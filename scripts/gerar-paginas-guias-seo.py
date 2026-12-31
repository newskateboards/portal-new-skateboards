#!/usr/bin/env python3
"""Guias perenes de busca (SEO) do Portal — conteúdo real, sem página fina.

- /melhores-pistas-de-skate-do-brasil/ + /melhores-pistas/<uf>/ (27 estados,
  ranking transparente com dado do cadastro: destaque, foto real, ficha)
- /skate-para-iniciantes/, /quanto-custa-montar-um-skate/,
  /equipamentos-de-protecao-para-skate/, /qual-tamanho-de-skate-escolher/
Texto próprio; preço só nas faixas já publicadas no guia de montagem.
Depois: gerar-sitemap.py.
"""
import importlib.util
import json
import re
import shutil
import unicodedata
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "conteudo", RAIZ / "scripts" / "gerar-paginas-conteudo.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
esc, cabecalho, rodape, migalhas, gravar, BASE = (
    C.esc, C.cabecalho, C.rodape, C.migalhas, C.gravar, C.BASE)
def faq_html(faq):
    return C.faq_html([{"pergunta": q, "resposta": a} for q, a in faq])


def faq_schema(faq):
    return C.faq_schema([{"pergunta": q, "resposta": a} for q, a in faq])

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
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "pista"


def url_pista(p):
    return f"/pistas/{p['uf'].lower()}/{slug(p['city'])}/{slug(p['name'])}/"


def pontos(p):
    s = 0
    if p.get("highlight"):
        s += 5
    if p.get("photo") and not p.get("photoIllustrative"):
        s += 3
    for campo in ("address", "neighborhood", "surface", "lit", "covered", "lat", "note"):
        if p.get(campo):
            s += 1
    return s


def linha_ranking(i, p):
    foto = " · foto real na ficha" if p.get("photo") and not p.get("photoIllustrative") else ""
    luz = " · tem iluminação" if p.get("lit") else ""
    tipo = f" · {esc(p['type'])}" if p.get("type") else ""
    return (f'<li><strong>{i}º <a href="{url_pista(p)}">{esc(p["name"])}</a></strong> — '
            f'{esc(p["city"])}/{esc(p["uf"])}{tipo}{foto}{luz}</li>')


def pagina(rel, titulo, desc, mig_itens, corpo, schema_extra):
    mig, mig_s = migalhas(mig_itens)
    schema = {"@context": "https://schema.org", "@graph": [mig_s] + schema_extra}
    gravar(rel, cabecalho(titulo, desc, BASE + rel, schema, "guias-seo")
           + mig + corpo + rodape())


