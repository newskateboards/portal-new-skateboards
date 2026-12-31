#!/usr/bin/env python3
"""Gera /privacidade/ e /termos/ do Portal New Skateboards.

Preparação para monetização (AdSense) pedida pelo Marcos em 31/12/2026:
política de privacidade completa e honesta (formulários via FormSubmit,
Google Analytics e divulgação de cookies de publicidade do Google) e
termos de uso. Idempotente. Depois rode gerar-sitemap.py.
"""
import importlib.util
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
_spec = importlib.util.spec_from_file_location(
    "gerar_paginas_conteudo", RAIZ / "scripts" / "gerar-paginas-conteudo.py")
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)
BASE, cabecalho, gravar, migalhas, rodape = (
    G.BASE, G.cabecalho, G.gravar, G.migalhas, G.rodape)

ESTILO = """<style>
.legal-texto{max-width:46rem;margin:0 auto}
.legal-texto h1{font-family:'Archivo Black',Archivo,sans-serif;text-transform:uppercase;font-size:clamp(1.7rem,5vw,2.6rem);line-height:1.05;margin:1rem 0 .5rem}
.legal-texto h2{text-transform:uppercase;font-weight:900;font-size:clamp(1.15rem,3vw,1.45rem);margin:2rem 0 .6rem}
.legal-texto p,.legal-texto li{line-height:1.75;font-size:1.03rem}
.legal-texto p{margin:.7rem 0}
.legal-texto ul{margin:.5rem 0 1rem;padding-left:1.3rem}
.legal-atualizado{color:var(--dim);font-weight:700}
</style>
"""

CONTATO = '<a href="mailto:newskateboards@muse.ai">newskateboards@muse.ai</a>'


def pagina(slug, titulo, descricao, corpo):
    mig, mig_schema = migalhas([("Início", "/"), (titulo, None)])
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": titulo, "url": f"{BASE}/{slug}/",
         "inLanguage": "pt-BR", "description": descricao},
        mig_schema]}
    html = (cabecalho(f"{titulo} | Portal New Skateboards", descricao,
                      f"{BASE}/{slug}/", schema)
            + ESTILO + mig
            + f'<article class="legal-texto">{corpo}</article>' + rodape())
    gravar(slug, html)
    print(f"/{slug}/ gerada")


