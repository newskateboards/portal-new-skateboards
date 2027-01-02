#!/usr/bin/env python3
"""Gera páginas estáticas SEO por pista/cidade/estado a partir de data/pistas.json.

Uso: python3 scripts/gerar-paginas-pistas.py
Saída (idempotente — a pasta pistas/ é regenerada por completo):
  pistas/index.html
  pistas/<uf>/index.html
  pistas/<uf>/<cidade>/index.html
  pistas/<uf>/<cidade>/<pista>/index.html
Só usa dados existentes em pistas.json; campo ausente é omitido, nunca inventado.
Depois de rodar: python3 scripts/gerar-sitemap.py
"""
import hashlib
import math
import html
import json
import re
import shutil
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote_plus

from navegacao import menu_html, rodape_html

RAIZ = Path(__file__).resolve().parent.parent
BASE = "https://portalnewskate.com.br"
NOMES_UF = {
    "AC": "Acre", "AL": "Alagoas", "AP": "Amapá", "AM": "Amazonas", "BA": "Bahia",
    "CE": "Ceará", "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás",
    "MA": "Maranhão", "MT": "Mato Grosso", "MS": "Mato Grosso do Sul", "MG": "Minas Gerais",
    "PA": "Pará", "PB": "Paraíba", "PR": "Paraná", "PE": "Pernambuco", "PI": "Piauí",
    "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte", "RS": "Rio Grande do Sul",
    "RO": "Rondônia", "RR": "Roraima", "SC": "Santa Catarina", "SP": "São Paulo",
    "SE": "Sergipe", "TO": "Tocantins",
}
# Explicação genérica do formato (educacional, não afirma obstáculo específico da pista)
TIPO_TEXTO = {
    "street": "O formato street reproduz obstáculos da rua — bordas, corrimões, escadas e gaps — e é onde a maioria aprende as manobras de flip e slide.",
    "bowl": "O bowl é a piscina de concreto com paredes curvas e coping na borda: rolê de transição, velocidade e aéreo para quem já domina a base.",
    "park": "O formato park mistura transição e street num circuito só, bom para linhas longas e para treinar fluidez.",
    "vert": "O vert é a rampa alta com parede vertical no topo, território de aéreo e manobra de borda em altura.",
    "half": "O half pipe é a meia-tubo clássica de transição, ideal para ganhar velocidade e aprender rock, axle e aéreo.",
    "mini": "A mini ramp é a transição baixa e amigável: melhor escola para aprender drop, rock to fakie e as primeiras manobras de borda.",
    "indoor": "Pista indoor é coberta, então o rolê não depende do tempo — costuma ter horário e regras próprias do espaço.",
    "diy": "Pico DIY é construído pela própria cena local, na base do faça-você-mesmo: respeite quem construiu e ajude a cuidar.",
    "coberta": "Pista coberta protege do sol e da chuva, o que mantém o rolê firme em qualquer tempo.",
    "skatepark": "Skatepark é a pista construída para o skate, com obstáculos pensados para todos os níveis, do primeiro ollie à linha completa.",
}


def slug(texto):
    t = unicodedata.normalize("NFD", str(texto))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t or "pista"


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def variante(chave, opcoes):
    """Escolha determinística por página, para o texto não ser idêntico entre pistas."""
    h = int(hashlib.md5(chave.encode("utf-8")).hexdigest(), 16)
    return opcoes[h % len(opcoes)]


def tipo_texto(tipo):
    t = tipo.lower()
    if t.strip() == "skatepark":
        return TIPO_TEXTO["skatepark"]
    partes = [v for k, v in TIPO_TEXTO.items() if k in t and k != "skatepark"]
    if not partes:
        partes = [TIPO_TEXTO["skatepark"]]
    return " ".join(dict.fromkeys(partes))


def plural(n, sing, plur):
    return f"{n} {sing if n == 1 else plur}"


def hav_km(a, b):
    p = math.radians
    x = (math.sin(p(b["lat"] - a["lat"]) / 2) ** 2
         + math.cos(p(a["lat"])) * math.cos(p(b["lat"]))
         * math.sin(p(b["lon"] - a["lon"]) / 2) ** 2)
    return 2 * 6371 * math.atan2(math.sqrt(x), math.sqrt(1 - x))


SUPERFICIE = {"concrete": "concreto", "asphalt": "asfalto", "paved": "pavimentada",
              "wood": "madeira", "metal": "metal", "unpaved": "terra batida",
              "ground": "terra", "grass": "grama", "sand": "areia",
              "paving_stones": "blocos de concreto", "fine_gravel": "pedrisco"}


PREP_UF = {"AC": "No", "AL": "Em", "AP": "No", "AM": "No", "BA": "Na", "CE": "No",
           "DF": "No", "ES": "No", "GO": "Em", "MA": "No", "MT": "Em", "MS": "Em",
           "MG": "Em", "PA": "No", "PB": "Na", "PR": "No", "PE": "Em", "PI": "No",
           "RJ": "No", "RN": "No", "RS": "No", "RO": "Em", "RR": "Em", "SC": "Em",
           "SP": "Em", "SE": "Em", "TO": "No"}


