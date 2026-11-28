"""Testes do orquestrador (sem chave de API).

    python -m unittest discover -s testes -v
"""
import json
import os
import shutil
import tempfile
import unittest

from orquestrador.consenso import agrupa, lista_para_redator, mesmo_trecho
from orquestrador.loop import RAIZ, Config, Loop, separa_mudancas, verificar

PECA_MINIMA = """[ENDERECAMENTO] AO JUÍZO DA VARA CÍVEL DA COMARCA DE CIDADE EXEMPLO
# 1. DOS FATOS
O Autor foi aprovado em **2º lugar** no concurso, e o Município, durante a validade do certame, contratou temporários para a mesma função, razão pela qual ele pede a nomeação no cargo para o qual foi aprovado e que hoje é exercido por vínculo precário.
# 2. DOS PEDIDOS
Ante o exposto, requer:
- **a procedência do pedido** para determinar a nomeação do Autor.
Termos em que pede deferimento.
"""


def juiz(nota, trecho="contratou temporários para a mesma função"):
    crit = {"A": 20, "B": 20, "C": 15, "D": 15, "E": 10, "F": 15, "G": 5}
    falta = 100 - nota
    crit["A"] -= falta  # tira tudo do critério A, só para a soma bater
    return {"nota": nota, "criterios": crit, "defeitos": [{"criterio": "A", "trecho": trecho, "problema": "x", "correcao": "y"}]}


class Silencioso:
    def __init__(self):
        self.linhas = []

    def __call__(self, *a):
        self.linhas.append(" ".join(str(x) for x in a))


def grava_respostas(pasta, medias_por_rodada):
    """Respostas gravadas mínimas: o mesmo texto em toda rodada e três juízes com a nota pedida."""
    for r, nota in enumerate(medias_por_rodada, 1):
        base = os.path.join(pasta, f"r{r}")
        os.makedirs(base)
        for nome, conteudo in (("redator-1.md", PECA_MINIMA), ("revisor-1.md", PECA_MINIMA),
                               ("critico-1.json", json.dumps({"veredito": "APROVADO", "correcoes": []}))):
            with open(os.path.join(base, nome), "w", encoding="utf-8") as f:
                f.write(conteudo)
        for j in (1, 2, 3):
            with open(os.path.join(base, f"juiz{j}-1.json"), "w", encoding="utf-8") as f:
                json.dump(juiz(nota), f)


class TestConsenso(unittest.TestCase):
    def test_mesmo_trecho_tolera_recorte_e_acento(self):
        self.assertTrue(mesmo_trecho("Em 10/03/2026, depois do início dos contratos temporários, o Impetrante protocolou",
                                     "depois do inicio dos contratos temporarios"))
        self.assertFalse(mesmo_trecho("a liminar abre com uma frase solta", "o pedido de exibição quebra a ordem"))

    def test_agrupa_e_ordena_pelo_numero_de_juizes(self):
        avs = [{"juiz": 1, "defeitos": [{"trecho": "fato deduzido sem apoio na fonte do caso", "criterio": "F"},
                                        {"trecho": "frase isolada que só um juiz viu", "criterio": "A"}]},
               {"juiz": 2, "defeitos": [{"trecho": "Fato deduzido sem apoio na fonte do caso.", "criterio": "F"}]},
               {"juiz": 3, "defeitos": [{"trecho": "fato deduzido sem apoio na fonte", "criterio": "F"}]}]
        g = agrupa(avs)
        self.assertEqual(g[0]["juizes"], {1, 2, 3})
        self.assertEqual(g[1]["juizes"], {1})
        texto = lista_para_redator(g)
        self.assertIn("Defeitos de consenso (1)", texto)
        self.assertIn("Apontados por um juiz só (1)", texto)


class TestUtilitarios(unittest.TestCase):
    def test_separa_mudancas(self):
        peca, mud = separa_mudancas("texto da peça\n---MUDANCAS---\n- cortei o 3.2")
        self.assertEqual(peca, "texto da peça\n")
        self.assertEqual(mud, "- cortei o 3.2")

    def test_verificador_pega_texto_picado(self):
        picado = "# 1. DOS FATOS\n" + "\n".join([
            "O Autor prestou o concurso público para o cargo de professor em 2025.",
            "O resultado final foi homologado pelo Município no mês de julho.",
            "O Autor ficou em segundo lugar na lista de classificação final.",
            "O Município contratou seis professores temporários no ano seguinte.",
            "O requerimento de nomeação do Autor continua sem nenhuma resposta."])
        regras = {r for r, _, _ in verificar(picado)}
        self.assertIn("7 Texto seco: parágrafos curtos demais", regras)
        self.assertIn("1 Poucos conectivos", regras)

    def test_verificador_pega_nao_x_mas_y(self):
        regras = {r for r, _, _ in verificar("# 1. DO DIREITO\nA cirurgia não é estética, mas terapêutica, conforme o laudo do médico assistente, razão pela qual a negativa é abusiva e deve ser afastada pelo Juízo.")}
        self.assertTrue(any("Não é X, mas Y" in r for r in regras), regras)


class TestLoop(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.environ["LLM_PROVEDOR"] = "simulado"
        for k in ("LLM_PROVEDOR_REDATOR", "LLM_PROVEDOR_REVISOR", "LLM_PROVEDOR_CRITICO", "LLM_PROVEDOR_JUIZ"):
            os.environ.pop(k, None)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def loop(self, respostas, **kw):
        cfg = Config(caso=os.path.join(RAIZ, "casos", "ms-pretericao-parnaiba"), saida=os.path.join(self.tmp, "saida"),
                     respostas=respostas, log=Silencioso(), **kw)
        return Loop(cfg).rodar()

    def test_exemplo_gravado_de_ponta_a_ponta(self):
        res = self.loop(os.path.join(RAIZ, "respostas_gravadas"), max_rodadas=2)
        self.assertEqual([r["notas"] for r in res["rodadas"]], [[81.5, 80.0, 83.0], [85.0, 86.5, 89.5]])
        self.assertEqual(res["melhor"], "v2")
        self.assertAlmostEqual(res["melhor_media"], 87.0)  # o juiz 2 declarou 87, mas os critérios somam 86,5
        saida = os.path.join(self.tmp, "saida")
        for f in ("v1.md", "v2.md", "melhor.md", "placar.json", "consenso-v2.md", "nota-j3-v2.json"):
            self.assertTrue(os.path.exists(os.path.join(saida, f)), f)
        with open(os.path.join(saida, "consenso-v2.md"), encoding="utf-8") as f:
            self.assertIn("Defeitos de consenso", f.read())

    def test_para_quando_atinge_a_meta_duas_vezes(self):
        r = os.path.join(self.tmp, "resp")
        grava_respostas(r, [80, 92, 93, 99])
        res = self.loop(r, max_rodadas=4, meta=90)
        self.assertEqual(len(res["rodadas"]), 3)
        self.assertIn("meta", res["parada"])
        self.assertEqual(res["melhor"], "v3")

    def test_para_no_plato_e_guarda_a_melhor(self):
        r = os.path.join(self.tmp, "resp")
        grava_respostas(r, [86, 84, 85, 99])
        res = self.loop(r, max_rodadas=4, meta=95, paciencia=2)
        self.assertEqual(len(res["rodadas"]), 3)
        self.assertIn("platô", res["parada"])
        self.assertEqual(res["melhor"], "v1")
        self.assertTrue(res["rodadas"][1]["situacao"].startswith("descartada"))


if __name__ == "__main__":
    unittest.main()
