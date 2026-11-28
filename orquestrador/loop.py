"""O loop multiagente: Redator → verificador → Revisor ⇄ Crítico → 3 juízes cegos → consenso.

Cada chamada a um juiz é uma conversa NOVA, que recebe só a rubrica, a skill, as fontes e a peça. O juiz
nunca vê notas anteriores, versões antigas nem a lista de mudanças: foi assim que a nota parou de inflar.
"""
import glob
import importlib.util
import json
import os
import re
import statistics
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from .consenso import agrupa, lista_para_redator
from .provedores import ErroLLM, provedor_para

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEPARADOR = "---MUDANCAS---"
# alertas do verificador que nunca se ignoram (texto picado, parágrafo sem conectivo, parágrafo longo...)
BLOQUEANTES = re.compile(r"^(1 |1/7 |7 )")


@dataclass
class Config:
    caso: str
    saida: str
    respostas: str = os.path.join(RAIZ, "respostas_gravadas")
    meta: float = 90.0
    max_rodadas: int = 6
    paciencia: int = 2           # rodadas sem superar a melhor versão antes de parar (platô)
    juizes: int = 3
    max_sub_critico: int = 3     # idas e voltas Revisor ⇄ Crítico por rodada
    max_verificador: int = 2     # tentativas do Revisor para zerar os alertas bloqueantes
    log: object = field(default=print)


def _ler(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def _grava(p, texto):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(texto)


def texto_da_skill():
    partes = [_ler(os.path.join(RAIZ, "skill", "SKILL.md"))]
    for p in sorted(glob.glob(os.path.join(RAIZ, "skill", "references", "*.md"))):
        partes.append(f"\n\n# ARQUIVO {os.path.basename(p)}\n\n" + _ler(p))
    return "".join(partes)


def texto_das_fontes(caso):
    arqs = sorted(glob.glob(os.path.join(caso, "*.txt")) + glob.glob(os.path.join(caso, "*.md")))
    if not arqs:
        raise FileNotFoundError(f"nenhuma fonte (.txt/.md) em {caso}")
    return "\n\n".join(f"=== FONTE {os.path.basename(p)} ===\n{_ler(p)}" for p in arqs)


def papel(nome):
    return _ler(os.path.join(RAIZ, "papeis", f"{nome}.md"))


def extrai_json(texto):
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", (texto or "").strip())
    i = t.find("{")
    if i < 0:
        raise ErroLLM("a resposta não contém JSON")
    return json.JSONDecoder().raw_decode(t[i:])[0]


def separa_mudancas(texto):
    peca, _, mud = (texto or "").partition(SEPARADOR)
    return peca.strip() + "\n", mud.strip()


_VERIF = None


def verificar(peca):
    """Roda skill/scripts/verificar.py sobre o texto e devolve [(regra, parágrafo, trecho)]."""
    global _VERIF
    if _VERIF is None:
        spec = importlib.util.spec_from_file_location("verificar", os.path.join(RAIZ, "skill", "scripts", "verificar.py"))
        _VERIF = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_VERIF)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "peca.md")
        _grava(p, peca)
        pars, rodape = _VERIF.ler_md(p)
        al, _, _ = _VERIF.verificar(_VERIF.classificar(pars), rodape)
    return [(regra, i, trecho) for regra, itens in sorted(al.items()) for i, trecho in itens]


