#!/usr/bin/env python3
"""Navegação principal compartilhada do Portal New Skateboards.

Arquitetura aprovada em 29/12/2026: no máximo 7 itens no topo.
Início · Notícias · Pistas ▾ · Eventos ▾ · Aprenda ▾ · Lojas ▾ ·
Envie sua manobra. O restante fica nos submenus ou no rodapé agrupado.
Home (app.js) espelha esta estrutura; não voltar para a lista longa.
"""

GRUPOS_ATIVOS = {
    "pistas": {"pistas"},
    "eventos": {"eventos", "resultados", "atletas", "rankings", "carreira", "organize"},
    "aprenda": {"ferramentas", "treino", "spots", "manobras", "guia-montar", "professores", "escolas", "historia", "modalidades", "glossario", "guia", "guias-seo"},
    "lojas": {"marcas", "lojas", "cupons", "anuncie", "midia-kit"},
}


def _grupo(chave, rotulo, links, ativa):
    aberto = chave in GRUPOS_ATIVOS and ativa in GRUPOS_ATIVOS[chave]
    classe = " ativa" if aberto else ""
    itens = "".join(
        f'<a href="{url}"{" aria-current=\"page\"" if chave_link == ativa else ""}>{nome}</a>'
        for chave_link, nome, url in links
    )
    return (
        f'<span class="nav-grupo" data-nav-grupo="{chave}">'
        f'<button type="button" class="nav-grupo-btn{classe}" aria-haspopup="true" '
        f'aria-expanded="false" aria-controls="submenu-{chave}">{rotulo} '
        f'<span aria-hidden="true">▾</span></button>'
        f'<span class="nav-sub" id="submenu-{chave}">{itens}</span></span>'
    )


def menu_html(ativa=""):
    """Retorna os 7 itens principais. `ativa` é a chave da página/seção."""
    def simples(chave, nome, url, classe_extra=""):
        ativa_cls = " ativa" if chave == ativa else ""
        atual = ' aria-current="page"' if chave == ativa else ""
        return f'<a href="{url}" class="nav-item{classe_extra}{ativa_cls}"{atual}>{nome}</a>'

    return "".join([
        simples("inicio", "Início", "/#inicio"),
        simples("noticias", "Notícias", "/noticias/"),
        _grupo("pistas", "Pistas", [
            ("pistas", "Mapa das pistas", "/#pistas"),
            ("pistas-cidades", "Pistas por cidade", "/pistas/"),
            ("onde-andar", "Onde andar por cidade", "/onde-andar-de-skate/"),
            ("cadastrar-pista", "Cadastrar pista ou foto", "/#pistas?foto=1"),
        ], ativa),
        _grupo("eventos", "Eventos", [
            ("eventos", "Calendário e ao vivo", "/#eventos"),
            ("resultados", "Resultados", "/resultados/"),
            ("atletas", "Atletas brasileiros", "/atletas/"),
            ("rankings", "Rankings", "/rankings/"),
            ("carreira", "Carreira do atleta", "/carreira/"),
            ("organize", "Organize seu evento", "/organize-seu-evento/"),
        ], ativa),
        _grupo("aprenda", "Aprenda", [
            ("manobras", "Manobras", "/manobras/"), ("ferramentas", "Ferramentas do skatista", "/ferramentas/"), ("treino", "Plano de treino", "/plano-de-treino/"), ("spots", "Spots de rua", "/spots-de-rua/"),
            ("guia-montar", "Como montar seu skate", "/guia-montar-skate/"),
            ("professores", "Professores", "/professores/"),
            ("escolas", "Escolas de skate", "/escolas-de-skate/"),
            ("historia", "História do skate", "/historia-do-skate/"),
            ("modalidades", "Modalidades", "/modalidades/"),
            ("glossario", "Glossário", "/glossario/"), ("guias-seo", "Como andar de skate", "/como-andar-de-skate/"), ("guias-seo", "Aulas de skate", "/aulas-de-skate/"), ("guias-seo", "Skate para iniciantes", "/skate-para-iniciantes/"), ("guias-seo", "Melhores pistas do Brasil", "/melhores-pistas-de-skate-do-brasil/"), ("guias-seo", "Qual tamanho de skate", "/qual-tamanho-de-skate-escolher/"), ("guias-seo", "Proteção para skate", "/equipamentos-de-protecao-para-skate/"), ("guias-seo", "Melhor skate para iniciante", "/melhor-skate-para-iniciante/"), ("guias-seo", "Skate feminino", "/skate-feminino/"), ("guias-seo", "Skate infantil", "/skate-infantil/"), ("guias-seo", "Longboard", "/longboard/"), ("guias-seo", "Peças de skate", "/pecas-de-skate/"),
            ("guia", "Guia do Portal", "/#guia"),
        ], ativa),
        _grupo("lojas", "Lojas", [
            ("lojas", "Onde comprar", "/#lojas"), ("marcas", "Marcas brasileiras", "/marcas-brasileiras/"),
            ("cupons", "Cupons e ofertas", "/cupons/"),
            ("anuncie", "Anuncie no Portal", "/#anuncie"),
            ("midia-kit", "Mídia kit", "/midia-kit/"),
        ], ativa),
        simples("envie", "Envie sua manobra", "/#envie", " nav-cta"),
    ])


