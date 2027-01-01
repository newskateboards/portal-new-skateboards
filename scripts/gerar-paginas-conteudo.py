#!/usr/bin/env python3
"""Gera páginas de conteúdo do Portal: /manobras/ (+ por manobra),
/guia-montar-skate/, /resultados/ (+ por resultado) e /professores/.

Fontes: data/manobras.json, data/resultados.json, data/professores.json.
Idempotente: recria as pastas geradas. Depois rode gerar-sitemap.py.
Autorizado pelo Marcos em 29/12/2026 (5 lacunas do Portal).
"""
import html
import json
import shutil
from pathlib import Path

from navegacao import menu_html, rodape_html

RAIZ = Path(__file__).resolve().parent.parent
BASE = "https://portalnewskate.com.br"
def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def cabecalho(titulo, descricao, canonical, schema, ativa=""):
    nav = menu_html(ativa)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(descricao)}">
<meta name="robots" content="index,follow">
<meta name="theme-color" content="#0f1e3f">
<link rel="canonical" href="{esc(canonical)}">
<link rel="alternate" type="application/rss+xml" title="Portal New Skateboards — Notícias de skate" href="{BASE}/feed.xml">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Portal New Skateboards">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(descricao)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{BASE}/assets/logo-new.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/logo-new.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wght@0,400;0,600;0,700;0,800;0,900;1,700&amp;family=Archivo+Black&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="/styles.css?v=31">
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
      <span class="logo-sub">Portal do skate brasileiro</span>
    </a>
    <div class="topo-acoes-pagina"><div class="live-slot"><a class="live-topo estado-apagado" href="/#eventos" aria-label="Nenhuma transmissão ao vivo agora — ver calendário de eventos" title="Nenhuma transmissão ao vivo agora — ver calendário de eventos"><span class="live-ponto" aria-hidden="true"></span>AO VIVO</a></div><div class="idiomas-slot idiomas-pagina"></div></div>
    <button class="hamburguer" id="btn-menu" aria-label="Abrir menu" aria-expanded="false">
      <span class="barra amarela"></span><span class="barra vermelha"></span><span class="barra azul"></span>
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
<script src="/navegacao.js?v=3"></script>
<script src="/live-topo.js?v=1"></script>
</body>
</html>
"""


def migalhas(itens):
    lis = "".join(f'<li><a href="{esc(u)}">{esc(n)}</a></li>' if u else
                  f'<li aria-current="page">{esc(n)}</li>' for n, u in itens)
    schema = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, **({"item": BASE + u} if u else {})}
        for i, (n, u) in enumerate(itens)]}
    return f'<nav class="migalhas" aria-label="Você está aqui"><ol>{lis}</ol></nav>', schema


def gravar(rel, conteudo):
    destino = RAIZ / rel.strip("/") / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(conteudo, encoding="utf-8")


def faq_html(faq):
    if not faq:
        return ""
    return "<h2>Perguntas frequentes</h2>" + "".join(
        f"<h3>{esc(f['pergunta'])}</h3><p>{esc(f['resposta'])}</p>" for f in faq)


def faq_schema(faq):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": f["pergunta"],
         "acceptedAnswer": {"@type": "Answer", "text": f["resposta"]}} for f in faq]}


def faixa_envie():
    return """<section class="faixa faixa-pista"><img src="/assets/personagem-envie.webp" alt="Juiz da New Skateboards convidando a enviar sua manobra" class="personagem-faixa">