def cabecalho(titulo, descricao, canonical, og_image, schema):
    nav = menu_html("pistas")
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(descricao)}">
<meta name="robots" content="index,follow">
<meta name="theme-color" content="#000">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Portal New Skateboards">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(descricao)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{esc(og_image)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/logo-new.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wght@0,400;0,600;0,700;0,800;0,900;1,700&amp;family=Archivo+Black&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="/styles.css?v=45">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
<meta name="google-site-verification" content="09ca1oaDYEJrpvtFphW7DEXhVUInBxbfDHOAOJkxnKs">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-TZRVVEYLMP"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-TZRVVEYLMP');</script>
</head>
<body>
<header class="topo">
  <div class="topo-inner topo-inner-pagina">
    <a href="/" class="logo-wrap" aria-label="Portal New Skateboards — início">
      <span class="logo-brilho"><img src="/assets/logo-transparente.webp" alt="New Skateboards" class="logo"></span>
    </a>
    <button class="hamburguer" id="btn-menu" aria-label="Abrir menu" aria-expanded="false">
      <span class="barra"></span><span class="barra"></span><span class="barra"></span>
    </button>
  </div>
  <nav class="nav" aria-label="Seções do portal"><div class="nav-inner nav-pagina">{nav}</div></nav>
</header>
<main class="container pagina-pista">
"""


def rodape():
    nav = rodape_html()
    return f"""</main>
<footer class="rodape">
  <div class="container rodape-grid">
    <div>
      <div class="rodape-marca"><img src="/assets/logo-rodape.jpg" alt="New Skateboards"><img src="/assets/personagem-rodape.webp" alt="Mascote New Skateboards" class="mascote-mini"></div>
      <p>O Portal New Skateboards é a casa do skate brasileiro na internet: notícias todos os dias, pistas de skate em todo o Brasil, lojas, guia e vídeos.</p>
    </div>
    <div><h3>Portal</h3>{nav}</div>
    <div><h3>Siga a New</h3>
      <p><a href="https://facebook.com/newskateboards" target="_blank" rel="noopener">Facebook @newskateboards</a></p>
      <p><a href="https://www.instagram.com/newskateboards" target="_blank" rel="noopener">Instagram @newskateboards</a></p>
      <p><a href="https://www.tiktok.com/@newskateboards" target="_blank" rel="noopener">TikTok @newskateboards</a></p>
      <p><a href="https://www.youtube.com/@newskateboards" target="_blank" rel="noopener">YouTube @newskateboards</a></p>
    </div>
  </div>
</footer>
<script src="/i18n.js?v=10"></script>
<script src="/navegacao.js?v=9"></script>
<script src="/live-topo.js?v=1"></script>
<script src="/tempo.js?v=1"></script>
<script src="/avaliacao.js?v=1" defer></script>
</body>
</html>
"""


def breadcrumbs(itens):
    """itens: [(nome, url_relativa_ou_None)]"""
    lis = []
    for nome, url in itens:
        if url:
            lis.append(f'<li><a href="{esc(url)}">{esc(nome)}</a></li>')
        else:
            lis.append(f'<li aria-current="page">{esc(nome)}</li>')
    schema = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": nome,
         **({"item": BASE + url} if url else {})}
        for i, (nome, url) in enumerate(itens)]}
    return f'<nav class="migalhas" aria-label="Você está aqui"><ol>{"".join(lis)}</ol></nav>', schema


def card(p):
    foto = "/" + p["photo"] if p.get("photo") else "/assets/hero-skatepark.jpg"
    selo = "Foto ilustrativa" if p.get("photoIllustrative") else "Foto da pista"
    endereco = p.get("address") or (f"Bairro {p['neighborhood']} — endereço a conferir no mapa"
                                    if p.get("neighborhood") else "Endereço a conferir no mapa")
    return f"""<article class="card"><a href="{esc(p['url'])}"><span class="foto-wrap"><img class="foto" src="{esc(foto)}" alt="{esc(p['name'])} — pista de skate em {esc(p['city'])}/{esc(p['uf'])}" loading="lazy"><span class="badge badge-tipo selo-tipo-foto">{esc(p['type'])}</span><span class="selo-foto selo-foto-canto">{selo}</span></span></a>
<div class="card-corpo"><h3><a href="{esc(p['url'])}">{esc(p['name'])}</a></h3>
<p class="cidade">📍 {esc(p['city'])} · {esc(p['uf'])}</p>
<p class="resumo">{esc(endereco)}</p>
<p class="btn-centro"><a class="btn" href="{esc(p['url'])}">Ver a pista ›</a></p></div></article>"""


def faixa_chamada():
    return """<section class="faixa faixa-pista"><img src="/assets/personagem-envie.webp" alt="Juiz da New Skateboards convidando a enviar sua manobra" class="personagem-faixa">