PRIVACIDADE = f"""
<h1>Política de privacidade</h1>
<p class="legal-atualizado">Última atualização: 31 de dezembro de 2026.</p>
<p>O Portal New Skateboards (portalnewskate.com.br) é o site da New
Skateboards, criada por Marcos Rodrigues de Lima, de São Paulo (SP). Esta
página explica, em linguagem simples, quais dados a gente coleta quando você
navega no Portal, para que eles servem e quais são os seus direitos. Se
ficar qualquer dúvida, fala com a gente pelo e-mail {CONTATO}.</p>

<h2>1. Dados que você envia nos formulários</h2>
<p>O Portal tem formulários para enviar sua manobra, cadastrar loja, projeto
ou professor no guia e cadastrar pista ou foto. Neles, você pode informar
nome, cidade, estado, e-mail, WhatsApp, Instagram, site e enviar vídeo ou
foto. Esses dados chegam para a nossa equipe pelo serviço FormSubmit e são
usados só para analisar o envio, responder você e, quando você autoriza no
próprio formulário, publicar o conteúdo no Portal com crédito.</p>
<p>A gente não vende seus dados pessoais para ninguém.</p>

<h2>2. Dados de navegação e Google Analytics</h2>
<p>Usamos o Google Analytics para entender, de forma agrupada, quantas
pessoas visitam o Portal, quais páginas são mais lidas e de onde vem o
tráfego. Para isso, o Google Analytics usa cookies e identificadores que
registram informações como páginas visitadas, tipo de aparelho e navegador e
localização aproximada. Esses dados servem para melhorar o Portal e não são
usados para identificar você pelo nome.</p>

<h2>3. Cookies e publicidade (Google AdSense)</h2>
<p>O Portal está se preparando para exibir anúncios do Google AdSense. Quando
os anúncios estiverem ativos, vale o seguinte:</p>
<ul>
<li>Fornecedores terceiros, incluindo o Google, usam cookies para exibir
anúncios com base nas suas visitas anteriores a este site ou a outros sites.</li>
<li>O uso de cookies de publicidade pelo Google permite que ele e seus
parceiros exibam anúncios para você com base nas suas visitas a este site
e/ou a outros sites na internet.</li>
<li>Você pode desativar a publicidade personalizada acessando as
<a href="https://adssettings.google.com" target="_blank" rel="noopener">Configurações de anúncios do Google</a>.
Também é possível desativar o uso de cookies de alguns fornecedores terceiros
para publicidade personalizada em
<a href="https://www.aboutads.info" target="_blank" rel="noopener">www.aboutads.info</a>.</li>
<li>Outros fornecedores ou redes de publicidade terceiros também podem usar
cookies para exibir anúncios neste site; se isso acontecer, esta política
será atualizada com os nomes e links dessas empresas.</li>
</ul>
<p>Você também pode bloquear ou apagar cookies nas configurações do seu
navegador. Sem cookies, o Portal continua funcionando normalmente.</p>

<h2>4. Serviços de terceiros</h2>
<p>Para o Portal funcionar, usamos serviços de outras empresas, que podem
tratar dados conforme as políticas delas: Google (Analytics, fontes e,
futuramente, anúncios do AdSense), FormSubmit (envio dos formulários) e
GitHub Pages (hospedagem do site). Links para redes sociais, lojas e outros
sites levam você para fora do Portal, e lá valem as regras de cada site.</p>

<h2>5. Por quanto tempo guardamos</h2>
<p>Dados de formulário ficam guardados pelo tempo necessário para analisar o
envio, manter o cadastro publicado (no caso de lojas, pistas e professores)
e cumprir obrigações legais. Vídeos e fotos publicados ficam no ar enquanto
o conteúdo fizer parte do Portal, salvo se você pedir a remoção.</p>

<h2>6. Seus direitos (LGPD)</h2>
<p>Pela Lei Geral de Proteção de Dados (Lei nº 13.709/2018), você pode pedir
a qualquer momento: confirmação e acesso aos seus dados, correção de dados
incompletos ou desatualizados, exclusão de dados pessoais, informação sobre
com quem compartilhamos e revogação de consentimento. É só escrever para
{CONTATO} que a gente responde e resolve.</p>

<h2>7. Crianças e adolescentes</h2>
<p>O Portal é um site de conteúdo sobre skate, aberto para todo mundo, mas
os formulários de envio e cadastro devem ser preenchidos por maiores de 18
anos ou com autorização de um responsável. Se você é responsável por uma
criança ou adolescente e quer remover algum dado ou conteúdo, chama a gente
no e-mail acima.</p>

<h2>8. Segurança</h2>
<p>O Portal roda com conexão segura (HTTPS) e a gente toma cuidado razoável
com os dados recebidos. Nenhum sistema é 100% à prova de falhas, mas se
acontecer algo relevante com os seus dados, você será avisado.</p>

<h2>9. Mudanças nesta política</h2>
<p>Se esta política mudar, a nova versão entra nesta mesma página, com a data
de atualização no topo. Mudança importante a gente anuncia no Portal.</p>

<h2>10. Contato</h2>
<p>Responsável pelo Portal: New Skateboards (Marcos Rodrigues de Lima), São
Paulo (SP). E-mail: {CONTATO}. Você também encontra a New no TikTok,
Facebook, YouTube e Instagram como @newskateboards.</p>
"""

