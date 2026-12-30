#!/usr/bin/env python3
"""Gera páginas estáticas SEO por evento a partir de data/eventos.json.

Uso: python3 scripts/gerar-paginas-eventos.py
Saída (idempotente — a pasta eventos/ é regenerada por completo):
  eventos/index.html
  eventos/<slug>/index.html
Transmissão ao vivo: só embed oficial (YouTube/Twitch) do canal organizador,
quando live.status='ao-vivo' ou dentro da janela programada com embedId.
Sem live oficial anunciada, a página diz isso plainmente — sem player vazio.
Só usa dados existentes; campo ausente é omitido, nunca inventado.
Depois de rodar: python3 scripts/gerar-sitemap.py
"""
import html
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = "https://portalnewskate.com.br"
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]
CAT_TEXTO = {
    "Street": "O street é a modalidade dos obstáculos de rua — bordas, corrimões, escadas e gaps — e a mais popular do skate brasileiro.",
    "Park": "O park é a modalidade de transição em circuito, com bowls e paredes curvas ligadas em linhas de velocidade e aéreo.",
    "Vert": "O vert é a rampa alta com parede vertical, território de aéreo e manobra de borda em altura.",
    "Festival": "Festival de skate é o formato encontro: sessão, best trick, música e cena reunida no pico, geralmente aberto a todos os níveis.",
    "Curso": "Curso de formação é onde a cena se profissionaliza: instrutores e árbitros federados sustentam escolinhas e campeonatos no Brasil inteiro.",
}


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def data_extenso(iso):
    if not iso:
        return "data a confirmar"
    a, m, d = map(int, iso.split("-"))
    return f"{d} de {MESES[m-1]} de {a}"


def periodo(e):
    if not e.get("start"):
        return "Data a confirmar pela organização"
    if not e.get("end") or e["end"] == e["start"]:
        return data_extenso(e["start"])
    return f"{data_extenso(e['start'])} a {data_extenso(e['end'])}"


def embed_url(live):
    if not live or not live.get("embedId"):
        return None
    eid = live["embedId"]
    if live.get("platform") == "youtube" and re.fullmatch(r"[\w-]{6,20}", eid):
        return f"https://www.youtube-nocookie.com/embed/{eid}?rel=0"
    if live.get("platform") == "twitch" and re.fullmatch(r"[\w-]{2,40}", eid):
        return ("https://player.twitch.tv/?channel=" + eid +
                "&parent=portalnewskate.com.br&parent=www.portalnewskate.com.br")
    return None


def ao_vivo(e, agora=None):
    live = e.get("live")
    if not live or not embed_url(live):
        return False
    if live.get("status") == "ao-vivo":
        return True
    if live.get("status") != "programada" or not live.get("startsAt"):
        return False
    agora = agora or datetime.now(timezone.utc)
    ini = datetime.fromisoformat(live["startsAt"])
    fim = datetime.fromisoformat(live["endsAt"]) if live.get("endsAt") else ini
    return ini <= agora <= fim


def nav(ativa="eventos"):
    abas = [("inicio", "Início"), ("pistas", "Mapa das pistas"), ("noticias", "Notícias"),
            ("eventos", "Próximos eventos"), ("manobras", "Manobras"), ("resultados", "Resultados"),
            ("lojas", "Lojas"), ("guia", "Guia"),
            ("videos", "Vídeos"), ("envie", "Envie sua manobra"),
            ("anuncie", "Anuncie no Portal"), ("sobre", "Sobre"), ("contato", "Contato")]
    externas = {"sobre": "/sobre/", "manobras": "/manobras/", "resultados": "/resultados/"}
    grupo = '<span class="nav-grupo"><button type="button" class="nav-grupo-btn{ativa}" aria-haspopup="true">Aprenda <span aria-hidden="true">▾</span></button><span class="nav-sub"><a href="/manobras/">Manobras</a><a href="/guia-montar-skate/">Como montar seu skate</a><a href="/professores/">Professores</a></span></span>'.replace("{ativa}", "")
    links = "".join(grupo if i == "manobras" else f'<a href="{externas[i]}">{n}</a>' if i in externas else
                    f'<a href="/#{i}"{" class=ativa" if i == ativa else ""}>{n}</a>' for i, n in abas)
    return f"""<header class="topo">
  <div class="topo-inner topo-inner-pagina">
    <a href="/" class="logo-wrap" aria-label="Portal New Skateboards — início">
      <span class="logo-brilho"><img src="/assets/logo-new.jpg" alt="New Skateboards" class="logo"></span>
      <span class="logo-sub">Portal do skate brasileiro</span>
    </a>
    <div class="topo-acoes-pagina"><div class="live-slot"><a class="live-topo estado-apagado" href="/#eventos" aria-label="Nenhuma transmissão ao vivo agora — ver calendário de eventos" title="Nenhuma transmissão ao vivo agora — ver calendário de eventos"><span class="live-ponto" aria-hidden="true"></span>AO VIVO</a></div><div class="idiomas-slot idiomas-pagina"></div></div>
  </div>
  <nav class="nav" aria-label="Seções do portal"><div class="nav-inner nav-pagina">{links}</div></nav>
</header>"""


