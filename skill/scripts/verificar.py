#!/usr/bin/env python3
"""Aponta, sem corrigir, os desvios das regras da skill numa peça.

Uso:
    python verificar.py peca.docx
    python verificar.py peca.md        (mesma marcação do gerar_docx.py)
    python verificar.py peca.txt       (texto corrido, um parágrafo por linha)
    python verificar.py --negrito peca.docx   (lista só o negrito de cada parágrafo)

O relatório é um mapa para a revisão humana ou do Claude: cada alerta traz o
número do parágrafo (P001...), a regra e o trecho. Alerta não é sentença; um
trecho apontado pode estar certo no contexto (ex.: dois-pontos de uma
qualificação). O que o script não pega (tese que dá voltas, argumento repetido
com outras palavras, pequenezas) continua sendo trabalho de leitura.

Ideia inspirada no detector do projeto jusmanizer (github.com/brunoflma/jusmanizer,
licença MIT), adaptada às regras da skill `voz-juridica`.
"""
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

# ---------------------------------------------------------------- leitura

TIT_ESTILOS = {"No Spacing": "n1", "Subtopico 1": "n2", "sub sub": "n3"}
TRANSC_ESTILOS = {"Juris/Citação", "Letra de Lei"}


def ler_docx(caminho):
    import docx  # python-docx
    d = docx.Document(caminho)
    pars = []
    for p in d.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        nome = p.style.name
        if nome in TIT_ESTILOS:
            tipo = "titulo"
        elif nome in TRANSC_ESTILOS:
            tipo = "transcricao"
        elif nome == "Pedidos":
            tipo = "pedido"
        elif nome in ("Endereço", "Intense Quote", "Default"):
            tipo = "parte_fixa"
        else:
            tipo = None  # decidir pela heurística
        if tipo is None:
            recuo = p.paragraph_format.left_indent or p.style.paragraph_format.left_indent
            if recuo is not None and recuo.cm >= 1.5:
                tipo = "transcricao"
        chars = sum(len(r.text) for r in p.runs if r.text.strip())
        bold = sum(len(r.text) for r in p.runs if r.text.strip() and (r.bold or (r.bold is None and p.style.font.bold)))
        trechos, atual = [], ""
        for r in p.runs:
            if r.bold or (r.bold is None and p.style.font.bold):
                atual += r.text
            elif atual.strip():
                trechos.append(atual.strip()); atual = ""
            else:
                atual = ""
        if atual.strip():
            trechos.append(atual.strip())
        pars.append({"texto": t, "tipo": tipo, "neg": (bold / chars) if chars else 0.0, "tem_neg": bold > 0,
                     "trechos": trechos})
    rodape = False
    for rel in d.part.rels.values():
        if rel.reltype.endswith("/footnotes"):
            xml = rel.target_part.blob.decode("utf-8", "ignore")
            rodape = xml.count("<w:footnote ") > 2  # 2 são separadores do Word
    return pars, rodape


def ler_md(caminho):
    pars = []
    for linha in Path(caminho).read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        s = linha.strip()
        if s.startswith("#"):
            pars.append({"texto": s.lstrip("#").strip(), "tipo": "titulo", "neg": 0.0})
        elif s.startswith(">"):
            pars.append({"texto": s.lstrip(">").strip(), "tipo": "transcricao", "neg": 0.0})
        elif s.startswith("- "):
            pars.append({"texto": re.sub(r"\*+", "", s[2:]), "tipo": "pedido", "neg": 0.0, "tem_neg": "**" in s,
                         "trechos": re.findall(r"\*\*(.+?)\*\*", s)})
        elif s.startswith("[ENDERECAMENTO]") or s.startswith("[ACAO]"):
            pars.append({"texto": s.split("]", 1)[1].strip(), "tipo": "parte_fixa", "neg": 0.0})
        else:
            neg = 0.0
            m = re.fullmatch(r"\*\*(.+)\*\*", s)
            if m:
                neg = 1.0
            pars.append({"texto": re.sub(r"\*+", "", s), "tipo": None, "neg": neg, "tem_neg": "**" in s,
                         "trechos": re.findall(r"\*\*(.+?)\*\*", s)})
    return pars, False


