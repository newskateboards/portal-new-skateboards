#!/usr/bin/env python3
"""Guias SEO 'Onde andar de skate em [Cidade]' a partir de data/pistas.json.

Uso: python3 scripts/gerar-paginas-cidades.py
Saída (idempotente):
  onde-andar-de-skate/index.html                  (índice dos guias)
  onde-andar-de-skate/<uf>/<cidade>/index.html    (capitais + cidades com 3+ pistas)

Complementa /pistas/<uf>/<cidade>/ (lista completa): aqui é o guia editorial
com ranking transparente (destaque, foto real e ficha completa), recortes por
bairro/formato/iluminação e FAQ — só com dado real do cadastro, nada inventado.
Depois de rodar: python3 scripts/gerar-sitemap.py
"""
import importlib.util
import json
import shutil
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = "https://portalnewskate.com.br"
CAPITAIS = {
    ("Rio Branco", "AC"), ("Maceió", "AL"), ("Macapá", "AP"), ("Manaus", "AM"),
    ("Salvador", "BA"), ("Fortaleza", "CE"), ("Brasília", "DF"), ("Vitória", "ES"),
    ("Goiânia", "GO"), ("São Luís", "MA"), ("Cuiabá", "MT"), ("Campo Grande", "MS"),
    ("Belo Horizonte", "MG"), ("Belém", "PA"), ("João Pessoa", "PB"),
    ("Curitiba", "PR"), ("Recife", "PE"), ("Teresina", "PI"),
    ("Rio de Janeiro", "RJ"), ("Natal", "RN"), ("Porto Alegre", "RS"),
    ("Porto Velho", "RO"), ("Boa Vista", "RR"), ("Florianópolis", "SC"),
    ("São Paulo", "SP"), ("Aracaju", "SE"), ("Palmas", "TO"),
}

_spec = importlib.util.spec_from_file_location(
    "gerar_paginas_pistas", RAIZ / "scripts" / "gerar-paginas-pistas.py")
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)
esc, slug, plural, variante = G.esc, G.slug, G.plural, G.variante
NOMES_UF, SUPERFICIE = G.NOMES_UF, G.SUPERFICIE


def bairro(p):
    b = (p["address"].split("—")[-1].strip()
         if p.get("address") and "—" in p["address"] else "") or p.get("neighborhood") or ""
    return "" if b.lower().startswith(("portão", "portao", "s/n", "km ")) else b


def nota_editorial(p):
    nota = (p.get("note") or "").strip()
    return nota if nota and not nota.startswith("Pista mapeada no OpenStreetMap") else ""


def pontuacao(p):
    """Critério público do ranking: destaque da cena, foto real e ficha completa."""
    s = 0
    if p.get("highlight"):
        s += 5
    if p.get("photo") and not p.get("photoIllustrative"):
        s += 3
    if nota_editorial(p):
        s += 2
    if p.get("address"):
        s += 2
    for campo in ("neighborhood", "surface", "lit", "covered", "fee", "openingHours"):
        if p.get(campo):
            s += 1
    return s


def lista_nomes(pistas, limite=4):
    nomes = [p["name"] for p in pistas[:limite]]
    if len(pistas) > limite:
        nomes.append(f"e mais {len(pistas) - limite}")
    return ", ".join(nomes)


