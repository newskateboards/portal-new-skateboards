#!/usr/bin/env python3
"""Gera /lojas/ + /lojas/<uf>/ + /lojas/<uf>/<cidade>/ de data/lojas.json.
Varredura 31/12/2026 (Marcos: máximo de lojas reais, sem inventar/copiar base).
Cada loja tem sourceUrl na ficha; página mostra fonte. Depois: gerar-sitemap.py.
"""
import importlib.util
import json
import re
import shutil
import unicodedata
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "conteudo", RAIZ / "scripts" / "gerar-paginas-conteudo.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
esc, cabecalho, rodape, migalhas, gravar, BASE = (
    C.esc, C.cabecalho, C.rodape, C.migalhas, C.gravar, C.BASE)

NOMES_UF = {"AC": "Acre", "AL": "Alagoas", "AP": "Amapá", "AM": "Amazonas",
            "BA": "Bahia", "CE": "Ceará", "DF": "Distrito Federal",
            "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão",
            "MT": "Mato Grosso", "MS": "Mato Grosso do Sul", "MG": "Minas Gerais",
            "PA": "Pará", "PB": "Paraíba", "PR": "Paraná", "PE": "Pernambuco",
            "PI": "Piauí", "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte",
            "RS": "Rio Grande do Sul", "RO": "Rondônia", "RR": "Roraima",
            "SC": "Santa Catarina", "SP": "São Paulo", "SE": "Sergipe",
            "TO": "Tocantins"}