def ler_txt(caminho):
    pars = []
    for linha in Path(caminho).read_text(encoding="utf-8").splitlines():
        if linha.strip():
            pars.append({"texto": linha.strip(), "tipo": None, "neg": 0.0})
    return pars, False


RE_TIT_NUM = re.compile(r"^(\d+(\.\d+)*\.?|[IVXL]+(\.[IVXL]+)*\s*[\.\-–—)]|[A-H]\))\s+\S")


def parece_titulo(t):
    if "OAB" in t:
        return False
    palavras = t.split()
    if len(palavras) > 25:
        return False
    if RE_TIT_NUM.match(t):
        return True
    letras = [c for c in t if c.isalpha()]
    return len(palavras) <= 14 and letras and sum(c.isupper() for c in letras) / len(letras) > 0.85


RE_REF_JULGADO = re.compile(r"^\(?\s*(STF|STJ|TRF|TJ|TST|TRT|TNU|REsp|RE |AgInt|AREsp|AC|MS|Processo|Apela)", re.I)


def parece_transcricao(t):
    """Ementa em caixa alta, linha de referência de julgado ou dispositivo de lei."""
    inicio = t.split()[:4]
    if len(inicio) >= 3 and all(w.isupper() or not any(c.isalpha() for c in w) for w in inicio) and palavras(t) >= 25:
        return True  # ementa: "ADMINISTRATIVO. SERVIDOR PÚBLICO. REMOÇÃO ..."
    if RE_REF_JULGADO.match(t) and re.search(r"relator|julgad|publica|dje|turma|c[aâ]mara", t, re.I):
        return True
    if re.match(r"^(Art\.|§|Parágrafo único)", t):
        return True
    return False


RE_ENDERECAMENTO = re.compile(r"^\s*(AO\s|À\s|AOS\s|EXCELENT|EXMO|ILUSTR|JUÍZO|JUIZO|EGR[ÉE]GI)", re.I)


def classificar(pars):
    """Completa o tipo de cada parágrafo e marca o que vem antes do 1º tópico numerado."""
    viu_topico = False
    for p in pars:
        if p["tipo"] is None:
            if not viu_topico and RE_ENDERECAMENTO.match(p["texto"]):
                p["tipo"] = "parte_fixa"  # "AO JUÍZO...", "EXCELENTÍSSIMO..." não é título
            elif parece_transcricao(p["texto"]):
                p["tipo"] = "transcricao"
            elif parece_titulo(p["texto"]):
                p["tipo"] = "titulo"
            else:
                p["tipo"] = "corpo"
        if p["tipo"] == "titulo" and RE_TIT_NUM.match(p["texto"]):
            viu_topico = True
        p["cabecalho"] = not viu_topico  # endereçamento, qualificação, nome da ação
    return pars


# ---------------------------------------------------------------- regras

def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


PROIBIDAS = {
    "fórmula vazia": [
        "insta salientar", "insta frisar", "cumpre destacar", "cumpre salientar", "cumpre frisar",
        "cumpre esclarecer", "vale ressaltar", "vale frisar", "vale mencionar", "vale dizer",
        "vale notar", "mister frisar", "mister se faz", "nesse diapasao", "neste diapasao",
        "nessa toada", "destarte", "como e cedico", "e cedico", "data venia", "data maxima venia",
        "com a devida venia", "com a maxima venia", "diga-se de passagem", "ressalta-se",
        "ressalte-se", "frise-se", "repise-se", "repita-se", "e importante destacar",
        "e importante mencionar", "importante destacar", "de ja, ressalta-se", "pois bem",
        "por mero amor ao debate", "remansosa jurisprudencia", "pretorio excelso",
    ],
    "exagero": [
        "cristalin", "flagrant", "absurd", "teratologic", "inquestionav", "incontestav",
        "irrefutav", "inegavel", "indiscutiv", "inequivoc", "clarividente", "esdruxul",
        "gritante", "escandalos", "kafkian", "famigerad", "sobejamente", "cabalmente",
        "fere de morte", "dilacer", "a troco de nada", "salta aos olhos", "clareza solar",
        "mais do que evidente", "mais que evidente", "totalmente ilegal", "completamente ilegal",
        "extremamente ilegal", "absolutamente", "surpreendentemente", "infelizmente", "descaso",
        "saga", "calvario", "via crucis", "gravissim", "ilegalidade patente", "e patente",
    ],
    "coloquial": [
        "deu entrada", "entrou com", "ficou sabendo", "tem que", "a lei manda", "dor de cabeca",
        "topou", "topasse", "de primeira viagem", "recalcular as rotas",
    ],
    "cara de IA": [
        "em suma", "vale notar", "em ultima analise", "o cerne da", "no cerne da",
        "a verdadeira questao", "o que realmente importa", "cinge-se a controversia",
    ],
}