<div><h2>Andou nessa pista?</h2><p>Filma sua manobra ou sua queda e manda pra New: os melhores vídeos entram nas páginas da New Skateboards marcando você. E se você tem loja, projeto ou é professor de skate, cadastra grátis no guia do Portal.</p>
<p class="faixa-botoes"><a class="btn btn-amarelo" href="/#envie">Envie sua manobra</a> <a class="btn btn-outline" href="/#anuncie">Anuncie grátis</a></p>
<p class="redes-ponte">Segue a New todo dia: <a href="https://www.tiktok.com/@newskateboards" target="_blank" rel="noopener">TikTok</a> · <a href="https://facebook.com/newskateboards" target="_blank" rel="noopener">Facebook</a> · <a href="https://www.youtube.com/@newskateboards" target="_blank" rel="noopener">YouTube</a> · <a href="https://www.instagram.com/newskateboards" target="_blank" rel="noopener">Instagram</a> — vídeos de skate todos os dias, e o Portal te mostra onde andar.</p></div></section>"""


def main():
    pistas = json.loads((RAIZ / "data/pistas.json").read_text(encoding="utf-8"))
    lojas = json.loads((RAIZ / "data/lojas.json").read_text(encoding="utf-8"))
    professores = json.loads((RAIZ / "data/professores.json").read_text(encoding="utf-8"))
    if isinstance(professores, dict): professores = professores.get("professores", [])
    if isinstance(lojas, dict): lojas = lojas.get("lojas", [])
    eventos = json.loads((RAIZ / "data/eventos.json").read_text(encoding="utf-8"))
    if isinstance(eventos, dict): eventos = eventos.get("eventos", [])
    # URLs estáveis com desambiguação determinística
    cidades = {}
    for p in pistas:
        chave = (p["uf"].lower(), slug(p["city"]))
        cidades.setdefault(chave, {"city": p["city"], "uf": p["uf"], "slug": chave[1], "pistas": []})
        cidades[chave]["pistas"].append(p)
    for (uf_slug, cid_slug), c in cidades.items():
        usados = Counter()
        for p in sorted(c["pistas"], key=lambda x: x["name"].lower()):
            base_slug = slug(p["name"])
            usados[base_slug] += 1
            s = base_slug if usados[base_slug] == 1 else f"{base_slug}-{usados[base_slug]}"
            p["url"] = f"/pistas/{uf_slug}/{cid_slug}/{s}/"
        c["url"] = f"/pistas/{uf_slug}/{cid_slug}/"
    estados = defaultdict(list)
    for c in cidades.values():
        estados[c["uf"]].append(c)
    total_cidades = len(cidades)

    destino = RAIZ / "pistas"
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir()
    contagem = Counter()

    def gravar(url_rel, conteudo):
        caminho = RAIZ / url_rel.strip("/") / "index.html"
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(conteudo, encoding="utf-8")

    # ---------- índice geral ----------
    mig, mig_schema = breadcrumbs([("Início", "/"), ("Pistas de skate", None)])
    chips = "".join(
        f'<a class="chip" href="/pistas/{uf.lower()}/">{NOMES_UF[uf]} <span class="uf">{uf}</span> · {sum(len(c["pistas"]) for c in estados[uf])}</a>'
        for uf in sorted(estados, key=lambda u: NOMES_UF[u]))
    destaques = [p for p in pistas if p.get("highlight")][:9]
    titulo = "Pistas de skate no Brasil por cidade e estado | Portal New Skateboards"
    desc = (f"Onde andar de skate no Brasil: {len(pistas)} pistas catalogadas em {total_cidades} cidades "
            f"dos 27 estados, com endereço, mapa e como chegar. Acha a pista da sua cidade.")
    schema = {"@context": "https://schema.org", "@graph": [mig_schema,
              {"@type": "CollectionPage", "name": titulo, "description": desc, "url": BASE + "/pistas/",
               "inLanguage": "pt-BR"}]}
    corpo = f"""{mig}
<div class="titulo-secao"><h1>Pistas de skate no Brasil</h1><div class="regua"></div>
<p>{len(pistas)} pistas catalogadas em {total_cidades} cidades dos 27 estados. Escolhe seu estado, sua cidade e vai andar.</p></div>
<p>Procurando onde andar de skate na sua cidade? O mapa do Portal New Skateboards reúne pistas públicas e skateparks de todo o Brasil — street, bowl, park, vert, mini ramp, indoor e pico DIY — cada uma com página própria, endereço quando confirmado, mapa e rota para chegar. Se a pista do seu bairro ainda não está aqui, <a href="/#pistas">cadastra ela no mapa</a> e ajuda a cena da sua cidade.</p>
<h2>Pistas de skate por estado</h2>
<div class="chips chips-estados">{chips}</div>
<h2>Pistas em destaque</h2>
<div class="grade grade-3">{''.join(card(p) for p in destaques)}</div>
{faixa_chamada()}"""
    gravar("/pistas/", cabecalho(titulo, desc, BASE + "/pistas/", BASE + "/assets/hero-skatepark.jpg", schema) + corpo + rodape())
    contagem["indice"] += 1

    # ---------- estados ----------
    for uf, lista_cidades in estados.items():
        nome_uf = NOMES_UF[uf]
        todas = [p for c in lista_cidades for p in c["pistas"]]
        tipos = Counter(p["type"] for p in todas)
        tipos_txt = ", ".join(t.lower() for t, _ in tipos.most_common(4))
        mig, mig_schema = breadcrumbs([("Início", "/"), ("Pistas de skate", "/pistas/"),
                                       (f"{nome_uf} ({uf})", None)])
        titulo = f"Pistas de skate em {nome_uf} ({uf}) — {plural(len(todas), 'pista', 'pistas')} | Portal New Skateboards"
        desc = (f"Onde andar de skate em {nome_uf}: {plural(len(todas), 'pista catalogada', 'pistas catalogadas')} "
                f"em {plural(len(lista_cidades), 'cidade', 'cidades')} ({tipos_txt}), com mapa e como chegar.")
        schema = {"@context": "https://schema.org", "@graph": [mig_schema,
                  {"@type": "CollectionPage", "name": titulo, "description": desc,
                   "url": f"{BASE}/pistas/{uf.lower()}/", "inLanguage": "pt-BR"},
                  {"@type": "ItemList", "numberOfItems": len(lista_cidades),
                   "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                        "name": f"Pistas de skate em {c['city']} ({uf})",
                                        "url": BASE + c["url"]}
                                       for i, c in enumerate(sorted(lista_cidades, key=lambda x: x["city"]))]}]}
        itens_cidades = "".join(
            f'<li><a href="{esc(c["url"])}">Pistas de skate em {esc(c["city"])}</a> '
            f'<span class="contador-cidade">{plural(len(c["pistas"]), "pista", "pistas")}</span></li>'
            for c in sorted(lista_cidades, key=lambda x: x["city"]))
        destaques_uf = sorted(todas, key=lambda p: (not p.get("highlight"), p["name"]))[:6]
        corpo = f"""{mig}