<div><h2>Aprendeu? Mostra pra New</h2><p>Filma sua manobra — ou sua queda aprendendo — e manda pra New: os melhores vídeos entram nas páginas da New Skateboards marcando você.</p>
<p class="faixa-botoes"><a class="btn btn-amarelo" href="/#envie">Envie sua manobra</a> <a class="btn btn-outline" href="/pistas/">Achar uma pista pra treinar</a></p></div></section>"""


# ---------------------------------------------------------------- manobras
CATEGORIAS = [
    ("Base e flatground", "base-e-flatground",
     "Andar, frear, ollie, flips e giros no chão liso: a fundação de todo o resto."),
    ("Grinds e slides", "grinds-e-slides",
     "Truck e shape deslizando em borda e corrimão, do 50-50 ao hurricane."),
    ("Transição, bowl e vert", "transicao-bowl-e-vert",
     "Mini ramp, bowl e vert: coping, stalls, grabs e aéreos com progressão e capacete."),
    ("Street e obstáculos", "street-e-obstaculos",
     "Escada, gap, hubba, corrimão e parede: obstáculos reais, tamanho por tamanho."),
    ("Freestyle e old school", "freestyle-e-old-school",
     "Primo, casper, pogo e os clássicos dos anos 80: equilíbrio e criatividade no flat."),
    ("Longboard e downhill", "longboard-e-downhill",
     "Carving, dancing, slides e ladeira com técnica: frear bem antes de descer rápido."),
]


def gerar_manobras(manobras):
    por_slug = {m["slug"]: m for m in manobras}
    niveis = ["Iniciante", "Intermediário", "Avançado"]
    ordem_nivel = {n: i for i, n in enumerate(niveis)}
    total = len(manobras)
    # Paginação (fluidez 01/01/2027): 36 tutoriais por página em /manobras/
    # e /manobras/pagina/N/, na mesma ordem (categoria, nível). Âncoras de
    # categoria continuam existindo na página onde a categoria começa; a
    # busca baixa data/manobras.json só quando alguém digita nela.
    ordenadas = []
    for nome_cat, ancora, desc_cat in CATEGORIAS:
        da_cat = sorted((m for m in manobras if m.get("categoria") == nome_cat),
                        key=lambda m: ordem_nivel.get(m.get("nivel"), 9))
        ordenadas += [(m, nome_cat, ancora, desc_cat) for m in da_cat]
    por_pagina = 36
    total_paginas = max(1, -(-len(ordenadas) // por_pagina))

    def url_pagina(p):
        return "/manobras/" if p == 1 else f"/manobras/pagina/{p}/"

    inicio_categoria = {}
    for idx, (_, nome_cat, ancora, _) in enumerate(ordenadas):
        inicio_categoria.setdefault(nome_cat, (idx // por_pagina + 1, ancora))
    nav_cat = "".join(
        f'<a class="btn btn-outline" href="{url_pagina(inicio_categoria[nome][0])}#{ancora}">{esc(nome)} ({sum(1 for m in manobras if m.get("categoria") == nome)})</a> '
        for nome, ancora, _ in CATEGORIAS if nome in inicio_categoria)

    def card_manobra(m, nome_cat):
        busca = f"{m['nome']} {m.get('nomeEn','')} {m['nivel']} {nome_cat}".lower()
        return f"""<article class="card card-manobra" data-busca="{esc(busca)}"><div class="card-corpo">
<span class="badge">{esc(m['nivel'])}</span>
<h3><a href="/manobras/{esc(m['slug'])}/">Como fazer {esc(m['nome'])}</a></h3>
<p class="resumo">{esc(m['resumo'])}</p>
<p class="btn-centro"><a class="btn" href="/manobras/{esc(m['slug'])}/">Aprender {esc(m['nome'])} ›</a></p>
</div></article>"""

    for pagina in range(1, total_paginas + 1):
        fatia = ordenadas[(pagina - 1) * por_pagina:pagina * por_pagina]
        mig, mig_s = migalhas([("Início", "/"), ("Manobras", None)])
        secoes = ""
        cat_atual = None
        for m, nome_cat, ancora, desc_cat in fatia:
            if nome_cat != cat_atual:
                if cat_atual is not None:
                    secoes += "</div></section>"
                primeira = inicio_categoria[nome_cat][0] == pagina
                id_ancora = f' id="{ancora}"' if primeira else ""
                rotulo = nome_cat if primeira else f"{nome_cat} (continuação)"
                secoes += (f'<section class="secao-manobras"{id_ancora}><h2>{esc(rotulo)}</h2>'
                           f'<p>{esc(desc_cat)}</p><div class="grade grade-3">')
                cat_atual = nome_cat
            secoes += card_manobra(m, nome_cat)
        if cat_atual is not None:
            secoes += "</div></section>"
        titulo = "Como fazer manobras de skate — tutoriais passo a passo | Portal New Skateboards"
        if pagina > 1:
            titulo = f"Manobras de skate — página {pagina} | Portal New Skateboards"
        desc = (f"{total} tutoriais de manobras de skate passo a passo: flatground, flips, "
                "grinds, slides, transição, bowl, escada, corrimão, freestyle e longboard, "
                "do iniciante ao avançado, com erros comuns e treino seguro.")
        if pagina > 1:
            desc += f" Página {pagina} de {total_paginas} do catálogo."
        schema = {"@context": "https://schema.org", "@graph": [mig_s,
                  {"@type": "ItemList", "name": "Tutoriais de manobras de skate",
                   "numberOfItems": len(fatia),
                   "itemListElement": [{"@type": "ListItem",
                                        "position": (pagina - 1) * por_pagina + i + 1,
                                        "name": m["nome"],
                                        "url": f"{BASE}/manobras/{m['slug']}/"}
                                       for i, (m, _, _, _) in enumerate(fatia)]}]}
        nav_paginas = ""
        if total_paginas > 1:
            botoes = []
            if pagina > 1:
                botoes.append(f'<a class="btn btn-branco" href="{url_pagina(pagina - 1)}" rel="prev">‹ Página anterior</a>')
            botoes.append(f'<span class="data">Página {pagina} de {total_paginas}</span>')
            if pagina < total_paginas:
                botoes.append(f'<a class="btn" href="{url_pagina(pagina + 1)}" rel="next">Mais manobras ›</a>')
            nav_paginas = f'<nav class="centro" aria-label="Páginas de manobras">{" ".join(botoes)}</nav>'
        corpo = f"""{mig}