TERMOS = f"""
<h1>Termos de uso</h1>
<p class="legal-atualizado">Última atualização: 31 de dezembro de 2026.</p>
<p>Bem-vindo ao Portal New Skateboards (portalnewskate.com.br), a casa do
skate brasileiro na internet, criada pela New Skateboards, de São Paulo
(SP). Ao navegar no Portal, você concorda com estes termos. Se não
concordar, é só não usar o site — sem ressentimento.</p>

<h2>1. O que é o Portal</h2>
<p>O Portal reúne notícias de skate, catálogo de pistas em todo o Brasil,
calendário de eventos, tutoriais de manobras, guia de lojas e espaço para a
comunidade enviar vídeos e cadastrar pistas, lojas e professores. O conteúdo
é gratuito e feito para fortalecer a cena do skate brasileiro.</p>

<h2>2. Informações do Portal</h2>
<p>A gente trabalha para manter notícias, pistas, eventos e resultados
corretos e atualizados, sempre com fonte e crédito quando o conteúdo vem de
terceiros. Mesmo assim, informações podem mudar sem aviso: pista pode fechar
para reforma, evento pode mudar de data, horário pode ser outro. Antes de
pegar a estrada, confirme no local ou com a organização. O Portal não se
responsabiliza por prejuízo causado por informação desatualizada de
terceiros.</p>

<h2>3. Skate é esporte de risco</h2>
<p>Andar de skate envolve risco de queda e lesão. Tutoriais e dicas do Portal
são orientação geral, não substituem acompanhamento de professor nem bom
senso. Use equipamento de proteção, respeite seu nível e as regras de cada
pista e espaço público. Você anda por sua conta e risco.</p>

<h2>4. Conteúdo que você envia</h2>
<p>Ao enviar vídeo, foto ou cadastro pelos formulários do Portal, você
declara que o conteúdo é seu ou que você tem autorização para enviar, e
autoriza a New Skateboards a publicar esse conteúdo no Portal e nas redes
@newskateboards, com crédito para você. Você continua dono do seu conteúdo;
a autorização é só para a gente poder mostrar. Se quiser remover algo seu do
ar, escreve para {CONTATO}.</p>
<p>Não envie conteúdo ofensivo, ilegal, de outra pessoa sem autorização ou
que coloque alguém em risco de propósito. A gente pode recusar ou remover
qualquer envio sem aviso.</p>

<h2>5. Cadastros de lojas, pistas e professores</h2>
<p>Quem cadastra loja, projeto, pista ou professor declara que os dados são
verdadeiros e que representa aquele negócio ou projeto. O cadastro no guia é
gratuito nesta fase de lançamento. A gente revisa antes de publicar e pode
corrigir, recusar ou remover cadastro com dado falso ou desatualizado.</p>

<h2>6. Direitos autorais</h2>
<p>Textos, marca, personagem e identidade visual da New Skateboards são
nossos. Fotos e imagens de terceiros aparecem com crédito e link da fonte, e
pertencem aos seus autores. Se você é autor de algo publicado aqui e quer
correção de crédito ou remoção, chama no e-mail {CONTATO} que a gente
resolve rápido.</p>

<h2>7. Links externos e anúncios</h2>
<p>O Portal tem links para redes sociais, lojas, transmissões oficiais e
outros sites. A gente não controla esses sites nem responde pelo conteúdo
deles. O Portal pode exibir anúncios (inclusive do Google AdSense) para se
manter no ar; anúncio não significa que a New recomenda aquele produto, e o
uso de cookies de publicidade está explicado na nossa
<a href="/privacidade/">Política de privacidade</a>.</p>

<h2>8. Uso aceitável</h2>
<p>Não vale usar o Portal para spam, fraude, coleta automatizada abusiva de
dados, tentar derrubar o site ou prejudicar outras pessoas. Quem fizer isso
pode ter o acesso e os cadastros removidos.</p>

<h2>9. Limitação de responsabilidade</h2>
<p>O Portal é oferecido "como está", sem garantia de funcionamento contínuo.
Na medida permitida pela lei brasileira, a New Skateboards não responde por
danos indiretos decorrentes do uso do site ou de sites de terceiros
linkados.</p>

<h2>10. Mudanças e lei aplicável</h2>
<p>Estes termos podem ser atualizados; a versão vigente é sempre a desta
página, com a data no topo. Vale a lei brasileira. Dúvida, reclamação ou
pedido: {CONTATO}.</p>
"""


def main():
    pagina("privacidade", "Política de privacidade",
           "Como o Portal New Skateboards trata seus dados: formulários, "
           "Google Analytics, cookies e publicidade do Google AdSense, "
           "seus direitos pela LGPD e contato.", PRIVACIDADE)
    pagina("termos", "Termos de uso",
           "Regras de uso do Portal New Skateboards: conteúdo, envios da "
           "comunidade, cadastros de lojas e pistas, direitos autorais e "
           "responsabilidades.", TERMOS)


if __name__ == "__main__":
    main()
