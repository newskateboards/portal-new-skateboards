#!/usr/bin/env python3
"""Guias de termos de busca que faltavam (auditoria 01/01/2027).

Páginas perenes, texto próprio e útil, sem keyword stuffing:
skate feminino, skate infantil, longboard, melhor skate para iniciante,
peças de skate, manutenção e tênis para skate.
Depois: gerar-sitemap.py.
"""
import importlib.util
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "conteudo", RAIZ / "scripts" / "gerar-paginas-conteudo.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
esc, cabecalho, rodape, migalhas, gravar, BASE = (
    C.esc, C.cabecalho, C.rodape, C.migalhas, C.gravar, C.BASE)

RELACIONADOS = """<h2>Continue no Portal</h2><p>
<a href="/skate-para-iniciantes/">Skate para iniciantes</a> ·
<a href="/guia-montar-skate/">Como montar seu skate</a> ·
<a href="/qual-tamanho-de-skate-escolher/">Qual tamanho de skate escolher</a> ·
<a href="/quanto-custa-montar-um-skate/">Quanto custa montar um skate</a> ·
<a href="/equipamentos-de-protecao-para-skate/">Equipamentos de proteção</a> ·
<a href="/manobras/">Manobras passo a passo</a> ·
<a href="/pistas/">Pistas de skate por cidade</a> ·
<a href="/lojas/">Lojas de skate</a> ·
<a href="/escolas-de-skate/">Escolas de skate</a></p>"""


def pagina(rel, titulo, desc, h1, intro, corpo, faq):
    mig, mig_s = migalhas([("Início", "/"), (h1, None)])
    faq_lista = [{"pergunta": q, "resposta": a} for q, a in faq]
    schema = {"@context": "https://schema.org", "@graph": [
        mig_s,
        {"@type": "Article", "headline": h1, "description": desc,
         "inLanguage": "pt-BR", "mainEntityOfPage": BASE + rel,
         "author": {"@type": "Organization", "name": "Portal New Skateboards"}},
        C.faq_schema(faq_lista)]}
    html = (cabecalho(titulo, desc, BASE + rel, schema, "guias-seo") + mig
            + f'<section class="conteudo-hero"><h1>{esc(h1)}</h1><p>{intro}</p></section>'
            + f'<article class="conteudo-texto">{corpo}{C.faq_html(faq_lista)}{RELACIONADOS}</article>'
            + rodape())
    gravar(rel, html)
    print("ok", rel)


