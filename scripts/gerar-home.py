#!/usr/bin/env python3
"""Gera data/home.json: só o que a home mostra (fluidez, 01/01/2027).

A home não precisa baixar pistas.json (1,2 MB), lojas.json e noticias.json
inteiros para montar: ela mostra 9 notícias, 6 pistas em destaque, 4 lojas
e os próximos eventos. Este arquivo leve (~15 KB) substitui os quatro
downloads no carregamento inicial; as páginas internas seguem buscando a
base completa da sua seção. Rodar junto da rotina de notícias (o
gerar-paginas-noticias.py chama no fim), para a home nunca ficar velha.
"""
import json
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def recortar(item, campos):
    return {c: item[c] for c in campos if item.get(c) not in (None, "")}


def gerar():
    noticias = json.loads((RAIZ / "data/noticias.json").read_text(encoding="utf-8"))
    noticias.sort(key=lambda n: (str(n.get("addedAt") or n.get("publishedAt") or ""),
                                 int(n.get("id") or 0)), reverse=True)
    pistas = json.loads((RAIZ / "data/pistas.json").read_text(encoding="utf-8"))
    lojas = json.loads((RAIZ / "data/lojas.json").read_text(encoding="utf-8"))
    eventos = json.loads((RAIZ / "data/eventos.json").read_text(encoding="utf-8"))
    if isinstance(eventos, dict):
        eventos = eventos.get("eventos", [])
    hoje = date.today().isoformat()
    home = {
        "noticias": [recortar(n, ("id", "title", "summary", "category", "addedAt",
                                  "publishedAt", "publishedLabel", "imageUrl",
                                  "imagePosition", "imageCredit", "sourceName"))
                     for n in noticias[:9]],
        "pistas": [recortar(p, ("name", "city", "uf", "address", "type", "photo",
                                "photoIllustrative", "photoCredit",
                                "photoCreditUrl", "note"))
                   for p in pistas if p.get("highlight")][:6],
        "lojas": [recortar(l, ("name", "url", "accent", "tagline", "specialty",
                               "base", "instagram")) for l in lojas[:4]],
        # eventos futuros (ou sem data final) + qualquer um com live marcada
        "eventos": [recortar(e, ("title", "start", "end", "place", "city", "uf",
                                 "category", "note", "sourceName", "sourceUrl",
                                 "slug", "live"))
                    for e in eventos
                    if not e.get("end") or e["end"] >= hoje or e.get("live")],
    }
    destino = RAIZ / "data/home.json"
    destino.write_text(json.dumps(home, ensure_ascii=False, separators=(",", ":")),
                       encoding="utf-8")
    print(f"home.json: {destino.stat().st_size} bytes "
          f"({len(home['noticias'])} notícias, {len(home['pistas'])} pistas, "
          f"{len(home['lojas'])} lojas, {len(home['eventos'])} eventos)")


if __name__ == "__main__":
    gerar()