def rodape_html():
    """Rodapé agrupado: nenhuma página importante some da navegação."""
    grupos = [
        ("Portal", [
            ("Início", "/#inicio"), ("Notícias", "/noticias/"),
            ("Vídeos", "/#videos"), ("Sobre", "/sobre/"),
            ("Contato", "/#contato"), ("Privacidade", "/privacidade/"),
            ("Termos de uso", "/termos/"),
        ]),
        ("Explore", [
            ("Mapa das pistas", "/#pistas"), ("Pistas por cidade", "/pistas/"),
            ("Onde andar por cidade", "/onde-andar-de-skate/"),
            ("Calendário e ao vivo", "/#eventos"), ("Resultados", "/resultados/"),
            ("Manobras", "/manobras/"), ("Skate para iniciantes", "/skate-para-iniciantes/"), ("Melhores pistas do Brasil", "/melhores-pistas-de-skate-do-brasil/"), ("Quanto custa montar skate", "/quanto-custa-montar-um-skate/"),
            ("Como montar seu skate", "/guia-montar-skate/"),
            ("Professores e escolinhas", "/professores/"),
            ("Escolas de skate", "/escolas-de-skate/"),
            ("Atletas brasileiros", "/atletas/"), ("Rankings", "/rankings/"),
            ("Carreira do atleta", "/carreira/"),
            ("História do skate", "/historia-do-skate/"),
            ("Modalidades", "/modalidades/"), ("Glossário", "/glossario/"), ("Como andar de skate", "/como-andar-de-skate/"), ("Pista perto de mim", "/pista-de-skate-perto-de-mim/"), ("Aulas de skate", "/aulas-de-skate/"), ("Skate feminino", "/skate-feminino/"), ("Skate infantil", "/skate-infantil/"), ("Longboard", "/longboard/"), ("Melhor skate para iniciante", "/melhor-skate-para-iniciante/"), ("Peças de skate", "/pecas-de-skate/"), ("Manutenção do skate", "/manutencao-do-skate/"), ("Tênis para skate", "/tenis-para-skate/"), ("Skate elétrico", "/skate-eletrico/"), ("Ferramentas do skatista", "/ferramentas/"), ("Plano de treino", "/plano-de-treino/"), ("Marcas brasileiras", "/marcas-brasileiras/"), ("Spots de rua", "/spots-de-rua/"),
        ]),
        ("Participe", [
            ("Envie sua manobra", "/#envie"), ("Lojas", "/#lojas"),
            ("Anuncie no Portal", "/#anuncie"), ("Cupons", "/cupons/"),
            ("Organize seu evento", "/organize-seu-evento/"),
            ("Mídia kit", "/midia-kit/"), ("Guia do Portal", "/#guia"),
        ]),
    ]
    return '<nav class="rodape-nav" aria-label="Mapa do Portal">' + "".join(
        f'<span class="rodape-grupo"><strong>{titulo}</strong>' +
        "".join(f'<a href="{url}">{nome}</a>' for nome, url in links) +
        "</span>"
        for titulo, links in grupos
    ) + "</nav>"