def main():
    pagina(
        "/skate-feminino/",
        "Skate feminino no Brasil — como começar, atletas e onde andar | Portal New Skateboards",
        "Skate feminino no Brasil: como começar do zero, equipamento certo, atletas brasileiras de referência, escolas e pistas para treinar com segurança.",
        "Skate feminino no Brasil",
        "O skate feminino brasileiro é potência mundial — e começar é mais simples do que parece: o equipamento é o mesmo, o que muda é achar o ambiente certo pra evoluir.",
        """<h2>Precisa de skate “de menina”?</h2>
<p>Não. Shape, truck, roda e rolamento são os mesmos para todo mundo: o que manda é o tamanho do shape em relação ao seu pé e ao seu estilo, não o gênero. Começa pelo <a href="/qual-tamanho-de-skate-escolher/">guia de tamanhos</a> e pelo <a href="/guia-montar-skate/">guia de montagem</a>; arte do shape é gosto pessoal.</p>
<h2>Referências brasileiras</h2>
<p>O Brasil tem algumas das melhores skatistas do mundo — Rayssa Leal, Pâmela Rosa, Dora Varella, Raicca Ventura e Isadora Pacheco, entre outras. Os perfis e trajetórias estão em <a href="/atletas/">atletas brasileiros de skate</a>, e os resultados em <a href="/resultados/">resultados</a> e <a href="/rankings/">rankings</a>.</p>
<h2>Onde treinar</h2>
<p>Escolinha acelera muito o começo: procura uma em <a href="/escolas-de-skate/">escolas de skate</a> ou <a href="/professores/">professores e escolinhas</a> na sua cidade. Pra treinar por conta, o mapa tem <a href="/pistas/">pistas por cidade e estado</a> — prefere horário mais vazio no início e sempre capacete e proteção, como mostra o <a href="/equipamentos-de-protecao-para-skate/">guia de proteção</a>.</p>
<h2>Primeiras manobras</h2>
<p>Andar, empurrar, frear e cair sem se machucar vêm antes de qualquer flip. A progressão completa, do equilíbrio ao ollie e ao kickflip, está em <a href="/manobras/">manobras passo a passo</a> e no <a href="/skate-para-iniciantes/">guia para iniciantes</a>.</p>
<h2>Quer competir?</h2>
<p>O caminho — categoria, filiação, campeonatos e Bolsa Atleta — está explicado em <a href="/carreira/">carreira do atleta de skate</a>, e o calendário em <a href="/eventos/">eventos e campeonatos</a>.</p>""",
        [("Existe skate feminino específico?",
          "Não precisa: o equipamento é o mesmo. O tamanho certo depende do pé e do estilo de quem anda, não do gênero."),
         ("Com que idade dá pra começar no skate?",
          "Qualquer idade, com proteção e progressão. Crianças começam com shape menor e supervisão; adultas começam direto no tamanho padrão."),
         ("Onde acho outras skatistas pra andar junto?",
          "Escolinhas, projetos sociais e os horários de pico das pistas da sua cidade. Começa pelo cadastro de escolas e pistas do Portal.")])

    pagina(
        "/skate-infantil/",
        "Skate infantil — tamanho certo por idade, proteção e como começar | Portal New Skateboards",
        "Skate infantil sem erro: tamanho de shape por idade e altura, proteção obrigatória, onde a criança aprende e o que evitar na hora de comprar.",
        "Skate infantil: tamanho, proteção e primeiro rolê",
        "Criança no skate é equilíbrio, confiança e diversão — desde que o skate seja do tamanho dela e a proteção venha antes da primeira descida.",
        """<h2>Tamanho do shape por idade</h2>
<p>Regra prática usada nas escolinhas: até uns 6 anos, shape mini (em torno de 7.0"); de 7 a 10 anos, entre 7.25" e 7.75"; a partir dos 11, já pode ir pro tamanho padrão conforme o pé. O detalhe completo, com truck e roda combinando, está em <a href="/qual-tamanho-de-skate-escolher/">qual tamanho de skate escolher</a>. Shape grande demais pra criança vira peso morto: ela não consegue virar nem levantar a frente.</p>
<h2>Proteção não é opcional</h2>
<p>Capacete bem ajustado, joelheira, cotoveleira e munhequeira desde o primeiro dia — cair faz parte do aprendizado e é a proteção que transforma queda em risada. O <a href="/equipamentos-de-protecao-para-skate/">guia de equipamentos de proteção</a> mostra o que comprar e como ajustar.</p>
<h2>Onde aprender</h2>
<p>Chão liso e plano, longe de carro: quadra, praça ou pista em horário vazio. Escolinha com professor acelera e ensina a cair certo — procura em <a href="/escolas-de-skate/">escolas de skate</a> e <a href="/professores/">professores</a>, e pista perto de casa em <a href="/pistas/">pistas por cidade</a>.</p>
<h2>O que evitar na compra</h2>
<p>Skate de brinquedo, de plástico ou de supermercado sem marca de skate: rolamento trava, truck entorta e a criança desanima achando que o problema é ela. Um completo de marca nacional de skate custa mais que brinquedo, mas anda de verdade — as faixas estão em <a href="/quanto-custa-montar-um-skate/">quanto custa montar um skate</a> e as lojas em <a href="/lojas/">lojas de skate por cidade</a>.</p>
<h2>Primeiros passos</h2>
<p>Subir e descer parado, empurrar devagar, frear com o pé e só depois pensar em rampa. A progressão está em <a href="/skate-para-iniciantes/">skate para iniciantes</a> e nas primeiras <a href="/manobras/">manobras</a>.</p>""",
        [("Qual o tamanho de skate para criança de 7 anos?",
          "Em geral shape entre 7.25 e 7.75 polegadas, ajustando pelo tamanho do pé. Menor que isso só para crianças bem pequenas."),
         ("Criança precisa de capacete pra andar de skate?",
          "Sim, sempre — junto com joelheira e cotoveleira. É o equipamento que permite aprender caindo sem se machucar."),
         ("Skate de brinquedo serve pra começar?",
          "Não recomendamos: rolamento e truck fracos travam e entortam, e a criança desanima. Um completo de marca de skate anda de verdade.")])

    pagina(
        "/longboard/",
        "Longboard — tipos, tamanhos, como começar e onde andar | Portal New Skateboards",
        "Guia de longboard: cruiser, carving, dancing e downhill, como escolher tamanho e roda, frear com segurança e as primeiras manobras.",
        "Longboard: guia completo para começar",
        "Longboard é o skate comprido, feito pra deslizar: passear, carvar, dançar em cima da tábua ou descer ladeira. Cada uso pede um formato — escolher errado é o erro número um.",
        """<h2>Os tipos principais</h2>
<p><strong>Cruiser:</strong> curto e ágil, pra deslocamento e passeio na cidade. <strong>Carving/freeride:</strong> médio, pra curvas fechadas e slides controlados. <strong>Dancing:</strong> bem comprido e flexível, pra passos e giros em cima da tábua. <strong>Downhill:</strong> rígido e rebaixado, pra velocidade em ladeira — esse exige técnica de freio e proteção completa antes de qualquer descida.</p>
<h2>Como escolher</h2>
<p>Roda grande e macia (70mm ou mais) passa por asfalto ruim sem travar; truck largo (180mm) dá estabilidade. Flex combina com passeio e dancing; tábua rígida combina com velocidade. Pra montar peça por peça, o <a href="/guia-montar-skate/">guia de montagem</a> e o de <a href="/qual-tamanho-de-skate-escolher/">tamanhos</a> valem como base, e as <a href="/lojas/">lojas de skate</a> do Portal vendem completo e peças.</p>
<h2>Frear antes de descer</h2>
<p>A regra de ouro do longboard: só desce quem sabe parar. Footbrake (frear com o pé no chão) e slides são as técnicas — estão nos tutoriais de <a href="/manobras/">manobras de longboard e downhill</a>, junto com carving, cross-step e Coleman slide. Capacete sempre; em ladeira, luva de slide e proteção completa, como no <a href="/equipamentos-de-protecao-para-skate/">guia de proteção</a>.</p>
<h2>Onde andar</h2>
<p>Ciclovia, orla, parque e rua fechada são o habitat natural. Pra pista e bowl, confere o mapa de <a href="/pistas/">pistas por cidade</a> — longboard grande não foi feito pra bowl apertado.</p>""",
        [("Longboard é mais fácil que skate comum?",
          "Para passear e se deslocar, sim: é mais estável e passa melhor no asfalto ruim. Para manobra de rua e pista, o skate comum é o certo."),
         ("Qual longboard comprar para começar?",
          "Um cruiser ou carving completo de marca de skate, com roda macia de 70mm ou mais e truck de 180mm. Evita longboard de brinquedo sem marca."),
         ("Precisa de capacete no longboard?",
          "Sim. E em ladeira, proteção completa e luva de slide. Aprende a frear antes de descer qualquer rua.")])

    pagina(
        "/melhor-skate-para-iniciante/",
        "Melhor skate para iniciante — completo ou montado, o que comprar | Portal New Skateboards",
        "Qual o melhor skate para iniciante: completo de marca ou montado peça por peça, tamanho certo, o que evitar e onde comprar no Brasil.",
        "Melhor skate para iniciante: o que comprar sem errar",
        "O melhor skate pra quem tá começando não é o mais caro nem o de brinquedo: é um completo de marca de skate, no tamanho certo pro seu pé.",
        """<h2>Completo ou montado?</h2>
<p>Pra começar, <strong>completo de marca de skate</strong> (shape, truck, roda, rolamento e lixa já montados pela marca) resolve com o melhor custo-benefício. Montar peça por peça vale quando você já sabe o que gosta — o <a href="/guia-montar-skate/">guia de montagem</a> mostra como, e <a href="/quanto-custa-montar-um-skate/">quanto custa</a> compara as faixas.</p>
<h2>Tamanho certo</h2>
<p>Adulto começando: shape entre 8.0" e 8.5" é o ponto seguro pra maioria dos pés — estável pra aprender e ainda vira manobra. Criança usa menor, como mostra o guia de <a href="/skate-infantil/">skate infantil</a>. Detalhe completo em <a href="/qual-tamanho-de-skate-escolher/">qual tamanho de skate escolher</a>.</p>
<h2>O que evitar</h2>
<p>Skate de supermercado/brinquedo, shape de plástico, rolamento que não gira e truck de metal mole: trava, entorta e faz o iniciante desistir achando que não leva jeito. Se o preço parece bom demais pra um skate de verdade, desconfia.</p>
<h2>Não esquece a proteção</h2>
<p>Capacete, joelheira e cotoveleira entram no orçamento do primeiro skate — ver <a href="/equipamentos-de-protecao-para-skate/">equipamentos de proteção</a>. E tênis de sola reta, como no guia de <a href="/tenis-para-skate/">tênis para skate</a>.</p>
<h2>Onde comprar</h2>
<p>Skateshop de verdade, física ou online, com marca de skate no catálogo: o Portal lista <a href="/lojas/">lojas de skate por cidade</a> e lojas online. Comprando na loja, pede pra subir no skate e sentir o tamanho antes de pagar.</p>
<h2>Comprou, e agora?</h2>
<p>Progressão do zero em <a href="/skate-para-iniciantes/">skate para iniciantes</a>, primeiras <a href="/manobras/">manobras</a> e <a href="/pistas/">pista perto de você</a> pra treinar.</p>""",
        [("Qual o melhor skate para quem nunca andou?",
          "Um completo de marca de skate, shape entre 8.0 e 8.5 polegadas para adulto, com proteção. Nem brinquedo, nem o mais caro da loja."),
         ("Vale a pena montar o primeiro skate peça por peça?",
          "Só se você já souber o que quer. Para começar, o completo de marca entrega mais pelo mesmo dinheiro."),
         ("Skate barato de supermercado serve?",
          "Não: rolamento trava, truck entorta e o aprendizado fica impossível. É o erro que mais faz iniciante desistir.")])

    pagina(
        "/pecas-de-skate/",
        "Peças de skate — shape, truck, roda, rolamento e lixa explicados | Portal New Skateboards",
        "Todas as peças do skate explicadas: shape, truck, roda, rolamento, lixa, parafuso e amortecedor — o que cada uma faz e como escolher.",
        "Peças de skate: o que é cada uma e como escolher",
        "Um skate tem poucas peças, mas cada uma muda o rolê: entender shape, truck, roda, rolamento e lixa é o que separa compra certa de dinheiro jogado fora.",
        """<h2>Shape</h2>
<p>A tábua. Largura (em polegadas) manda na estabilidade e na manobra; concave é a curvatura que encaixa o pé; nose e tail são as pontas levantadas. Tamanho certo no <a href="/qual-tamanho-de-skate-escolher/">guia de tamanhos</a>.</p>
<h2>Truck</h2>
<p>O eixo de metal que segura as rodas e faz o skate virar. Largura do truck tem que casar com a do shape; altura (low, mid, high) muda a resposta e o risco de wheelbite, quando a roda trava no shape na curva.</p>
<h2>Roda</h2>
<p>Diâmetro em milímetros e dureza em durometer (A): roda menor e dura (52–54mm, 99A+) é rua e pista lisa; maior e macia é asfalto ruim, cruiser e longboard. Roda gasta vira cone e perde aderência — troca em par do mesmo eixo.</p>
<h2>Rolamento</h2>
<p>Dois por roda, oito no skate. O número ABEC indica precisão de fabricação, não velocidade real no rolê: rolamento limpo e lubrificado anda mais que rolamento “rápido” sujo. Manutenção em <a href="/manutencao-do-skate/">manutenção do skate</a>.</p>
<h2>Lixa, parafuso e amortecedor</h2>
<p>A lixa é o atrito que segura o tênis no shape; parafuso de base prende o truck; amortecedor (bushing) é a borracha que define o quanto o truck vira e volta. Truck duro demais ou mole demais se resolve trocando amortecedor, não o truck inteiro.</p>
<h2>Montando o seu</h2>
<p>Ordem de montagem, ferramentas e combinações que funcionam estão no <a href="/guia-montar-skate/">guia completo de montagem</a>, com faixas de preço em <a href="/quanto-custa-montar-um-skate/">quanto custa montar um skate</a> e onde comprar em <a href="/lojas/">lojas de skate</a>.</p>""",
        [("Quais são as peças de um skate?",
          "Shape, lixa, dois trucks, quatro rodas, oito rolamentos, parafusos de base e amortecedores nos trucks."),
         ("Rolamento ABEC maior é mais rápido?",
          "Não necessariamente: ABEC mede precisão, não desempenho no skate. Limpeza e lubrificação pesam mais que o número."),
         ("Quando trocar a roda do skate?",
          "Quando gastar a ponto de virar cone, perder aderência ou ficar pequena demais pro seu rolê. Troca as duas do mesmo eixo juntas.")])

    pagina(
        "/manutencao-do-skate/",
        "Manutenção do skate — limpar rolamento, trocar lixa e cuidar do shape | Portal New Skateboards",
        "Como cuidar do skate: limpar e lubrificar rolamento, apertar truck, trocar lixa e roda, e guardar o shape longe de umidade.",
        "Manutenção do skate: cuidar pra durar",
        "Skate bem cuidado anda mais, quebra menos e dura o dobro. A manutenção é simples: rolamento limpo, truck no aperto certo e shape longe de água.",
        """<h2>Rolamento</h2>
<p>Rolamento rangendo ou travando quase sempre é sujeira, não defeito. Tira a roda, remove as proteções laterais com cuidado, lava em solvente próprio ou álcool isopropílico, seca bem e pinga lubrificante específico de rolamento — óleo de cozinha e desengripante comum atraem mais sujeira. Nunca anda com rolamento molhado: enferruja por dentro.</p>
<h2>Truck</h2>
<p>Porca central (kingpin) regula o quanto o skate vira: aperta aos poucos e testa. Amortecedor rachado ou deformado troca — é barato e muda o rolê inteiro. Parafuso de base frouxo faz barulho e trinca o shape: confere o aperto toda semana.</p>
<h2>Lixa e shape</h2>
<p>Lixa suja perde aderência: escova própria ou borracha de lixa limpa sem arrancar o grão. Shape molhado empenha e perde o pop: guarda em lugar seco, longe de sol direto, e nunca deixa o skate na chuva ou dentro de carro quente por horas. Trinca no nose/tail e delaminação são sinal de troca.</p>
<h2>Roda</h2>
<p>Rodízio das rodas (trocar de posição) iguala o desgaste. Roda em cone, com flat spot de derrapagem ou pequena demais: troca o jogo ou o par do eixo.</p>
<h2>Ferramenta certa</h2>
<p>Uma chave de skate (skate tool) resolve porca de roda, kingpin e parafuso de base. Peça de reposição você acha nas <a href="/lojas/">lojas de skate</a> do Portal, e o que cada peça faz está em <a href="/pecas-de-skate/">peças de skate</a>.</p>""",
        [("Como limpar rolamento de skate?",
          "Tira as proteções, lava em solvente ou álcool isopropílico, seca bem e lubrifica com produto próprio de rolamento. Sem óleo de cozinha."),
         ("Posso andar de skate na chuva?",
          "Evita: água enferruja rolamento, empenha o shape e destrói a lixa. Se molhar, seca tudo no mesmo dia."),
         ("De quanto em quanto tempo apertar o truck?",
          "Confere toda semana: parafuso de base frouxo trinca o shape, e a porca central define o quanto o skate vira.")])

    pagina(
        "/tenis-para-skate/",
        "Tênis para skate — sola reta, reforço e como escolher | Portal New Skateboards",
        "Como escolher tênis para skate: sola reta vulcanizada ou cupsole, reforço no ollie, amortecimento e o que evitar para não rasgar em uma semana.",
        "Tênis para skate: como escolher o certo",
        "Tênis de skate não é tênis de corrida: sola reta pra sentir a tábua, reforço onde a lixa raspa e borracha que aguenta o atrito. Escolher errado custa um par por mês.",
        """<h2>Sola reta, sempre</h2>
<p>Solado plano e largo dá contato e controle sobre o shape. Tênis de corrida, com sola curva e alta, tira a sensibilidade, torce o tornozelo e descola na lixa. Dentro do skate, dois tipos: <strong>vulcanizado</strong> (sola colada e flexível, mais sensibilidade, menos amortecimento) e <strong>cupsole</strong> (sola em forma de copo, mais proteção e durabilidade, um pouco menos de sensação).</p>
<h2>Reforço onde raspa</h2>
<p>O ollie e os flips raspam sempre no mesmo lugar: lateral do pé da frente. Tênis de skate de verdade tem camurça ou material reforçado ali — tecido fino e mesh rasgam em dias. Costura exposta nessa área também abre rápido; prefere peça única ou reforço colado.</p>
<h2>Amortecimento e palmilha</h2>
<p>Quem pula escada e gap precisa de palmilha com absorção de impacto; quem anda mais de flat e transição pode priorizar sensibilidade. Dor no calcanhar depois do rolê é sinal de palmilha vencida ou tênis errado pro seu rolê.</p>
<h2>Quanto dura</h2>
<p>Depende do rolê: quem treina flip todo dia gasta a lateral em semanas, e isso é normal — cola de reparo própria pra skate estende a vida do par. Rodízio entre dois pares e secar longe do sol ajuda a borracha a não ressecar.</p>
<h2>Onde comprar</h2>
<p>Skateshop vende tênis feito pra skate, com numeração e troca: confere as <a href="/lojas/">lojas de skate por cidade</a> e online no Portal. Combina com o resto do equipamento nos guias de <a href="/melhor-skate-para-iniciante/">melhor skate para iniciante</a> e <a href="/equipamentos-de-protecao-para-skate/">proteção</a>.</p>""",
        [("Pode andar de skate com tênis de corrida?",
          "Não é o ideal: sola curva e alta tira o controle, torce o tornozelo e rasga rápido na lixa. Tênis de skate tem sola reta e reforço lateral."),
         ("Vulcanizado ou cupsole, qual o melhor?",
          "Vulcanizado dá mais sensibilidade da tábua; cupsole protege mais e dura mais. Quem pula escada costuma preferir cupsole."),
         ("Por que meu tênis rasga sempre no mesmo lugar?",
          "É onde o pé raspa na lixa no ollie e nos flips. Tênis de skate tem reforço de camurça exatamente ali.")])

    pagina(
        "/skate-eletrico/",
        "Skate elétrico — tipos, autonomia, segurança e regras | Portal New Skateboards",
        "Skate elétrico explicado: como funciona, autonomia e velocidade reais, proteção, manutenção da bateria e cuidados para andar na cidade.",
        "Skate elétrico: o que saber antes de comprar",
        "Skate elétrico é transporte: motor, bateria e controle na mão. Anda longe sem empurrar, mas pede proteção, manutenção e respeito às regras da cidade.",
        """<h2>Como funciona</h2>
<p>Motor embutido na roda (hub) ou com correia, bateria embaixo do shape e controle remoto na mão pra acelerar e frear. Autonomia e velocidade anunciadas são em condição ideal — peso do piloto, subida, vento e modo de velocidade derrubam os dois números no uso real.</p>
<h2>Segurança primeiro</h2>
<p>Velocidade de skate elétrico é velocidade de bicicleta, sem guidão: capacete sempre, e luva e proteção em trajeto longo. Freio eletrônico não substitui saber frear com o pé e cair rolando — quem nunca andou de skate aprende primeiro no comum, pelo <a href="/skate-para-iniciantes/">guia para iniciantes</a>.</p>
<h2>Bateria e manutenção</h2>
<p>Carrega com o carregador original, longe de material inflamável, e não guarda descarregado por meses. Água é inimiga de motor, bateria e rolamento: poça e chuva forte ficam fora do rolê, como em qualquer skate — ver <a href="/manutencao-do-skate/">manutenção do skate</a>.</p>
<h2>Regras na cidade</h2>
<p>Regra de circulação muda por município: ciclovia, calçada e rua têm tratamentos diferentes e a fiscalização varia. Confere a regra da sua cidade antes de usar como transporte diário e anda na velocidade do ambiente — pedestre tem prioridade sempre.</p>
<h2>Elétrico ou comum?</h2>
<p>Pra deslocamento, elétrico. Pra manobra, pista e cultura do skate, o comum — e é ele que o Portal cobre em <a href="/manobras/">manobras</a>, <a href="/pistas/">pistas</a> e <a href="/eventos/">eventos</a>. Muita gente tem os dois: um pra chegar, outro pra andar.</p>""",
        [("Skate elétrico precisa de capacete?",
          "Sim, sempre. A velocidade é de bicicleta, sem guidão: capacete e proteção são obrigatórios na prática."),
         ("A autonomia anunciada é real?",
          "É medida em condição ideal. Peso, subida, vento e modo rápido reduzem bastante a autonomia no uso real."),
         ("Pode andar de skate elétrico na ciclovia?",
          "Depende da regra do município. Confere a norma da sua cidade e respeita pedestre e ciclista sempre.")])
    pagina(
        "/como-andar-de-skate/",
        "Como andar de skate — passo a passo para iniciantes | Portal New Skateboards",
        "Como andar de skate do zero: descobrir sua base, subir, empurrar, virar, frear e cair sem se machucar, com progressão segura para iniciantes.",
        "Como andar de skate: passo a passo do zero",
        "Andar de skate se aprende em camadas: primeiro equilíbrio, depois empurrar e frear, e só então manobra. Quem pula etapa cai mais e desanima mais rápido.",
        """<h2>1. Descubra sua base</h2>
<p>Pé esquerdo na frente é <strong>regular</strong>; pé direito na frente é <strong>goofy</strong>. Um teste simples: peça um empurrão leve nas costas — o pé que você coloca na frente para se apoiar costuma ser o da frente no skate. Não existe base certa ou errada.</p>
<h2>2. Suba e fique de pé</h2>
<p>Comece em chão liso e plano, longe de carro. Coloque o pé da frente sobre os parafusos dianteiros, suba com o outro pé na parte de trás e flexione os joelhos. Olhe para onde quer ir, não para os pés. Repita subir e descer até ficar natural.</p>
<h2>3. Empurre sem perder o equilíbrio</h2>
<p>O pé da frente fica no skate e o de trás empurra o chão em passos curtos. Depois do empurrão, volte o pé de trás para a tábua e ande com os dois pés atravessados. Velocidade de caminhada já basta no começo.</p>
<h2>4. Vire inclinando o corpo</h2>
<p>Para curvas suaves, incline o peso para os dedos ou para os calcanhares e deixe os trucks responderem. Ombros e quadril acompanham a direção. Curva fechada e tic-tac vêm depois, nos <a href="/manobras/">tutoriais de manobras</a>.</p>
<h2>5. Freie antes de acelerar</h2>
<p>O freio básico é arrastar levemente a sola do pé de trás no chão, mantendo o peso no pé da frente. Treine parar em velocidade baixa até virar reflexo. Saber parar é o que permite andar em pista, praça e rua com segurança.</p>
<h2>6. Aprenda a cair</h2>
<p>Queda faz parte: dobre os joelhos, tente rolar em vez de apoiar a mão rígida e afaste o skate dos tornozelos. Capacete, joelheira e cotoveleira desde o primeiro dia — o <a href="/equipamentos-de-protecao-para-skate/">guia de proteção</a> mostra o que usar.</p>
<h2>Progressão das primeiras semanas</h2>
<p>Semana 1: subir, empurrar e frear. Semana 2: curvas e andar por mais tempo sem colocar o pé no chão. Depois: tic-tac, manual e a preparação para o <a href="/manobras/ollie/">ollie</a>. O <a href="/plano-de-treino/">plano de treino de 4 semanas</a> organiza essa evolução sessão a sessão.</p>
<h2>Onde praticar</h2>
<p>Quadra, praça e pista em horário vazio são os melhores lugares. Encontre uma <a href="/pista-de-skate-perto-de-mim/">pista de skate perto de você</a> ou uma <a href="/aulas-de-skate/">aula de skate</a> para acelerar o começo com orientação.</p>""",
        [("Quanto tempo demora para aprender a andar de skate?",
          "Empurrar, virar e frear com confiança costuma levar algumas semanas de prática regular. Manobra vem depois dessa base."),
         ("Qual pé fica na frente no skate?",
          "Depende da sua base: esquerdo na frente é regular, direito na frente é goofy. As duas são normais."),
         ("Preciso saber ollie para andar de skate?",
          "Não. Primeiro vem andar, empurrar, virar e frear. O ollie é a primeira manobra depois dessa base.")])

    pagina(
        "/pista-de-skate-perto-de-mim/",
        "Pista de skate perto de mim — encontre por cidade | Portal New Skateboards",
        "Procurando pista de skate perto de você? Busque por cidade entre 1.766 pistas catalogadas em 791 cidades dos 27 estados, com endereço e rota.",
        "Pista de skate perto de mim",
        "Digite sua cidade na busca do topo ou navegue pelo mapa do Portal: são 1.766 pistas catalogadas em 791 cidades dos 27 estados, cada uma com página própria.",
        """<h2>Como encontrar a pista mais perto</h2>
<p>Use a busca de cidade no cabeçalho desta página ou abra <a href="/pistas/">pistas de skate por cidade e estado</a>. Na ficha de cada pista você encontra endereço quando confirmado, tipo de estrutura, foto quando disponível, botão de rota para chegar e compartilhamento no WhatsApp para mandar para a crew.</p>
<h2>Não achou sua cidade?</h2>
<p>Confira também os <a href="/onde-andar-de-skate/">guias de onde andar por cidade</a> e as <a href="/melhores-pistas-de-skate-do-brasil/">melhores pistas do Brasil por estado</a>. Se a pista do seu bairro ainda não está no mapa, cadastre pelo Portal e ajude a cena da sua cidade a aparecer.</p>
<h2>Qual pista escolher para começar?</h2>
<p>Iniciante rende mais em área plana, bowl raso ou mini ramp baixa, em horário vazio. Street com escada e corrimão é para depois. Antes de ir, confira o <a href="/como-andar-de-skate/">passo a passo de como andar</a> e leve proteção.</p>
<h2>Além da pista</h2>
<p>Na mesma cidade costuma ter <a href="/lojas/">loja de skate</a>, <a href="/escolas-de-skate/">escola</a> e <a href="/eventos/">evento</a>. As páginas de cidade do Portal juntam tudo isso para você montar o rolê completo.</p>""",
        [("Como acho uma pista de skate perto de mim?",
          "Digite sua cidade na busca do Portal ou navegue por estado em pistas de skate por cidade. Cada ficha tem endereço e rota quando confirmados."),
         ("Quantas pistas o Portal cataloga?",
          "São 1.766 pistas em 791 cidades dos 27 estados, com novas fichas entrando conforme são confirmadas."),
         ("Posso cadastrar a pista do meu bairro?",
          "Sim. Se ela ainda não está no mapa, o cadastro pelo Portal ajuda outros skatistas da sua cidade a encontrá-la.")])

    pagina(
        "/aulas-de-skate/",
        "Aulas de skate — escolas, professores e como escolher | Portal New Skateboards",
        "Aulas de skate para crianças e adultos: como escolher escola ou professor, o que esperar da primeira aula, equipamento e onde encontrar na sua cidade.",
        "Aulas de skate: como escolher e onde fazer",
        "Aula acelera o começo e ensina a cair certo. O segredo é escolher professor ou escola que trabalhe com a sua idade e o seu nível — não só o preço.",
        """<h2>Escola ou professor particular?</h2>
<p><strong>Escola/escolinha</strong> tem turma, estrutura e convivência — ótima para criança e para quem quer andar junto. <strong>Professor particular</strong> ajusta cada sessão ao seu objetivo, do primeiro empurrão ao ollie. O Portal lista os dois: <a href="/escolas-de-skate/">escolas de skate por cidade</a> e <a href="/professores/">professores e escolinhas</a>.</p>
<h2>O que perguntar antes de fechar</h2>
<p>Turma separada por idade e nível? Capacete e proteção são obrigatórios e emprestados para quem não tem? O skate é emprestado na aula experimental? Onde é a aula — pista, quadra ou praça? Professor que responde isso com clareza costuma ser professor sério.</p>
<h2>Primeira aula: o que esperar</h2>
<p>Base, subir e descer, empurrar, frear e cair com segurança. Manobra na primeira aula é exceção, não regra — desconfie de promessa de ollie em um dia. A progressão natural está em <a href="/como-andar-de-skate/">como andar de skate</a> e no <a href="/plano-de-treino/">plano de treino</a>.</p>
<h2>Preciso ter skate próprio?</h2>
<p>Para a aula experimental, muitas escolas emprestam. Para continuar, skate próprio no tamanho certo muda tudo: veja <a href="/melhor-skate-para-iniciante/">o melhor skate para iniciante</a> e, para criança, o guia de <a href="/skate-infantil/">skate infantil</a>.</p>
<h2>Onde fazer aula</h2>
<p>Busque sua cidade em <a href="/escolas-de-skate/">escolas de skate</a> e <a href="/professores/">professores</a>. Se não houver aula perto, comece pelo <a href="/skate-para-iniciantes/">guia para iniciantes</a> numa <a href="/pista-de-skate-perto-de-mim/">pista perto de você</a>, em horário vazio e com proteção.</p>""",
        [("Aula de skate é só para criança?",
          "Não. Adulto iniciante aprende mais rápido e com menos queda feia com orientação. Turma boa separa por idade e nível."),
         ("Preciso ter skate para fazer aula?",
          "Na aula experimental muitas escolas emprestam skate e proteção. Pergunte antes de fechar."),
         ("Em quanto tempo aprendo com aula?",
          "Base, empurrar e frear costumam sair nas primeiras semanas. O ritmo depende da frequência de treino entre as aulas.")])

    print("guias de termos gerados")


if __name__ == "__main__":
    main()