class Loop:
    def __init__(self, cfg):
        self.cfg = cfg
        self.skill = texto_da_skill()
        self.fontes = texto_das_fontes(cfg.caso)
        self.rubrica = _ler(os.path.join(RAIZ, "rubrica", "rubrica.md"))
        self.placar = []
        self._provedores = {}

    # ------------------------------------------------------------------ chamadas aos papéis
    def chama(self, nome_papel, rodada, sistema, usuario):
        return provedor_para(nome_papel, self.cfg.respostas, self._provedores).completar(nome_papel, rodada, sistema, usuario)

    def redigir(self, rodada, base, feedback):
        usuario = f"# FONTES DO CASO\n{self.fontes}"
        if base:
            usuario += f"\n\n# MELHOR VERSÃO ATÉ AGORA\n{base}\n\n# DEFEITOS APONTADOS PELOS JUÍZES CEGOS\n{feedback}"
        else:
            usuario += "\n\nEscreva a primeira versão da peça a partir das fontes."
        return separa_mudancas(self.chama("redator", rodada, papel("redator") + "\n\n# SKILL\n" + self.skill, usuario))

    def revisar(self, rodada, peca, instrucoes):
        usuario = f"# FONTES DO CASO\n{self.fontes}\n\n# PEÇA\n{peca}\n\n# O QUE CORRIGIR\n{instrucoes}"
        return separa_mudancas(self.chama("revisor", rodada, papel("revisor") + "\n\n# SKILL\n" + self.skill, usuario))

    def criticar(self, rodada, peca):
        usuario = f"# FONTES DO CASO\n{self.fontes}\n\n# PEÇA REVISADA\n{peca}"
        return extrai_json(self.chama("critico", rodada, papel("critico") + "\n\n# SKILL\n" + self.skill, usuario))

    def julgar(self, rodada, peca):
        """Três juízes em paralelo, cada um numa chamada nova, sem nenhum histórico."""
        sistema = papel("juiz-cego") + "\n\n# RUBRICA\n" + self.rubrica + "\n\n# SKILL\n" + self.skill
        usuario = f"# FONTES DO CASO\n{self.fontes}\n\n# PEÇA A AVALIAR\n{peca}"

        def um(j):
            av = extrai_json(self.chama(f"juiz{j}", rodada, sistema, usuario))
            av["juiz"] = j
            soma = sum(float(v) for v in (av.get("criterios") or {}).values())
            if av.get("criterios") and abs(soma - float(av["nota"])) > 0.01:
                av["nota_declarada"], av["nota"] = av["nota"], round(soma, 2)  # a soma dos critérios manda
            return av
        with ThreadPoolExecutor(self.cfg.juizes) as ex:
            return list(ex.map(um, range(1, self.cfg.juizes + 1)))

    # ------------------------------------------------------------------ uma rodada
    def rodada(self, n, base, feedback):
        log, pasta = self.cfg.log, self.cfg.saida
        peca, mud = self.redigir(n, base, feedback)
        log(f"  redator: v{n} escrita ({len(peca.split())} palavras)")
        anterior = None
        for t in range(1, self.cfg.max_verificador + 1):  # verificador por código
            alertas = verificar(peca)
            bloq = [a for a in alertas if BLOQUEANTES.match(a[0])]
            log(f"  verificador ({t}): {len(alertas)} alerta(s), {len(bloq)} bloqueante(s)")
            if not alertas or alertas == anterior:  # zerou, ou o Revisor não conseguiu mudar nada
                break
            anterior = alertas
            lista = "\n".join(f"- [{r}] P{i:03d}: {tr}" for r, i, tr in alertas)
            peca, m = self.revisar(n, peca, "Alertas do verificador automático:\n" + lista)
            mud += "\n" + m
        for s in range(1, self.cfg.max_sub_critico + 1):  # Revisor ⇄ Crítico
            v = self.criticar(n, peca)
            log(f"  crítico ({s}): {v.get('veredito')} {len(v.get('correcoes') or [])} correção(ões)")
            if v.get("veredito") == "APROVADO" or s == self.cfg.max_sub_critico:
                break
            lista = "\n".join(f"{k}) \"{c.get('trecho')}\": {c.get('o_que_fazer')}" for k, c in enumerate(v["correcoes"], 1))
            peca, m = self.revisar(n, peca, "Correções do Crítico:\n" + lista)
            mud += "\n" + m
        _grava(os.path.join(pasta, f"v{n}.md"), peca)
        _grava(os.path.join(pasta, f"mudancas-v{n}.md"), mud.strip() + "\n")
        avs = self.julgar(n, peca)
        for av in avs:
            _grava(os.path.join(pasta, f"nota-j{av['juiz']}-v{n}.json"), json.dumps(av, ensure_ascii=False, indent=1))
        notas = [float(a["nota"]) for a in avs]
        for a in avs:
            if "nota_declarada" in a:
                log(f"  juiz {a['juiz']}: declarou {a['nota_declarada']}, mas os critérios somam {a['nota']} (vale a soma)")
        grupos = agrupa(avs)
        fb = lista_para_redator(grupos)
        _grava(os.path.join(pasta, f"consenso-v{n}.md"), fb + "\n")
        media = round(statistics.mean(notas), 2)
        log(f"  juízes cegos: {notas} | média {media} | consenso: {sum(1 for g in grupos if len(g['juizes']) >= 2)} defeito(s)")
        return peca, media, notas, fb

    # ------------------------------------------------------------------ o loop
    def rodar(self):
        cfg, log = self.cfg, self.cfg.log
        os.makedirs(cfg.saida, exist_ok=True)
        melhor = {"versao": None, "media": -1.0, "peca": None, "feedback": None}
        sem_melhora, ant_meta = 0, False
        motivo = f"limite de {cfg.max_rodadas} rodadas"
        for n in range(1, cfg.max_rodadas + 1):
            log(f"[rodada {n}]")
            peca, media, notas, fb = self.rodada(n, melhor["peca"], melhor["feedback"])
            nova_melhor = media > melhor["media"]
            self.placar.append({"versao": f"v{n}", "notas": notas, "media": media,
                                "situacao": "nova melhor" if nova_melhor else f"descartada (melhor: {melhor['versao']})"})
            if nova_melhor:
                melhor = {"versao": f"v{n}", "media": media, "peca": peca, "feedback": fb}
                sem_melhora = 0
            else:
                sem_melhora += 1
            na_meta = media >= cfg.meta
            if na_meta and ant_meta:
                motivo = f"meta de {cfg.meta} atingida em duas rodadas seguidas"
                break
            if sem_melhora >= cfg.paciencia:
                motivo = f"platô: {cfg.paciencia} rodada(s) sem superar a {melhor['versao']}"
                break
            ant_meta = na_meta
        res = {"caso": os.path.basename(os.path.normpath(cfg.caso)), "meta": cfg.meta, "parada": motivo,
               "melhor": melhor["versao"], "melhor_media": melhor["media"], "rodadas": self.placar,
               "terminado_em": time.strftime("%Y-%m-%d %H:%M:%S")}
        _grava(os.path.join(cfg.saida, "placar.json"), json.dumps(res, ensure_ascii=False, indent=1))
        if melhor["peca"]:
            _grava(os.path.join(cfg.saida, "melhor.md"), melhor["peca"])
        log(f"fim: {motivo}. Melhor versão: {melhor['versao']} (média {melhor['media']}).")
        return res
