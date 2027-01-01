#!/usr/bin/env python3
"""Pós-processamento SEO/Performance de todas as páginas HTML do Portal.

Idempotente. Rodar depois de qualquer gerador (o gerar-sitemap.py chama este
script automaticamente):
- manifest + apple-touch-icon + theme-color em toda página
- robots com max-image-preview/snippet, author
- og:image absoluto + og:image:alt, twitter:title/description/image
- preconnect fonts.gstatic.com
- <img> com width/height reais (anti-CLS), decoding=async e loading=lazy
  (logo do cabeçalho fica eager + fetchpriority=high)
- skip-link de acessibilidade + id no <main>
Não inventa conteúdo: só completa metadados a partir do que a página já tem.
"""
import html as htmlmod
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = "https://portalnewskate.com.br"
_dim_cache = {}


def dimensoes(src):
    if src in _dim_cache:
        return _dim_cache[src]
    resultado = None
    caminho = None
    if src.startswith("/"):
        caminho = RAIZ / src.lstrip("/")
    elif not src.startswith(("http://", "https://", "data:")):
        caminho = RAIZ / src
    if caminho and caminho.exists() and caminho.suffix.lower() in (
            ".jpg", ".jpeg", ".png", ".webp", ".gif"):
        try:
            from PIL import Image
            with Image.open(caminho) as im:
                resultado = im.size
        except Exception:
            resultado = None
    _dim_cache[src] = resultado
    return resultado


def meta_content(s, attr, nome):
    m = re.search(rf'<meta {attr}="{re.escape(nome)}" content="([^"]*)"', s)
    return m.group(1) if m else ""


def otimizar(s):
    original = s
    titulo = ""
    m = re.search(r"<title>(.*?)</title>", s, re.S)
    if m:
        titulo = m.group(1).strip()
    og_img = meta_content(s, "property", "og:image")
    if og_img and not og_img.startswith("http"):
        absoluto = BASE + "/" + og_img.lstrip("/")
        s = s.replace(f'property="og:image" content="{og_img}"',
                      f'property="og:image" content="{absoluto}"')
        og_img = absoluto
    if not og_img:
        og_img = f"{BASE}/assets/logo-new.jpg"
        s = s.replace("</head>",
                      f'<meta property="og:image" content="{og_img}">\n</head>', 1)
    extras = []
    if 'name="robots"' in s:
        s = re.sub(r'<meta name="robots" content="[^"]*">',
                   '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">',
                   s, count=1)
    else:
        extras.append('<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">')
    if 'name="author"' not in s:
        extras.append('<meta name="author" content="New Skateboards">')
    if 'property="og:image:alt"' not in s and titulo:
        extras.append(f'<meta property="og:image:alt" content="{titulo}">')
    if 'name="twitter:title"' not in s and titulo:
        extras.append(f'<meta name="twitter:title" content="{titulo}">')
    desc = meta_content(s, "name", "description")
    if 'name="twitter:description"' not in s and desc:
        extras.append(f'<meta name="twitter:description" content="{desc}">')
    if 'name="twitter:image"' not in s:
        extras.append(f'<meta name="twitter:image" content="{og_img}">')
    if 'application/rss+xml' not in s:
        extras.append('<link rel="alternate" type="application/rss+xml" '
                      'title="Portal New Skateboards — Notícias de skate" '
                      f'href="{BASE}/feed.xml">')
    if 'rel="manifest"' not in s:
        extras.append('<link rel="manifest" href="/manifest.webmanifest">')
    if 'rel="apple-touch-icon"' not in s:
        extras.append('<link rel="apple-touch-icon" href="/assets/icone-180.png">')
    if 'rel="icon"' not in s:
        extras.append('<link rel="icon" type="image/png" sizes="192x192" href="/assets/icone-192.png">')
    if "fonts.gstatic.com" not in s:
        extras.append('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>')
    if extras:
        s = s.replace("</head>", "\n".join(extras) + "\n</head>", 1)

    # imagens: dimensões reais + lazy (exceto logo do cabeçalho)
    def img_repl(m):
        tag = m.group(0)
        src_m = re.search(r'src="([^"]+)"', tag)
        if not src_m:
            return tag
        src = src_m.group(1)
        eh_logo = "logo-transparente" in src or 'class="logo"' in tag
        if "width=" not in tag:
            dim = dimensoes(src.split("?")[0])
            if dim:
                tag = tag.replace("<img", f'<img width="{dim[0]}" height="{dim[1]}"', 1)
        if "decoding=" not in tag:
            tag = tag.replace("<img", '<img decoding="async"', 1)
        if "loading=" not in tag:
            tag = tag.replace("<img", '<img loading="eager" fetchpriority="high"' if eh_logo
                              else '<img loading="lazy"', 1)
        return tag
    s = re.sub(r"<img[^>]+>", img_repl, s)

    # acessibilidade: skip-link + id no main
    if "skip-link" not in s and "<main" in s:
        s = re.sub(r"<main(?![^>]*\bid=)", '<main id="conteudo"', s, count=1)
        s = s.replace("<body>", '<body>\n<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>', 1)
        s = re.sub(r"(<body[^>]*>)", r'\1\n<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>',
                   s, count=1) if "skip-link" not in s else s
    return s, s != original


def main():
    alteradas = 0
    total = 0
    for caminho in sorted(RAIZ.rglob("*.html")):
        rel = caminho.relative_to(RAIZ).as_posix()
        if rel.startswith(("qc/", ".git/", "scripts/")):
            continue
        total += 1
        s = caminho.read_text(encoding="utf-8", errors="ignore")
        novo, mudou = otimizar(s)
        if mudou:
            caminho.write_text(novo, encoding="utf-8")
            alteradas += 1
    print(f"otimizar-seo: {alteradas}/{total} páginas ajustadas")


if __name__ == "__main__":
    main()
