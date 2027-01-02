#!/usr/bin/env python3
"""Varredura de portais 01/01/2027 — seções que faltavam e valem implantar.

Ferramentas interativas (calculadora de tamanho, orçamento, checklist do
rolê, quiz de nível), plano de treino de 4 semanas, marcas brasileiras e
spots de rua (dados dos arquivos de pesquisa, só fonte verificável).
Texto próprio, nada copiado. Depois: gerar-sitemap.py.
"""
import importlib.util
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "conteudo", RAIZ / "scripts" / "gerar-paginas-conteudo.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
esc, cabecalho, rodape, migalhas, gravar, BASE = (
    C.esc, C.cabecalho, C.rodape, C.migalhas, C.gravar, C.BASE)

REL = """<h2>Continue no Portal</h2><p>
<a href="/ferramentas/">Ferramentas do skatista</a> ·
<a href="/plano-de-treino/">Plano de treino</a> ·
<a href="/marcas-brasileiras/">Marcas brasileiras</a> ·
<a href="/spots-de-rua/">Spots de rua</a> ·
<a href="/manobras/">Manobras passo a passo</a> ·
<a href="/pistas/">Pistas por cidade</a> ·
<a href="/lojas/">Lojas de skate</a></p>"""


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
            + f'<article class="conteudo-texto">{corpo}{C.faq_html(faq_lista)}{REL}</article>'
            + rodape())
    gravar(rel, html)
    print("ok", rel)


