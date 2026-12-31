#!/usr/bin/env python3
"""Recursos adaptados de portais concorrentes (varredura 31/12/2026, Marcos):
/atletas/ (+perfil), /rankings/, /carreira/, /historia-do-skate/,
/modalidades/, /glossario/, /escolas-de-skate/, /cupons/,
/organize-seu-evento/, /midia-kit/.
Ideias de recurso adaptadas com texto/dado próprio e fonte — nada copiado.
Depois rode gerar-sitemap.py."""
import html, json, re, shutil
from collections import defaultdict
from pathlib import Path
import importlib.util
_spec = importlib.util.spec_from_file_location(
    "conteudo", Path(__file__).resolve().parent / "gerar-paginas-conteudo.py")
_c = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_c)
cabecalho, rodape, migalhas, gravar = _c.cabecalho, _c.rodape, _c.migalhas, _c.gravar
faq_html, faq_schema, esc, BASE, RAIZ = _c.faq_html, _c.faq_schema, _c.esc, _c.BASE, _c.RAIZ

FORM = "https://formsubmit.co/2dcecad32812f257c5c5c2d5255005e1"

def pagina(rel, titulo, desc, ativa, mig_itens, corpo, schema_extra=None):
    mig, mig_s = migalhas(mig_itens)
    graph = [mig_s] + (schema_extra or [])
    schema = {"@context": "https://schema.org", "@graph": graph}
    gravar(rel, cabecalho(titulo, desc, BASE + rel, schema, ativa) + mig + corpo + rodape())

def hero(h1, p):
    return f'<section class="conteudo-hero"><h1>{esc(h1)}</h1><p>{p}</p></section>'

# ------------------------------------------------------------------ atletas
def gerar_atletas(atletas):
    mods = sorted({a["modalidade"] for a in atletas})
    botoes = "".join(f'<a class="btn btn-outline" href="#{re.sub(r"[^a-z]+","-",m.lower()).strip("-")}">{esc(m)}</a> ' for m in mods)
    secoes = ""
    for m in mods:
        lista = [a for a in atletas if a["modalidade"] == m]
        ancora = re.sub(r"[^a-z]+", "-", m.lower()).strip("-")
        secoes += f'<section id="{ancora}"><h2 class="titulo-secao">{esc(m)} ({len(lista)})</h2><div class="grade grade-3">'
        for a in lista:
            loc = f"{a['cidade']}/{a['uf']}" if a.get("cidade") else "Brasil"
            top = a["resultados"][0] if a.get("resultados") else None
            foto = (f'<a href="/atletas/{esc(a["slug"])}/"><img class="foto foto-atleta" src="{esc(a["foto"])}" '
                    f'alt="{esc(a["nome"])}" loading="lazy"></a>') if a.get("foto") else ""
            secoes += f"""<article class="card">{foto}<div class="card-corpo">
<span class="badge">{esc(a['modalidade'])}</span>
<h3><a href="/atletas/{esc(a['slug'])}/">{esc(a['nome'])}</a></h3>
<p class="cidade">📍 {esc(loc)}</p>
{f'<p class="resumo">🏆 {esc(top["evento"])}: <strong>{esc(top["colocacao"])}</strong></p>' if top else ''}
<p class="btn-centro"><a class="btn" href="/atletas/{esc(a['slug'])}/">Ver trajetória ›</a></p>
</div></article>"""
        secoes += "</div></section>"
    corpo = hero("Atletas brasileiros de skate",
        f"{len(atletas)} perfis permanentes de skatistas brasileiros — seleção, street, park, vert, paraskate e downhill — "
        "com resultados confirmados e fonte em cada ficha. Buscou o nome, achou a trajetória.") + \
        f"<p>{botoes}</p>{secoes}" + \
        """<article class="conteudo-texto"><h2>Como esta lista é feita</h2>
<p>Entram atletas com presença confirmada em seleção, circuito mundial ou resultado oficial relevante. Resultado só entra com fonte pública (CBSk, World Skate, SLS, STU, COB ou imprensa confiável) — nada de número de ouvido. Faltou alguém ou algum pódio? Manda pelo <a href="/#contato">contato</a> com a fonte que a gente confere e atualiza.</p>
<p>Veja também os <a href="/resultados/">resultados de campeonatos</a>, a <a href="/rankings/">central de rankings</a> e o <a href="/carreira/">caminho da carreira do atleta</a>.</p></article>"""
    pagina("/atletas/", "Atletas brasileiros de skate — perfis e trajetórias | Portal New Skateboards",
           f"Perfis de {len(atletas)} skatistas brasileiros: modalidade, cidade, principais resultados e fontes oficiais. Street, park, vert, paraskate e downhill.",
           "atletas", [("Início", "/"), ("Atletas", None)], corpo,
           [{"@type": "ItemList", "name": "Atletas brasileiros de skate", "numberOfItems": len(atletas),
             "itemListElement": [{"@type": "ListItem", "position": i+1, "name": a["nome"],
                                  "url": f"{BASE}/atletas/{a['slug']}/"} for i, a in enumerate(atletas)]}])
    for a in atletas:
        loc = f"{a['cidade']}/{a['uf']}" if a.get("cidade") else "Brasil"
        linhas = "".join(f'<tr><td>{esc(r.get("ano",""))}</td><td><strong>{esc(r["evento"])}</strong></td><td>{esc(r["colocacao"])}</td></tr>'
                         for r in a.get("resultados", []))
        fontes = [(a.get("fonteNome"), a.get("fonteUrl"))] + \
                 [(f.get("fonteNome"), f.get("fonteUrl")) for f in a.get("fontesAdicionais", [])]
        fontes_html = "".join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(n)}</a></li>'
                              for n, u in fontes if u)
        foto_fig = ""
        if a.get("foto"):
            cred = esc(a.get("fotoCredito", ""))
            fonte = a.get("fotoFonteUrl")
            cred_html = f'<a href="{esc(fonte)}" target="_blank" rel="noopener">{cred}</a>' if fonte else cred
            foto_fig = (f'<figure class="foto-pista"><img src="{esc(a["foto"])}" alt="{esc(a["nome"])}">'
                        f'<figcaption><span class="credito">Foto: {cred_html}</span></figcaption></figure>')
        corpo = hero(a["nome"], f"{esc(a['modalidade'])} · {esc(loc)} — trajetória e principais resultados confirmados.") + foto_fig + f"""
<article class="conteudo-texto">
<h2>Principais resultados</h2>
<div class="tabela-wrap"><table class="podio"><thead><tr><th>Ano</th><th>Evento</th><th>Colocação</th></tr></thead>
<tbody>{linhas or '<tr><td colspan="3">Resultados em apuração com fonte oficial.</td></tr>'}</tbody></table></div>
<h2>Fontes</h2><ul>{fontes_html}</ul>
<p>Quer seguir a temporada? Confere o <a href="/#eventos">calendário de eventos</a>, os <a href="/resultados/">resultados recentes</a> e a <a href="/rankings/">central de rankings</a>. E pra treinar como eles: <a href="/manobras/">tutoriais de manobras</a> e <a href="/pistas/">pistas perto de você</a>.</p>
</article>"""
        pagina(f"/atletas/{a['slug']}/",
               f"{a['nome']} — skatista brasileiro de {a['modalidade'].lower()} | Portal New Skateboards",
               f"Trajetória de {a['nome']} ({a['modalidade']}, {loc}): principais resultados confirmados com fonte oficial.",
               "atletas", [("Início", "/"), ("Atletas", "/atletas/"), (a["nome"], None)], corpo,
               [{"@type": "Person", "name": a["nome"], "nationality": "BR",
                 **({"image": BASE + a["foto"]} if a.get("foto") else {}),
                 "homeLocation": {"@type": "Place", "name": loc}}])