<section class="conteudo-hero"><h1>Como fazer manobras de skate</h1>
<p>{total} tutoriais passo a passo, organizados por categoria e nível: do primeiro empurrão ao invert, com os erros que travam todo mundo e como treinar sem se machucar à toa.</p>
<p>Regra da casa: manobra nova se aprende em progressão — parado, andando devagar, depois na velocidade. E capacete em transição não é vergonha, é inteligência.</p>
<p style="margin:1rem 0"><input id="busca-manobra" type="search" placeholder="Buscar manobra: kickflip, grind, bowl…" aria-label="Buscar manobra" style="width:100%;max-width:34rem;padding:.85rem 1rem;border-radius:999px;border:3px solid var(--yellow);font:inherit;font-weight:700"></p>
<p id="busca-resultado" aria-live="polite"></p>
<p>{nav_cat}</p></section>
<div id="busca-grade" class="grade grade-3" hidden></div>
<div id="listagem-manobras">{secoes}
{nav_paginas}</div>
<p id="busca-vazia" class="caixa-alerta" hidden>Nenhuma manobra com esse nome ainda. Tenta “ollie”, “grind” ou “air” — ou manda a sugestão pelo <a href="/#contato">contato</a>.</p>
<script>
(function(){{var campo=document.getElementById('busca-manobra');if(!campo)return;
var grade=document.getElementById('busca-grade'),listagem=document.getElementById('listagem-manobras'),dados=null,carregando=false;
function norm(t){{return String(t||'').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');}}
function esc(t){{return String(t||'').replace(/[&<>"']/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c];}});}}
function mostrar(q){{
  if(!q){{grade.hidden=true;grade.innerHTML='';listagem.hidden=false;
    document.getElementById('busca-vazia').hidden=true;
    document.getElementById('busca-resultado').textContent='';return;}}
  var achadas=dados.filter(function(m){{return norm(m.nome+' '+(m.nomeEn||'')+' '+m.nivel+' '+m.categoria).indexOf(q)>-1;}});
  grade.innerHTML=achadas.map(function(m){{return '<article class="card card-manobra"><div class="card-corpo">'
    +'<span class="badge">'+esc(m.nivel)+'</span>'
    +'<h3><a href="/manobras/'+esc(m.slug)+'/">Como fazer '+esc(m.nome)+'</a></h3>'
    +'<p class="resumo">'+esc(m.resumo)+'</p>'
    +'<p class="btn-centro"><a class="btn" href="/manobras/'+esc(m.slug)+'/">Aprender '+esc(m.nome)+' ›</a></p>'
    +'</div></article>';}}).join('');
  grade.hidden=false;listagem.hidden=true;
  document.getElementById('busca-vazia').hidden=achadas.length>0;
  document.getElementById('busca-resultado').textContent=achadas.length+' manobra(s) encontrada(s)';
}}
campo.addEventListener('input',function(){{var q=norm(campo.value.trim());
  if(!q){{mostrar('');return;}}
  if(dados){{mostrar(q);return;}}
  if(carregando)return;carregando=true;
  document.getElementById('busca-resultado').textContent='Buscando…';
  fetch('/data/manobras.json').then(function(r){{return r.json();}}).then(function(d){{
    dados=Array.isArray(d)?d:(d.manobras||[]);carregando=false;mostrar(norm(campo.value.trim()));
  }}).catch(function(){{carregando=false;
    document.getElementById('busca-resultado').textContent='Não consegui buscar agora. Tenta de novo.';}});
}});}})();
</script>
{faixa_envie()}"""
        gravar(url_pagina(pagina),
               cabecalho(titulo, desc, BASE + url_pagina(pagina), schema, "manobras")
               + corpo + rodape())

    ancora_cat = {nome: ancora for nome, ancora, _ in CATEGORIAS}
    for m in manobras:
        mig, mig_s = migalhas([("Início", "/"), ("Manobras", "/manobras/"), (m["nome"], None)])
        pre = []
        for p in m.get("preRequisitos", []):
            if p in por_slug:
                pre.append(f'<a href="/manobras/{esc(p)}/">{esc(por_slug[p]["nome"])}</a>')
            else:
                pre.append(esc(p))
        proximas = [por_slug[s] for s in m.get("proximas", []) if s in por_slug]
        bloco_prox = ""
        if proximas:
            bloco_prox = "<h2>Próximas manobras pra aprender</h2><div class=\"grade grade-3\">" + "".join(
                f"""<article class="card"><div class="card-corpo"><span class="badge">{esc(x['nivel'])}</span>
<h3><a href="/manobras/{esc(x['slug'])}/">Como fazer {esc(x['nome'])}</a></h3>
<p class="resumo">{esc(x['resumo'])}</p>
<p class="btn-centro"><a class="btn" href="/manobras/{esc(x['slug'])}/">Aprender ›</a></p></div></article>"""
                for x in proximas) + "</div>"
        passos = "".join(f"<li>{esc(p)}</li>" for p in m.get("passos", []))
        erros = "".join(f"<li>{esc(e)}</li>" for e in m.get("errosComuns", []))
        titulo = f"Como fazer {m['nome']} no skate — passo a passo | Portal New Skateboards"
        desc = (m["resumo"] + f" Tutorial completo de {m['nome']} ({m['nivel'].lower()}): "
                "base dos pés, movimento, erros comuns e treino.")[:300]
        schema = {"@context": "https://schema.org", "@graph": [mig_s,
                  {"@type": "HowTo", "name": f"Como fazer {m['nome']} no skate",
                   "description": m["resumo"], "inLanguage": "pt-BR",
                   "step": [{"@type": "HowToStep", "position": i + 1, "text": p}
                            for i, p in enumerate(m.get("passos", []))]},
                  faq_schema(m.get("faq", []))]}
        cat = m.get("categoria", "")
        selo_cat = (f'<span class="selo-info"><a href="/manobras/#{ancora_cat[cat]}">{esc(cat)}</a></span>'
                    if cat in ancora_cat else "")
        corpo = f"""{mig}
<section class="conteudo-hero"><h1>Como fazer {esc(m['nome'])}</h1><p>{esc(m['resumo'])}</p></section>
<article class="conteudo-texto">
<div class="selos-manobra"><span class="selo-nivel">Nível: {esc(m['nivel'])}</span>{selo_cat}
{f'<span class="selo-info">Antes, domine: {", ".join(pre)}</span>' if pre else ''}</div>
<h2>Base e posição dos pés</h2><p>{esc(m.get('base',''))}</p>
<h2>Passo a passo</h2><ol>{passos}</ol>
<h2>Erros mais comuns</h2><ul>{erros}</ul>
<h2>Como treinar</h2><p>{esc(m.get('treino',''))}</p>
<div class="caixa-alerta"><strong>Segurança:</strong> {esc(m.get('seguranca',''))}</div>
{faq_html(m.get('faq', []))}
<p>Treina numa <a href="/pistas/">pista perto de você</a>, filma o processo e <a href="/#envie">manda pra New</a> quando sair — ou quando a queda for boa demais pra guardar. Veja também todas as <a href="/manobras/">manobras do catálogo</a>.</p>
</article>
{bloco_prox}
{faixa_envie()}"""
        gravar(f"/manobras/{m['slug']}/",
               cabecalho(titulo, desc, f"{BASE}/manobras/{m['slug']}/", schema, "manobras") + corpo + rodape())


# ---------------------------------------------------------------- guia montar
GUIA_FAQ = [
    {"pergunta": "Qual o tamanho de shape ideal para iniciante?",
     "resposta": "Criança e iniciante de pé pequeno: 7.5\" a 7.75\". Adolescente e adulto começando no street: 8.0\" a 8.25\" é o ponto certo — gira fácil nas manobras e ainda dá estabilidade. Pé grande (42+) ou foco em bowl/park: 8.5\" ou mais."},
    {"pergunta": "Skate completo ou montado peça por peça?",
     "resposta": "Começando do zero com orçamento apertado, o completo de loja especializada vem equilibrado e sai mais barato. Quem já sabe tamanho e estilo ganha skate muito superior pelo mesmo dinheiro montando peça por peça. Fuja de skate de supermercado/loja de brinquedo: shape sem pop e roda de plástico ensinam o corpo errado."},
    {"pergunta": "Quanto custa montar um skate bom no Brasil?",
     "resposta": "Faixas realistas (variam por loja e época): completo de entrada de loja especializada, R$ 350–600; montagem intermediária peça por peça, R$ 700–1.100; setup avançado com truck e rolamento premium, R$ 1.200+. Abaixo disso em loja não especializada, desconfie da qualidade."},
    {"pergunta": "Truck precisa ser do mesmo tamanho do shape?",
     "resposta": "Sim: a largura do truck deve acompanhar a do shape para a roda ficar alinhada com a borda. Shape 8.0\" pede truck 139mm (5.25\"); 8.25\" pede 144–149mm; 8.5\" pede 149–159mm. Truck muito estreito deixa o skate instável; muito largo, pesado de girar."},
    {"pergunta": "Qual roda escolher para andar na rua?",
     "resposta": "Street em pista/liso: 52–54mm, dureza 99A–101A. Rua esburacada e deslocamento: 56mm ou mais, dureza 78A–90A (macia, absorve o asfalto). Bowl/park: 54–58mm, 97A–99A. Roda maior anda mais rápido; menor facilita pop e giro."},
]


def gerar_guia():
    mig, mig_s = migalhas([("Início", "/"), ("Guia", "/#guia"), ("Como montar seu skate", None)])
    titulo = "Como montar seu skate — guia completo de peças e tamanhos | Portal New Skateboards"
    desc = ("Guia completo para montar seu skate: tamanho de shape por idade e pé, truck, "
            "rodas, rolamentos, lixa, preços em reais e erros de iniciante para comprar "
            "certo na primeira vez.")
    schema = {"@context": "https://schema.org", "@graph": [mig_s,
              {"@type": "Article", "headline": "Como montar seu skate: guia completo",
               "inLanguage": "pt-BR", "author": {"@type": "Organization", "name": "New Skateboards"}},
              faq_schema(GUIA_FAQ)]}
    corpo = f"""{mig}
<section class="conteudo-hero"><h1>Como montar seu skate</h1>
<p>Shape, truck, roda, rolamento e lixa explicados do jeito que a cena fala — pra você comprar certo na primeira vez e não jogar dinheiro fora.</p></section>
<article class="conteudo-texto">
<h2>1 · Shape — a alma do skate</h2>
<p>É a tábua onde você pisa, e o tamanho certo muda tudo. Shape menor gira mais fácil nas manobras técnicas; maior dá estabilidade pra corrimão, gap e bowl. Maple canadense é o mais resistente e com melhor pop; marfim nacional é o custo-benefício de quem está começando.</p>
<div class="tabela-wrap"><table class="podio"><thead><tr><th>Largura</th><th>Para quem</th><th>Estilo</th></tr></thead><tbody>
<tr><td><strong>7.5" – 7.75"</strong></td><td>Crianças e iniciantes de pé pequeno</td><td>Aprendizado e manobras técnicas</td></tr>
<tr><td><strong>8.0"</strong></td><td>O tamanho mais popular do street</td><td>Street técnico, flip tricks</td></tr>
<tr><td><strong>8.25"</strong></td><td>Equilíbrio entre giro e estabilidade</td><td>Street completo, corrimão e gap</td></tr>
<tr><td><strong>8.5"</strong></td><td>Skatistas maiores ou de park/bowl</td><td>Bowl, transição e velocidade</td></tr>
<tr><td><strong>8.75"+</strong></td><td>Old school e pool riders</td><td>Pool, bowl grande e cruiser</td></tr>
</tbody></table></div>
<p><strong>Por idade, em geral:</strong> até 8 anos, 7.25"–7.5"; 9 a 12 anos, 7.5"–7.75"; 13+ e adulto, 8.0" pra cima conforme o pé. É referência, não lei: se a criança já tem pé grande, sobe um tamanho.</p>
<h2>2 · Truck — o eixo que vira</h2>
<p>O truck precisa ter a mesma largura do shape: shape 8.0" pede truck 139mm (5.25"); 8.25" pede 144–149mm; 8.5" pede 149–159mm. Truck <em>low</em> deixa o skate mais perto do chão e o pop mais rápido; <em>high</em> dá espaço pra roda maior sem travar (wheel bite). Não economize aqui: truck bom dura anos e atravessa vários shapes.</p>
<h2>3 · Rodas — tamanho e dureza</h2>
<p>Street: 52–54mm e dureza 99A–101A (dura, desliza no slide). Bowl e park: 54–58mm, 97A–99A. Rolê na rua esburacada e cruiser: 56mm ou mais e dureza 78A–90A (macia, absorve o asfalto). Roda maior anda mais rápido e passa por cima de pedra; menor acelera o pop e o giro.</p>
<h2>4 · Rolamentos — o que faz andar</h2>
<p>São 8 rolamentos (2 por roda). ABEC 5 já resolve pra começar; ABEC 7 e 9 giram mais livres. Mais importante que o número: rolamento limpo e com espaçador dura o dobro. Se o skate não anda, quase nunca é a roda — é rolamento sujo ou truck apertado demais.</p>
<h2>5 · Lixa, parafusos e montagem</h2>
<p>Lixa emborrachada dá mais grip pra manobra; a comum é mais barata e dura bem. Parafuso de base: 7/8" pra montar sem pad, 1" se usar pad elevador. Aperte a porca da roda até girar livre sem folga lateral, e o kingpin no seu gosto: truck solto vira fácil, apertado dá estabilidade em velocidade.</p>
<h2>Completo ou peça por peça?</h2>
<p>Começando do zero e com orçamento apertado: skate completo de loja especializada já vem equilibrado e sai mais barato. Já sabe seu tamanho e estilo: montar peça por peça entrega um skate muito superior pelo mesmo dinheiro. Fuja de skate de supermercado e loja de brinquedo — shape sem pop e roda de plástico ensinam o corpo errado e desanimam qualquer iniciante.</p>
<h2>Quanto custa (faixas realistas)</h2>
<div class="tabela-wrap"><table class="podio"><thead><tr><th>Setup</th><th>Faixa em R$</th><th>Pra quem</th></tr></thead><tbody>
<tr><td>Completo de entrada (loja especializada)</td><td><strong>R$ 350–600</strong></td><td>Primeiro skate, criança e iniciante</td></tr>
<tr><td>Montagem intermediária peça por peça</td><td><strong>R$ 700–1.100</strong></td><td>Quem já anda e quer evoluir</td></tr>
<tr><td>Setup avançado (truck/rolamento premium)</td><td><strong>R$ 1.200+</strong></td><td>Skatista experiente, competição</td></tr>
</tbody></table></div>
<p>Preço varia por loja, época e câmbio — use como referência pra não cair em cilada, e confira nas <a href="/#lojas">lojas do guia do Portal</a>.</p>
<h2>Erros de iniciante comprando skate</h2>
<ul>
<li>Comprar skate de supermercado/brinquedo porque é barato — e desistir achando que o problema é você.</li>
<li>Shape grande demais pra criança “pra durar” — ela não alcança a borda e não aprende.</li>
<li>Economizar no truck e gastar tudo no shape — truck ruim estraga qualquer setup.</li>
<li>Roda dura de street pra andar em asfalto ruim — vibra, trava em pedra e derruba.</li>
<li>Não conferir a largura do truck com a do shape.</li>
</ul>
<h2>Checklist antes de fechar a compra</h2>
<ul>
<li>Shape na largura certa pro pé/idade e estilo (street, park ou cruiser).</li>
<li>Truck da mesma largura do shape.</li>
<li>Rodas no tamanho/dureza do piso onde você vai andar.</li>
<li>Rolamentos ABEC 5+ com espaçadores.</li>
<li>Lixa aplicada sem bolha, parafusos na medida, porcas firmes sem travar a roda.</li>
<li>Capacete se for pra transição/bowl — e joelheira/cotoveleira pra quem está começando.</li>
</ul>
{faq_html(GUIA_FAQ)}
<p>Quer aprender com quem sabe? Acha um <a href="/professores/">professor ou escolinha de skate</a> na sua cidade — aula encurta o caminho e evita a queda boba que desanima.</p>
<p>Montou? Escolhe uma <a href="/pistas/">pista perto de você</a>, aprende o <a href="/manobras/ollie/">ollie</a> e <a href="/#envie">manda sua manobra pra New</a>. Tem loja? <a href="/#anuncie">Anuncia grátis no Portal</a>.</p>
</article>"""
    gravar("/guia-montar-skate/",
           cabecalho(titulo, desc, BASE + "/guia-montar-skate/", schema, "guia-montar") + corpo + rodape())


# ---------------------------------------------------------------- resultados
def data_br(iso):
    try:
        a, m, d = iso[:10].split("-")
        return f"{d}/{m}/{a}"
    except Exception:
        return iso or ""


def gerar_resultados(resultados):
    mig, mig_s = migalhas([("Início", "/"), ("Resultados", None)])
    cards = ""
    for r in resultados:
        campeao = r["podio"][0]["nome"] if r.get("podio") else ""
        cards += f"""<article class="card"><div class="card-corpo">
<span class="badge">{esc(r.get('categoria',''))}</span>
<h3><a href="/resultados/{esc(r['slug'])}/">{esc(r['campeonato'])}</a></h3>
<p class="cidade">📍 {esc(r.get('cidade',''))}{(' · ' + esc(r['pais'])) if r.get('pais') else ''} · {esc(data_br(r.get('data','')))}</p>
<p class="resumo">{esc(r.get('resumo',''))}</p>
{f'<p class="resumo">🏆 Campeão(ã): <strong>{esc(campeao)}</strong></p>' if campeao else ''}
<p class="btn-centro"><a class="btn" href="/resultados/{esc(r['slug'])}/">Ver pódio completo ›</a></p>
</div></article>"""
    titulo = "Resultados de campeonatos de skate — pódios oficiais | Portal New Skateboards"
    desc = ("Pódios e resultados confirmados de campeonatos de skate: SLS, STU, Mundial, "
            "Tampa Pro e mais, sempre com fonte oficial.")
    schema = {"@context": "https://schema.org", "@graph": [mig_s,
              {"@type": "ItemList", "name": "Resultados de campeonatos de skate",
               "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                    "name": r["campeonato"],
                                    "url": f"{BASE}/resultados/{r['slug']}/"}
                                   for i, r in enumerate(resultados)]}]}
    corpo = f"""{mig}
<section class="conteudo-hero"><h1>Resultados de campeonatos</h1>
<p>Pódio só entra aqui confirmado em fonte oficial — nada de resultado de ouvido. Calendário e transmissão ao vivo ficam na seção de <a href="/#eventos" style="color:var(--yellow)">eventos</a>.</p></section>
<div class="grade grade-3">{cards}</div>"""
    gravar("/resultados/", cabecalho(titulo, desc, BASE + "/resultados/", schema, "resultados") + corpo + rodape())

    for r in resultados:
        mig, mig_s = migalhas([("Início", "/"), ("Resultados", "/resultados/"), (r["campeonato"], None)])
        linhas = ""
        for p in r.get("podio", []):
            medalha = {1: "🥇", 2: "🥈", 3: "🥉"}.get(p.get("posicao"), "")
            linhas += (f'<tr><td class="pos">{medalha} {esc(p.get("posicao",""))}º</td>'
                       f'<td><strong>{esc(p["nome"])}</strong></td>'
                       f'<td>{esc(p.get("pais",""))}</td>'
                       f'<td>{esc(p["nota"]) if p.get("nota") is not None else "—"}</td></tr>')
        titulo = f"{r['campeonato']} ({r.get('categoria','')}) — resultado e pódio | Portal New Skateboards"
        desc = (r.get("resumo", "") + f" Pódio completo de {r['campeonato']} "
                f"({r.get('categoria','')}), com fonte oficial.")[:300]
        schema = {"@context": "https://schema.org", "@graph": [mig_s,
                  {"@type": "SportsEvent", "name": r["campeonato"],
                   "startDate": r.get("data"), "sport": "Skateboarding",
                   "location": {"@type": "Place", "name": r.get("cidade", ""),
                                "address": {"@type": "PostalAddress",
                                            "addressLocality": r.get("cidade", ""),
                                            "addressCountry": r.get("pais", "")}}}]}
        corpo = f"""{mig}
<section class="conteudo-hero"><h1>{esc(r['campeonato'])}</h1>
<p>{esc(r.get('categoria',''))} · {esc(r.get('cidade',''))}{(' · ' + esc(r['pais'])) if r.get('pais') else ''} · {esc(data_br(r.get('data','')))}</p></section>
<article class="conteudo-texto">
<p>{esc(r.get('resumo',''))}</p>
<h2>Pódio</h2>
<div class="tabela-wrap"><table class="podio"><thead><tr><th>Posição</th><th>Skatista</th><th>País</th><th>Nota</th></tr></thead>
<tbody>{linhas}</tbody></table></div>
<p class="credito">Fonte: <a href="{esc(r.get('fonteUrl',''))}" target="_blank" rel="noopener">{esc(r.get('fonteNome','fonte oficial'))}</a></p>
<p>Quer ver o próximo campeonato ao vivo? Confere o <a href="/#eventos">calendário de eventos</a> — quando tem transmissão oficial, ela roda aqui no Portal.</p>
</article>"""
        gravar(f"/resultados/{r['slug']}/",
               cabecalho(titulo, desc, f"{BASE}/resultados/{r['slug']}/", schema, "resultados") + corpo + rodape())


# ---------------------------------------------------------------- professores
def gerar_professores(professores):
    mig, mig_s = migalhas([("Início", "/"), ("Professores e escolinhas", None)])
    if professores:
        from collections import defaultdict
        por_uf = defaultdict(list)
        for p in professores:
            por_uf[p.get("uf") or "BR"].append(p)
        cards = ""
        for uf in sorted(por_uf):
            lista = por_uf[uf]
            cards += f'<h2 class="titulo-secao">Professores e escolinhas — {esc(uf)} ({len(lista)})</h2><div class="grade grade-3">'
            for p in lista:
                contato = ""
                if p.get("contato"):
                    contato = f'<p class="btn-centro"><a class="btn" href="{esc(p["contato"])}" target="_blank" rel="noopener">Falar com o professor ›</a></p>'
                fonte = ""
                if p.get("sourceUrl"):
                    fonte = f'<p class="resumo"><a href="{esc(p["sourceUrl"])}" target="_blank" rel="noopener">Fonte da ficha</a></p>'
                cards += f"""<article class="card"><div class="card-corpo">
<span class="badge">Professor de skate</span>
<h3>{esc(p['nome'])}</h3>
<p class="cidade">📍 {esc(p.get('cidade',''))}{(' · ' + esc(p['uf'])) if p.get('uf') else ''}{(' — ' + esc(p['bairro'])) if p.get('bairro') else ''}</p>
{f'<p class="resumo">{esc(p["descricao"])}</p>' if p.get('descricao') else ''}
{f'<p class="resumo">Idades e níveis: {esc(p["idades"])}</p>' if p.get('idades') else ''}
{contato}{fonte}</div></article>"""
            cards += "</div>"
    else:
        cards = """<div class="caixa-alerta"><strong>A seção acabou de abrir.</strong>
Ainda não há professor cadastrado — e a gente não inventa cadastro. Se você dá aula de skate
ou tem escolinha, cadastra grátis e seja o primeiro da sua cidade aqui.</div>"""
    titulo = "Professores e escolinhas de skate no Brasil | Portal New Skateboards"
    desc = (f"{len(professores)} professores, escolas e projetos de skate catalogados no Brasil: "
            "aulas para crianças e adultos, cidade por cidade, com contato público de cada um.")
    schema = {"@context": "https://schema.org", "@graph": [mig_s,
              {"@type": "ItemList", "name": "Professores e escolinhas de skate",
               "numberOfItems": len(professores),
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["nome"]}
                                   for i, p in enumerate(professores)]}]}
    corpo = f"""{mig}
<section class="conteudo-hero"><h1>Professores e escolinhas de skate</h1>
<p>{len(professores)} professores, escolas e projetos catalogados — só cadastro real, com fonte pública na ficha. Aprender com quem sabe encurta o caminho e evita a queda boba que desanima. Confirma horários e vagas no contato de cada um.</p></section>
{cards}
<article class="conteudo-texto">
<h2>Você dá aula de skate?</h2>
<p>Cadastra grátis pelo <a href="/#anuncie">Anuncie no Portal</a> escolhendo o tipo <strong>professor / escolinha</strong>: nome, cidade e bairro, idades que atende, níveis (iniciante, intermediário, avançado) e contato. A gente revisa e publica aqui e no guia — o aluno da sua cidade te encontra pelo Portal e pelo Google.</p>
<h2>Quer aprender sozinho primeiro?</h2>
<p>Começa pelos <a href="/manobras/">tutoriais de manobras</a> na ordem certa, monta o skate certo no <a href="/guia-montar-skate/">guia de montagem</a> e acha uma <a href="/pistas/">pista perto de você</a> pra treinar.</p>
</article>"""
    gravar("/professores/", cabecalho(titulo, desc, BASE + "/professores/", schema, "professores") + corpo + rodape())

def main():
    manobras = json.loads((RAIZ / "data/manobras.json").read_text(encoding="utf-8"))
    if isinstance(manobras, dict):
        manobras = manobras.get("manobras", [])
    resultados = json.loads((RAIZ / "data/resultados.json").read_text(encoding="utf-8"))
    if isinstance(resultados, dict):
        resultados = resultados.get("resultados", [])
    professores = json.loads((RAIZ / "data/professores.json").read_text(encoding="utf-8"))
    if isinstance(professores, dict):
        professores = professores.get("professores", [])
    for pasta in ("manobras", "resultados", "guia-montar-skate", "professores"):
        alvo = RAIZ / pasta
        if alvo.exists():
            shutil.rmtree(alvo)
    gerar_manobras(manobras)
    gerar_guia()
    gerar_resultados(resultados)
    gerar_professores(professores)
    print(f"Conteúdo gerado: {len(manobras)} manobras (+índice), guia-montar-skate, "
          f"{len(resultados)} resultados (+índice), professores ({len(professores)} cadastrados)")


if __name__ == "__main__":
    main()