def rodape():
    return """<footer class="rodape"><div class="container">
<p><strong>Portal New Skateboards</strong> — notícias, pistas, eventos e vídeos de skate todo dia.</p>
<p><a href="/#eventos">Calendário de eventos</a> · <a href="/pistas/">Mapa de pistas</a> ·
<a href="/#noticias">Notícias</a> · <a href="/#envie">Envie sua manobra</a> ·
<a href="/#anuncie">Anuncie no Portal</a> · <a href="/sobre/">Sobre</a> · <a href="/manobras/">Manobras</a> · <a href="/resultados/">Resultados</a> · <a href="/guia-montar-skate/">Como montar seu skate</a> · <a href="/professores/">Professores</a></p>
</div></footer>
<script src="/i18n.js?v=7"></script>
<script src="/live-topo.js?v=1"></script>"""


def pagina(titulo, descricao, url, schema, corpo):
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(descricao)}">
<meta name="robots" content="index,follow">
<meta name="theme-color" content="#0f1e3f">
<link rel="canonical" href="{esc(url)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Portal New Skateboards">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(descricao)}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:image" content="{BASE}/assets/logo-new.jpg">
<meta name="twitter:card" content="summary">
<link rel="icon" href="/assets/logo-new.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wght@0,400;0,600;0,700;0,800;0,900;1,700&amp;family=Archivo+Black&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="/styles.css?v=21">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body>
{nav()}
<main class="container pagina-pista">
{corpo}
</main>
{rodape()}
</body>
</html>
"""


def bloco_live(e):
    live = e.get("live")
    if not live:
        return ""
    if ao_vivo(e):
        return f"""<section class="faixa faixa-live" id="ao-vivo" aria-label="Transmissão ao vivo">
<div class="live-cab"><span class="badge-live">● AO VIVO AGORA</span>
<h2>{esc(e['title'])} — transmissão oficial</h2></div>
<div class="live-player"><iframe src="{esc(embed_url(live))}" title="Transmissão oficial — {esc(e['title'])}" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
<p class="live-credito">Transmissão oficial de <strong>{esc(live.get('channelName') or e['sourceName'])}</strong> — o player é do canal organizador.
{f'<a href="{esc(live["watchUrl"])}" target="_blank" rel="noopener">Assistir no canal oficial ›</a>' if live.get('watchUrl') else ''}</p>
</section>"""
    if live.get("status") == "programada":
        return f"""<section class="caixa-fonte">
<h2>📺 Onde assistir ao vivo</h2>
<p>{esc(live.get('note') or 'Transmissão oficial programada.')}</p>
<p>No dia do evento, o player oficial entra nesta página. Canal: <strong>{esc(live.get('channelName') or e['sourceName'])}</strong>.</p>
{f'<p><a class="btn" href="{esc(live["watchUrl"])}" target="_blank" rel="noopener">Página oficial da transmissão ›</a></p>' if live.get('watchUrl') else ''}
</section>"""
    if live.get("status") == "encerrada":
        return f"""<section class="caixa-fonte"><h2>Transmissão encerrada</h2>
<p>A live oficial deste evento já terminou.{f' <a href="{esc(live["watchUrl"])}" target="_blank" rel="noopener">Ver no canal oficial ›</a>' if live.get('watchUrl') else ''}</p></section>"""
    return f"""<section class="caixa-fonte">