# ------------------------------------------------------------------ rankings
def gerar_rankings():
    faq = [
        {"pergunta": "Qual ranking vale para as Olimpíadas de Los Angeles 2028?",
         "resposta": "O World Skateboarding Ranking (WSR), da World Skate, nas disciplinas Street e Park. A classificação para LA28 acontece em duas fases entre junho de 2026 e junho de 2028, só em eventos sancionados pela World Skate."},
        {"pergunta": "Ranking da SLS é o mesmo que ranking mundial?",
         "resposta": "Não. A SLS é um circuito privado de Street: os pontos da temporada definem quem entra no Super Crown, a final da liga. Não é ranking federativo nem classificatório olímpico."},
        {"pergunta": "Onde consulto o ranking brasileiro oficial?",
         "resposta": "A CBSk/Skate Brasil administra os rankings nacionais. Como a tabela muda por temporada e circuito homologado, consulte sempre o site oficial da CBSk e o regulamento vigente antes de se inscrever."},
    ]
    corpo = hero("Central de rankings do skate",
        "Ranking brasileiro, mundial, SLS e STU explicados sem grego: o que cada um vale, "
        "onde consultar o oficial e como funciona a corrida para Los Angeles 2028.") + f"""
<article class="conteudo-texto">
<h2>Ranking Mundial — World Skateboarding Ranking (WSR)</h2>
<p>É o ranking oficial das disciplinas olímpicas <strong>Street</strong> e <strong>Park</strong>, mantido pela World Skate, com listas separadas por disciplina e gênero. Pontua em eventos sancionados, numa janela móvel de 18 meses contando os 4 melhores resultados no Street e os 3 melhores no Park. É ele que define a classificação olímpica.</p>
<p><a class="btn" href="https://www.worldskate.org/olympic-qualifying-system/road-to-la28.html" target="_blank" rel="noopener">Consultar na World Skate ›</a></p>
<h2>Road to LA28 — a corrida olímpica</h2>
<p>Los Angeles 2028 terá 22 skatistas por prova (Street e Park, masculino e feminino), máximo de 3 por país em cada prova. A classificação vai de junho de 2026 a junho de 2028 em duas fases: primeiro o World Skateboarding Tour, depois uma série final só com os 44 melhores de cada disciplina e gênero. Cada etapa que pontua muda a foto — acompanhe pelo <a href="/#eventos">calendário de eventos</a> e pelos <a href="/resultados/">resultados</a> aqui do Portal.</p>
<h2>Ranking Brasileiro — CBSk/Skate Brasil</h2>
<p>A CBSk administra os rankings nacionais e emite declarações para competidores ranqueados em todas as modalidades e categorias. O ranking profissional de Street/Park é definido em circuitos homologados a cada temporada. Antes de se inscrever, confira a tabela e o regulamento vigentes no site oficial.</p>
<p><a class="btn" href="https://cbsk.com.br/" target="_blank" rel="noopener">Consultar na CBSk ›</a></p>
<h2>SLS — pontos da temporada</h2>
<p>A Street League é circuito privado só de Street. Os pontos da temporada (vias Arena e Takeover) definem os classificados para o Super Crown. Vale prestígio e premiação, não vaga olímpica.</p>
<p><a class="btn" href="https://www.streetleague.com/seasonresults" target="_blank" rel="noopener">Standings oficiais da SLS ›</a></p>
<h2>STU — circuito brasileiro</h2>
<p>O STU National soma pontos por etapa e define o campeão da temporada no circuito, com etapas homologadas pela CBSk. Ranking do STU, ranking brasileiro CBSk e ranking mundial são classificações diferentes — confira no regulamento da temporada o que cada etapa vale.</p>
<p><a class="btn" href="https://www.skatetotalurbe.com.br/" target="_blank" rel="noopener">Site oficial do STU ›</a></p>
{faq_html(faq)}
<p>Quer entrar nessa corrida? Começa pelo <a href="/carreira/">guia de carreira do atleta</a>: categoria por idade, filiação, Bolsa Atleta e declarações.</p>
</article>"""
    pagina("/rankings/", "Rankings de skate — brasileiro, mundial, SLS, STU e LA28 | Portal New Skateboards",
           "Central de rankings do skate: World Skateboarding Ranking, ranking brasileiro CBSk, pontos SLS e STU e o caminho para Los Angeles 2028, com links oficiais.",
           "rankings", [("Início", "/"), ("Rankings", None)], corpo, [faq_schema(faq)])