PRIMEIRA_PESSOA = re.compile(
    r"\b(demonstraremos|passaremos|veremos|colacionamos|trazemos|ressaltamos|destacamos|"
    r"entendemos|queremos|pretendemos|mostraremos|nosso|nossa|nossos|nossas|a gente)\b", re.I)
NAO_X_MAS_Y = re.compile(
    r"\bn[aã]o (se trata|[ée]|s[aã]o|foi|apenas|somente|s[oó])\b[^.;]{0,120}?\bmas\b"
    r"|\bn[aã]o (apenas|somente|s[oó])\b[^.;]{0,120}?,\s*como\b", re.I)
# formas invertidas: "Y, e não X" / "Y, e sim X"
NAO_INVERTIDO = re.compile(
    r",\s*e\s+(n[aã]o|sim)\s+(a|o|as|os|de|da|do|das|dos|em|na|no|um|uma|pela|pelo|para|à|ao|sua|seu)\b", re.I)
PROTESTO = re.compile(r"(protest\w*[^.;]{0,60}prova|todos os meios de prova|todas as provas (em direito )?admitid)", re.I)
DOC = re.compile(r"\(?\b(?:doc|docs|documento)\.?\s*(?:n[ºo°]\.?\s*)?(\d+(?:\.\d+)?)", re.I)
CAIXA_ALTA = re.compile(r"\b(?:[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{3,}\s+){2,}[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{3,}\b")
LEI_REVOGADA = re.compile(r"\b(1\.?533/?(19)?51)\b")
FECHO_ERRADO = re.compile(r"(termos em que espera|nestes termos|neste termos|pede e espera deferimento)", re.I)
CONECTIVOS = re.compile(
    r"\b(porque|pois|uma vez que|j[aá] que|visto que|por isso|assim|portanto|de modo que|raz[aã]o pela qual|"
    r"ocorre que|entretanto|contudo|todavia|no entanto|al[eé]m disso|ademais|ainda que|embora|desta forma|"
    r"dessa forma|desse modo|deste modo|com efeito|logo|isto porque|isso porque|diante d|tanto [eé] assim|"
    r"na mesma data|somente depois|soma-se|em seguida|por sua vez|com base n\w+|no caso|nesse per[ií]odo|"
    r"do mesmo modo|da mesma forma|afinal)\b"
    # retomada nominal no começo do parágrafo: "Esse histórico", "Tal exigência", "Foi essa conduta"
    r"|^(ess[ea]s?|est[ea]s?|tal|tais|foi ess[ea]|nesse|nessa|desse|dessa|com isso|recebid[oa]s?)\b", re.I | re.M)
# citar a mesma norma várias vezes é normal; o alerta de repetição só olha os fatos
NORMATIVAS = {"lei", "resolucao", "decreto", "emenda", "constitucional", "constituicao", "portaria",
              "sumula", "tema", "cnmp", "cpc", "cf", "edital", "item", "anexo", "quadro", "inciso"}
FIM_FRASE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ])")


def frases_de(t):
    return [f for f in FIM_FRASE.split(t) if f.strip()]


def palavras(t):
    return len(t.split())