<h2>📺 Transmissão ao vivo</h2>
<p>{esc(live.get('note') or 'Transmissão oficial ainda não anunciada pela organização.')}</p>
<p>A gente confere o canal oficial nos dias do evento: se sair live, o player oficial aparece aqui e na home do Portal.</p>
</section>"""


def main():
    eventos = json.loads((RAIZ / "data/eventos.json").read_text(encoding="utf-8"))
    pistas = json.loads((RAIZ / "data/pistas.json").read_text(encoding="utf-8"))
    por_cidade = {}
    for p in pistas:
        por_cidade.setdefault((p.get("city"), p.get("uf")), []).append(p)
    eventos.sort(key=lambda e: e.get("start") or "9999-12-31")
    saida = RAIZ / "eventos"
    if saida.exists():
        shutil.rmtree(saida)
    saida.mkdir()

    # índice
    itens = "".join(
        f'<div class="lista-item"><span class="evento-data">📅 {esc(periodo(e))}</span><div>'
        f'<strong><a href="/eventos/{esc(e["slug"])}/">{esc(e["title"])}</a></strong> '
        f'<span class="badge badge-evento">{esc(e["category"])}</span>'
        f'<div class="resumo">📍 {esc(e["place"])} · {esc(e["city"])}{" · " + esc(e["uf"]) if e.get("uf") else ""}</div>'
        f'{"<div class=resumo>📺 Transmissão oficial programada — player aqui no dia</div>" if (e.get("live") or {}).get("status") == "programada" else ""}'
        f'</div></div>' for e in eventos)
    titulo_idx = "Campeonatos e eventos de skate — calendário e onde assistir ao vivo | Portal New Skateboards"
    desc_idx = ("Calendário de campeonatos e eventos de skate com datas confirmadas pelas organizações: "
                + ", ".join(e["title"] for e in eventos[:4]) + " e mais. Transmissão ao vivo oficial aqui quando houver.")
    schema_idx = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Eventos de skate"}]},
        {"@type": "CollectionPage", "name": titulo_idx, "description": desc_idx,
         "url": BASE + "/eventos/", "inLanguage": "pt-BR"},
        {"@type": "ItemList", "numberOfItems": len(eventos), "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": e["title"],
             "url": f"{BASE}/eventos/{e['slug']}/"} for i, e in enumerate(eventos)]}]}
    corpo_idx = f"""<nav class="migalhas" aria-label="Você está aqui"><ol><li><a href="/">Início</a></li><li aria-current="page">Eventos de skate</li></ol></nav>