def main():
    pistas = json.loads((RAIZ / "data/pistas.json").read_text(encoding="utf-8"))
    cidades = {}
    for p in pistas:
        chave = (p["uf"].lower(), slug(p["city"]))
        cidades.setdefault(chave, {"city": p["city"], "uf": p["uf"], "pistas": []})
        cidades[chave]["pistas"].append(p)
    for (uf_slug, cid_slug), c in cidades.items():
        usados = Counter()
        for p in sorted(c["pistas"], key=lambda x: x["name"].lower()):
            base = slug(p["name"])
            usados[base] += 1
            s = base if usados[base] == 1 else f"{base}-{usados[base]}"
            p["url"] = f"/pistas/{uf_slug}/{cid_slug}/{s}/"
        c["url"] = f"/pistas/{uf_slug}/{cid_slug}/"
        c["guia_url"] = f"/onde-andar-de-skate/{uf_slug}/{cid_slug}/"
    estados = defaultdict(list)
    for c in cidades.values():
        estados[c["uf"]].append(c)

    guias = [c for c in cidades.values()
             if len(c["pistas"]) >= 3 or (c["city"], c["uf"]) in CAPITAIS]
    guias.sort(key=lambda c: (-len(c["pistas"]), c["city"]))

    destino = RAIZ / "onde-andar-de-skate"
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir()

    def gravar(url_rel, conteudo):
        caminho = RAIZ / url_rel.strip("/") / "index.html"
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(conteudo, encoding="utf-8")

    # ---------- índice dos guias ----------
    mig, mig_schema = G.breadcrumbs([("Início", "/"), ("Pistas de skate", "/pistas/"),
                                     ("Onde andar de skate", None)])
    titulo = "Onde andar de skate no Brasil — guias por cidade | Portal New Skateboards"
    desc = (f"Guia de onde andar de skate nas capitais e nas cidades com mais pistas do Brasil: "
            f"{len(guias)} guias com as melhores pistas, bairro, formato, iluminação e mapa. "
            f"Base completa: {len(pistas)} pistas em {len(cidades)} cidades.")
    schema = {"@context": "https://schema.org", "@graph": [mig_schema,
              {"@type": "CollectionPage", "name": titulo, "description": desc,
               "url": BASE + "/onde-andar-de-skate/", "inLanguage": "pt-BR"},
              {"@type": "ItemList", "numberOfItems": len(guias),
               "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                    "name": f"Onde andar de skate em {c['city']} ({c['uf']})",
                                    "url": BASE + c["guia_url"]}
                                   for i, c in enumerate(guias)]}]}
    itens = "".join(
        f'<li><a href="{esc(c["guia_url"])}">Onde andar de skate em {esc(c["city"])} ({c["uf"]})</a> '
        f'<span class="contador-cidade">{plural(len(c["pistas"]), "pista", "pistas")}'
        f'{" · capital" if (c["city"], c["uf"]) in CAPITAIS else ""}</span></li>'
        for c in guias)
    corpo = f"""{mig}
<div class="titulo-secao"><h1>Onde andar de skate: guias por cidade</h1><div class="regua"></div>
<p>{len(guias)} guias — capitais e cidades com mais pistas catalogadas</p></div>
<p>Procurando onde andar de skate na sua cidade? Estes guias juntam, cidade por cidade, as pistas catalogadas no Portal com ranking das mais completas, recorte por bairro e formato, quais têm iluminação para o rolê noturno e o mapa de cada uma. A base completa tem {len(pistas)} pistas em {len(cidades)} cidades dos 27 estados — se a sua cidade não tem guia ainda, a <a href="/pistas/">lista de pistas por cidade</a> cobre o Brasil inteiro.</p>
<h2>Guias de skate por cidade</h2>
<ul class="lista-cidades">{itens}</ul>
{G.faixa_chamada()}"""
    gravar("/onde-andar-de-skate/",
           G.cabecalho(titulo, desc, BASE + "/onde-andar-de-skate/",
                       BASE + "/assets/hero-skatepark.jpg", schema) + corpo + G.rodape())

    # ---------- guia por cidade ----------
    for c in guias:
        cidade, uf = c["city"], c["uf"]
        nome_uf = NOMES_UF[uf]
        lista = sorted(c["pistas"], key=lambda p: (-pontuacao(p), p["name"].lower()))
        n = len(lista)
        tipos = Counter(p["type"] for p in lista)
        tipos_txt = ", ".join(f"{t.lower()} ({q})" for t, q in tipos.most_common())
        bairros = Counter(bairro(p) for p in lista if bairro(p))
        com_luz = [p for p in lista if p.get("lit") == "yes"]
        cobertas = [p for p in lista if p.get("covered") == "yes"]
        gratuitas = [p for p in lista if p.get("fee") == "no"]
        fotos_reais = [p for p in lista if p.get("photo") and not p.get("photoIllustrative")]
        superficies = Counter(SUPERFICIE.get(str(p["surface"]).lower(), p["surface"])
                              for p in lista if p.get("surface"))
        top = lista[:min(5, n)]
        capital = (cidade, uf) in CAPITAIS

        mig, mig_schema = G.breadcrumbs([("Início", "/"), ("Pistas de skate", "/pistas/"),
                                         ("Onde andar de skate", "/onde-andar-de-skate/"),
                                         (f"{cidade} ({uf})", None)])
        titulo = (f"Onde andar de skate em {cidade} ({uf}): "
                  f"{plural(n, 'pista', 'pistas')} e as melhores | Portal New Skateboards")
        desc = (f"Onde andar de skate em {cidade}/{uf}: {plural(n, 'pista catalogada', 'pistas catalogadas')} "
                f"({', '.join(t.lower() for t, _ in tipos.most_common(3))}), com ranking, bairro, "
                f"iluminação e mapa. Destaques: {lista_nomes(top, 3)}.")[:300]

        abertura = variante(c["guia_url"], [
            f"Quem quer andar de skate em {cidade} tem {plural(n, 'pista catalogada', 'pistas catalogadas')} no Portal{', na capital ' + ('do ' if uf in ('AC','AP','CE','ES','MA','MT','PA','PR','RJ','RN','RS','TO') else 'de ') + nome_uf if capital else ''}, nos formatos {tipos_txt}.",
            f"Em {cidade}/{uf}, o mapa do Portal marca {plural(n, 'opção de rolê', 'opções de rolê')}: {tipos_txt}. Este guia ordena as mais completas e mostra onde fica cada uma.",
            f"Procurando pista de skate em {cidade}? São {plural(n, 'pista catalogada', 'pistas catalogadas')} ({tipos_txt}) — abaixo, o ranking, os bairros e quais funcionam à noite.",
        ])
        paragrafos = [f"<p>{esc(abertura)}</p>"]
        if bairros:
            principais = ", ".join(f"{b} ({q})" if q > 1 else b
                                   for b, q in bairros.most_common(8))
            paragrafos.append(
                f"<p><strong>Por bairro:</strong> as pistas catalogadas de {esc(cidade)} ficam em "
                f"{esc(principais)}. Cada pista abaixo linka para a ficha completa, com endereço "
                f"quando confirmado e rota no mapa.</p>")
        detalhes = []
        if com_luz:
            detalhes.append(f"{plural(len(com_luz), 'pista tem', 'pistas têm')} iluminação registrada "
                            f"para o rolê noturno ({esc(lista_nomes(com_luz, 3))})")
        if cobertas:
            detalhes.append(f"{plural(len(cobertas), 'é coberta', 'são cobertas')} "
                            f"({esc(lista_nomes(cobertas, 3))})")
        if gratuitas:
            detalhes.append(f"{plural(len(gratuitas), 'tem', 'têm')} entrada gratuita confirmada "
                            f"({esc(lista_nomes(gratuitas, 3))})")
        if superficies:
            detalhes.append("superfícies registradas: " + esc(
                ", ".join(f"{s} ({q})" for s, q in superficies.most_common(4))))
        if fotos_reais:
            detalhes.append(f"{plural(len(fotos_reais), 'pista já tem', 'pistas já têm')} foto real "
                            f"na ficha ({esc(lista_nomes(fotos_reais, 3))})")
        if detalhes:
            paragrafos.append(f"<p>Na prática, em {esc(cidade)}: " + "; ".join(detalhes) + ".</p>")

        linhas = ""
        for i, p in enumerate(lista, 1):
            extras = []
            if p.get("lit") == "yes":
                extras.append("iluminação")
            if p.get("covered") == "yes":
                extras.append("coberta")
            if p.get("fee") == "no":
                extras.append("grátis")
            if p.get("photo") and not p.get("photoIllustrative"):
                extras.append("foto real")
            linhas += (f'<tr><th scope="row">{i}º</th>'
                       f'<td><a href="{esc(p["url"])}">{esc(p["name"])}</a></td>'
                       f'<td>{esc(bairro(p) or "—")}</td><td>{esc(p["type"])}</td>'
                       f'<td>{esc(", ".join(extras) or "—")}</td></tr>')
        tabela = (f'<div class="tabela-scroll"><table class="ficha-pista tabela-ranking"><caption>Ranking das pistas de {esc(cidade)} '
                  f'no Portal (destaque, foto real e ficha completa)</caption>'
                  f'<tr><th scope="col">#</th><th scope="col">Pista</th><th scope="col">Bairro</th>'
                  f'<th scope="col">Formato</th><th scope="col">Na ficha</th></tr>{linhas}</table>')

        recortes = ""
        grupos = []
        if com_luz:
            grupos.append((f"Pistas com iluminação em {cidade} (rolê noturno)", com_luz))
        if cobertas:
            grupos.append((f"Pistas cobertas em {cidade}", cobertas))
        for tipo, q in tipos.most_common(2):
            if q >= 2 and len(tipos) > 1:
                grupos.append((f"Pistas de {tipo.lower()} em {cidade}",
                               [p for p in lista if p["type"] == tipo]))
        for titulo_grupo, grupo in grupos[:3]:
            recortes += (f"<h2>{esc(titulo_grupo)}</h2>"
                         f'<div class="grade grade-3">{"".join(G.card(p) for p in grupo[:6])}</div>')

        faq = [
            (f"Quantas pistas de skate tem em {cidade}?",
             f"O Portal cataloga {plural(n, 'pista', 'pistas')} em {cidade}/{uf}: "
             f"{lista_nomes(lista, 6)}{'.' if n <= 6 else ', entre outras.'}"),
            (f"Quais são as melhores pistas de skate de {cidade}?",
             f"Pelo critério do Portal (destaque na cena, foto real e ficha completa), "
             f"as primeiras do ranking são {lista_nomes(top, 3)}. "
             f"O ranking completo está na tabela desta página."),
            (f"Onde andar de skate em {cidade} à noite?",
             (f"Com iluminação registrada: {lista_nomes(com_luz, 4)}. "
              "Confere o horário na ficha de cada pista antes de ir."
              if com_luz else
              f"Nenhuma pista de {cidade} tem iluminação confirmada no nosso cadastro até agora. "
              "Se você conhece uma que acende à noite, cadastra ou corrige pelo mapa do Portal.")),
        ]
        if gratuitas:
            faq.append((f"Tem pista de skate gratuita em {cidade}?",
                        f"Sim, com entrada gratuita confirmada: {lista_nomes(gratuitas, 4)}."))
        if bairros:
            faq.append((f"Em quais bairros de {cidade} tem pista de skate?",
                        "Bairros com pista catalogada: " + ", ".join(
                            b for b, _ in bairros.most_common(10)) + "."))

        outras = [o for o in guias if o is not c and o["uf"] == uf]
        outras.sort(key=lambda o: -len(o["pistas"]))
        links_outras = ""
        if outras:
            links_outras = (f"<h2>Guias de outras cidades de {esc(nome_uf)}</h2>"
                            '<div class="chips">' + "".join(
                                f'<a class="chip" href="{esc(o["guia_url"])}">Onde andar em {esc(o["city"])} · {len(o["pistas"])}</a>'
                                for o in outras[:12]) + "</div>")
        schema = {"@context": "https://schema.org", "@graph": [mig_schema,
                  {"@type": "CollectionPage", "name": titulo, "description": desc,
                   "url": BASE + c["guia_url"], "inLanguage": "pt-BR"},
                  {"@type": "ItemList", "name": f"Melhores pistas de skate em {cidade}",
                   "numberOfItems": n,
                   "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                        "name": p["name"], "url": BASE + p["url"]}
                                       for i, p in enumerate(lista)]},
                  {"@type": "FAQPage", "mainEntity": [
                      {"@type": "Question", "name": q,
                       "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
        corpo = f"""{mig}
<div class="titulo-secao"><h1>Onde andar de skate em {esc(cidade)} ({uf})</h1><div class="regua"></div>
<p>Guia com {plural(n, 'pista catalogada', 'pistas catalogadas')}{', na capital de ' + esc(nome_uf) if capital else ''} — ranking, bairros, formato e mapa</p></div>
{''.join(paragrafos)}
<h2>Melhores pistas de skate em {esc(cidade)}</h2>
<p>O ranking abaixo ordena as pistas de {esc(cidade)} pelo que a ficha comprova: destaque na cena, foto real e cadastro completo (endereço, bairro, superfície, iluminação). Não é nota de qualidade do piso — é o quanto dá para confiar e planejar o rolê antes de sair de casa. A lista completa da cidade, sem ranking, está em <a href="{esc(c['url'])}">pistas de skate em {esc(cidade)}</a>.</p>
{tabela}
<div class="grade grade-3">{''.join(G.card(p) for p in top)}</div>
{recortes}
<h2>Perguntas frequentes sobre skate em {esc(cidade)}</h2>
{''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in faq)}
<p>Conhece uma pista de {esc(cidade)} que não está aqui, ou tem foto real de alguma delas? <a href="/#pistas">Cadastra ou manda a foto pelo mapa</a> — a ficha ganha seu crédito e o guia fica completo. Vendo outras opções no estado: <a href="/pistas/{uf.lower()}/">pistas de skate em {esc(nome_uf)} ({uf})</a>.</p>
{links_outras}
{G.faixa_chamada()}"""
        og_foto = (fotos_reais[0]["photo"] if fotos_reais
                   else (lista[0].get("photo") or "assets/hero-skatepark.jpg"))
        gravar(c["guia_url"],
               G.cabecalho(titulo, desc, BASE + c["guia_url"], BASE + "/" + og_foto, schema)
               + corpo + G.rodape())

    print(f"Guias gerados: índice=1 cidades={len(guias)} total={len(guias) + 1}")


if __name__ == "__main__":
    main()