# ------------------------------------------------------------------ carreira
def gerar_carreira():
    faq = [
        {"pergunta": "Em que categoria eu entro pelo ano de nascimento?",
         "resposta": "A CBSk usa a idade que você completa até 31 de dezembro da temporada. Até 8 anos: Infantil (festiva). Até 12: Mirim. Até 16: Iniciante. Depois: Amador, sem faixa etária, até ser reconhecido profissional. Use a calculadora desta página e confirme no regulamento do campeonato."},
        {"pergunta": "Como me filio para competir oficialmente?",
         "resposta": "O caminho é pela federação estadual de skate do seu estado (a CBSk não filia associação diretamente). Procure a federação, confirme documentos e taxa com ela e guarde os comprovantes — filiação é exigida, por exemplo, no Bolsa Atleta."},
        {"pergunta": "Bolsa Atleta garante o benefício se eu cumprir os requisitos?",
         "resposta": "Não garante: é seleção anual por edital, depende de orçamento e classificação. O caminho prático é resultado oficial no ano anterior, vínculo com clube, filiação à federação e à CBSk e a declaração da confederação."},
    ]
    corpo = hero("Carreira do atleta de skate",
        "Categoria por idade, filiação, Bolsa Atleta e declarações: o caminho oficial explicado "
        "em português claro, com link para a fonte de cada passo.") + f"""
<article class="conteudo-texto">
<h2>Em que categoria eu entro?</h2>
<p>Regra da CBSk: vale a idade que você <strong>completa até 31 de dezembro</strong> da temporada — não a idade no dia do campeonato. A escada jovem atual é Infantil (até 8, festiva) → Mirim (até 12) → Iniciante (até 16) → Amador (sem idade). Não existe mais Juvenil na nomenclatura atual; regulamento antigo com esse nome está defasado.</p>
<div class="caixa-alerta">
<label for="ano-nasc"><strong>Seu ano de nascimento:</strong></label>
<input id="ano-nasc" type="number" min="1950" max="2026" placeholder="Ex.: 2012" style="padding:.6rem 1rem;border-radius:999px;border:3px solid var(--yellow);font:inherit;font-weight:700;margin:0 .5rem">
<button class="btn" type="button" id="calc-cat">Descobrir minha categoria</button>
<p id="cat-resultado" aria-live="polite" style="font-weight:800;margin-top:.8rem"></p>
</div>
<script>
document.getElementById('calc-cat').addEventListener('click',function(){{
var ano=parseInt(document.getElementById('ano-nasc').value,10);var el=document.getElementById('cat-resultado');
if(!ano||ano<1950||ano>2026){{el.textContent='Digita um ano válido, ex.: 2012.';return;}}
var idade=2026-ano;var cat;
if(idade<=8)cat='Infantil (festiva — só medalha)';
else if(idade<=12)cat='Mirim';
else if(idade<=16)cat='Iniciante';
else cat='Amador (ou Profissional, se reconhecido pela CBSk; old school a partir dos 30/35 conforme o gênero)';
el.textContent='Em 2026 você completa '+idade+' anos → categoria: '+cat+'. Confirma no regulamento do campeonato, porque nem todo evento oferece todas as categorias.';
}});
</script>
<div class="tabela-wrap"><table class="podio"><thead><tr><th>Categoria</th><th>Idade até 31/12 da temporada</th></tr></thead><tbody>
<tr><td>Infantil (festiva)</td><td>até 8 anos</td></tr>
<tr><td>Mirim</td><td>até 12 anos</td></tr>
<tr><td>Iniciante</td><td>até 16 anos</td></tr>
<tr><td>Amador</td><td>sem faixa etária</td></tr>
<tr><td>Master</td><td>feminino 30+ · masculino 35+</td></tr>
<tr><td>Grand Master / Legend / Grand Legend / Vintage</td><td>40+ / 45+ / 50+ / 55+</td></tr>
<tr><td>Open · Paraskatista · Profissional</td><td>sem faixa etária (regras próprias)</td></tr>
</tbody></table></div>
<p class="credito">Fonte: <a href="https://cbsk.com.br/pagina/categorias" target="_blank" rel="noopener">CBSk — Nomenclatura das categorias</a> (temporada 2026; confirme a vigente).</p>
<h2>Filiação: o caminho oficial</h2>
<p>A CBSk não filia associação diretamente: o vínculo é pela <strong>federação estadual</strong> do seu estado. É a filiação que abre porta para campeonato homologado, ranking e Bolsa Atleta. Documentos e taxa quem confirma é a sua federação — desconfie de quem promete carteirinha por fora do caminho oficial.</p>
<h2>Bolsa Atleta</h2>
<p>Programa federal com seleção anual por edital e inscrição online no gov.br. Na prática, o skatista precisa de: resultado oficial no ano anterior, vínculo com clube, filiação à federação estadual e à CBSk e a declaração da confederação. Valores mensais por categoria vão de R$ 410 (base/estudantil) a até R$ 16.629 (pódio), conforme o decreto vigente. Cumprir os requisitos não garante a bolsa — depende de orçamento e classificação no edital.</p>
<p><a class="btn" href="https://www.gov.br/esporte/pt-br/acoes-e-programas/programa-bolsa-atleta/categoria-bolsa-atleta" target="_blank" rel="noopener">Bolsa Atleta no gov.br ›</a></p>
<h2>Declarações e certificados CBSk</h2>
<p>Competidor do Ranking Brasileiro e entidade filiada podem pedir declaração à CBSk (para Bolsa Atleta, abono de falta, apresentação a órgão público) pelo e-mail da secretaria, com nome completo, documento, condição de confederado e endereço. Taxa informada pela CBSk: R$ 40 por e-mail e R$ 60 pelos Correios — confirme o valor vigente antes de pagar qualquer coisa.</p>
{faq_html(faq)}
<p>Próximos passos: veja a <a href="/rankings/">central de rankings</a>, o <a href="/#eventos">calendário de campeonatos</a> e os <a href="/atletas/">atletas que já trilharam esse caminho</a>. Começando agora? <a href="/professores/">Acha um professor</a> e <a href="/pistas/">uma pista</a> pra treinar.</p>
</article>"""
    pagina("/carreira/", "Carreira do atleta de skate — categoria, filiação e Bolsa Atleta | Portal New Skateboards",
           "Guia da carreira no skate: calculadora de categoria por idade (CBSk), filiação pela federação estadual, Bolsa Atleta e declarações, com fontes oficiais.",
           "carreira", [("Início", "/"), ("Carreira do atleta", None)], corpo, [faq_schema(faq)])