<div class="titulo-secao"><h1>Campeonatos e eventos de skate</h1><div class="regua"></div>
<p>Só entram datas confirmadas pelas organizações · calendário atualizado toda semana</p></div>
<p>Este é o calendário do Portal New Skateboards: campeonatos, festivais e cursos de skate no Brasil e os grandes eventos internacionais, sempre com a fonte oficial de cada data. Quando o organizador anuncia transmissão ao vivo, o player oficial entra na página do evento e na home do Portal no dia — sem restream, direto do canal de quem organiza.</p>
<div class="lista">{itens}</div>
<div class="caixa-fonte centro"><h3>Organiza um campeonato ou encontro?</h3><p>Divulga seu evento no Portal e lota a pista.</p><a class="btn" href="/#anuncie">Anunciar evento grátis</a></div>"""
    (saida / "index.html").write_text(
        pagina(titulo_idx, desc_idx, BASE + "/eventos/", schema_idx, corpo_idx), encoding="utf-8")

    for i, e in enumerate(eventos):
        live = e.get("live") or {}
        transmissivel = e["category"] != "Curso"
        if live.get("status") == "programada":
            titulo = f"{e['title']} ao vivo — onde assistir, data e local | Portal New Skateboards"
        elif transmissivel:
            titulo = f"{e['title']} — data, local e transmissão ao vivo | Portal New Skateboards"
        else:
            titulo = f"{e['title']} — data, local e inscrições | Portal New Skateboards"
        descricao = (f"{e['title']}: {periodo(e).lower()}, em {e['place']}, {e['city']}"
                     f"{'/' + e['uf'] if e.get('uf') and len(e['uf']) == 2 else ''}. {e['note']} "
                     + ("Transmissão oficial programada: o player entra aqui no dia do evento."
                        if live.get("status") == "programada"
                        else "Confira onde assistir e a fonte oficial." if transmissivel
                        else "Confira a fonte oficial para inscrições."))
        url = f"{BASE}/eventos/{e['slug']}/"
        schema_ev = {"@type": "SportsEvent", "name": e["title"], "description": e["note"],
                     "url": url, "inLanguage": "pt-BR",
                     "location": {"@type": "Place", "name": e["place"],
                                  "address": {"@type": "PostalAddress",
                                              "addressLocality": e["city"],
                                              **({"addressRegion": e["uf"]} if e.get("uf") else {})}},
                     "organizer": {"@type": "Organization", "name": e["sourceName"],
                                   "url": e["sourceUrl"]}}
        if e.get("start"):
            schema_ev["startDate"] = e["start"]
            schema_ev["endDate"] = e.get("end") or e["start"]
            schema_ev["eventStatus"] = "https://schema.org/EventScheduled"
        faq = [
            (f"Quando é o {e['title']}?",
             f"{periodo(e)}, em {e['place']}, {e['city']}{'/' + e['uf'] if e.get('uf') else ''}, segundo {e['sourceName']}."),
            (f"Onde assistir ao {e['title']} ao vivo?",
             live.get("note") if live else
             "É um curso presencial; confira inscrições e detalhes na fonte oficial."),
        ]
        schema = {"@context": "https://schema.org", "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Início", "item": BASE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Eventos de skate", "item": BASE + "/eventos/"},
                {"@type": "ListItem", "position": 3, "name": e["title"]}]},
            schema_ev,
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
        cidade_pistas = por_cidade.get((e["city"], e.get("uf")), [])
        bloco_pistas = ""
        if cidade_pistas:
            bloco_pistas = (f"<h2>Onde andar em {esc(e['city'])} no fim de semana do evento</h2>"
                            f"<p>O Portal cataloga {len(cidade_pistas)} pista(s) em {esc(e['city'])}: "
                            + ", ".join(esc(p["name"]) for p in cidade_pistas[:5])
                            + f'. <a href="/#pistas?q={esc(e["city"])}">Ver no mapa de pistas ›</a></p>')
        outros = [x for x in eventos if x is not e][:4]
        bloco_outros = ("<h2>Outros eventos no calendário</h2><div class=\"lista\">" + "".join(
            f'<div class="lista-item"><span class="evento-data">📅 {esc(periodo(x))}</span><div>'
            f'<strong><a href="/eventos/{esc(x["slug"])}/">{esc(x["title"])}</a></strong>'
            f'<div class="resumo">📍 {esc(x["city"])}{" · " + esc(x["uf"]) if x.get("uf") else ""}</div></div></div>'
            for x in outros) + "</div>")
        corpo = f"""<nav class="migalhas" aria-label="Você está aqui"><ol><li><a href="/">Início</a></li><li><a href="/eventos/">Eventos de skate</a></li><li aria-current="page">{esc(e['title'])}</li></ol></nav>
<div class="titulo-secao"><h1>{esc(e['title'])}</h1><div class="regua"></div>
<p>{esc(periodo(e))} · {esc(e['place'])} · {esc(e['city'])}{' · ' + esc(e['uf']) if e.get('uf') else ''}</p></div>
<p><span class="badge badge-evento">{esc(e['category'])}</span></p>
<p>{esc(e['note'])}</p>
<p>{esc(CAT_TEXTO.get(e['category'], ''))}</p>
{bloco_live(e)}
<h2>Ficha do evento</h2>
<div class="lista">
<div class="lista-item"><span class="evento-data">📅 Quando</span><div>{esc(periodo(e))}</div></div>
<div class="lista-item"><span class="evento-data">📍 Onde</span><div>{esc(e['place'])} · {esc(e['city'])}{' · ' + esc(e['uf']) if e.get('uf') else ''}</div></div>
<div class="lista-item"><span class="evento-data">🏷️ Categoria</span><div>{esc(e['category'])}</div></div>
<div class="lista-item"><span class="evento-data">🔗 Fonte oficial</span><div><a href="{esc(e['sourceUrl'])}" target="_blank" rel="noopener">{esc(e['sourceName'])}</a> — data e local confirmados pela organização; confira mudanças de última hora na fonte.</div></div>
</div>
{bloco_pistas}
{bloco_outros}
<div class="caixa-fonte centro"><h3>Vai andar no fim de semana?</h3><p>Acha a pista da sua cidade no mapa com 400 pistas catalogadas.</p><a class="btn" href="/pistas/">Mapa de pistas ›</a></div>"""
        destino = saida / e["slug"]
        destino.mkdir()
        (destino / "index.html").write_text(
            pagina(titulo, descricao, url, schema, corpo), encoding="utf-8")
    print(f"eventos/: índice + {len(eventos)} páginas geradas")


if __name__ == "__main__":
    main()
