#!/usr/bin/env python3
"""Regenera sitemaps do Portal: índice + sitemaps por seção, com lastmod e imagens.

sitemap.xml vira <sitemapindex> apontando para sitemap-<secao>.xml.
Varre TODAS as páginas HTML reais do repo (fora qc/scripts/assets/data),
então página nova de qualquer gerador entra sozinha. Antes de gerar, roda
otimizar-seo.py (manifest, og/twitter, dimensões de imagem, skip-link).
Uso: python3 scripts/gerar-sitemap.py [base_url]
"""
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parent.parent
base = (sys.argv[1] if len(sys.argv) > 1 else "https://portalnewskate.com.br").rstrip("/")
subprocess.run([sys.executable, str(RAIZ / "scripts" / "otimizar-seo.py")], check=False)

SECOES = {
    "noticias": ("noticias",),
    "pistas": ("pistas",),
    "onde-andar": ("onde-andar-de-skate", "melhores-pistas"),
    "lojas": ("lojas",),
    "manobras": ("manobras",),
    "eventos": ("eventos", "resultados"),
}
IGNORAR = {"qc", "scripts", "assets", "data", ".git", ".github"}


def secao_de(rel):
    topo = rel.split("/")[0]
    for nome, pastas in SECOES.items():
        if topo in pastas:
            return nome
    return "conteudo" if "/" in rel else "home"


paginas = []
for index in sorted(RAIZ.rglob("index.html")):
    rel = index.parent.relative_to(RAIZ).as_posix()
    if rel == ".":
        rel = ""
    if rel.split("/")[0] in IGNORAR:
        continue
    url = f"{base}/{rel}/" if rel else f"{base}/"
    lastmod = datetime.fromtimestamp(index.stat().st_mtime, timezone.utc).strftime("%Y-%m-%d")
    imagem = ""
    try:
        cabeca = index.read_text(encoding="utf-8", errors="ignore")[:6000]
        m = re.search(r'property="og:image" content="([^"]+)"', cabeca)
        if m and m.group(1).startswith(base) and "logo-new" not in m.group(1):
            imagem = m.group(1)
    except Exception:
        pass
    paginas.append((secao_de(rel), url, lastmod, imagem))

por_secao = {}
for secao, url, lastmod, imagem in paginas:
    por_secao.setdefault(secao, []).append((url, lastmod, imagem))

hoje = datetime.now(timezone.utc).strftime("%Y-%m-%d")
indice = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for secao in sorted(por_secao):
    itens = sorted(por_secao[secao])
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for url, lastmod, imagem in itens:
        img = (f"<image:image><image:loc>{escape(imagem)}</image:loc></image:image>"
               if imagem else "")
        xml.append(f"  <url><loc>{escape(url)}</loc><lastmod>{lastmod}</lastmod>{img}</url>")
    xml.append("</urlset>")
    (RAIZ / f"sitemap-{secao}.xml").write_text("\n".join(xml) + "\n", encoding="utf-8")
    indice.append(f"  <sitemap><loc>{base}/sitemap-{secao}.xml</loc>"
                  f"<lastmod>{hoje}</lastmod></sitemap>")
indice.append("</sitemapindex>")
(RAIZ / "sitemap.xml").write_text("\n".join(indice) + "\n", encoding="utf-8")
print(f"sitemap.xml (índice) + {len(por_secao)} sitemaps de seção, "
      f"{len(paginas)} URLs no total (base {base})")
for secao in sorted(por_secao):
    print(f"  sitemap-{secao}.xml: {len(por_secao[secao])} URLs")