# ------------------------------------------------------------------ história/modalidades/glossário
def gerar_historia():
    corpo = hero("História do skate",
        "Da Califórnia dos anos 50 às Olimpíadas: a linha do tempo do skate no mundo e no Brasil, "
        "pra entender de onde veio cada manobra que você treina hoje.") + """
<article class="conteudo-texto">
<h2>Anos 1950–60 · Nasce o skate</h2>
<p>Surfistas da Califórnia queriam “surfar o asfalto” quando o mar estava flat: prenderam rodinhas de patins em tábuas de madeira e nasceram os primeiros skates. Nos anos 60 vieram as primeiras marcas, campeonatos e a primeira febre — seguida da primeira queda de popularidade.</p>
<h2>Anos 1970 · Piscina vazia e revolução</h2>
<p>Na seca da Califórnia, a molecada dos Z-Boys entrou nas piscinas vazias das casas e inventou o skate vertical: carving na parede, depois os primeiros aéreos. A roda de uretano mudou tudo — grip e velocidade que a roda de barro não tinha. É dessa época a alma do bowl e do vert que você vê hoje nos <a href="/manobras/">tutoriais de transição</a>.</p>
<h2>Anos 1980 · Vert, freestyle e o ollie</h2>
<p>Alan Gelfand inventou o ollie no fim dos anos 70 e Rodney Mullen levou a técnica ao flatground nos 80: kickflip, heelflip e a base de quase toda manobra moderna nasceram ali. O vert encheu ginásio, o freestyle virou arte de equilíbrio — e o skate brasileiro começou a se organizar em campeonatos e revistas próprias.</p>
<h2>Anos 1990 · Street domina o mundo</h2>
<p>A rua virou a pista: escada, corrimão, gap e borda de calçada. O skate ficou técnico, rápido e filmado — videoparte virou o currículo do skatista. No Brasil, a cena cresceu nas capitais e no interior, com marcas, lojas e pistas públicas se espalhando pelo país.</p>
<h2>Anos 2000–2010 · Mega ramp, X Games e profissionalização</h2>
<p>Bob Burnquist colocou o Brasil no topo do vert mundial, o X Games levou o skate pra TV do planeta e circuitos como a SLS transformaram Street em liga profissional com ranking e premiação grande. No Brasil, o STU e os circuitos homologados profissionalizaram o calendário nacional.</p>
<h2>2020–hoje · Skate olímpico e Brasil no pódio</h2>
<p>O skate estreou nas Olimpíadas em Tóquio 2020 e o Brasil já saiu com medalha: Rayssa Leal e Pedro Barros subiram ao pódio logo na estreia. Paris 2024 confirmou a força brasileira, e a corrida agora é para Los Angeles 2028 — acompanhe na <a href="/rankings/">central de rankings</a> e nos perfis dos <a href="/atletas/">atletas brasileiros</a>.</p>
<h2>E o skate brasileiro hoje?</h2>
<p>São milhares de pistas públicas, lojas em centenas de cidades, professores e projetos sociais em todo o país — muito disso catalogado aqui no Portal: <a href="/pistas/">1.766 pistas</a>, <a href="/professores/">professores e escolinhas</a> e <a href="/#lojas">lojas</a>. A história continua sendo escrita todo dia, inclusive por quem manda a manobra pelo <a href="/#envie">Envie sua manobra</a>.</p>
</article>"""
    pagina("/historia-do-skate/", "História do skate — do surf de asfalto às Olimpíadas | Portal New Skateboards",
           "Linha do tempo do skate: origem na Califórnia, Z-Boys e piscinas, ollie e freestyle, era street, X Games e o Brasil medalhista olímpico.",
           "historia", [("Início", "/"), ("História do skate", None)], corpo,
           [{"@type": "Article", "headline": "História do skate", "inLanguage": "pt-BR",
             "author": {"@type": "Organization", "name": "New Skateboards"}}])