<div class="titulo-secao"><h1>Pistas de skate em {esc(nome_uf)} ({uf})</h1><div class="regua"></div>
<p>{plural(len(todas), 'pista catalogada', 'pistas catalogadas')} em {plural(len(lista_cidades), 'cidade', 'cidades')} de {esc(nome_uf)}</p></div>
<p>Quem anda de skate em {esc(nome_uf)} tem {plural(len(todas), 'opção catalogada', 'opções catalogadas')} no Portal, nos formatos {esc(tipos_txt)}. Escolhe a cidade abaixo para ver endereço, mapa e como chegar em cada pista — e se faltar a pista do seu bairro, <a href="/#pistas">cadastra ela no mapa</a>.</p>
<h2>Cidades com pista de skate em {esc(nome_uf)}</h2>
<ul class="lista-cidades">{itens_cidades}</ul>
<h2>{'Pistas em destaque' if any(p.get('highlight') for p in todas) else 'Pistas'} em {esc(nome_uf)}</h2>
<div class="grade grade-3">{''.join(card(p) for p in destaques_uf)}</div>
{faixa_chamada()}"""
        gravar(f"/pistas/{uf.lower()}/",
               cabecalho(titulo, desc, f"{BASE}/pistas/{uf.lower()}/", BASE + "/assets/hero-skatepark.jpg", schema) + corpo + rodape())
        contagem["estado"] += 1

    # ---------- cidades e pistas ----------
    for (uf_slug, cid_slug), c in cidades.items():
        uf, cidade = c["uf"], c["city"]
        nome_uf = NOMES_UF[uf]
        lista = sorted(c["pistas"], key=lambda p: (not p.get("highlight"), p["name"].lower()))
        tipos = Counter(p["type"] for p in lista)
        tipos_txt = ", ".join(t.lower() for t, _ in tipos.most_common(4))
        mig, mig_schema = breadcrumbs([("Início", "/"), ("Pistas de skate", "/pistas/"),
                                       (f"{nome_uf} ({uf})", f"/pistas/{uf_slug}/"),
                                       (cidade, None)])
        titulo = f"Pistas de skate em {cidade} ({uf}) — onde andar | Portal New Skateboards"
        desc = (f"Onde andar de skate em {cidade}/{uf}: {plural(len(lista), 'pista catalogada', 'pistas catalogadas')} "
                f"({tipos_txt}) com endereço, mapa e como chegar. "
                + ", ".join(p["name"] for p in lista[:3]) + ".")
        desc = desc[:300]
        faq = [
            (f"Quantas pistas de skate tem em {cidade}?",
             f"O Portal New Skateboards cataloga {plural(len(lista), 'pista', 'pistas')} em {cidade}/{uf}: "
             + ", ".join(p["name"] for p in lista[:6]) + ("." if len(lista) <= 6 else ", entre outras.")),
            (f"Onde andar de skate em {cidade}?",
             f"As opções catalogadas em {cidade} são nos formatos {tipos_txt}. "
             "Cada pista tem página própria com mapa e rota para chegar."),
        ]
        schema = {"@context": "https://schema.org", "@graph": [mig_schema,
                  {"@type": "CollectionPage", "name": titulo, "description": desc,
                   "url": BASE + c["url"], "inLanguage": "pt-BR"},
                  {"@type": "ItemList", "numberOfItems": len(lista),
                   "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["name"],
                                        "url": BASE + p["url"]} for i, p in enumerate(lista)]},
                  {"@type": "FAQPage", "mainEntity": [
                      {"@type": "Question", "name": q,
                       "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
        abertura = variante(c["url"], [
            f"Procurando onde andar de skate em {cidade}? A cidade tem {plural(len(lista), 'pista catalogada', 'pistas catalogadas')} no Portal, nos formatos {tipos_txt}.",
            f"Quem é de {cidade}/{uf} e quer andar de skate tem {plural(len(lista), 'opção catalogada', 'opções catalogadas')} aqui no Portal: {tipos_txt}.",
            f"Em {cidade}, o mapa do Portal marca {plural(len(lista), 'pista de skate', 'pistas de skate')} ({tipos_txt}) para você escolher onde vai ser o rolê.",
        ])
        outras_cidades = [o for o in estados[uf] if o is not c]
        outras_cidades.sort(key=lambda o: -len(o["pistas"]))
        links_outras = ""
        if outras_cidades:
            links_outras = ("<h2>Pistas em outras cidades de " + esc(nome_uf) + "</h2>"
                            '<div class="chips">' + "".join(
                                f'<a class="chip" href="{esc(o["url"])}">{esc(o["city"])} · {len(o["pistas"])}</a>'
                                for o in outras_cidades[:12]) + "</div>")
        bairros = sorted({p["neighborhood"] for p in lista if p.get("neighborhood")} |
                         {b for p in lista if p.get("address") and "—" in p["address"]
                          for b in [p["address"].split("—")[-1].strip()]
                          if b and not b.lower().startswith(("portão", "portao", "s/n", "km "))})
        resumo_tipos = " · ".join(f"{t}: {n}" for t, n in tipos.most_common())
        bloco_resumo = f'<p class="resumo-cidade"><strong>Na cidade:</strong> {esc(resumo_tipos)}.</p>'
        if bairros:
            bloco_resumo += (f'<p class="resumo-cidade"><strong>Bairros com pista catalogada:</strong> '
                             f'{esc(", ".join(bairros))}.</p>')
        capitais = {("Rio Branco","AC"),("Maceió","AL"),("Macapá","AP"),("Manaus","AM"),("Salvador","BA"),("Fortaleza","CE"),("Brasília","DF"),("Vitória","ES"),("Goiânia","GO"),("São Luís","MA"),("Cuiabá","MT"),("Campo Grande","MS"),("Belo Horizonte","MG"),("Belém","PA"),("João Pessoa","PB"),("Curitiba","PR"),("Recife","PE"),("Teresina","PI"),("Rio de Janeiro","RJ"),("Natal","RN"),("Porto Alegre","RS"),("Porto Velho","RO"),("Boa Vista","RR"),("Florianópolis","SC"),("São Paulo","SP"),("Aracaju","SE"),("Palmas","TO")}
        guia = (f'<p class="resumo-cidade"><strong>Guia da cidade:</strong> '
                f'<a href="/onde-andar-de-skate/{uf_slug}/{cid_slug}/">onde andar de skate em {esc(cidade)} — ranking, bairros e rolê noturno</a>.</p>'
                if len(lista) >= 3 or (cidade, uf) in capitais else "")
        lojas_cidade = [l for l in lojas if l.get("cidade") == cidade and l.get("uf") == uf]
        prof_cidade = [x for x in professores if x.get("cidade") == cidade and x.get("uf") == uf]
        eventos_cidade = [e for e in eventos if e.get("city") == cidade and e.get("uf") == uf]
        partes_extra = []
        if lojas_cidade:
            partes_extra.append("<h3>Lojas de skate em " + esc(cidade) + "</h3><ul>" + "".join(
                f'<li><a href="/lojas/{uf_slug}/{cid_slug}/">{esc(l["name"])}</a>'
                + (f' — {esc(l["endereco"])}' if l.get("endereco") else "") + "</li>"
                for l in lojas_cidade[:12]) + "</ul>")
        if prof_cidade:
            partes_extra.append("<h3>Escolas e professores em " + esc(cidade) + "</h3><ul>" + "".join(
                f'<li><a href="/professores/">{esc(x["nome"])}</a>'
                + (f' — {esc(x["bairro"])}' if x.get("bairro") else "") + "</li>"
                for x in prof_cidade[:12]) + "</ul>")
        if eventos_cidade:
            partes_extra.append("<h3>Eventos em " + esc(cidade) + "</h3><ul>" + "".join(
                f'<li><a href="/eventos/{esc(e.get("slug",""))}/">{esc(e["title"])}</a>'
                + (f' — {esc(e["place"])}' if e.get("place") else "") + "</li>"
                for e in eventos_cidade[:12]) + "</ul>")
        bloco_extra = ('<section class="cidade-extra"><h2>A cena do skate em ' + esc(cidade) + "</h2>"
                       + "".join(partes_extra) + "</section>") if partes_extra else ""
        corpo = f"""{mig}