def melhores(pistas):
    por_uf = defaultdict(list)
    for p in pistas:
        por_uf[p["uf"]].append(p)
    top_brasil = sorted(pistas, key=pontos, reverse=True)[:20]
    links_uf = " · ".join(
        f'<a href="/melhores-pistas/{uf.lower()}/">{esc(NOMES_UF[uf])} ({len(por_uf[uf])})</a>'
        for uf in sorted(por_uf, key=lambda u: NOMES_UF[u]))
    faq = [("Qual é a melhor pista de skate do Brasil?",
            "Depende do estilo: bowl, street e park pedem pistas diferentes. Nosso ranking usa critério público — destaque na cena, foto real e ficha completa — e lista as 20 mais fortes do cadastro, com guia próprio por estado."),
           ("Quantas pistas de skate tem no Brasil?",
            f"O Portal catalogou {len(pistas)} pistas em {len({(p['city'], p['uf']) for p in pistas})} cidades dos 27 estados, todas verificáveis em fonte pública. Pista de bairro entra: é onde a maioria aprende."),
           ("Como achar pista de skate perto de mim?",
            "Abre o mapa de pistas do Portal e filtra por estado e cidade, ou entra no guia da sua cidade em Onde andar de skate. Cada ficha traz bairro, mapa e como chegar quando a fonte confirma.")]
    corpo = f"""<section class="conteudo-hero"><h1>Melhores pistas de skate do Brasil</h1>
<p>Ranking transparente das pistas mais fortes entre as {len(pistas)} catalogadas no Portal: entra quem é destaque na cena, tem foto real e ficha completa. Sem achismo — o critério tá dito e cada pista linka pra ficha com mapa.</p></section>
<article class="conteudo-texto"><h2>Top 20 do Brasil</h2><ol>{''.join(linha_ranking(i+1, p) for i, p in enumerate(top_brasil))}</ol>
<h2>Melhores pistas por estado</h2><p>{links_uf}</p>
<h2>Como o ranking é feito</h2><p>Pontua pista em destaque na cena, com foto real confirmada e ficha completa (bairro, superfície, iluminação, cobertura). Pista famosa sem ficha não some: ela entra e a gente enriquece com a comunidade. Achou uma pista que falta? <a href="/#pistas?foto=1">Cadastra ela ou manda foto</a>.</p>
<p>Vai viajar? Confere também <a href="/onde-andar-de-skate/">onde andar de skate por cidade</a>, as <a href="/lojas/">lojas de skate</a> do destino e os <a href="/professores/">professores e escolinhas</a>.</p>
{faq_html(faq)}</article>"""
    pagina("/melhores-pistas-de-skate-do-brasil/",
           "Melhores pistas de skate do Brasil — ranking por estado | Portal New Skateboards",
           f"As melhores pistas de skate do Brasil entre {len(pistas)} catalogadas: top 20 nacional e ranking dos 27 estados, com mapa, foto e ficha de cada pista.",
           [("Início", "/"), ("Melhores pistas do Brasil", None)], corpo,
           [{"@type": "ItemList", "name": "Melhores pistas de skate do Brasil",
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["name"],
                                  "url": BASE + url_pista(p)} for i, p in enumerate(top_brasil)]},
            faq_schema(faq)])

    if (RAIZ / "melhores-pistas").exists():
        shutil.rmtree(RAIZ / "melhores-pistas")
    for uf, lista in por_uf.items():
        nome = NOMES_UF[uf]
        top = sorted(lista, key=pontos, reverse=True)[:15]
        cidades = sorted({p["city"] for p in lista})
        com_luz = sum(1 for p in lista if p.get("lit"))
        faq_uf = [(f"Quantas pistas de skate tem em {nome}?",
                   f"O Portal catalogou {len(lista)} pistas em {len(cidades)} cidades de {nome} ({uf}), todas com página própria, bairro e mapa quando a fonte confirma."),
                  (f"Tem pista de skate com iluminação em {nome}?",
                   f"{com_luz} das {len(lista)} pistas catalogadas em {nome} têm iluminação registrada na ficha — confere a ficha da pista antes do rolê noturno.")]
        corpo = f"""<section class="conteudo-hero"><h1>Melhores pistas de skate em {esc(nome)} ({uf})</h1>
<p>{len(lista)} pistas catalogadas em {len(cidades)} cidades de {esc(nome)}. Ranking pelo mesmo critério do Portal: destaque na cena, foto real e ficha completa.</p></section>
<article class="conteudo-texto"><h2>Top {len(top)} de {esc(nome)}</h2>
<ol>{''.join(linha_ranking(i+1, p) for i, p in enumerate(top))}</ol>
<h2>Todas as pistas do estado</h2>
<p>Lista completa por cidade em <a href="/pistas/{uf.lower()}/">pistas de skate em {esc(nome)}</a>. Lojas do estado em <a href="/lojas/{uf.lower()}/">lojas de skate em {esc(nome)}</a>.</p>
<p>Comparando com o resto do país? Volta pro <a href="/melhores-pistas-de-skate-do-brasil/">ranking nacional</a>.</p>
{faq_html(faq_uf)}</article>"""
        pagina(f"/melhores-pistas/{uf.lower()}/",
               f"Melhores pistas de skate em {nome} ({uf}) | Portal New Skateboards",
               f"Ranking das melhores pistas de skate em {nome}: {len(lista)} pistas em {len(cidades)} cidades, com mapa, foto, iluminação e ficha completa.",
               [("Início", "/"), ("Melhores pistas do Brasil", "/melhores-pistas-de-skate-do-brasil/"),
                (f"{nome} ({uf})", None)], corpo,
               [{"@type": "ItemList", "name": f"Melhores pistas de skate em {nome}",
                 "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["name"],
                                      "url": BASE + url_pista(p)} for i, p in enumerate(top)]},
                faq_schema(faq_uf)])