def gerar_modalidades():
    mods = [
        ("Street", "A rua como pista: escada, corrimão, gap, hubba e borda. É a disciplina olímpica mais técnica e a que mais aparece em vídeo. Comece pelos tutoriais de flatground e obstáculos.", "/manobras/#street-e-obstaculos"),
        ("Park / Bowl", "Transição com paredes curvas, coping e linhas fluidas. Também é disciplina olímpica. Exige pumping, carving e leitura de linha — e capacete sempre.", "/manobras/#transicao-bowl-e-vert"),
        ("Vert", "Halfpipe gigante com parede vertical: aéreos altos, grabs e inverts. Berço dos Z-Boys e palco de lendas como Bob Burnquist e Gui Khury.", "/manobras/#transicao-bowl-e-vert"),
        ("Mini ramp / Transição", "A porta de entrada da transição: rampa menor, coping acessível e progressão segura do rock to fakie ao blunt.", "/manobras/#transicao-bowl-e-vert"),
        ("Freestyle / Old school", "Equilíbrio e criatividade no flat: primo, casper, pogo e os clássicos dos anos 80. Ótimo pra treinar em qualquer chão liso.", "/manobras/#freestyle-e-old-school"),
        ("Downhill / Longboard", "Ladeira com técnica: carving, slides de freio, tuck e velocidade. Luva, capacete e rua sem trânsito — segurança aqui é regra, não opção.", "/manobras/#longboard-e-downhill"),
        ("Paraskate", "Skate adaptado para pessoas com deficiência física ou visual, com categoria reconhecida e atletas brasileiros de nível mundial como Felipe Nunes e Ítalo Romano.", "/atletas/"),
        ("Cruiser / Transporte", "Skate pra se deslocar: roda macia e grande, shape confortável e rolê pela cidade. A modalidade de quem usa o skate todo dia.", "/guia-montar-skate/"),
    ]
    cards = "".join(f"""<article class="card"><div class="card-corpo"><h3>{esc(n)}</h3>
<p class="resumo">{esc(d)}</p><p class="btn-centro"><a class="btn" href="{u}">Aprender ›</a></p></div></article>"""
                    for n, d, u in mods)
    corpo = hero("Modalidades do skate",
        "Street, park, vert, freestyle, downhill, paraskate e mais: o que é cada modalidade, "
        "onde ela acontece e por onde começar a aprender.") + \
        f'<div class="grade grade-3">{cards}</div>' + \
        """<article class="conteudo-texto"><h2>Qual modalidade combina com você?</h2>
<p>Curte manobra técnica e obstáculo de rua? Street. Gosta de velocidade e linha fluida? Park/bowl. Quer equilíbrio e criatividade sem sair do flat? Freestyle. Ladeira e vento na cara? Downhill, com equipamento de segurança. Não sabe ainda? Monta o skate certo no <a href="/guia-montar-skate/">guia de montagem</a>, acha uma <a href="/pistas/">pista</a> e testa — modalidade boa é a que te faz voltar amanhã.</p></article>"""
    pagina("/modalidades/", "Modalidades do skate — street, park, vert, downhill e mais | Portal New Skateboards",
           "Guia das modalidades do skate: street, park/bowl, vert, mini ramp, freestyle, downhill/longboard, paraskate e cruiser, com caminho para aprender cada uma.",
           "modalidades", [("Início", "/"), ("Modalidades", None)], corpo)