def verificar(pars, rodape):
    al = defaultdict(list)

    def add(regra, i, trecho):
        al[regra].append((i, trecho if len(trecho) <= 160 else trecho[:157] + "..."))

    docs = defaultdict(list)
    corpo_seq = []  # (id, nº de frases, palavras, conectivos) dos parágrafos de corpo
    corpo_txt = []  # (id, texto sem acento) para achar o fato repetido
    neg_corpo = []  # (id, tem negrito?) dos parágrafos de argumento
    neg_total = [0, 0]  # palavras em negrito, palavras do corpo
    neg_pedido = []  # (id, tem negrito?) dos pedidos
    for i, p in enumerate(pars, 1):
        tipo = p["tipo"]
        # o texto das marcas [[ ... ]] e os endereços web não são texto do escritório
        t = re.sub(r"\[\[.*?\]\]", "", p["texto"])
        t = re.sub(r"https?://\S+", "", t).strip()
        if not t:
            continue
        st = sem_acento(t)

        if tipo == "titulo":
            if re.match(r"^[IVXL]+(\.[IVXL]+)*\s*[\.\-–—)]|^[A-H]\)", t):
                add("12 Numeração (romanos ou letras no título)", i, t)
            if t.rstrip().endswith(":") or re.search(r"\s[–—\-→]\s|→", t):
                add("4 Título com dois-pontos, travessão ou seta", i, t)
            corpo_tit = RE_TIT_NUM.sub("", t)
            if palavras(corpo_tit) > 10:
                add("4 Título longo (mais de 10 palavras)", i, t)
            if "jurisprud" in st and palavras(t) <= 5:
                add("8 Tópico só de jurisprudência (ela vai dentro de cada tópico)", i, t)
            continue

        if tipo in ("transcricao", "parte_fixa"):
            continue

        # vocabulário
        for grupo, lista in PROIBIDAS.items():
            for termo in lista:
                if re.search(r"\b" + re.escape(termo), st):
                    add(f"14 Vocabulário: {grupo}", i, f"«{termo}» em: {t}")
        if NAO_X_MAS_Y.search(t):
            add("14 «Não é X, mas Y»", i, NAO_X_MAS_Y.search(t).group(0))
        elif NAO_INVERTIDO.search(t):
            add("14 «Y, e não X» (forma invertida do «não é X, mas Y»)", i, t)
        if tipo in ("corpo", None) and not p["cabecalho"]:
            corpo_txt.append((i, st))
            if palavras(t) >= 40:
                neg_corpo.append((i, p.get("tem_neg")))
            trechos = p.get("trechos") or []
            n_neg = sum(palavras(x) for x in trechos)
            neg_total[0] += n_neg
            neg_total[1] += palavras(t)
            longos = [x for x in trechos if palavras(x) > 12]
            if longos:
                add("10 Negrito longo (destaque frases curtas, de 2 a 10 palavras)", i, longos[0])
            elif palavras(t) >= 30 and n_neg / palavras(t) > 0.35:
                add("10 Negrito demais no parágrafo (no máximo um quarto dele)", i,
                    " … ".join(trechos))
        if tipo == "pedido":
            neg_pedido.append((i, p.get("tem_neg")))
        if PRIMEIRA_PESSOA.search(t):
            add("14 Primeira pessoa", i, PRIMEIRA_PESSOA.search(t).group(0) + " em: " + t)
        if LEI_REVOGADA.search(t):
            add("15 Lei revogada (Lei 1.533/51; use a Lei 12.016/2009)", i, t)

        if tipo == "pedido" or p["cabecalho"]:
            if PROTESTO.search(t):
                add("13 Protesto genérico por provas", i, t)
            for m in DOC.finditer(t):
                docs[m.group(1)].append(i)
            continue

        # dois-pontos no meio da prosa (o do fim do parágrafo apresenta transcrição ou lista;
        # o de dentro das marcas [[ ... ]] é da própria skill)
        sem_marca = re.sub(r"\[\[.*?\]\]", "", t).rstrip()
        meio = sem_marca[:-1] if sem_marca.endswith(":") else sem_marca
        if ":" in meio and not re.search(r"\bin verbis:\s*$", sem_marca, re.I):
            add("2 Dois-pontos na prosa", i, t)
        if re.search(r"[!?]", t):
            add("3 Exclamação ou pergunta retórica", i, t)
        m = CAIXA_ALTA.search(t)
        if m:
            add("10 Caixa alta de ênfase no corpo", i, m.group(0))
        if p["neg"] >= 0.8 and palavras(t) >= 40 and len(frases_de(t)) > 1:
            add("10 Negrito no parágrafo (quase) inteiro", i, t)
        n = palavras(t)
        if n > 70:
            add("7 Parágrafo longo (acima de 70 palavras; divida em dois ligados por conectivo)", i, f"{n} palavras: {t}")
        frases = frases_de(t)
        if len(frases) >= 3 and not CONECTIVOS.findall(t):
            add("1 Parágrafo sem conectivo (frases soltas, uma atrás da outra)", i, t)
        if len(frases) >= 4 and sum(palavras(f) for f in frases) / len(frases) < 9:
            add("1/7 Texto picado (frases curtas e soltas)", i, t)
        if not re.search(r"\[\[.*\]\]", t) and n >= 12:
            corpo_seq.append((i, len(frases), n, len(CONECTIVOS.findall(t))))
        if re.search(r"\b(o|a) (autora?|impetrante|requerente|reclamante)s? (afirma|alega|sustenta|diz|informa) que\b", t, re.I):
            add("5 Fato da cliente atribuído a ela («afirma que»)", i, t)
        if re.search(r"\b(provavelmente|ao que parece|aparentemente|salvo melhor ju[ií]zo|talvez)\b", t, re.I):
            add("5 Ressalva que enfraquece o argumento", i, t)
        if PROTESTO.search(t):
            add("13 Protesto genérico por provas", i, t)
        if FECHO_ERRADO.search(t):
            add("13 Fecho fora do padrão («Termos em que pede deferimento.»)", i, t)
        for m in DOC.finditer(t):
            docs[m.group(1)].append(i)

    for num, onde in docs.items():
        if len(onde) > 1:
            add("6 Documento citado mais de uma vez (cite só na 1ª menção)",
                onde[1], f"doc. {num} aparece {len(onde)} vezes: P" + ", P".join(f"{x:03d}" for x in onde))
    # sequência de parágrafos de uma frase só (o texto picado que os sócios mais rejeitam)
    seq = []
    for k, (i, nf, n, c) in enumerate(corpo_seq):
        contiguo = seq and i == seq[-1] + 1
        if nf == 1 and n < 35:
            seq = seq + [i] if contiguo else [i]
        else:
            if len(seq) >= 3:
                add("7 Parágrafos de uma frase em sequência (junte num parágrafo encorpado)",
                    seq[0], "P" + ", P".join(f"{x:03d}" for x in seq))
            seq = []
    if len(seq) >= 3:
        add("7 Parágrafos de uma frase em sequência (junte num parágrafo encorpado)",
            seq[0], "P" + ", P".join(f"{x:03d}" for x in seq))
    if corpo_seq:
        media = sum(x[2] for x in corpo_seq) / len(corpo_seq)
        con = sum(x[3] for x in corpo_seq) / len(corpo_seq)
        um = sum(1 for x in corpo_seq if x[1] == 1) / len(corpo_seq)
        if media < 35:
            add("7 Texto seco: parágrafos curtos demais", 0,
                f"média de {media:.0f} palavras por parágrafo e {um:.0%} de parágrafos de uma frase "
                "(as peças boas do escritório ficam entre 37 e 51 palavras por parágrafo)")
        if media > 65:
            add("7 Parágrafos grandes demais", 0,
                f"média de {media:.0f} palavras por parágrafo (o alvo é de 40 a 60)")
        if con < 0.8:
            add("1 Poucos conectivos", 0,
                f"{con:.2f} conectivo ou retomada por parágrafo (o alvo é 1 ou mais)")
    # fato decisivo repetido: a mesma sequência de 6 palavras em 3 ou mais parágrafos de corpo
    vazias = {"a", "o", "as", "os", "de", "da", "do", "das", "dos", "e", "em", "na", "no", "que", "por",
              "para", "com", "um", "uma", "se", "ao", "à", "nos", "nas", "pela", "pelo", "art", "lei", "n"}
    onde = defaultdict(set)
    for i, st in corpo_txt:
        w = re.findall(r"[a-z0-9]+", st)
        for k in range(len(w) - 5):
            g = tuple(w[k:k + 6])
            if sum(1 for x in g if x not in vazias) >= 4 and not (set(g) & NORMATIVAS):
                onde[g].add(i)
    vistos = []
    for g, ids in sorted(onde.items(), key=lambda x: -len(x[1])):
        if len(ids) >= 3 and not any(set(g[:3]) <= set(v) for v in vistos):
            vistos.append(g)
            add("7 Fato repetido em vários parágrafos (narre uma vez e remeta)", min(ids),
                f"«{' '.join(g)}» em " + ", ".join(f"P{x:03d}" for x in sorted(ids)))
        if len(vistos) >= 5:
            break
    # negrito escasso: os sócios leem a peça pelos destaques
    conhecidos = [x for x in neg_corpo if x[1] is not None]
    sem = [i for i, tn in conhecidos if not tn]
    if conhecidos and len(sem) / len(conhecidos) > 0.4:
        add("10 Negrito escasso (negrite o trecho decisivo de cada parágrafo)", sem[0],
            f"{len(sem)} de {len(conhecidos)} parágrafos de argumento sem negrito: " + ", ".join(f"P{x:03d}" for x in sem[:12]))
    if neg_total[1] >= 300 and neg_total[0] / neg_total[1] > 0.25:
        add("10 Negrito em excesso na peça (grifar demais é o mesmo que não grifar)", 0,
            f"{100 * neg_total[0] / neg_total[1]:.0f}% das palavras do corpo em negrito; o alvo é 15% a 20%")
    ped_sem = [i for i, tn in neg_pedido if tn is not None and not tn]
    if ped_sem:
        add("10 Pedido sem negrito no núcleo", ped_sem[0], ", ".join(f"P{x:03d}" for x in ped_sem))
    total_docs = sum(len(v) for v in docs.values())
    if rodape:
        add("9 Nota de rodapé (o escritório não usa)", 0, "o arquivo tem notas de rodapé")
    pend = [i for i, p in enumerate(pars, 1) if "[[" in p["texto"]]
    return al, total_docs, pend