def slug(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "loja"


def card(l):
    insta = ""
    if l.get("instagram") and l["instagram"] != l.get("url"):
        insta = (f' <a class="btn btn-outline" href="{esc(l["instagram"])}" '
                 f'target="_blank" rel="noopener">Instagram</a>')
    fonte = ""
    if l.get("sourceUrl"):
        fonte = (f'<p class="resumo"><a href="{esc(l["sourceUrl"])}" '
                 f'target="_blank" rel="noopener">Fonte da ficha</a></p>')
    return f"""<article class="card card-loja"><div class="card-corpo">
<h3 class="loja-nome"><a href="{esc(l.get('url') or '#')}" target="_blank" rel="noopener">{esc(l['name'])}</a></h3>
{f'<p class="resumo">{esc(l["specialty"])}</p>' if l.get('specialty') else ''}
{f'<p class="data">📍 {esc(l["base"])}</p>' if l.get('base') else ''}
<p class="btn-centro"><a class="btn" href="{esc(l.get('url') or '#')}" target="_blank" rel="noopener">🛍 Ir para a loja</a>{insta}</p>
{fonte}</div></article>"""


def main():
    lojas = json.loads((RAIZ / "data/lojas.json").read_text(encoding="utf-8"))
    pistas = json.loads((RAIZ / "data/pistas.json").read_text(encoding="utf-8"))
    cidades_com_pista = {(p["uf"], slug(p["city"])) for p in pistas}
    por_uf = defaultdict(lambda: defaultdict(list))
    online = []
    for l in lojas:
        if l.get("uf") and l.get("cidade"):
            por_uf[l["uf"]][l["cidade"]].append(l)
        else:
            online.append(l)
    if (RAIZ / "lojas").exists():
        shutil.rmtree(RAIZ / "lojas")
    total_cidades = sum(len(c) for c in por_uf.values())

    # índice
    mig, mig_s = migalhas([("Início", "/"), ("Lojas de skate", None)])
    secoes = ""
    for uf in sorted(por_uf, key=lambda u: NOMES_UF.get(u, u)):
        cidades = por_uf[uf]
        n = sum(len(v) for v in cidades.values())
        links = " · ".join(
            f'<a href="/lojas/{uf.lower()}/{slug(c)}/">{esc(c)} ({len(cidades[c])})</a>'
            for c in sorted(cidades))
        secoes += (f'<article class="conteudo-texto"><h2>'
                   f'<a href="/lojas/{uf.lower()}/">Lojas de skate em {esc(NOMES_UF.get(uf, uf))} ({uf})</a> — {n}</h2>'
                   f'<p>{links}</p></article>')
    if online:
        secoes += ('<article class="conteudo-texto"><h2>Lojas online que enviam para todo o Brasil</h2></article>'
                   '<div class="grade grade-3">' + "".join(card(l) for l in online) + "</div>")
    titulo = "Lojas de skate no Brasil por cidade | Portal New Skateboards"
    desc = (f"{len(lojas)} lojas de skate catalogadas em {total_cidades} cidades: "
            "onde comprar skate, shapes, trucks, rodas e tênis, com link oficial de cada loja.")
    schema = {"@context": "https://schema.org", "@graph": [mig_s,
              {"@type": "ItemList", "name": "Lojas de skate no Brasil",
               "numberOfItems": len(lojas)}]}
    corpo = f"""{mig}
<section class="conteudo-hero"><h1>Lojas de skate no Brasil</h1>
<p>{len(lojas)} lojas catalogadas em {total_cidades} cidades dos {len(por_uf)} estados com cadastro — só loja real, com fonte pública na ficha. Acha a sua cidade, confere o endereço e vai direto pro site ou Instagram oficial. Faltou a loja da sua cidade? <a href="/#anuncie">Cadastra grátis no Anuncie</a>.</p></section>
{secoes}
<article class="conteudo-texto"><h2>Antes de comprar</h2>
<p>Confere o <a href="/guia-montar-skate/">guia de como montar seu skate</a> pra comprar shape, truck e roda no tamanho certo — e foge de skate de supermercado, que ensina o corpo errado.</p></article>"""
    gravar("/lojas/", cabecalho(titulo, desc, BASE + "/lojas/", schema, "lojas") + corpo + rodape())

    # estado + cidade
    for uf, cidades in por_uf.items():
        nome_uf = NOMES_UF.get(uf, uf)
        n = sum(len(v) for v in cidades.values())
        mig, mig_s = migalhas([("Início", "/"), ("Lojas de skate", "/lojas/"),
                               (f"{nome_uf} ({uf})", None)])
        links = "".join(
            f'<li><a href="/lojas/{uf.lower()}/{slug(c)}/">Lojas de skate em {esc(c)}</a> — {len(cidades[c])}</li>'
            for c in sorted(cidades))
        titulo = f"Lojas de skate em {nome_uf} ({uf}) | Portal New Skateboards"
        desc = f"{n} lojas de skate em {len(cidades)} cidades de {nome_uf}: endereço, site e Instagram oficial de cada loja."
        schema = {"@context": "https://schema.org", "@graph": [mig_s]}
        corpo = f"""{mig}
<section class="conteudo-hero"><h1>Lojas de skate em {esc(nome_uf)} ({uf})</h1>
<p>{n} lojas catalogadas em {len(cidades)} cidades. Escolhe a cidade:</p></section>
<article class="conteudo-texto"><ul>{links}</ul></article>"""
        gravar(f"/lojas/{uf.lower()}/",
               cabecalho(titulo, desc, f"{BASE}/lojas/{uf.lower()}/", schema, "lojas") + corpo + rodape())
        for cidade, lista in cidades.items():
            mig, mig_s = migalhas([("Início", "/"), ("Lojas de skate", "/lojas/"),
                                   (f"{nome_uf} ({uf})", f"/lojas/{uf.lower()}/"),
                                   (cidade, None)])
            titulo = f"Onde comprar skate em {cidade}/{uf} — lojas de skate | Portal New Skateboards"
            desc = (f"{len(lista)} loja(s) de skate em {cidade}/{uf}: "
                    + ", ".join(l["name"] for l in lista[:5])
                    + ". Endereço, site e Instagram oficial.")
            schema = {"@context": "https://schema.org", "@graph": [mig_s,
                      {"@type": "ItemList", "name": f"Lojas de skate em {cidade}/{uf}",
                       "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                            "item": {"@type": "Store", "name": l["name"],
                                                     "url": l.get("url") or BASE + "/lojas/",
                                                     "address": {"@type": "PostalAddress",
                                                                 "addressLocality": cidade,
                                                                 "addressRegion": uf,
                                                                 "addressCountry": "BR"}}}
                                           for i, l in enumerate(lista)]}]}
            corpo = f"""{mig}
<section class="conteudo-hero"><h1>Lojas de skate em {esc(cidade)}/{uf}</h1>
<p>Onde comprar skate em {esc(cidade)}: {len(lista)} loja(s) catalogada(s), com endereço e link oficial. Antes de fechar o carrinho, confere o <a href="/guia-montar-skate/">guia de montagem</a> e acha uma {f'<a href="/pistas/{uf.lower()}/{slug(cidade)}/">pista em {esc(cidade)}</a>' if (uf, slug(cidade)) in cidades_com_pista else f'<a href="/pistas/{uf.lower()}/">pista em {esc(nome_uf)}</a>'} pra estrear.</p></section>
<div class="grade grade-3">{''.join(card(l) for l in lista)}</div>
<article class="conteudo-texto"><h2>Conhece outra loja em {esc(cidade)}?</h2>
<p>Cadastra grátis pelo <a href="/#anuncie">Anuncie no Portal</a> — a gente revisa e publica aqui, do lado das outras.</p></article>"""
            gravar(f"/lojas/{uf.lower()}/{slug(cidade)}/",
                   cabecalho(titulo, desc, f"{BASE}/lojas/{uf.lower()}/{slug(cidade)}/",
                             schema, "lojas") + corpo + rodape())
    print(f"lojas: {len(lojas)} em {total_cidades} cidades/{len(por_uf)} UFs + {len(online)} online")


if __name__ == "__main__":
    main()