FERRAMENTAS_JS = """
<style>
.ferr{background:#0f1e3f;color:#fff;border-radius:14px;padding:18px;margin:18px 0}
.ferr h2{color:#f5c400;margin-top:0}
.ferr label{display:block;margin:10px 0 4px;font-weight:700}
.ferr select,.ferr input{width:100%;padding:12px;border-radius:10px;border:0;font-size:16px;box-sizing:border-box}
.ferr .resultado{background:#fff;color:#0f1e3f;border-radius:10px;padding:14px;margin-top:14px;font-size:17px}
.ferr .resultado strong{color:#b8860b}
.ferr .check{display:flex;gap:10px;align-items:center;background:rgba(255,255,255,.08);border-radius:10px;padding:12px;margin:8px 0;cursor:pointer}
.ferr .check input{width:22px;height:22px;flex:none}
.ferr .check.feito{opacity:.55;text-decoration:line-through}
</style>
<section class="ferr" id="calc-tamanho">
<h2>📏 Calculadora de tamanho do skate</h2>
<p>Responde três coisas e a gente indica shape, truck e roda pra começar sem errar.</p>
<label for="f-idade">Idade</label>
<select id="f-idade"><option value="crianca">Criança (até 10 anos)</option>
<option value="jovem">Jovem (11 a 15 anos)</option>
<option value="adulto" selected>Adulto (16+)</option></select>
<label for="f-pe">Número do tênis</label>
<select id="f-pe"><option value="p">Até 36</option><option value="m" selected>37 a 41</option>
<option value="g">42 ou mais</option></select>
<label for="f-estilo">Onde você vai andar mais?</label>
<select id="f-estilo"><option value="rua" selected>Rua / manobra (street)</option>
<option value="pista">Pista / bowl / transição</option>
<option value="passeio">Passeio / deslocamento</option></select>
<div class="resultado" id="f-tamanho-resultado" aria-live="polite"></div>
</section>
<section class="ferr" id="calc-orcamento">
<h2>💰 Calculadora de orçamento do primeiro skate</h2>
<p>Marca o que você precisa comprar e vê a faixa de preço realista no Brasil. É estimativa pra planejar, não preço de loja.</p>
<div id="f-itens"></div>
<div class="resultado" id="f-orcamento-resultado" aria-live="polite"></div>
</section>
<section class="ferr" id="checklist-role">
<h2>✅ Checklist do rolê</h2>
<p>Confere antes de sair de casa. Fica salvo neste aparelho.</p>
<div id="f-checklist"></div>
<div class="resultado" id="f-checklist-resultado" aria-live="polite"></div>
</section>
<section class="ferr" id="quiz-nivel">
<h2>🎯 Qual seu nível? O que treinar agora</h2>
<label for="f-nivel">O que você já faz com segurança?</label>
<select id="f-nivel">
<option value="0">Ainda não ando / só subo no skate</option>
<option value="1">Ando, empurro e freio</option>
<option value="2">Ollie parado e andando</option>
<option value="3">Ollie + shove-it / manual</option>
<option value="4">Kickflip ou heelflip</option>
<option value="5">Flip + grind/slide em borda</option>
</select>
<div class="resultado" id="f-nivel-resultado" aria-live="polite"></div>
</section>
<script>
(function(){
function tamanho(){
 var idade=document.getElementById('f-idade').value, pe=document.getElementById('f-pe').value,
     estilo=document.getElementById('f-estilo').value, shape, truck, roda, nota;
 if(idade==='crianca'){shape='7.0" a 7.5"';truck='129mm';roda='52mm';nota='Shape menor = criança consegue virar e levantar a frente. Proteção completa sempre.';}
 else if(idade==='jovem'){shape=pe==='g'?'8.0"':'7.75" a 8.0"';truck='139mm';roda='52 a 54mm';nota='Se o pé crescer, o próximo shape sobe junto.';}
 else{shape=pe==='p'?'7.75" a 8.0"':(pe==='m'?'8.0" a 8.25"':'8.25" a 8.5"');
      truck=pe==='g'?'149mm':'139 a 144mm';roda='52 a 54mm';
      nota='Ponto seguro pra maioria dos adultos: estável pra aprender, ainda vira manobra.';}
 if(estilo==='pista'&&idade==='adulto'){shape='8.25" a 8.75"';truck='149 a 159mm';roda='54 a 58mm';nota='Transição pede shape mais largo e roda maior pra manter velocidade na parede.';}
 if(estilo==='passeio'){roda='56 a 60mm macia';nota='Roda grande e macia passa no asfalto ruim sem travar. Pra passeio puro, considera um cruiser ou longboard.';}
 document.getElementById('f-tamanho-resultado').innerHTML=
  'Shape <strong>'+shape+'</strong> · Truck <strong>'+truck+'</strong> · Roda <strong>'+roda+'</strong><br>'+nota+
  '<br><a href="/qual-tamanho-de-skate-escolher/">Guia completo de tamanhos</a> · <a href="/lojas/">Onde comprar</a>';
}
['f-idade','f-pe','f-estilo'].forEach(function(id){document.getElementById(id).addEventListener('change',tamanho);});
tamanho();
var ITENS=[['Skate completo de marca nacional',350,650],['Capacete',120,280],
['Joelheira + cotoveleira + munhequeira',120,260],['Tênis de skate',250,550],
['Chave de skate (ferramenta)',40,90],['Rolamento reserva (jogo)',80,200]];
var box=document.getElementById('f-itens'), marcados=[true,true,true,false,false,false];
function orcamento(){
 var min=0,max=0;
 ITENS.forEach(function(it,i){if(marcados[i]){min+=it[1];max+=it[2];}});
 document.getElementById('f-orcamento-resultado').innerHTML=min?
  'Faixa estimada: <strong>R$ '+min.toLocaleString('pt-BR')+' a R$ '+max.toLocaleString('pt-BR')+'</strong><br>Preço varia por marca e loja — compara em <a href="/lojas/">lojas de skate</a> e vê <a href="/quanto-custa-montar-um-skate/">quanto custa montar</a>.'
  :'Marca pelo menos um item pra ver a faixa.';
}
ITENS.forEach(function(it,i){
 var l=document.createElement('label');l.className='check'+(marcados[i]?' feito':'');
 l.innerHTML='<input type="checkbox" '+(marcados[i]?'checked':'')+'> '+it[0]+' — R$ '+it[1]+' a R$ '+it[2];
 l.querySelector('input').addEventListener('change',function(e){marcados[i]=e.target.checked;l.classList.toggle('feito',marcados[i]);orcamento();});
 box.appendChild(l);});
orcamento();
var CHECK=['Skate (shape sem trinca, truck apertado)','Capacete e proteção','Tênis de skate','Água','Chave de skate','Celular carregado','Protetor solar (rolê de dia)','Pano pra secar a pista se chover'];
var cbox=document.getElementById('f-checklist'), salvo=[];
try{salvo=JSON.parse(localStorage.getItem('portal-checklist-role')||'[]');}catch(e){}
function checklist(){
 var feitos=salvo.filter(Boolean).length;
 document.getElementById('f-checklist-resultado').innerHTML=
  feitos===CHECK.length?'<strong>Tudo conferido. Só vai! 🛹</strong> Acha a pista em <a href="/pistas/">pistas por cidade</a>.'
  :feitos+' de '+CHECK.length+' itens conferidos.';
 try{localStorage.setItem('portal-checklist-role',JSON.stringify(salvo));}catch(e){}
}
CHECK.forEach(function(item,i){
 var l=document.createElement('label');l.className='check'+(salvo[i]?' feito':'');
 l.innerHTML='<input type="checkbox" '+(salvo[i]?'checked':'')+'> '+item;
 l.querySelector('input').addEventListener('change',function(e){salvo[i]=e.target.checked;l.classList.toggle('feito',salvo[i]);checklist();});
 cbox.appendChild(l);});
checklist();
var NIVEIS=[
 'Começa pelo básico que salva joelho: <a href="/manobras/andar-e-empurrar/">andar e empurrar</a>, frear e cair rolando. Depois o <a href="/plano-de-treino/">plano de treino de 4 semanas</a>.',
 'Hora do ollie: treina parado, depois andando devagar. Tutorial em <a href="/manobras/">manobras passo a passo</a> e progressão no <a href="/plano-de-treino/">plano de treino</a>.',
 'Adiciona shove-it e manual: são as manobras que destravam o controle do skate. Vê em <a href="/manobras/">manobras</a>.',
 'Kickflip é o próximo degrau — e ollie subindo meio-fio junto. Progressão completa em <a href="/manobras/kickflip/">kickflip passo a passo</a>.',
 'Borda e corrimão baixo: 50-50 e boardslide primeiro, com capacete. Tutoriais em <a href="/manobras/50-50/">50-50</a> e <a href="/manobras/boardslide/">boardslide</a>.',
 'Nível de competir: filiação, categorias e calendário em <a href="/carreira/">carreira do atleta</a> e <a href="/eventos/">eventos</a>. E manda sua manobra pra gente em <a href="/#envie">Envie sua manobra</a>.'];
function nivel(){
 document.getElementById('f-nivel-resultado').innerHTML=NIVEIS[+document.getElementById('f-nivel').value];
}
document.getElementById('f-nivel').addEventListener('change',nivel);nivel();
})();
</script>
"""


