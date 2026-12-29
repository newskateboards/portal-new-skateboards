#!/usr/bin/env python3
"""Regenera sitemap.xml com as seções + todas as matérias do arquivo.
Uso: python3 scripts/gerar-sitemap.py [base_url]
base_url padrão: https://tinyurl.com/portalnewskate (trocar na publicação)."""
import json, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
base = (sys.argv[1] if len(sys.argv) > 1 else "https://tinyurl.com/portalnewskate").rstrip("/")
noticias = json.loads((RAIZ / "data/noticias.json").read_text(encoding="utf-8"))
urls = [f"{base}/#{s}" for s in ("inicio", "pistas", "noticias", "eventos", "lojas", "guia", "videos", "envie", "anuncie", "contato")]
urls += [f"{base}/#noticia/{n['id']}" for n in noticias]
xml = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
xml += [f"  <url><loc>{u}</loc></url>" for u in urls]
xml.append("</urlset>")
(RAIZ / "sitemap.xml").write_text("\n".join(xml) + "\n", encoding="utf-8")
print(f"sitemap.xml gerado com {len(urls)} URLs (base {base})")
