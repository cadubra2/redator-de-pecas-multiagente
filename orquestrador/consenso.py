"""Consenso entre juízes: agrupa os defeitos que apontam o mesmo trecho da peça.

Dois defeitos são o mesmo quando os trechos citados se sobrepõem (um contém boa parte do outro) ou são
muito parecidos. O grupo apontado por pelo menos dois juízes entra no consenso; o resto é sugestão.
"""
import re
import unicodedata
from difflib import SequenceMatcher


def _norm(t):
    t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", re.sub(r"\s+", " ", t)).strip()


def mesmo_trecho(a, b):
    a, b = _norm(a), _norm(b)
    if not a or not b:
        return False
    m = SequenceMatcher(None, a, b).find_longest_match(0, len(a), 0, len(b))
    return m.size >= min(25, len(a), len(b)) or SequenceMatcher(None, a, b).ratio() >= 0.6


def agrupa(avaliacoes):
    """avaliacoes: [{"juiz": 1, "defeitos": [...]}, ...] -> grupos [{"juizes": {1, 3}, "defeitos": [...]}]."""
    grupos = []
    for av in avaliacoes:
        for d in av.get("defeitos") or []:
            for g in grupos:
                if any(mesmo_trecho(d.get("trecho"), x.get("trecho")) for x in g["defeitos"]):
                    g["juizes"].add(av["juiz"])
                    g["defeitos"].append(dict(d, juiz=av["juiz"]))
                    break
            else:
                grupos.append({"juizes": {av["juiz"]}, "defeitos": [dict(d, juiz=av["juiz"])]})
    grupos.sort(key=lambda g: (-len(g["juizes"]), g["defeitos"][0].get("criterio") or ""))
    return grupos


def lista_para_redator(grupos):
    """Texto de feedback: primeiro o consenso (2+ juízes), depois as sugestões de um juiz só."""
    cons = [g for g in grupos if len(g["juizes"]) >= 2]
    sol = [g for g in grupos if len(g["juizes"]) < 2]
    linhas = [f"## Defeitos de consenso ({len(cons)}): corrija todos"]
    for i, g in enumerate(cons, 1):
        d = g["defeitos"][0]
        linhas.append(f"C{i}. [{d.get('criterio')}] juízes {sorted(g['juizes'])} | trecho: \"{d.get('trecho')}\" | "
                      f"problema: {d.get('problema')} | correção sugerida: {d.get('correcao')}")
    linhas.append(f"\n## Apontados por um juiz só ({len(sol)}): aplique só se não contrariar a skill nem as fontes")
    for i, g in enumerate(sol, 1):
        d = g["defeitos"][0]
        linhas.append(f"S{i}. [{d.get('criterio')}] trecho: \"{d.get('trecho')}\" | problema: {d.get('problema')} | "
                      f"correção sugerida: {d.get('correcao')}")
    return "\n".join(linhas)