<div class="titulo-secao"><h1>Pistas de skate em {esc(cidade)} ({uf})</h1><div class="regua"></div>
<p>{plural(len(lista), 'pista catalogada', 'pistas catalogadas')} em {esc(cidade)}{'' if cidade == nome_uf else ', ' + esc(nome_uf)}</p></div>
<p>{esc(abertura)} Clica numa pista para ver endereço, mapa e como chegar. Conhece uma pista de {esc(cidade)} que não está aqui? <a href="/#pistas">Cadastra ela no mapa</a> e fortalece a cena local.</p>
{bloco_resumo}{guia}{bloco_extra}
<p class="resumo-cidade"><strong>Na cena de {esc(cidade)}/{uf}:</strong> <a href="/lojas/{uf_slug}/">lojas de skate em {esc(nome_uf)}</a> · <a href="/melhores-pistas/{uf_slug}/">melhores pistas de {esc(nome_uf)}</a> · <a href="/professores/">professores e escolinhas</a> · <a href="/skate-para-iniciantes/">skate para iniciantes</a>.</p>
<div class="grade grade-3">{''.join(card(p) for p in lista)}</div>
<h2>Perguntas frequentes sobre skate em {esc(cidade)}</h2>
{''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in faq)}
{links_outras}
{faixa_chamada()}"""
        og = BASE + "/" + (lista[0].get("photo") or "assets/hero-skatepark.jpg")
        gravar(c["url"], cabecalho(titulo, desc, BASE + c["url"], og, schema) + corpo + rodape())
        contagem["cidade"] += 1

        for p in lista:
            nome = p["name"]
            mig, mig_schema = breadcrumbs([("Início", "/"), ("Pistas de skate", "/pistas/"),
                                           (f"{nome_uf} ({uf})", f"/pistas/{uf_slug}/"),
                                           (cidade, c["url"]), (nome, None)])
            titulo = f"{nome} — pista de skate em {cidade} ({uf}) | Portal New Skateboards"
            nota = (p.get("note") or "").strip()
            nota_osm = nota.startswith("Pista mapeada no OpenStreetMap")
            desc_base = nota if nota and not nota_osm else f"Pista de skate do tipo {p['type'].lower()} em {cidade}/{uf}."
            desc = (f"{nome}, em {cidade}/{uf}: {desc_base} "
                    f"{'Endereço: ' + p['address'] + '. ' if p.get('address') else ''}"
                    "Mapa, como chegar e outras pistas da cidade no Portal New Skateboards.")[:300]
            foto = "/" + p["photo"] if p.get("photo") else "/assets/hero-skatepark.jpg"
            selo = "Foto ilustrativa" if p.get("photoIllustrative") else "Foto da pista"
            credito = ""
            if p.get("photoCredit"):
                cred = esc(p["photoCredit"])
                if p.get("photoCreditUrl"):
                    cred = f'<a href="{esc(p["photoCreditUrl"])}" target="_blank" rel="noopener">{cred}</a>'
                credito = f'<p class="credito">Foto: {cred} · É sua foto e quer remoção? <a href="/#contato">Fala com a gente</a>.</p>'
            endereco_schema = {"@type": "PostalAddress", "addressLocality": cidade,
                               "addressRegion": uf, "addressCountry": "BR"}
            if p.get("address"):
                endereco_schema["streetAddress"] = p["address"]
            local_schema = {"@type": "SportsActivityLocation", "name": nome,
                            "description": desc_base, "url": BASE + p["url"],
                            "image": BASE + foto, "address": endereco_schema,
                            "sport": "Skateboarding"}
            if p.get("lat") is not None:
                local_schema["geo"] = {"@type": "GeoCoordinates",
                                       "latitude": p["lat"], "longitude": p["lon"]}
            if p.get("openingHours"):
                local_schema["openingHours"] = p["openingHours"]
            if p.get("fee") == "no":
                local_schema["isAccessibleForFree"] = True
            if p.get("website"):
                local_schema["sameAs"] = p["website"]
            schema = {"@context": "https://schema.org", "@graph": [mig_schema, local_schema]}
            if p.get("lat") is not None:
                consulta = f"{p['lat']},{p['lon']}"
            else:
                consulta = quote_plus(", ".join(x for x in [nome, p.get("address"), cidade, uf, "Brasil"] if x))
            intro = variante(p["url"], [
                f"A {nome} é uma pista de skate do tipo {p['type'].lower()} em {cidade}" + ("." if cidade == nome_uf else f", {nome_uf}."),
                f"Em {cidade}/{uf}, quem procura pista de skate encontra a {nome}, do tipo {p['type'].lower()}.",
                f"A {nome}, em {cidade} ({uf}), entra no mapa do Portal como pista do tipo {p['type'].lower()}.",
            ])
            bairro = (p["address"].split("—")[-1].strip()
                      if p.get("address") and "—" in p["address"] else "") or p.get("neighborhood") or ""
            if bairro.lower().startswith(("portão", "portao", "s/n", "km ")):
                bairro = ""
            ficha_itens = [("Tipo de pista", p["type"]), ("Cidade", f"{cidade} · {uf}")]
            if bairro:
                ficha_itens.append(("Bairro", bairro))
            if p.get("address"):
                ficha_itens.append(("Endereço", p["address"]))
            if p.get("surface"):
                ficha_itens.append(("Superfície", SUPERFICIE.get(p["surface"].lower(), p["surface"])))
            if p.get("lit") in ("yes", "no"):
                ficha_itens.append(("Iluminação", "tem iluminação" if p["lit"] == "yes" else "sem iluminação"))
            if p.get("covered") == "yes":
                ficha_itens.append(("Cobertura", "pista coberta"))
            if p.get("fee") in ("yes", "no"):
                ficha_itens.append(("Entrada", "gratuita" if p["fee"] == "no" else "paga"))
            if p.get("openingHours"):
                ficha_itens.append(("Horário", p["openingHours"]))
            if p.get("operator"):
                ficha_itens.append(("Quem mantém", p["operator"]))
            if p.get("startDate"):
                ficha_itens.append(("Desde", str(p["startDate"])[:4]))
            if p.get("lat") is not None:
                ficha_itens.append(("Localização no mapa",
                                    "ponto aproximado (praça/parque)" if p.get("coordPrecision") == "approx"
                                    else "ponto exato confirmado"))
            ficha_itens.append(("Foto", "Foto real da pista" if not p.get("photoIllustrative") else "Foto ilustrativa"))
            ficha = ('<table class="ficha-pista"><caption>Ficha da pista</caption>'
                     + "".join(f"<tr><th scope=\"row\">{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in ficha_itens)
                     + "</table>")
            if bairro:
                intro += f" Fica no bairro {bairro}."
            paragrafos = [f"<p>{esc(intro)} {esc(tipo_texto(p['type']))}</p>"]
            if nota and not nota_osm:
                paragrafos.append(f"<p>{esc(nota)}</p>")
            estrutura = []
            if p.get("surface"):
                estrutura.append(f"piso de {SUPERFICIE.get(p['surface'].lower(), p['surface'])}")
            if p.get("lit") == "yes":
                estrutura.append("iluminação para o rolê noturno")
            elif p.get("lit") == "no":
                estrutura.append("sem iluminação — o rolê é de dia")
            if p.get("covered") == "yes":
                estrutura.append("cobertura contra chuva e sol")
            if p.get("fee") == "no":
                estrutura.append("entrada gratuita")
            elif p.get("fee") == "yes":
                estrutura.append("entrada paga")
            if estrutura:
                paragrafos.append(f"<p>Na ficha da {esc(nome)} consta: {esc(', '.join(estrutura))}."
                                  + (f" Quem mantém o espaço é {esc(p['operator'])}." if p.get("operator") else "")
                                  + (f" Horário registrado: {esc(p['openingHours'])}." if p.get("openingHours") else "")
                                  + "</p>")
            if p.get("address"):
                paragrafos.append(f"<p><strong>Endereço:</strong> {esc(p['address'])} — {esc(cidade)}/{uf}. "
                                  "Usa os botões abaixo para abrir no mapa ou traçar a rota de onde você estiver.</p>")
            elif p.get("lat") is not None:
                paragrafos.append(f"<p>O {'ponto aproximado' if p.get('coordPrecision') == 'approx' else 'ponto exato'} da {esc(nome)} está marcado no mapa abaixo"
                                  + (f", no bairro {esc(bairro)}" if bairro else "")
                                  + f", em {esc(cidade)}/{uf} — usa o botão de rota para chegar. "
                                  "Se você conhece o endereço completo, ajuda a cena: "
                                  "<a href=\"/#pistas\">completa pelo formulário do mapa</a>.</p>")
            else:
                paragrafos.append(f"<p>O endereço exato da {esc(nome)} ainda não está confirmado no nosso cadastro. "
                                  "O botão de mapa abaixo busca a pista pelo nome em "
                                  f"{esc(cidade)}/{uf} — confere o ponto antes de sair de casa. "
                                  "Se você conhece o endereço, ajuda a cena: <a href=\"/#pistas\">corrige pelo formulário do mapa</a>.</p>")
            # contexto verificável da cidade/estado com dados reais
            outras_cidade = [o for o in lista if o is not p]
            if outras_cidade:
                nomes = ", ".join(o["name"] for o in outras_cidade[:3])
                paragrafos.append(
                    f"<p>{esc(cidade)} tem {plural(len(lista), 'pista catalogada', 'pistas catalogadas')} no Portal; "
                    f"além da {esc(nome)}, vale conhecer {esc(nomes)}"
                    f"{' e outras opções na página da cidade' if len(outras_cidade) > 3 else ''}. "
                    f"No estado de {esc(nome_uf)} são {plural(sum(len(cc['pistas']) for cc in estados[uf]), 'pista', 'pistas')} "
                    f"em {plural(len(estados[uf]), 'cidade', 'cidades')} catalogadas.</p>")
            else:
                paragrafos.append(
                    f"<p>A {esc(nome)} é a pista catalogada de {esc(cidade)} no Portal até agora. "
                    f"{PREP_UF.get(uf, 'Em')} {esc(nome_uf)} são {plural(sum(len(cc['pistas']) for cc in estados[uf]), 'pista', 'pistas')} "
                    f"em {plural(len(estados[uf]), 'cidade', 'cidades')} — se você conhece outra pista em {esc(cidade)}, "
                    f'<a href="/#pistas">cadastra no mapa</a> e completa a cena local.</p>')
            todas_uf = [o for oc in estados[uf] for o in oc["pistas"] if o is not p]
            if p.get("lat") is not None:
                com_coord = sorted((o for o in todas_uf if o.get("lat") is not None),
                                   key=lambda o: hav_km(p, o))
                proximas = com_coord[:6]
                titulo_prox = "Pistas mais próximas"
                if proximas:
                    itens_km = "".join(
                        f'<li><a href="{esc(o["url"])}">{esc(o["name"])}</a> — {esc(o["city"])}/{uf}, '
                        f'a {f"{hav_km(p, o):.1f}".replace(".", ",")} km daqui</li>'
                        for o in proximas)
                    paragrafos.append(f"<p><strong>Perto da {esc(nome)}:</strong></p>"
                                      f'<ul class="lista-proximas">{itens_km}</ul>')
            else:
                proximas = []
            if not proximas:
                proximas = [o for o in lista if o is not p][:6]
                titulo_prox = f"Outras pistas de skate em {cidade}"
            if not proximas:
                vizinhas = [o for oc in outras_cidades[:4] for o in oc["pistas"]][:6]
                proximas = vizinhas
                titulo_prox = f"Outras pistas em {nome_uf}"
            bloco_prox = ""
            if proximas:
                bloco_prox = (f"<h2>{esc(titulo_prox)}</h2>"
                              f'<div class="grade grade-3">{"".join(card(o) for o in proximas)}</div>')
            faq_pista = [(f"Onde fica a {nome}?",
                          (f"Fica em {p['address']}, {cidade}/{uf}." if p.get("address")
                           else f"Fica em {cidade}/{uf}" + (f", no bairro {bairro}." if bairro else ".")
                           + ((" O ponto aproximado (praça/parque) está no mapa desta página."
                                if p.get("coordPrecision") == "approx"
                                else " O ponto exato está no mapa desta página.") if p.get("lat") is not None
                              else " Confere o ponto no mapa desta página antes de ir.")))]
            if p.get("fee") in ("yes", "no"):
                faq_pista.append((f"A {nome} é gratuita?",
                                  "Sim, a entrada é gratuita." if p["fee"] == "no"
                                  else "Não, a entrada é paga — confere o valor no local."))
            if p.get("openingHours"):
                faq_pista.append((f"Qual o horário da {nome}?",
                                  f"Horário registrado: {p['openingHours']}."))
            faq_pista.append((f"Que tipo de pista é a {nome}?",
                              f"É uma pista do tipo {p['type'].lower()}. {tipo_texto(p['type'])}"))
            bloco_faq = (f"<h2>Perguntas frequentes</h2>"
                         + "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in faq_pista))
            chamada_foto = ""
            if p.get("photoIllustrative"):
                link_foto = ("/#pistas?foto=1&nome=" + quote_plus(nome)
                             + "&cidade=" + quote_plus(cidade) + "&ufpista=" + uf)
                chamada_foto = (f'<p class="centro chamada-foto"><strong>Tem foto dessa pista?</strong> '
                                f'A foto acima é ilustrativa. Manda uma foto real da {esc(nome)} que a gente '
                                f'publica aqui com o seu crédito. '
                                f'<a class="btn btn-amarelo" href="{esc(link_foto)}">📸 Mandar foto da pista</a></p>')
            credito_osm = ('<p class="credito">Localização e ficha: dados © '
                           '<a href="https://www.openstreetmap.org/copyright" target="_blank" '
                           'rel="noopener">OpenStreetMap</a> (ODbL), conferidos no cadastro do Portal.</p>'
                           if p.get("osmId") else "")
            bloco_tempo = ""
            if p.get("lat") is not None and p.get("lon") is not None:
                bloco_tempo = (f'<section class="tempo-pista" data-tempo-pista data-lat="{p["lat"]}" '
                               f'data-lon="{p["lon"]}" data-titulo="Tempo no rolê" hidden></section>')
            whats_texto = quote_plus(f"Olha essa pista de skate: {nome} — {cidade}/{uf}. {BASE}{p['url']}")
            bloco_avaliacao = f"""<section class="avaliacao-pista" data-avaliacao-pista>
