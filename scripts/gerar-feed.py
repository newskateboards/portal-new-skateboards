#!/usr/bin/env python3
"""Feed RSS 2.0 das notícias do Portal New Skateboards (feed.xml).

Gerado de data/noticias.json (mais recentes primeiro, até 50 itens).
Pré-requisito para agregadores (Flipboard Publisher, MGN360 etc.):
título, link canônico da matéria, data de entrada no Portal (addedAt),
descrição com 300+ caracteres, autor, categoria, imagem (media:content,
media:thumbnail e enclosure) e corpo completo em content:encoded.

Integrado ao fluxo de publicação: gerar-paginas-noticias.py chama este
gerador ao final, então a rotina horária de notícias atualiza o feed
sozinha a cada matéria nova. Também pode rodar avulso:
    python3 scripts/gerar-feed.py
"""
import json
import mimetypes
import re
import unicodedata
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parent.parent
BASE = "https://portalnewskate.com.br"
MAX_ITENS = 50
AUTOR = "Portal New Skateboards"


def slug(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:80].strip("-") or "noticia"


def url_noticia(n):
    # Mesmo slug de gerar-paginas-noticias.py — link canônico da matéria.
    return f"{BASE}/noticias/{slug(n['title'])}-{n['id']}/"


def data_rfc822(iso):
    try:
        dt = datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except ValueError:
        dt = datetime.strptime(str(iso)[:10], "%Y-%m-%d")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return format_datetime(dt)


def descricao(n):
    """Resumo com pelo menos 300 caracteres (exigência de agregadores)."""
    texto = re.sub(r"\s+", " ", n.get("summary", "")).strip()
    if len(texto) < 300:
        corpo = re.sub(r"\s+", " ", n.get("body", "")).strip()
        texto = (texto + " " + corpo).strip()
    if len(texto) > 600:
        corte = texto[:600].rsplit(" ", 1)[0]
        texto = corte.rstrip(" ,;:") + "…"
    return texto


def conteudo_html(n, img_url):
    partes = []
    if img_url:
        partes.append(
            f'<p><img src="{escape(img_url)}" alt="{escape(n["title"])}"></p>')
        if n.get("imageCredit"):
            partes.append(f"<p><em>{escape(n['imageCredit'])}</em></p>")
    if n.get("summary"):
        partes.append(f"<p><strong>{escape(n['summary'])}</strong></p>")
    for p in re.split(r"\n\s*\n", n.get("body", "")):
        if p.strip():
            partes.append(f"<p>{escape(p.strip())}</p>")
    if n.get("sourceUrl"):
        partes.append(
            f'<p>Fonte: <a href="{escape(n["sourceUrl"])}">'
            f'{escape(n.get("sourceName", "fonte oficial"))}</a></p>')
    return "\n".join(partes)


def item(n):
    link = url_noticia(n)
    publicado = n.get("addedAt") or n.get("publishedAt", "")
    img_rel = (n.get("imageUrl") or "").lstrip("/")
    img_url = f"{BASE}/{img_rel}" if img_rel else ""
    linhas = [
        "<item>",
        f"<title>{escape(n['title'])}</title>",
        f"<link>{escape(link)}</link>",
        f'<guid isPermaLink="true">{escape(link)}</guid>',
        f"<pubDate>{data_rfc822(publicado)}</pubDate>",
        f"<dc:creator>{escape(AUTOR)}</dc:creator>",
    ]
    if n.get("category"):
        linhas.append(f"<category>{escape(n['category'])}</category>")
    linhas.append(f"<description>{escape(descricao(n))}</description>")
    if img_url:
        tipo = mimetypes.guess_type(img_rel)[0] or "image/jpeg"
        arquivo = RAIZ / img_rel
        tamanho = arquivo.stat().st_size if arquivo.exists() else 0
        linhas.append(
            f'<media:content url="{escape(img_url)}" medium="image" '
            f'type="{tipo}"/>')
        linhas.append(f'<media:thumbnail url="{escape(img_url)}"/>')
        linhas.append(
            f'<enclosure url="{escape(img_url)}" length="{tamanho}" '
            f'type="{tipo}"/>')
    linhas.append(
        f"<content:encoded><![CDATA[{conteudo_html(n, img_url)}]]>"
        "</content:encoded>")
    linhas.append("</item>")
    return "\n".join(linhas)


def gerar():
    noticias = json.loads(
        (RAIZ / "data/noticias.json").read_text(encoding="utf-8"))
    noticias.sort(
        key=lambda n: (str(n.get("addedAt") or n.get("publishedAt") or ""),
                       int(n.get("id") or 0)), reverse=True)
    itens = noticias[:MAX_ITENS]
    atualizado = (itens[0].get("addedAt") or itens[0].get("publishedAt", "")
                  if itens else "")
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
     xmlns:atom="http://www.w3.org/2005/Atom"
     xmlns:content="http://purl.org/rss/1.0/modules/content/"
     xmlns:dc="http://purl.org/dc/elements/1.1/"
     xmlns:media="http://search.yahoo.com/mrss/">
<channel>
<title>Portal New Skateboards — Notícias de skate</title>
<link>{BASE}/noticias/</link>
<atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>
<description>Notícias de skate brasileiro e mundial atualizadas de hora em hora: campeonatos, pistas novas, atletas e cultura — só notícia de verdade, com foto real, fonte e crédito.</description>
<language>pt-BR</language>
<copyright>© New Skateboards</copyright>
<lastBuildDate>{data_rfc822(atualizado)}</lastBuildDate>
<ttl>60</ttl>
<image>
<url>{BASE}/assets/logo-new.jpg</url>
<title>Portal New Skateboards — Notícias de skate</title>
<link>{BASE}/noticias/</link>
</image>
{chr(10).join(item(n) for n in itens)}
</channel>
</rss>
"""
    (RAIZ / "feed.xml").write_text(feed, encoding="utf-8")
    print(f"feed.xml: {len(itens)} notícias")
    return len(itens)


if __name__ == "__main__":
    gerar()