def main():
    pagina(
        "/ferramentas/",
        "Ferramentas do skatista — calculadora de tamanho, orçamento e checklist | Portal New Skateboards",
        "Calculadora de tamanho de shape, truck e roda, calculadora de orçamento do primeiro skate, checklist do rolê e quiz de nível com o que treinar agora.",
        "Ferramentas do skatista",
        "Quatro ferramentas rápidas e gratuitas: tamanho certo do skate, quanto separar pro primeiro rolê, checklist antes de sair e o que treinar conforme seu nível.",
        FERRAMENTAS_JS + """
<h2>Como usar</h2>
<p>A calculadora de tamanho cruza idade, número do tênis e onde você anda. O orçamento usa faixas realistas de marca nacional — preço fechado só na loja, e o Portal lista <a href="/lojas/">lojas de skate por cidade</a>. O checklist fica salvo no seu aparelho. O quiz aponta a próxima manobra na progressão certa, sem pular etapa e sem se machucar à toa.</p>
<p>Quer o detalhe completo? <a href="/qual-tamanho-de-skate-escolher/">Guia de tamanhos</a>, <a href="/quanto-custa-montar-um-skate/">quanto custa montar</a>, <a href="/equipamentos-de-protecao-para-skate/">proteção</a> e <a href="/plano-de-treino/">plano de treino de 4 semanas</a>.</p>""",
        [("Qual tamanho de shape para adulto iniciante?",
          "Entre 8.0 e 8.25 polegadas para a maioria dos pés adultos; pé 42 ou mais, 8.25 a 8.5. A calculadora acima ajusta por idade, tênis e estilo."),
         ("Quanto custa o primeiro skate com proteção?",
          "Um completo de marca nacional com capacete e proteções fica, em faixa estimada, entre R$ 590 e R$ 1.190. A calculadora de orçamento detalha item a item."),
         ("O checklist do rolê fica salvo?",
          "Sim, no seu próprio aparelho. Nada é enviado para servidor.")])

    pagina(
        "/plano-de-treino/",
        "Plano de treino de skate — 4 semanas do zero ao ollie | Portal New Skateboards",
        "Plano de treino de skate de 4 semanas para iniciante: equilíbrio, empurrar, frear, cair certo, ollie e primeiras manobras, sessão a sessão.",
        "Plano de treino: 4 semanas do zero ao ollie",
        "Três sessões por semana, 45 a 60 minutos, sempre com capacete. Progressão sem pular etapa: é assim que iniciante vira skatista sem virar paciente.",
        """
<h2>Semana 1 — Equilíbrio e controle</h2>
<p><strong>Sessão 1:</strong> subir e descer parado, achar sua base (regular ou goofy), empurrar devagar em chão liso. <strong>Sessão 2:</strong> <a href="/manobras/andar-e-empurrar/">andar e empurrar</a> com o pé no lugar certo, curvas largas inclinando o corpo. <strong>Sessão 3:</strong> frear com o pé e com o tail, parar onde você quer — não onde o skate quer.</p>
<h2>Semana 2 — Cair certo e andar de verdade</h2>
<p>Aprende a cair rolando e a sair correndo do skate antes de qualquer manobra: é a habilidade que protege todas as outras. Depois: empurrar forte, carvar, andar de fakie devagar e descer uma rampinha leve. Proteção completa, como no <a href="/equipamentos-de-protecao-para-skate/">guia de proteção</a>.</p>
<h2>Semana 3 — Ollie</h2>
<p>Primeiro o movimento parado, segurando numa grade se precisar: bater o tail, deslizar o pé da frente, nivelar. Depois andando devagar, depois sobre uma linha no chão, depois sobre um objeto baixo. Tutorial completo nas <a href="/manobras/">manobras passo a passo</a>. Travou? Volta um passo — ollie é coordenação, não força.</p>
<h2>Semana 4 — Primeiras manobras</h2>
<p>Shove-it parado e andando, manual curto, ollie subindo meio-fio baixo. Fecha a semana filmando uma linha simples: empurra, ollie, shove-it. Manda pra gente em <a href="/#envie">Envie sua manobra</a>.</p>
<h2>Regras do plano</h2>
<p>Dor aguda para a sessão — teimosia vira lesão. Chão molhado não é treino, é tombo. E escolinha com professor acelera tudo: procura em <a href="/escolas-de-skate/">escolas de skate</a> e <a href="/professores/">professores</a>. Pista perto de casa: <a href="/pistas/">pistas por cidade</a>. Antes de sair, confere o <a href="/ferramentas/">checklist do rolê</a>.</p>""",
        [("Quantas vezes por semana treinar skate?",
          "Para iniciante, três sessões de 45 a 60 minutos por semana evoluem mais que uma sessão longa e rara — e machucam menos."),
         ("Em quanto tempo aprendo ollie?",
          "Com a base das duas primeiras semanas, a maioria consegue os primeiros ollies andando na terceira ou quarta semana de treino regular."),
         ("Preciso de professor para começar?",
          "Não é obrigatório, mas acelera muito e ensina a cair certo. O Portal lista escolas e professores por cidade.")])

    dados = RAIZ / "data" / "varredura.json"
    extra = json.loads(dados.read_text(encoding="utf-8")) if dados.exists() else {}
    for chave in ("marcas", "spots"):
        if chave not in extra:
            print("sem dados ainda:", chave)
    if "marcas" in extra:
        pagina("/marcas-brasileiras/",
               "Marcas brasileiras de skate — shape, truck, roda, tênis e roupa | Portal New Skateboards",
               "Guia de marcas brasileiras de skate ativas: quem faz shape, truck, roda, tênis e roupa no Brasil, com site oficial de cada uma.",
               "Marcas brasileiras de skate",
               "Comprar de marca brasileira fortalece a cena e costuma custar menos que importado. Só entra aqui marca ativa, com canal oficial verificável.",
               extra["marcas"] + """
<h2>Como escolher</h2>
<p>Marca brasileira boa tem shape de maple ou marfim prensado direito, truck que não entorta e loja de skate vendendo. Compara na <a href="/lojas/">loja da sua cidade</a>, usa a <a href="/ferramentas/">calculadora de tamanho</a> e, se for o primeiro skate, lê <a href="/melhor-skate-para-iniciante/">melhor skate para iniciante</a>. Sua marca não está aqui? Cadastra pelo <a href="/#anuncie">Anuncie no Portal</a> — é grátis e a gente confere antes de publicar.</p>""",
               [("Marca brasileira de skate é boa?",
                 "Sim: as principais usam maple canadense ou marfim de qualidade, prensagem profissional e times de skatistas brasileiros. E custam menos que importado equivalente."),
                ("Onde comprar marca brasileira de skate?",
                 "Nas skateshops do país, físicas e online. O Portal lista lojas de skate por cidade e lojas online.")])
    if "spots" in extra:
        pagina("/spots-de-rua/",
               "Spots de rua famosos do skate brasileiro — praças, escadarias e bordas | Portal New Skateboards",
               "Os spots de rua mais famosos e históricos do skate no Brasil: onde ficam, o que tem pra andar e o respeito que cada pico pede.",
               "Spots de rua do skate brasileiro",
               "Antes da pista, o skate brasileiro nasceu na rua: praça, escadaria e borda. Estes são os picos históricos — com a regra de ouro: respeita o lugar, os moradores e quem chegou antes.",
               extra["spots"] + """
<h2>Regras de qualquer spot</h2>
<p>Spot não é pista: tem pedestre, morador e, em alguns lugares, proibição. Chega cumprimentando, não bloqueia passagem, leva seu lixo embora e, se pedirem pra sair, sai sem discutir — pico bom é pico que continua existindo. Pra treinar sem estresse, o mapa tem <a href="/pistas/">pistas por cidade</a> no Brasil inteiro.</p>""",
               [("Pode andar de skate em qualquer praça?",
                 "Depende da cidade e do local: algumas praças têm área liberada, outras têm proibição e fiscalização. Respeita a placa e o pedido de quem cuida do lugar."),
                ("Qual o spot de rua mais famoso do Brasil?",
                 "Praça XV, no Rio, e o Vale do Anhangabaú, em São Paulo, estão entre os mais históricos do skate brasileiro de rua.")])

if __name__ == "__main__":
    main()