<h2>Avalie a {esc(nome)}</h2>
<p>Já andou aqui? Dá sua nota e conta como é o rolê — piso, iluminação, movimento.</p>
<div class="estrelas" role="group" aria-label="Nota de 1 a 5 estrelas">
{''.join(f'<button type="button" class="estrela" data-nota="{n}" aria-label="{n} estrela{"s" if n>1 else ""}" aria-pressed="false">★</button>' for n in range(1,6))}
</div>
<p class="avaliacao-msg" role="status"></p>
<form action="https://formsubmit.co/2dcecad32812f257c5c5c2d5255005e1" method="POST">
<input type="hidden" name="_subject" value="[Portal] Avaliação de pista — {esc(nome)} ({esc(cidade)}/{uf})">
<input type="hidden" name="_template" value="table">
<input type="hidden" name="_captcha" value="false">
<input type="hidden" name="_next" value="{BASE}{p['url']}">
<input type="text" name="_honey" class="campo-oculto" tabindex="-1" autocomplete="off" aria-hidden="true" style="display:none">
<input type="hidden" name="pista" value="{esc(nome)} — {esc(cidade)}/{uf}">
<input type="hidden" name="url" value="{BASE}{p['url']}">
<input type="hidden" name="nota" value="">
<label>Seu nome ou @ (opcional)<input type="text" name="nome" maxlength="60" placeholder="Ex.: @seuinstagram"></label>
<label>Seu comentário<textarea name="comentario" rows="3" maxlength="600" required placeholder="Como é andar nessa pista?"></textarea></label>
<p class="nota-moderacao">Seu comentário passa por revisão da equipe antes de aparecer no Portal — nada é publicado automaticamente.</p>
<button class="btn btn-amarelo" type="submit">Enviar avaliação</button>
</form></section>"""
            corpo = f"""{mig}
