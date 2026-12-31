#!/usr/bin/env python3
"""Regenera sitemap.xml com URLs canônicas reais: home + sobre + pistas + eventos + conteúdo (manobras/resultados/guia/professores).

Uso: python3 scripts/gerar-sitemap.py [base_url]
base_url padrão: https://portalnewskate.com.br
Rotas por hash (#noticias etc.) ficam fora: fragmento não é URL indexável.
Após mexer em pistas, rode antes: python3 scripts/gerar-paginas-pistas.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
base = (sys.argv[1] if len(sys.argv) > 1 else "https://portalnewskate.com.br").rstrip("/")
urls = [f"{base}/", f"{base}/sobre/", f"{base}/privacidade/", f"{base}/termos/"]
for pasta in ("pistas", "onde-andar-de-skate", "eventos", "manobras", "resultados", "guia-montar-skate", "professores", "lojas", "atletas", "rankings", "carreira", "historia-do-skate", "modalidades", "glossario", "escolas-de-skate", "cupons", "organize-seu-evento", "midia-kit"):
    pasta_dir = RAIZ / pasta
    if pasta_dir.exists():
        for index in sorted(pasta_dir.rglob("index.html")):
            rel = index.parent.relative_to(RAIZ).as_posix()
            urls.append(f"{base}/{rel}/")
xml = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
xml += [f"  <url><loc>{u}</loc></url>" for u in urls]
xml.append("</urlset>")
(RAIZ / "sitemap.xml").write_text("\n".join(xml) + "\n", encoding="utf-8")
print(f"sitemap.xml gerado com {len(urls)} URLs (base {base})")
