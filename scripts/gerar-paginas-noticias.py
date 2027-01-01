#!/usr/bin/env python3
"""Páginas SEO de notícias: /noticias/ + /noticias/<slug>-<id>/.

Antes as matérias viviam só na rota hash #noticia/<id> (não indexável).
Agora cada notícia do arquivo vira página própria com NewsArticle, foto real
com crédito, fonte, relacionadas e breadcrumbs. A home (app.js) linka direto
pra cá; a rota hash antiga segue funcionando pra link já compartilhado.
Rodar depois de adicionar notícia: gerar-paginas-noticias.py && gerar-sitemap.py
(a rotina horária deve incluir este passo).
"""
import importlib.util
import json
import re
import shutil
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "conteudo", RAIZ / "scripts" / "gerar-paginas-conteudo.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
esc, cabecalho, rodape, migalhas, gravar, BASE = (
    C.esc, C.cabecalho, C.rodape, C.migalhas, C.gravar, C.BASE)

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]


def slug(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:80].strip("-") or "noticia"


def sem_acento(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def links_relacionados(n, cidades, atletas):
    """Links internos reais: cidade citada -> pistas da cidade; atleta citado
    -> perfil. Só entra o que a matéria cita de verdade (nome exato)."""
    texto = sem_acento(" ".join(str(n.get(k, "")) for k in
                                ("title", "summary", "body")))
    achados = []
    for nome, url in atletas:
        if sem_acento(nome) in texto:
            achados.append((f"perfil de {nome}", url))
        if len(achados) >= 3:
            break
    locais = []
    for nome, uf, url in cidades:
        if len(nome) >= 5 and sem_acento(nome) in texto:
            locais.append((f"pistas de skate em {nome}/{uf}", url))
        if len(locais) >= 3:
            break
    itens = achados + locais
    if not itens:
        return ""
    links = " · ".join(f'<a href="{esc(u)}">{esc(t)}</a>' for t, u in itens)
    return (f'<article class="conteudo-texto"><h2>Relacionado no Portal</h2>'
            f"<p>{links}</p></article>")


def url_noticia(n):
    return f"/noticias/{slug(n['title'])}-{n['id']}/"


def data_extenso(iso):
    try:
        a, m, d = iso[:10].split("-")
        return f"{int(d)} de {MESES[int(m) - 1]} de {a}"
    except Exception:
        return iso or ""


def card(n):
    img = "/" + n["imageUrl"].lstrip("/") if n.get("imageUrl") else "/assets/logo-new.jpg"
    return f"""<article class="card"><a href="{url_noticia(n)}"><span class="foto-wrap"><img class="foto" src="{esc(img)}" alt="{esc(n['title'])}" loading="lazy"></span></a>
<div class="card-corpo"><span class="badge">{esc(n.get('category', 'Notícia'))}</span>
<p class="data">{esc(data_extenso(n.get('addedAt') or n.get('publishedAt', '')))}</p>
<h3><a href="{url_noticia(n)}">{esc(n['title'])}</a></h3><p class="resumo">{esc(n.get('summary', ''))}</p>
<p class="btn-centro"><a class="btn" href="{url_noticia(n)}">Leia mais ›</a></p></div></article>"""


def main():
    noticias = json.loads((RAIZ / "data/noticias.json").read_text(encoding="utf-8"))
    noticias.sort(key=lambda n: (str(n.get("addedAt") or n.get("publishedAt") or ""),
                                 int(n.get("id") or 0)), reverse=True)
    pistas = json.loads((RAIZ / "data/pistas.json").read_text(encoding="utf-8"))
    cidades_vistas = {}
    for p in pistas:
        chave = (p.get("city", ""), p.get("uf", ""))
        if chave[0] and chave[1] and chave not in cidades_vistas:
            cidades_vistas[chave] = (f"/pistas/{chave[1].lower()}/"
                                     f"{slug(chave[0])}/")
    # Cidades maiores primeiro: nome genérico curto não rouba o link.
    contagem = {}
    for p in pistas:
        contagem[(p.get("city", ""), p.get("uf", ""))] = \
            contagem.get((p.get("city", ""), p.get("uf", "")), 0) + 1
    cidades = sorted(((c, uf, u) for (c, uf), u in cidades_vistas.items()),
                     key=lambda x: -contagem.get((x[0], x[1]), 0))
    atletas = []
    try:
        dados_atletas = json.loads(
            (RAIZ / "data/atletas.json").read_text(encoding="utf-8"))
        atletas = [(a["nome"], f"/atletas/{a['slug']}/")
                   for a in dados_atletas.get("atletas", [])
                   if a.get("nome") and a.get("slug")]
    except Exception:
        atletas = []
    if (RAIZ / "noticias").exists():
        shutil.rmtree(RAIZ / "noticias")

    # Paginação (fluidez 01/01/2027): 24 matérias por página em
    # /noticias/ e /noticias/pagina/N/ — URL própria, canonical próprio e
    # entrada automática no sitemap; nenhuma URL de matéria muda.
    cats = sorted({n.get("category", "") for n in noticias if n.get("category")})
    por_pagina = 24
    total_paginas = max(1, -(-len(noticias) // por_pagina))

    def url_pagina(p):
        return "/noticias/" if p == 1 else f"/noticias/pagina/{p}/"

    for pagina in range(1, total_paginas + 1):
        fatia = noticias[(pagina - 1) * por_pagina:pagina * por_pagina]
        mig, mig_s = migalhas([("Início", "/"), ("Notícias de skate", None)])
        schema = {"@context": "https://schema.org", "@graph": [mig_s,
                  {"@type": "CollectionPage", "name": "Notícias de skate",
                   "url": BASE + url_pagina(pagina), "inLanguage": "pt-BR"},
                  {"@type": "ItemList", "name": "Notícias de skate do Portal New Skateboards",
                   "numberOfItems": len(fatia),
                   "itemListElement": [{"@type": "ListItem",
                                        "position": (pagina - 1) * por_pagina + i + 1,
                                        "name": n["title"], "url": BASE + url_noticia(n)}
                                       for i, n in enumerate(fatia)]}]}
        nav_paginas = ""
        if total_paginas > 1:
            botoes = []
            if pagina > 1:
                botoes.append(f'<a class="btn btn-branco" href="{url_pagina(pagina - 1)}" rel="prev">‹ Mais novas</a>')
            botoes.append(f'<span class="data">Página {pagina} de {total_paginas}</span>')
            if pagina < total_paginas:
                botoes.append(f'<a class="btn" href="{url_pagina(pagina + 1)}" rel="next">Matérias mais antigas ›</a>')
            nav_paginas = f'<nav class="centro" aria-label="Páginas de notícias">{" ".join(botoes)}</nav>'
        rotulo_pagina = f" Página {pagina} de {total_paginas}." if pagina > 1 else ""
        corpo = f"""{mig}
<section class="conteudo-hero"><h1>Notícias de skate</h1>
<p>Skate brasileiro e mundial atualizado de hora em hora: campeonatos, pistas novas, atletas e cultura — só notícia de verdade, com foto real e fonte. {len(noticias)} matérias no arquivo, da mais nova pra mais antiga.{rotulo_pagina}</p></section>
<p>{' · '.join(esc(c) for c in cats)}</p>
<div class="grade grade-3">{''.join(card(n) for n in fatia)}</div>
{nav_paginas}
<article class="conteudo-texto"><h2>Continue no Portal</h2>
<p>Veja os <a href="/resultados/">resultados de campeonatos</a>, o <a href="/#eventos">calendário de eventos e transmissões ao vivo</a>, os <a href="/atletas/">perfis dos atletas brasileiros</a> e ache uma <a href="/pistas/">pista de skate na sua cidade</a>.</p></article>"""
        titulo = "Notícias de skate brasileiro e mundial | Portal New Skateboards"
        if pagina > 1:
            titulo = f"Notícias de skate — página {pagina} | Portal New Skateboards"
        desc = (f"Notícias de skate atualizadas de hora em hora: SLS, STU, CBSk, pistas novas e atletas. "
                f"{len(noticias)} matérias com foto real, fonte e crédito.")
        if pagina > 1:
            desc += f" Página {pagina} de {total_paginas} do arquivo."
        gravar(url_pagina(pagina),
               cabecalho(titulo, desc, BASE + url_pagina(pagina), schema, "noticias")
               + corpo + rodape())

    for i, n in enumerate(noticias):
        url = url_noticia(n)
        img = BASE + "/" + n["imageUrl"].lstrip("/") if n.get("imageUrl") else BASE + "/assets/logo-new.jpg"
        publicado = n.get("addedAt") or n.get("publishedAt", "")
        mig, mig_s = migalhas([("Início", "/"), ("Notícias", "/noticias/"),
                               (n.get("category", "Notícia"), None)])
        schema = {"@context": "https://schema.org", "@graph": [mig_s, {
            "@type": "NewsArticle", "headline": n["title"][:110],
            "description": n.get("summary", ""), "image": [img],
            "datePublished": publicado, "dateModified": publicado,
            "inLanguage": "pt-BR", "articleSection": n.get("category", "Skate"),
            "author": {"@type": "Organization", "name": "Portal New Skateboards",
                       "url": BASE + "/"},
            "publisher": {"@type": "Organization", "name": "New Skateboards",
                          "logo": {"@type": "ImageObject", "url": BASE + "/assets/logo-new.jpg"}},
            "mainEntityOfPage": BASE + url,
            "isBasedOn": n.get("sourceUrl", "")}]}
        paragrafos = "".join(f"<p>{esc(p)}</p>" for p in
                             re.split(r"\n\s*\n", n.get("body", "")) if p.strip())
        relacionadas = [x for x in noticias
                        if x["id"] != n["id"] and x.get("category") == n.get("category")][:3]
        if len(relacionadas) < 3:
            relacionadas += [x for x in noticias
                             if x["id"] != n["id"] and x not in relacionadas][:3 - len(relacionadas)]
        anterior = noticias[i + 1] if i + 1 < len(noticias) else None
        proxima = noticias[i - 1] if i > 0 else None
        nav = ""
        if anterior or proxima:
            nav = '<nav class="conteudo-texto" aria-label="Outras notícias">'
            if proxima:
                nav += f'<p>← Mais nova: <a href="{url_noticia(proxima)}">{esc(proxima["title"])}</a></p>'
            if anterior:
                nav += f'<p>Mais antiga: <a href="{url_noticia(anterior)}">{esc(anterior["title"])}</a> →</p>'
            nav += "</nav>"
        corpo = f"""{mig}
<article class="conteudo-texto">
<span class="badge">{esc(n.get('category', 'Notícia'))}</span>
<h1>{esc(n['title'])}</h1>
<p class="data">Publicado no Portal em {esc(data_extenso(publicado))} · Fonte: <a href="{esc(n.get('sourceUrl', ''))}" target="_blank" rel="noopener">{esc(n.get('sourceName', 'fonte oficial'))}</a>{f" (publicada na fonte em {esc(n['publishedLabel'])})" if n.get('publishedLabel') else ''}</p>
<figure class="foto-pista"><img src="{esc('/' + n['imageUrl'].lstrip('/')) if n.get('imageUrl') else '/assets/logo-new.jpg'}" alt="{esc(n['title'])}">
<figcaption class="credito">{esc(n.get('imageCredit', ''))}</figcaption></figure>
<p><strong>{esc(n.get('summary', ''))}</strong></p>
{paragrafos}
<p class="credito">Matéria do Portal New Skateboards a partir de <a href="{esc(n.get('sourceUrl', ''))}" target="_blank" rel="noopener">{esc(n.get('sourceName', 'fonte oficial'))}</a>.</p>
</article>
<section><h2 class="titulo-secao">Leia também</h2>
<div class="grade grade-3">{''.join(card(x) for x in relacionadas)}</div></section>
{nav}
{links_relacionados(n, cidades, atletas)}
<article class="conteudo-texto"><p>Ache uma <a href="/pistas/">pista de skate na sua cidade</a>, veja os <a href="/#eventos">próximos eventos</a> e aprenda uma manobra nova nos <a href="/manobras/">tutoriais do Portal</a>.</p></article>"""
        desc = (n.get("summary", "") or n["title"])[:300]
        gravar(url, cabecalho(f"{n['title']} | Portal New Skateboards", desc,
                              BASE + url, schema, "noticias") + corpo + rodape())
    print(f"noticias: índice + {len(noticias)} matérias indexáveis")
    # Feed RSS acompanha as notícias (agregadores: Flipboard, MGN360).
    _spec_feed = importlib.util.spec_from_file_location(
        "feed", RAIZ / "scripts" / "gerar-feed.py")
    _feed = importlib.util.module_from_spec(_spec_feed)
    _spec_feed.loader.exec_module(_feed)
    _feed.gerar()
    # Home leve acompanha as notícias (data/home.json, fluidez 01/01/2027).
    _spec_home = importlib.util.spec_from_file_location(
        "home", RAIZ / "scripts" / "gerar-home.py")
    _home = importlib.util.module_from_spec(_spec_home)
    _spec_home.loader.exec_module(_home)
    _home.gerar()


if __name__ == "__main__":
    main()