<article>
<div class="titulo-secao"><h1>{esc(nome)}</h1><div class="regua"></div>
<p>Pista de skate {esc(p['type'].lower())} em {esc(cidade)} · {uf}</p></div>
<figure class="foto-pista"><img src="{esc(foto)}" alt="{esc(nome)} — pista de skate em {esc(cidade)}/{uf}" loading="lazy">
<figcaption><span class="selo-foto">{selo}</span>{credito}</figcaption></figure>
{chamada_foto}
{ficha}
{''.join(paragrafos)}
<p class="botoes-pista botoes-pagina">
<a class="btn" target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&amp;query={consulta}">Abrir no mapa</a>
<a class="btn btn-branco" target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&amp;destination={consulta}">Como chegar</a>
<a class="btn btn-whats" target="_blank" rel="noopener" href="https://wa.me/?text={whats_texto}">Compartilhar no WhatsApp</a>
</p>
<div class="mapa-pista"><iframe title="Mapa: {esc(nome)}, {esc(cidade)}/{uf}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q={consulta}&amp;output=embed"></iframe></div>
<p class="centro">Informação errada ou pista nova na cidade? <a href="/#pistas">Corrige ou cadastra pelo mapa de pistas</a>.</p>
{bloco_tempo}
{bloco_avaliacao}
{bloco_faq}
{credito_osm}
</article>
{bloco_prox}
{faixa_chamada()}"""
            gravar(p["url"], cabecalho(titulo, desc, BASE + p["url"], BASE + foto, schema) + corpo + rodape())
            contagem["pista"] += 1

    print(f"Páginas geradas: índice={contagem['indice']} estados={contagem['estado']} "
          f"cidades={contagem['cidade']} pistas={contagem['pista']} "
          f"total={sum(contagem.values())}")


if __name__ == "__main__":
    main()