def gerar_glossario():
    termos = [
        ("Ollie", "O salto básico do skate: bater o tail, deslizar o pé da frente e nivelar o shape no ar. Sem ollie, quase nada anda."),
        ("Pop", "A força e altura que o shape ganha ao bater o tail no chão. Shape novo tem mais pop; shape cansado perde."),
        ("Flip", "Manobra em que o shape gira no eixo longitudinal (kickflip, heelflip) ou em outros eixos combinados."),
        ("Grind", "Deslizar com o truck (o eixo de metal) sobre borda ou corrimão. Ex.: 50-50, 5-0, smith."),
        ("Slide", "Deslizar com o shape (a madeira) sobre o obstáculo. Ex.: boardslide, tailslide, noseslide."),
        ("Coping", "O cano de metal na borda da transição/bowl, onde acontecem stalls e grinds de transição."),
        ("Stall", "Parar equilibrado no coping por um instante antes de voltar pra rampa. Ex.: rock to fakie, blunt stall."),
        ("Fakie", "Andar de costas, com o tail na frente, sem trocar a base dos pés."),
        ("Switch", "Andar na base contrária à sua natural — como escrever com a outra mão."),
        ("Nollie", "Ollie batendo o nose (a frente do shape) em vez do tail."),
        ("Goofy / Regular", "Goofy: pé direito na frente. Regular: pé esquerdo na frente. Não existe certo — existe o seu."),
        ("Gap", "Vão que o skatista salta de um ponto a outro, geralmente com ollie ou flip."),
        ("Hubba", "Borda inclinada ao lado de uma escada, feita pra grind e slide descendo."),
        ("Spot / Pico", "Lugar de rua onde a cena anda: praça, escada, borda, chão liso. Pico bom é patrimônio da cena."),
        ("Session / Sessão", "O rolê em si: juntar a crew e andar por um tempo num pico ou pista."),
        ("Crew", "A galera que anda junta. Skate é individual na manobra e coletivo no rolê."),
        ("Shape", "A tábua do skate. Largura, concave e pop mudam conforme o estilo."),
        ("Truck", "O eixo de metal que liga as rodas ao shape e permite virar."),
        ("Wheel bite", "Quando a roda trava no shape ao virar forte e derruba o skatista. Truck alto e roda menor evitam."),
        ("Concave", "A curvatura do shape que encaixa o pé e ajuda no controle das manobras."),
        ("Videoparte", "O vídeo com as melhores manobras do skatista — o currículo dele na cena."),
        ("Trick", "Manobra, em inglês. Trick for cash: campeonato rápido valendo dinheiro por manobra acertada."),
        ("Bowl", "Pista em formato de tigela, com paredes curvas e coping em volta."),
        ("Pump / Pumping", "Ganhar velocidade na transição flexionando e estendendo o corpo, sem empurrar com o pé."),
        ("Carving", "Curvar na parede da transição desenhando a linha, base de todo rolê de bowl."),
        ("Drop-in", "Entrar na transição descendo da borda com o tail apoiado no coping. O primeiro drop ninguém esquece."),
        ("S.K.A.T.E.", "Jogo de manobras: um propõe, o outro tem que repetir; quem erra ganha uma letra. Completou S.K.A.T.E., perdeu."),
        ("Old school", "Estilo e categorias dos skatistas veteranos (Master, Legend, Vintage) e do skate clássico dos anos 80."),
    ]
    linhas = "".join(f"<h3>{esc(t)}</h3><p>{esc(d)}</p>" for t, d in termos)
    corpo = hero("Glossário do skate",
        "O dicionário da cena em português claro: manobra, peça, pico e gíria explicados "
        "pra quem está chegando — e pra quem anda há anos e nunca soube o nome.") + \
        f'<article class="conteudo-texto">{linhas}' + \
        """<p>Quer ver os termos em ação? Os <a href="/manobras/">tutoriais de manobras</a> usam esse vocabulário passo a passo, e o <a href="/guia-montar-skate/">guia de montagem</a> explica cada peça do skate.</p></article>"""
    pagina("/glossario/", "Glossário do skate — termos e gírias explicados | Portal New Skateboards",
           "Glossário completo do skate em português: ollie, pop, grind, slide, coping, fakie, switch, gap, hubba, spot e dezenas de termos da cena explicados.",
           "glossario", [("Início", "/"), ("Glossário", None)], corpo,
           [{"@type": "DefinedTermSet", "name": "Glossário do skate",
             "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t, "description": d} for t, d in termos]}])

# ------------------------------------------------------------------ escolas
def gerar_escolas(professores):
    escolas = [p for p in professores
               if re.search(r"escola|escolinha|projeto|aulas", p["nome"] + " " + p.get("descricao", ""), re.I)]
    por_uf = defaultdict(list)
    for p in escolas:
        por_uf[p.get("uf") or "BR"].append(p)
    secoes = ""
    for uf in sorted(por_uf):
        lista = por_uf[uf]
        secoes += f'<h2 class="titulo-secao">Escolas e projetos — {esc(uf)} ({len(lista)})</h2><div class="grade grade-3">'
        for p in lista:
            contato = (f'<p class="btn-centro"><a class="btn" href="{esc(p["contato"])}" target="_blank" rel="noopener">Falar com a escola ›</a></p>'
                       if p.get("contato") else "")
            fonte = (f'<p class="resumo"><a href="{esc(p["sourceUrl"])}" target="_blank" rel="noopener">Fonte da ficha</a></p>'
                     if p.get("sourceUrl") else "")
            secoes += f"""<article class="card"><div class="card-corpo">
<span class="badge">Escola de skate</span><h3>{esc(p['nome'])}</h3>
<p class="cidade">📍 {esc(p.get('cidade',''))}{(' · ' + esc(p['uf'])) if p.get('uf') else ''}{(' — ' + esc(p['bairro'])) if p.get('bairro') else ''}</p>
{f'<p class="resumo">{esc(p["descricao"])}</p>' if p.get('descricao') else ''}{contato}{fonte}</div></article>"""
        secoes += "</div>"
    corpo = hero("Escolas de skate no Brasil",
        f"{len(escolas)} escolas, escolinhas e projetos de skate catalogados por estado — aula pra criança "
        "e adulto com quem sabe ensinar. Confirma horários e vagas no contato de cada uma.") + secoes + \
        """<article class="conteudo-texto"><h2>Escola ou professor particular?</h2>
<p>Escola costuma ter turma por idade/nível, pista própria ou parceria e equipamento pra emprestar — ótimo pra criança começando. Professor particular acelera quem já anda e quer destravar manobra específica. Veja também todos os <a href="/professores/">professores e escolinhas</a> do Portal.</p>
<p>Tem escola ou projeto? <a href="/#anuncie">Cadastra grátis</a> e aparece aqui e no Google da sua cidade.</p></article>"""
    pagina("/escolas-de-skate/", "Escolas de skate no Brasil — aulas por estado e cidade | Portal New Skateboards",
           f"{len(escolas)} escolas, escolinhas e projetos de skate no Brasil catalogados por estado, com cidade, bairro e contato público.",
           "escolas", [("Início", "/"), ("Escolas de skate", None)], corpo,
           [{"@type": "ItemList", "name": "Escolas de skate no Brasil", "numberOfItems": len(escolas)}])
    return len(escolas)

# ------------------------------------------------------------------ comercial
def form_alerta(origem, interesses):
    opts = "".join(f'<option>{esc(i)}</option>' for i in interesses)
    return f"""<form class="form" action="{FORM}" method="POST">
<input type="hidden" name="_subject" value="Portal New — {esc(origem)}">
<input type="hidden" name="origem" value="{esc(origem)}">
<label>Seu nome<input name="nome" required autocomplete="name"></label>
<label>Seu e-mail<input name="email" type="email" required autocomplete="email"></label>
<label>Cidade/UF<input name="cidade" placeholder="Ex.: São Paulo/SP"></label>
<label>Interesse<select name="interesse">{opts}</select></label>
<label>Mensagem (opcional)<textarea name="mensagem" rows="3"></textarea></label>
<label class="check"><input type="checkbox" required> Autorizo a New Skateboards a me enviar avisos sobre este tema. Posso sair quando quiser.</label>
<button class="btn btn-amarelo" type="submit">Quero receber</button>
</form>"""

def gerar_comercial():
    corpo = hero("Cupons e ofertas de skate",
        "A New está fechando cupons com as lojas do guia. Cadastra seu e-mail e cidade pra ser "
        "avisado quando o primeiro cupom sair — sem spam, só oferta de verdade.") + f"""
<article class="conteudo-texto">
<h2>Como vai funcionar</h2>
<p>Cupom de verdade, com loja parceira confirmada e desconto real — nada de código inventado que não funciona no caixa. Enquanto os primeiros parceiros não entram, aproveita as <a href="/#lojas">648 lojas do guia</a> e o <a href="/guia-montar-skate/">guia de montagem</a> pra comprar certo.</p>
<h2>Avise-me dos cupons</h2>
{form_alerta("Cupons e ofertas", ["Cupons de lojas", "Ofertas de shape/truck/roda", "Tênis de skate", "Tudo de skate"])}
<h2>Você tem loja?</h2>
<p>Quer oferecer cupom pra audiência da New e aparecer aqui? <a href="/#anuncie">Anuncia grátis no Portal</a> e fala com a gente — loja do guia tem prioridade.</p>
</article>"""
    pagina("/cupons/", "Cupons e ofertas de skate | Portal New Skateboards",
           "Cadastre-se para receber cupons e ofertas reais de lojas de skate parceiras da New Skateboards, por cidade e interesse.",
           "cupons", [("Início", "/"), ("Cupons", None)], corpo)

    corpo = hero("Organize seu campeonato de skate",
        "Vai organizar campeonato, festival ou seletiva? O Portal divulga no calendário, "
        "cobre o resultado e conecta seu evento com skatistas, lojas e patrocinadores.") + f"""
<article class="conteudo-texto">
<h2>O que o Portal faz pelo seu evento</h2>
<ul>
<li><strong>Calendário:</strong> seu evento no <a href="/#eventos">calendário nacional</a> com página própria que o Google encontra.</li>
<li><strong>Ao vivo:</strong> transmissão oficial embutida aqui no dia, com crédito do seu canal.</li>
<li><strong>Resultado:</strong> pódio publicado nos <a href="/resultados/">resultados</a> com fonte, pra sempre.</li>
<li><strong>Divulgação:</strong> notícia no Portal e chamada nas páginas da New, conforme o tamanho do evento.</li>
</ul>
<h2>Para patrocinadores</h2>
<p>Quer apoiar o skate brasileiro com marca em evento, pista ou atleta? Conta pra gente o objetivo e a região que conectamos com organizadores e projetos reais — veja também o <a href="/midia-kit/">mídia kit do Portal</a>.</p>
<h2>Fala com a New</h2>
{form_alerta("Organize seu evento / patrocine", ["Organizar campeonato", "Patrocinar evento", "Patrocinar atleta/projeto", "Divulgar meu evento"])}
</article>"""
    pagina("/organize-seu-evento/", "Organize seu campeonato de skate — divulgação e patrocínio | Portal New Skateboards",
           "Divulgue seu campeonato de skate no Portal New: calendário, transmissão oficial ao vivo, resultados e conexão com patrocinadores.",
           "organize", [("Início", "/"), ("Organize seu evento", None)], corpo)

    corpo = hero("Mídia kit — anuncie no Portal New Skateboards",
        "O maior catálogo de skate do Brasil em estrutura: sua marca onde o skatista procura "
        "pista, loja, professor e notícia — segmentado por cidade e estado.") + f"""
<article class="conteudo-texto">
<h2>O inventário</h2>
<ul>
<li><strong>1.766 pistas</strong> em 791 cidades, cada uma com página própria que o Google indexa.</li>
<li><strong>648 lojas</strong> e <strong>217 professores/escolas</strong> catalogados por cidade.</li>
<li><strong>162 tutoriais</strong> de manobras, guias de cidade, notícias todos os dias e calendário de eventos.</li>
<li>Audiência da New Skateboards nas redes (Facebook, TikTok, Instagram e YouTube) apontando pro Portal.</li>
</ul>
<h2>Formatos</h2>
<ul>
<li><strong>Destaque local:</strong> sua loja/escola em evidência nas páginas da sua cidade e estado.</li>
<li><strong>Banner segmentado:</strong> por cidade, estado ou seção (pistas, lojas, manobras, notícias).</li>
<li><strong>Cupom parceiro:</strong> oferta rastreável na página de <a href="/cupons/">cupons</a>.</li>
<li><strong>Conteúdo patrocinado:</strong> matéria e vídeo com identificação clara de publicidade.</li>
</ul>
<p>Cadastro no guia é <strong>grátis no lançamento</strong> pelo <a href="/#anuncie">Anuncie no Portal</a>. Destaque e banner são sob consulta — a gente não vende barato o que vale: fala com a New e montamos o formato certo pra sua cidade.</p>
<h2>Pedir proposta</h2>
{form_alerta("Mídia kit / publicidade", ["Destaque local", "Banner segmentado", "Cupom parceiro", "Conteúdo patrocinado"])}
</article>"""
    pagina("/midia-kit/", "Mídia kit do Portal New Skateboards — publicidade segmentada | Portal New Skateboards",
           "Anuncie no maior catálogo de skate do Brasil: destaque local, banner por cidade/estado, cupom parceiro e conteúdo patrocinado no Portal New Skateboards.",
           "midia-kit", [("Início", "/"), ("Mídia kit", None)], corpo)

def main():
    atletas = json.loads((RAIZ / "data/atletas.json").read_text(encoding="utf-8"))
    if isinstance(atletas, dict):
        atletas = atletas.get("atletas", [])
    professores = json.loads((RAIZ / "data/professores.json").read_text(encoding="utf-8"))
    if isinstance(professores, dict):
        professores = professores.get("professores", [])
    for pasta in ("atletas", "rankings", "carreira", "historia-do-skate", "modalidades",
                  "glossario", "escolas-de-skate", "cupons", "organize-seu-evento", "midia-kit"):
        alvo = RAIZ / pasta
        if alvo.exists():
            shutil.rmtree(alvo)
    gerar_atletas(atletas)
    gerar_rankings(); gerar_carreira(); gerar_historia(); gerar_modalidades(); gerar_glossario()
    n_esc = gerar_escolas(professores)
    gerar_comercial()
    print(f"Recursos gerados: {len(atletas)} atletas (+índice), rankings, carreira, história, "
          f"modalidades, glossário, {n_esc} escolas, cupons, organize, mídia kit")

if __name__ == "__main__":
    main()
