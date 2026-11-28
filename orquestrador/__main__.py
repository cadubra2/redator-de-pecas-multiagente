"""Linha de comando do loop.

  python -m orquestrador                                   caso de exemplo, modo simulado (sem chave)
  python -m orquestrador --caso casos/plano-de-saude-home-care --rodadas 6 --meta 90
  python -m orquestrador --saida execucoes/teste --paciencia 2

O provedor de cada papel vem do .env (LLM_PROVEDOR, LLM_PROVEDOR_REDATOR, LLM_PROVEDOR_JUIZ...).
"""
import argparse
import os
import sys

from .loop import RAIZ, Config, Loop


def carrega_env(caminho=os.path.join(RAIZ, ".env")):
    if not os.path.exists(caminho):
        return
    with open(caminho, encoding="utf-8") as f:
        for linha in f.read().splitlines():
            linha = linha.strip()
            if linha and not linha.startswith("#") and "=" in linha:
                k, _, v = linha.partition("=")
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def main(argv=None):
    carrega_env()
    ap = argparse.ArgumentParser(description="Loop Redator → Revisor ⇄ Crítico → 3 juízes cegos")
    ap.add_argument("--caso", default=os.path.join(RAIZ, "casos", "ms-pretericao-parnaiba"))
    ap.add_argument("--saida", default=None, help="pasta das versões e notas (padrão: execucoes/<caso>)")
    ap.add_argument("--rodadas", type=int, default=None, help="máximo de rodadas (padrão: 2 no simulado, 6 no real)")
    ap.add_argument("--meta", type=float, default=90.0)
    ap.add_argument("--paciencia", type=int, default=2)
    a = ap.parse_args(argv)
    simulado = (os.environ.get("LLM_PROVEDOR") or "simulado").lower() == "simulado"
    saida = a.saida or os.path.join(RAIZ, "execucoes", os.path.basename(os.path.normpath(a.caso)))
    cfg = Config(caso=a.caso, saida=saida, meta=a.meta, paciencia=a.paciencia,
                 max_rodadas=a.rodadas or (2 if simulado else 6))
    print(f"caso: {a.caso}\nsaída: {saida}\nprovedor padrão: {os.environ.get('LLM_PROVEDOR') or 'simulado'}")
    Loop(cfg).rodar()
    return 0


if __name__ == "__main__":
    sys.exit(main())