GUIAS = [
    ("skate-para-iniciantes", "Skate para iniciantes — por onde começar do zero",
     "Guia de skate para iniciantes: qual skate comprar, proteção, postura, primeiros rolês, manobras na ordem certa e onde andar. Sem enrolação.",
     """<p>Começar no skate é simples: skate certo, proteção, chão liso e constância. O que trava iniciante não é talento — é skate de supermercado, medo sem proteção e querer ollie antes de saber andar.</p>
<h2>1. O skate certo pra começar</h2><p>Shape entre 8.0" e 8.25" pra adulto iniciante, truck compatível, roda 52–54mm. Montagem de entrada de loja especializada fica entre R$ 350–600. Detalhe peça por peça no <a href="/guia-montar-skate/">guia de como montar seu skate</a> e lojas reais no <a href="/lojas/">guia de lojas</a>.</p>
<h2>2. Proteção sem vergonha</h2><p>Capacete sempre; joelheira e cotoveleira no começo. Proteção é o que deixa você tentar de novo depois da queda. Veja <a href="/equipamentos-de-protecao-para-skate/">equipamentos de proteção para skate</a>.</p>
<h2>3. Primeiras semanas</h2><ol><li>Subir, empurrar e andar reto sem olhar pro pé.</li><li>Frear com o pé e descer do skate em movimento.</li><li>Curvas (frontside e backside) e andar de costas devagar.</li><li>Manual curto e tic-tac.</li><li>Só então o <a href="/manobras/ollie/">ollie</a> — ele é a porta de quase tudo.</li></ol>
<h2>4. Onde andar</h2><p>Chão liso e plano primeiro; pista depois. Acha a sua no <a href="/pistas/">mapa de pistas</a> ou no guia <a href="/onde-andar-de-skate/">onde andar de skate na sua cidade</a>. Aula encurta o caminho: <a href="/professores/">professores e escolinhas</a>.</p>
<h2>5. Ordem das manobras</h2><p>Base e flatground primeiro nos <a href="/manobras/">162 tutoriais de manobras</a>: ollie, pop shove-it, kickflip, heelflip. Grind e bowl vêm depois que o flat tá firme.</p>""",
     [("Qual o melhor skate para iniciante?", "Shape 8.0\"–8.25\", truck compatível e roda 52–54mm de loja especializada, entre R$ 350–600 montado. Skate de supermercado/brinquedo atrapalha o aprendizado."),
      ("Com quantos anos dá pra começar no skate?", "Criança a partir de 4–5 anos com skate menor e proteção completa; adulto começa em qualquer idade, com progressão e capacete."),
      ("Precisa de aula pra aprender skate?", "Não é obrigatório, mas aula com professor acelera e evita vício de postura. O Portal cataloga professores e escolas em todo o Brasil.")]),
    ("quanto-custa-montar-um-skate", "Quanto custa montar um skate em 2026",
     "Quanto custa montar um skate: faixas reais por nível (entrada R$ 350–600, intermediário R$ 700–1.100, avançado R$ 1.200+), o que entra em cada peça e onde economizar sem cair em cilada.",
     """<p>Montar um skate de verdade no Brasil custa, em faixas honestas de loja especializada:</p>
<ul><li><strong>Entrada (iniciante): R$ 350–600</strong> — shape nacional, truck de entrada, roda e rolamento básicos. Aprende tudo sem brigar com o equipamento.</li>
<li><strong>Intermediário peça por peça: R$ 700–1.100</strong> — shape melhor, truck leve, rolamento que gira de verdade. É onde a maioria fica.</li>
<li><strong>Avançado: R$ 1.200+</strong> — truck premium, rolamento cerâmico/premium, shape importado.</li></ul>
<p>Abaixo de R$ 350 em loja não especializada, desconfie: shape sem pop, truck torto e rolamento travado ensinam o corpo errado e quebram rápido.</p>
<h2>Onde o dinheiro rende mais</h2><p>Shape e truck mandam na sensação; rolamento bom aparece no rolê longo; roda certa pro seu chão evita troca precoce. O passo a passo completo, com tamanho por idade e pé, tá no <a href="/guia-montar-skate/">guia de como montar seu skate</a>.</p>
<h2>Onde comprar</h2><p>Loja especializada, com atendimento de quem anda: o Portal cataloga lojas reais em todo o Brasil no <a href="/lojas/">guia de lojas de skate</a>, com link oficial. Somando proteção, separa mais um valor pro capacete — <a href="/equipamentos-de-protecao-para-skate/">guia de proteção</a>.</p>""",
     [("Quanto custa um skate completo bom?", "Entre R$ 350–600 na entrada de loja especializada; R$ 700–1.100 intermediário peça por peça; R$ 1.200+ avançado."),
      ("Vale a pena skate montado ou peça por peça?", "Montado de loja especializada serve pra começar. Peça por peça rende mais a partir do intermediário, escolhendo shape e truck pro seu estilo."),
      ("Skate barato de supermercado presta?", "Não pra aprender: shape sem pop, truck fraco e rolamento travado atrapalham e quebram. Junte pra entrada de loja especializada.")]),
    ("equipamentos-de-protecao-para-skate", "Equipamentos de proteção para skate — o que usar",
     "Proteção para skate sem vergonha: capacete, joelheira, cotoveleira e munhequeira — quando cada um é obrigatório, como escolher tamanho e o que muda no bowl e na rua.",
     """<p>Proteção não é acessório de iniciante: é o que separa quem evolui de quem para na primeira queda feia. Profissional de bowl e vert anda de capacete e joelheira sempre.</p>
<h2>O kit</h2><ul><li><strong>Capacete:</strong> sempre, em qualquer modalidade. Tem que ficar firme, sem balançar, com a fivela ajustada.</li>
<li><strong>Joelheira:</strong> essencial em bowl/transição (aprender a cair de joelho deslizando) e recomendada no street iniciante.</li>
<li><strong>Cotoveleira e munhequeira:</strong> começo e volta de lesão; munhequeira salva pulso, a fratura mais comum de quem tá aprendendo.</li></ul>
<h2>Como escolher</h2><p>Tamanho certo é o que não escorrega na queda: mede a circunferência acima do joelho/cotovelo e segue a tabela da marca. Proteção folgada vira enfeite. Compra em <a href="/lojas/">loja especializada</a> e prova se der.</p>
<h2>Aprender a cair</h2><p>Proteção anda junto com técnica de queda: rolar, não travar o braço esticado, cair de joelho no bowl. Os <a href="/manobras/">tutoriais de manobras</a> trazem segurança em cada passo, e <a href="/professores/">professor</a> corrige na hora.</p>""",
     [("Capacete é obrigatório no skate?", "Em campeonato e na maioria das pistas organizadas, sim. No rolê livre, é a proteção mais importante: queda de cabeça é a que não dá segunda chance."),
      ("Que proteção iniciante precisa?", "Capacete, joelheira, cotoveleira e munhequeira no começo. Depois ajusta por modalidade: bowl pede joelheira sempre."),
      ("Proteção atrapalha a manobra?", "Tamanho certo não atrapalha; pelo contrário, dá confiança pra tentar de novo. O que atrapalha é proteção folgada escorregando.")]),
    ("qual-tamanho-de-skate-escolher", "Qual tamanho de skate escolher — shape, truck e roda",
     "Qual tamanho de skate escolher por idade, pé e estilo: largura do shape, truck compatível, roda pra rua, pista e bowl — tabela simples sem grego.",
     """<p>Tamanho de skate é largura do shape em polegadas. Regra prática:</p>
<ul><li><strong>Criança pequena:</strong> 7.0"–7.5". <strong>Pré-adolescente:</strong> 7.75"–8.0".</li>
<li><strong>Adulto iniciante:</strong> 8.0"–8.25" — equilíbrio entre controle e estabilidade.</li>
<li><strong>Street técnico:</strong> 8.0"–8.25". <strong>Bowl/park e pé grande:</strong> 8.5"+, mais base pra pousar.</li></ul>
<h2>Truck acompanha o shape</h2><p>Shape 8.0" pede truck 139mm (5.25"); 8.25" pede 144–149mm; 8.5" pede 149–159mm. Truck estreito demais deixa instável; largo demais, pesado de girar.</p>
<h2>Roda por chão</h2><p>Pista/liso: 52–54mm dura (99A–101A). Rua esburacada: 56mm+ macia (78A–90A). Bowl: 54–58mm (97A–99A). Montagem completa no <a href="/guia-montar-skate/">guia de como montar seu skate</a>, preço em <a href="/quanto-custa-montar-um-skate/">quanto custa montar um skate</a> e compra no <a href="/lojas/">guia de lojas</a>.</p>""",
     [("Qual tamanho de skate para adulto iniciante?", "Shape 8.0\" a 8.25\", truck compatível (139–149mm) e roda 52–54mm. É o equilíbrio pra aprender sem o skate fugir do pé."),
      ("Shape maior é melhor?", "Maior dá estabilidade e base no bowl; menor gira e flipa mais fácil no street. Melhor é o do seu estilo e pé."),
      ("Truck precisa ser do mesmo tamanho do shape?", "Sim, a largura do truck acompanha a do shape pra roda alinhar com a borda: 8.0\"→139mm, 8.25\"→144–149mm, 8.5\"→149–159mm.")]),
]


def guias():
    for slug_g, h1, desc, corpo_html, faq in GUIAS:
        corpo = (f'<section class="conteudo-hero"><h1>{esc(h1)}</h1><p>{esc(desc)}</p></section>'
                 f'<article class="conteudo-texto">{corpo_html}{faq_html(faq)}</article>')
        pagina(f"/{slug_g}/", f"{h1} | Portal New Skateboards", desc,
               [("Início", "/"), (h1.split(" — ")[0], None)], corpo,
               [{"@type": "Article", "headline": h1, "description": desc,
                 "inLanguage": "pt-BR", "author": {"@type": "Organization",
                 "name": "Portal New Skateboards", "url": BASE + "/"}},
                faq_schema(faq)])


def main():
    pistas = json.loads((RAIZ / "data/pistas.json").read_text(encoding="utf-8"))
    if isinstance(pistas, dict):
        pistas = pistas.get("pistas", [])
    melhores(pistas)
    guias()
    print(f"guias-seo: melhores pistas Brasil + 27 estados + {len(GUIAS)} guias perenes")


if __name__ == "__main__":
    main()