def leitura_do_negrito(pars):
    """Mostra, parágrafo a parágrafo, só o que está em negrito (regra 10)."""
    print("Leitura do negrito: o que o juiz lê se ler só os destaques.\n")
    for i, p in enumerate(pars, 1):
        if p.get("cabecalho") or p["tipo"] in ("parte_fixa", "transcricao"):
            continue
        if p["tipo"] == "titulo":
            print(f"\n{p['texto']}")
            continue
        if "[[" in p["texto"] and len(re.sub(r"\[\[.*?\]\]", "", p["texto"]).split()) < 5:
            continue  # parágrafo que é só uma marca pendente
        if re.match(r"(Ante o exposto|Diante do exposto|Dá-se à causa|Termos em que|Nesses termos|[A-ZÀ-Ú][\w\s]+/[A-Z]{2},)", p["texto"]):
            continue  # fecho fixo
        trechos = p.get("trechos") or []
        print(f"  P{i:03d}  " + (" … ".join(trechos) if trechos else "(sem negrito)"))


def main():
    args = [a for a in sys.argv[1:] if a != "--negrito"]
    so_negrito = "--negrito" in sys.argv[1:]
    if len(args) != 1:
        sys.exit(__doc__)
    caminho = args[0]
    ext = Path(caminho).suffix.lower()
    if ext == ".docx":
        pars, rodape = ler_docx(caminho)
    elif ext == ".md":
        pars, rodape = ler_md(caminho)
    else:
        pars, rodape = ler_txt(caminho)
    pars = classificar(pars)
    if so_negrito:
        leitura_do_negrito(pars)
        return
    al, total_docs, pend = verificar(pars, rodape)

    print(f"Peça: {caminho}  ({len(pars)} parágrafos; citações de documento: {total_docs})")
    print("Títulos encontrados:")
    for i, p in enumerate(pars, 1):
        if p["tipo"] == "titulo":
            print(f"  P{i:03d}  {p['texto']}")
    if not al:
        print("\nNenhum alerta.")
    for regra in sorted(al, key=lambda r: (int(re.match(r"\d+", r).group(0)), r)):
        itens = al[regra]
        print(f"\n[{regra}]  {len(itens)} ocorrência(s)")
        for i, trecho in itens:
            print(f"  P{i:03d}  {trecho}")
    if pend:
        print("\nMarcações pendentes [[ ... ]] em: " + ", ".join(f"P{i:03d}" for i in pend))


if __name__ == "__main__":
    main()
