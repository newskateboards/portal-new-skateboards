'use strict';
const ABAS=[['inicio','Início'],['pistas','Mapa das pistas'],['noticias','Notícias'],['eventos','Próximos eventos'],['lojas','Lojas'],['guia','Guia'],['videos','Vídeos'],['envie','Envie sua manobra'],['anuncie','Anuncie no Portal'],['contato','Contato']];
const SEO={inicio:['Portal New Skateboards | Notícias de skate, pistas de skate e onde comprar','Notícias de skate todo dia e 1.766 pistas catalogadas em 791 cidades dos 27 estados.'],
pistas:['Pistas de skate no Brasil | Mapa das pistas — Portal New Skateboards','Encontre pistas de skate na sua cidade: 1.766 pistas catalogadas em 791 cidades dos 27 estados.'],
noticias:['Notícias de skate | Portal New Skateboards','Arquivo de notícias de skate brasileiro, das mais novas para as mais antigas.'],
eventos:['Campeonatos e eventos de skate | Portal New Skateboards','Calendário de campeonatos e eventos de skate com datas confirmadas pelas organizações.'],
lojas:['Onde comprar skate | Lojas de skate — Portal New Skateboards','As melhores lojas de skate do Brasil para montar seu skate, com link direto para o site oficial.'],
guia:['Como montar seu skate | Guia — Portal New Skateboards','Guia completo: shape, truck, rodas, rolamentos, lixa e tabela de tamanhos de shape.'],
videos:['Vídeos de skate todo dia | New Skateboards','Quedas julgadas pela dor, decisões questionáveis e skate raiz todos os dias nas redes da New.'],
envie:['Envie sua manobra | Portal New Skateboards','Manda o vídeo da sua manobra ou queda para a New Skateboards: os melhores entram nas páginas da New marcando você.'],
anuncie:['Anuncie no Portal | Cadastro gratuito — Portal New Skateboards','Loja, pista, projeto social, professor, marca ou evento de skate: cadastre grátis no guia do Portal New Skateboards e seja encontrado por skatistas da sua cidade.'],
contato:['Contato | Portal New Skateboards','Fale com a equipe do Portal New Skateboards e siga @newskateboards nas redes sociais.']};
const UFS=['AC','AL','AP','AM','BA','CE','DF','ES','GO','MA','MT','MS','MG','PA','PB','PR','PE','PI','RJ','RN','RS','RO','RR','SC','SP','SE','TO'];
const NOMES_UF={AC:'Acre',AL:'Alagoas',AP:'Amapá',AM:'Amazonas',BA:'Bahia',CE:'Ceará',DF:'Distrito Federal',ES:'Espírito Santo',GO:'Goiás',MA:'Maranhão',MT:'Mato Grosso',MS:'Mato Grosso do Sul',MG:'Minas Gerais',PA:'Pará',PB:'Paraíba',PR:'Paraná',PE:'Pernambuco',PI:'Piauí',RJ:'Rio de Janeiro',RN:'Rio Grande do Norte',RS:'Rio Grande do Sul',RO:'Rondônia',RR:'Roraima',SC:'Santa Catarina',SP:'São Paulo',SE:'Sergipe',TO:'Tocantins'};
let DADOS={}, noticiasVisiveis=13;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const norm=s=>String(s??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
/* Fluidez (01/01/2027): cada página baixa só a base que usa. A home usa o
   data/home.json leve (9 notícias, destaques, 4 lojas, próximos eventos);
   pistas/lojas/notícias completas só entram quando a seção é aberta. */
async function carregar(...nomes){
  const faltam=nomes.filter(n=>!DADOS[n]);
  await Promise.all(faltam.map(async nome=>{
    // notícias/home: no-cache revalida com o servidor (ETag) — navegador
    // nunca mostra arquivo velho; as demais bases seguem no cache normal.
    const fresco=(nome==='noticias'||nome==='home')?{cache:'no-cache'}:undefined;
    DADOS[nome]=await fetch(`data/${nome}.json`,fresco).then(r=>r.json());
    if(nome==='noticias')
      // ordem = entrada no Portal (addedAt), não data da fonte (publishedAt)
      DADOS.noticias.sort((a,b)=>String(b.addedAt||b.publishedAt||'').localeCompare(String(a.addedAt||a.publishedAt||''))||b.id-a.id);
  }));
  return DADOS;
}
function titulo(t,sub){return `<div class="titulo-secao"><h2>${esc(t)}</h2><div class="regua"></div>${sub?`<p>${esc(sub)}</p>`:''}</div>`}
// Notícia de portal usa FOTO REAL do assunto/local/modalidade (Marcos 30/12:
// capa tipográfica/editorial proibida). O adicionar-noticia.py exige foto
// real única com crédito; sem foto utilizável, a notícia não publica.
function temFotoNoticia(n){return n.imageUrl&&!n.imageUrl.startsWith('./blobs/')&&!n.imageUrl.includes('hero-skatepark')}
function fotoNoticia(n){return temFotoNoticia(n)?n.imageUrl:null}
function imagemNoticia(n){return temFotoNoticia(n)?`<img class="foto" src="${esc(n.imageUrl)}" alt="${esc(n.title)}" loading="lazy" style="object-position:${esc(n.imagePosition||'50% 50%')}">`:''}
// Data exibida = entrada no Portal (addedAt), nunca a data da fonte:
// notícia que entrou hoje não pode parecer velha (print do Marcos 30/12).
const MESES_LONGOS=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
function dataEntradaNoticia(n){
  const m=String(n.addedAt||'').match(/^(\d{4})-(\d{2})-(\d{2})/);
  if(!m) return n.publishedLabel||'Arquivo do Portal';
  const entrada=new Date(+m[1],+m[2]-1,+m[3]);
  const hoje=new Date(); hoje.setHours(0,0,0,0);
  const dias=Math.round((hoje-entrada)/86400000);
  const rotulo=`${+m[3]} de ${MESES_LONGOS[+m[2]-1]} de ${m[1]}`;
  if(dias===0) return `Hoje, ${rotulo}`;
  if(dias===1) return `Ontem, ${rotulo}`;
  return rotulo;
}
function creditoNoticia(n){const cred=n.imageCredit||n.sourceName;return `Foto: ${esc(cred)} · Fonte: ${esc(n.sourceName)}`}
const urlNoticia=n=>`/noticias/${norm(n.title).replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'').slice(0,80).replace(/-+$/,'')}-${n.id}/`;
function cardNoticia(n,destaque){
  return `<article class="card ${destaque?'destaque':''}"><a href="${urlNoticia(n)}">${imagemNoticia(n)}</a>
  <div class="card-corpo"><span class="linha-meta">${destaque?'<span class="badge">Destaque</span>':''}<span class="categoria">${esc(n.category)}</span><span class="data">🕐 ${esc(dataEntradaNoticia(n))}</span></span>
  <h3><a href="${urlNoticia(n)}">${esc(n.title)}</a></h3><p class="resumo">${esc(n.summary)}</p>
  <p class="credito">${creditoNoticia(n)}</p><p class="btn-centro"><a class="btn" href="${urlNoticia(n)}">Leia mais${destaque?' ›':''}</a></p></div></article>`;
}
const slugPista=s=>norm(s).replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'')||'pista';
function urlPista(p){return `/pistas/${p.uf.toLowerCase()}/${slugPista(p.city)}/${slugPista(p.name)}/`}
function cardPista(p){
  const q=encodeURIComponent([p.name,p.address,p.city,p.uf,'Brasil'].filter(Boolean).join(', '));
  return `<article class="card"><a href="${urlPista(p)}"><div class="foto-wrap"><img class="foto" src="${esc(p.photo||'assets/hero-skatepark.jpg')}" alt="${esc(p.name)}" loading="lazy"><span class="badge badge-tipo selo-tipo-foto">${esc(p.type)}</span><span class="selo-foto selo-foto-canto">${p.photoIllustrative?'Foto ilustrativa':'Foto da pista'}</span></div></a>
  <div class="card-corpo">
  <h3><a href="${urlPista(p)}">${esc(p.name)}</a></h3><p class="cidade">📍 ${esc(p.city)} · ${esc(p.uf)}</p>
  <p class="resumo">${esc(p.address||'Endereço a conferir no mapa')}</p>${p.note?`<p class="resumo">${esc(p.note)}</p>`:''}
  ${p.photoCredit?`<p class="credito">Foto: ${p.photoCreditUrl?`<a href="${esc(p.photoCreditUrl)}" target="_blank" rel="noopener">${esc(p.photoCredit)}</a>`:esc(p.photoCredit)}</p>`:''}
  <div class="botoes-pista"><a class="btn" href="${urlPista(p)}">Ver a pista ›</a><a class="btn btn-branco" target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&query=${q}">Abrir no mapa</a>
  <a class="btn btn-branco" target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&destination=${q}">Como chegar</a></div></div></article>`;
}
function cardLoja(l){
  const accent=!l.accent||l.accent.toLowerCase()==='#fff'||l.accent.toLowerCase()==='#ffffff'?'var(--navy)':l.accent;
  return `<article class="card card-loja"><div class="card-corpo">
  <h3 class="loja-nome"><a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.name)}</a></h3><div class="accent" style="background:${esc(accent)}"></div>
  ${l.tagline?`<p class="tagline">“${esc(l.tagline)}”</p>`:''}${l.specialty?`<p class="resumo">${esc(l.specialty)}</p>`:''}
  ${l.base?`<p class="data">📍 ${esc(l.base)}</p>`:''}
  <p class="btn-centro"><a class="btn" href="${esc(l.url)}" target="_blank" rel="noopener">🛍 Ir para a loja</a>${l.instagram&&l.instagram!==l.url?` <a class="btn btn-outline" href="${esc(l.instagram)}" target="_blank" rel="noopener">Instagram</a>`:''}</p></div></article>`;
}
function cardAnuncio(l){
  const accent=!l.accent||l.accent.toLowerCase()==='#fff'||l.accent.toLowerCase()==='#ffffff'?'var(--navy)':l.accent;
  return `<article class="card card-loja card-anuncio"><div class="card-corpo">
  <span class="linha-meta"><span class="badge badge-anuncio">Anúncio</span><span class="categoria">Loja de skate</span></span>
  <h3 class="loja-nome"><a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.name)}</a></h3><div class="accent" style="background:${esc(accent)}"></div>
  ${l.tagline?`<p class="tagline">“${esc(l.tagline)}”</p>`:''}${l.specialty?`<p class="resumo">${esc(l.specialty)}</p>`:''}
  ${l.base?`<p class="data">📍 ${esc(l.base)}</p>`:''}
  <p class="btn-centro"><a class="btn" href="${esc(l.url)}" target="_blank" rel="noopener">Ver anúncio ›</a></p></div></article>`;
}
const MESES=['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'];
function dataEvento(e){if(!e.start)return 'Data a confirmar';const i=new Date(e.start+'T12:00:00'),f=new Date((e.end||e.start)+'T12:00:00');
 if(e.start===(e.end||e.start))return `${i.getDate()} ${MESES[i.getMonth()]} ${i.getFullYear()}`;
 if(i.getMonth()===f.getMonth())return `${i.getDate()}–${f.getDate()} ${MESES[i.getMonth()]} ${i.getFullYear()}`;
 return `${i.getDate()} ${MESES[i.getMonth()]} – ${f.getDate()} ${MESES[f.getMonth()]} ${f.getFullYear()}`;}
function eventosFuturos(eventos){const hoje=new Date();hoje.setHours(0,0,0,0);
 return eventos.filter(e=>!e.end||new Date(e.end+'T23:59:59')>=hoje)
  .sort((a,b)=>(a.start||'9999').localeCompare(b.start||'9999'));}
function eventosPassados(eventos){const hoje=new Date();hoje.setHours(0,0,0,0);
 return eventos.filter(e=>e.end&&new Date(e.end+'T23:59:59')<hoje)
  .sort((a,b)=>b.end.localeCompare(a.end));}
/* ===== transmissões ao vivo oficiais (embed do canal organizador) =====
   Regra: só embed oficial YouTube/Twitch do organizador. Sem live, sem player. */
function liveEmbedUrl(e){const l=e.live;if(!l||!l.embedId)return null;
 if(l.platform==='youtube'&&/^[\w-]{6,20}$/.test(l.embedId))return `https://www.youtube-nocookie.com/embed/${l.embedId}?rel=0`;
 if(l.platform==='twitch'&&/^[\w-]{2,40}$/.test(l.embedId))return `https://player.twitch.tv/?channel=${l.embedId}&parent=portalnewskate.com.br&parent=www.portalnewskate.com.br`;
 return null;}
function eventoAoVivo(e,agora=new Date()){const l=e.live;if(!l||!liveEmbedUrl(e))return false;
 if(l.status==='ao-vivo')return true;
 if(l.status!=='programada'||!l.startsAt)return false;
 const ini=new Date(l.startsAt),fim=l.endsAt?new Date(l.endsAt):new Date(ini.getTime()+12*3600e3);
 return agora>=ini&&agora<=fim;}
function faixaLive(eventos){const e=eventos.find(x=>eventoAoVivo(x));if(!e)return '';
 const l=e.live;
 return `<section class="faixa faixa-live" id="ao-vivo" aria-label="Transmissão ao vivo"><div class="live-cab"><span class="badge-live">● AO VIVO AGORA</span>
 <h2>${esc(e.title)}</h2><p>${esc(dataEvento(e))} · ${esc(e.place)} · ${esc(e.city)}${e.uf?' · '+esc(e.uf):''}</p></div>
 <div class="live-player"><iframe src="${esc(liveEmbedUrl(e))}" title="Transmissão oficial — ${esc(e.title)}" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
 <p class="live-credito">Transmissão oficial de <strong>${esc(l.channelName||e.sourceName)}</strong> — o player é do canal organizador.
 ${l.watchUrl?`<a href="${esc(l.watchUrl)}" target="_blank" rel="noopener">Assistir no canal oficial ›</a>`:''}
 ${e.slug?` · <a href="/eventos/${esc(e.slug)}/">Página do evento</a>`:''}</p></section>`;}
function linhaLive(e){const l=e.live;if(!l)return '';
 if(eventoAoVivo(e))return `<div class="resumo live-linha"><span class="badge-live">● AO VIVO</span> transmissão oficial de ${esc(l.channelName||e.sourceName)} rolando agora${e.slug?` — <a href="/eventos/${esc(e.slug)}/">assistir aqui</a>`:''}</div>`;
 if(l.status==='programada')return `<div class="resumo live-linha">📺 Transmissão oficial aqui no dia do evento${l.channelName?` · canal: ${esc(l.channelName)}`:''}${e.slug?` — <a href="/eventos/${esc(e.slug)}/">onde assistir</a>`:''}</div>`;
 return '';}
function listaEventos(eventos){return `<div class="lista">${eventos.map(e=>`<div class="lista-item"><span class="evento-data">📅 ${esc(dataEvento(e))}</span><div><strong>${e.slug?`<a href="/eventos/${esc(e.slug)}/">${esc(e.title)}</a>`:esc(e.title)}</strong> <span class="badge badge-evento">${esc(e.category||'Evento')}</span><div class="resumo">📍 ${esc(e.place)} · ${esc(e.city)}${e.uf?' · '+esc(e.uf):''}</div>${e.note?`<div class="resumo">${esc(e.note)}</div>`:''}${linhaLive(e)}${e.sourceUrl?`<div class="credito">Fonte: <a href="${esc(e.sourceUrl)}" target="_blank" rel="noopener">${esc(e.sourceName||'organização')}</a></div>`:''}</div></div>`).join('')}</div>`}

async function paginaInicio(){
  const d=(await carregar('home')).home;
  const destaques=d.pistas;
  return `<nav class="atalhos" aria-label="Atalhos do Portal">
  <a class="atalho" href="#pistas"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg><span>Pistas</span></a>
  <a class="atalho" href="/escolas-de-skate/"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 1 8l11 5 9-4.1V15h2V8L12 3zM5 11.6V16c0 1.7 3.1 3 7 3s7-1.3 7-3v-4.4l-7 3.2-7-3.2z"/></svg><span>Escolas</span></a>
  <a class="atalho" href="#lojas"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 4H4L2 10h20L20 4zM4 12v8h16v-8a3.5 3.5 0 0 1-6 0 3.5 3.5 0 0 1-4 0 3.5 3.5 0 0 1-6 0zm4 6v-4h8v4H8z"/></svg><span>Lojas</span></a>
  <a class="atalho" href="/noticias/"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 4H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zM8 18H5v-2h3v2zm0-4H5v-2h3v2zm0-4H5V8h3v2zm11 8h-8v-2h8v2zm0-4h-8v-2h8v2zm0-4h-8V8h8v2z"/></svg><span>Notícias</span></a>
  <a class="atalho" href="/eventos/"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 3h-1V1h-2v2H8V1H6v2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V5a2 2 0 0 0-2-2zm0 16H5V9h14v10zM7 11h3v3H7v-3zm5 0h3v3h-3v-3z"/></svg><span>Eventos</span></a>
  </nav>
  ${faixaLive(d.eventos)}
  ${titulo('Notícias de skate','As matérias mais recentes do arquivo do Portal')}
  ${d.noticias[0]?cardNoticia(d.noticias[0],true):''}
  <div class="grade grade-4">${d.noticias.slice(1,9).map(n=>cardNoticia(n)).join('')}</div>
  <p class="centro"><a class="btn btn-branco" href="/noticias/">Ver todas as notícias de skate ›</a></p>
  ${titulo('Pistas de skate em destaque','Pistas de skate pelo Brasil inteiro')}
  <div class="grade grade-3">${destaques.map(cardPista).join('')}</div>
  <p class="centro"><a class="btn" href="#pistas">Mapa de pistas de skate do Brasil ›</a></p>
  <h3 class="centro">Pistas de skate por estado</h3>
  <div class="chips">${UFS.map(u=>`<a class="chip" href="#pistas?uf=${u}">${NOMES_UF[u]} <span class="uf">${u}</span></a>`).join('')}</div>
  ${titulo('Campeonatos e eventos de skate','Só entram datas confirmadas pelas organizações')}
  ${listaEventos(eventosFuturos(d.eventos).slice(0,4))}
  <p class="centro"><a class="btn" href="#eventos">Calendário de campeonatos completo ›</a></p>
  ${titulo('Onde comprar skate','Lojas especializadas para montar seu skate')}
  <div class="grade grade-4">${d.lojas.slice(0,4).map(cardLoja).join('')}</div>
  <p class="centro"><a class="btn" href="#lojas">Todas as lojas de skate ›</a></p>
  ${titulo('Aprenda skate','Tutoriais de manobras, guia de montagem, professores e resultados de campeonatos')}
  <div class="grade grade-4">
  <article class="card"><div class="card-corpo"><span class="badge">Tutorial</span><h3><a href="/manobras/">Como fazer manobras</a></h3><p class="resumo">Do ollie ao 360 flip: passo a passo, erros comuns e treino seguro, na ordem certa.</p><p class="btn-centro"><a class="btn" href="/manobras/">Aprender manobras ›</a></p></div></article>
  <article class="card"><div class="card-corpo"><span class="badge">Guia</span><h3><a href="/guia-montar-skate/">Como montar seu skate</a></h3><p class="resumo">Shape, truck, rodas e rolamentos no tamanho certo, com preços reais em R$.</p><p class="btn-centro"><a class="btn" href="/guia-montar-skate/">Montar certo ›</a></p></div></article>
  <article class="card"><div class="card-corpo"><span class="badge">Aulas</span><h3><a href="/professores/">Professores e escolinhas</a></h3><p class="resumo">Aprende com quem sabe na sua cidade — ou cadastra suas aulas grátis.</p><p class="btn-centro"><a class="btn" href="/professores/">Ver professores ›</a></p></div></article>
  <article class="card"><div class="card-corpo"><span class="badge">Pódios</span><h3><a href="/resultados/">Resultados de campeonatos</a></h3><p class="resumo">Pódios confirmados de SLS, STU, Mundial e Tampa Pro, com fonte oficial.</p><p class="btn-centro"><a class="btn" href="/resultados/">Ver resultados ›</a></p></div></article>
  </div>
  <section class="faixa"><img class="personagem-faixa" loading="lazy" decoding="async" src="assets/personagem-videos.webp" alt="Juiz da New Skateboards espantado julgando uma queda">
  <div><h2>Vídeos de skate todo dia</h2><p>O juiz julga as quedas pela dor e as decisões mais questionáveis do skate, todos os dias nas redes da New.</p>
  <p class="faixa-botoes"><a class="btn btn-amarelo" href="#videos">▶ Assistir agora</a>
  <a class="btn btn-outline" href="#envie">🛹 Envie sua manobra</a>
  <a class="btn btn-outline" href="https://facebook.com/newskateboards" target="_blank" rel="noopener">Facebook</a>
  <a class="btn btn-outline" href="https://www.instagram.com/newskateboards" target="_blank" rel="noopener">Instagram</a>
  <a class="btn btn-outline" href="https://www.tiktok.com/@newskateboards" target="_blank" rel="noopener">TikTok</a>
  <a class="btn btn-outline" href="https://www.youtube.com/@newskateboards" target="_blank" rel="noopener">YouTube</a></p></div></section>`;
}
async function paginaNoticias(){
  const d=await carregar('noticias'); const visiveis=d.noticias.slice(0,noticiasVisiveis);
  return `${titulo('Notícias de skate','Arquivo completo do Portal: as matérias novas entram no topo e as antigas continuam aqui')}
  <p class="aviso-idioma centro">As notícias são publicadas em português, a língua da cena brasileira. A interface do Portal está no seu idioma.</p>
  <p class="centro"><button class="btn" id="btn-atualizar">↻ Atualizar notícias</button> <span class="data">Atualizado de hora em hora · ${d.noticias.length} matérias no arquivo</span></p>
  ${visiveis[0]?cardNoticia(visiveis[0],true):''}
  <div class="grade grade-3">${visiveis.slice(1).map(n=>cardNoticia(n)).join('')}</div>
  ${noticiasVisiveis<d.noticias.length?`<p class="centro"><button class="btn" id="btn-mais-noticias">Ver notícias mais antigas (${d.noticias.length-noticiasVisiveis})</button></p>`
  :`<p class="centro data">Você viu o arquivo inteiro: ${d.noticias.length} matérias</p>`}`;
}
async function paginaMateria(id){
  const d=await carregar('noticias'); const n=d.noticias.find(x=>x.id===Number(id));
  if(!n) return `${titulo('Matéria não encontrada')}<p class="centro"><a class="btn" href="#noticias">Voltar para as notícias</a></p>`;
  document.title=n.title+' | Portal New Skateboards';
  const rel=d.noticias.filter(x=>x.id!==n.id).slice(0,3);
  const corpo=(n.body||n.summary).split(/\n\s*\n/).map(p=>`<p>${esc(p)}</p>`).join('');
  return `<article class="artigo"><p class="data"><a href="#inicio">Início</a> › <a href="/noticias/">Notícias</a> › ${esc(n.category)}</p>
  <p><a href="#noticias">← Voltar</a></p><span class="badge">${esc(n.category)}</span>
  <p class="data">🕐 Publicado no Portal: ${esc(dataEntradaNoticia(n))}</p><p class="data">Fonte: ${esc(n.sourceName)}${n.publishedLabel?` · publicada na fonte em ${esc(n.publishedLabel)}`:''}</p>
  <p class="aviso-idioma">As notícias são publicadas em português, a língua da cena brasileira. A interface do Portal está no seu idioma.</p>
  <h1>${esc(n.title)}</h1><p class="resumo"><strong>${esc(n.summary)}</strong></p>
  ${imagemNoticia(n)}<p class="credito">${creditoNoticia(n)}</p>
  ${corpo}
  <div class="caixa-fonte"><p>Matéria do Portal New Skateboards, apurada a partir de ${esc(n.sourceName)}.</p>
  <a class="btn" href="${esc(n.sourceUrl)}" target="_blank" rel="noopener">Ver na fonte</a></div>
  <p><a href="#noticias">← Voltar para as notícias</a></p></article>
  ${titulo('Mais notícias de skate')}<div class="grade grade-3">${rel.map(x=>cardNoticia(x)).join('')}</div>`;
}
async function paginaPistas(params){
  const d=await carregar('pistas');
  const q=params.get('q')||'', uf=params.get('uf')||'', tipo=params.get('tipo')||'';
  const fotoPista=params.get('foto')==='1', nomeFoto=params.get('nome')||'', cidadeFoto=params.get('cidade')||'', ufFoto=params.get('ufpista')||'';
  const tipos=[...new Set(d.pistas.map(p=>p.type))].sort();
  const filtradas=d.pistas.filter(p=>(!uf||p.uf===uf)&&(!tipo||p.type===tipo)&&(!q||norm([p.name,p.city,p.uf,p.address].join(' ')).includes(norm(q))));
  const contagem=u=>d.pistas.filter(p=>p.uf===u).length;
  return `${titulo(uf?`Pistas de skate em ${NOMES_UF[uf]||uf} (${uf})`:'Mapa de pistas de skate do Brasil','1.766 pistas catalogadas em 791 cidades dos 27 estados')}
  <div class="chips"><a class="chip ${!uf?'ativa':''}" href="#pistas">Brasil todo</a>${UFS.map(u=>`<a class="chip ${uf===u?'ativa':''}" href="#pistas?uf=${u}">${NOMES_UF[u]} <span class="uf">${u}</span></a>`).join('')}</div>
  <form class="filtros" id="form-pistas"><input name="q" value="${esc(q)}" placeholder="Buscar por pista, cidade ou endereço" aria-label="Buscar pista">
  <select name="uf" aria-label="Estado"><option value="">Todos os estados</option>${UFS.map(u=>`<option value="${u}" ${uf===u?'selected':''}>${NOMES_UF[u]} (${u}) — ${contagem(u)}</option>`).join('')}</select>
  <select name="tipo" aria-label="Tipo de pista"><option value="">Todos os tipos</option>${tipos.map(t=>`<option ${tipo===t?'selected':''}>${esc(t)}</option>`).join('')}</select></form>
  <p class="centro contador">${filtradas.length} pistas de skate encontradas</p>
  <p class="centro"><a class="btn btn-cadastrar" href="#pistas" data-rolar="cadastro-pista">+ Cadastrar a pista da sua cidade</a></p>
  ${filtradas.length?`<div class="grade grade-3">${filtradas.map(cardPista).join('')}</div>`:'<p class="centro">Nenhuma pista encontrada com esses filtros. Tenta outra cidade ou estado.</p>'}
  <section class="cadastro" id="cadastro-pista"><p class="categoria">+ Comunidade</p><h2>${fotoPista?'Manda a foto dessa pista':'Cadastre a pista da sua cidade'}</h2><p class="resumo">${fotoPista?`Tem foto real da <strong>${esc(nomeFoto)}</strong> (${esc(cidadeFoto)}/${esc(ufFoto)})? Anexa aqui: a gente confere, credita você e troca a foto ilustrativa pela sua.`:'Indica a pista que falta no mapa — ou manda a foto real de uma pista que ainda está com foto ilustrativa.'}</p>
  ${params.get('enviada')==='1'?'<p class="resumo"><strong>Recebido!</strong> Obrigado por fortalecer a cena — a gente confere e publica com crédito.</p>':''}
  <div class="cadastro-grid"><img class="cadastro-mascote" src="assets/personagem-cadastro-pista.webp" alt="Juiz da New Skateboards rindo e convidando a cadastrar sua pista"><div>
  <form class="form" id="form-cadastro-pista" action="https://formsubmit.co/2dcecad32812f257c5c5c2d5255005e1" method="POST" enctype="multipart/form-data">
  <input type="hidden" name="_subject" id="cadastro-assunto" value="Cadastro de pista — Portal">
  <input type="hidden" name="_next" value="https://portalnewskate.com.br/#pistas?enviada=1">
  <input type="hidden" name="_template" value="table">
  <label>Nome da pista *<input name="nome" required value="${esc(nomeFoto)}"></label>
  <label>Cidade *<input name="cidade" required value="${esc(cidadeFoto)}"></label>
  <label>Estado (UF) *<select name="uf" required><option value="">Selecione</option>${UFS.map(u=>`<option ${u===ufFoto?'selected':''}>${u}</option>`).join('')}</select></label>
  <label>Endereço / bairro<input name="endereco"></label>
  <label>Tipo<select name="tipo">${['Street','Bowl','Park','Street+Bowl','Vert','Mini ramp','DIY-Street','Indoor'].map(t=>`<option>${t}</option>`).join('')}</select></label>
  <label>Seu nome / @ (para o crédito da foto)<input name="seunome" placeholder="Ex.: @seuinstagram"></label>
  <label>Foto real da pista (até 10 MB)<input type="file" name="attachment" id="cadastro-foto" accept="image/*"></label>
  <label>Descrição<textarea name="descricao" rows="3" placeholder="${fotoPista?'Conta quando tirou a foto e qualquer detalhe da pista…':''}"></textarea></label>
  <label class="check-autorizacao"><input type="checkbox" name="autorizacao_foto" value="Autorizo o Portal New Skateboards a publicar a foto enviada, com crédito ao meu nome/@" required> Autorizo o Portal a publicar a foto que eu enviar, com crédito ao meu nome/@. A foto é minha ou tenho direito de enviá-la. *</label>
  <button class="btn" type="submit">${fotoPista?'Enviar foto da pista':'Cadastrar pista'}</button><p id="cadastro-msg" role="status"></p></form></div></div></section>`;
}
async function paginaEventos(params){const d=await carregar('eventos');
 const futuros=eventosFuturos(d.eventos),passados=eventosPassados(d.eventos);
 const cats=[...new Set(futuros.map(e=>e.category).filter(Boolean))];
 const cat=params&&params.get('cat')||'';
 const lista=cat?futuros.filter(e=>e.category===cat):futuros;
 const prox=futuros.find(e=>e.start);
 let contagem='';
 if(prox){const hoje=new Date();hoje.setHours(0,0,0,0);
  const dias=Math.round((new Date(prox.start+'T00:00:00')-hoje)/86400000);
  contagem=`<section class="faixa faixa-evento"><div><p class="categoria">⏳ Próximo evento</p><h2>${esc(prox.title)}</h2><p>${esc(dataEvento(prox))} · ${esc(prox.city)}${prox.uf?' · '+esc(prox.uf):''}</p><p class="contagem-evento">${dias<=0?'É hoje!':dias===1?'Falta 1 dia':'Faltam '+dias+' dias'}</p></div></section>`;}
 const live=faixaLive(d.eventos);
 return `${titulo('Campeonatos e eventos de skate','Só entram datas confirmadas pelas organizações · calendário atualizado toda semana')}
 ${live||contagem}
 <div class="chips"><a class="chip ${!cat?'ativa':''}" href="#eventos">Todos</a>${cats.map(c=>`<a class="chip ${cat===c?'ativa':''}" href="#eventos?cat=${encodeURIComponent(c)}">${esc(c)}</a>`).join('')}</div>
 <p class="centro contador">${lista.length} eventos confirmados</p>
 ${lista.length?listaEventos(lista):'<p class="centro">Nenhum evento confirmado nessa categoria por enquanto.</p>'}
 ${passados.length?`${titulo('Já rolou')}${listaEventos(passados.slice(0,6))}`:''}
 <div class="caixa-fonte centro"><h3>Organiza um campeonato ou encontro?</h3><p>Divulga seu evento no Portal e lota a pista.</p><a class="btn" href="#anuncie">Anunciar evento grátis</a></div>`}
async function paginaLojas(params){const d=await carregar('lojas');params=params||new URLSearchParams();
 const q=params.get('q')||'',uf=params.get('uf')||'';
 const filtradas=d.lojas.filter(l=>(!uf||l.uf===uf)&&(!q||norm([l.name,l.cidade,l.uf,l.base,l.specialty].join(' ')).includes(norm(q))));
 const contagem=u=>d.lojas.filter(l=>l.uf===u).length;
 return `${titulo('Onde comprar skate','Lojas de skate de todo o Brasil, cidade por cidade, com link direto para o site ou Instagram oficial de cada uma')}
 <div class="chips"><a class="chip ${!uf?'ativa':''}" href="#lojas">Brasil todo</a>${UFS.filter(u=>contagem(u)).map(u=>`<a class="chip ${uf===u?'ativa':''}" href="#lojas?uf=${u}">${NOMES_UF[u]} <span class="uf">${u}</span></a>`).join('')}</div>
 <form class="filtros" id="form-lojas"><input name="q" value="${esc(q)}" placeholder="Buscar por loja, cidade ou bairro" aria-label="Buscar loja">
 <select name="uf" aria-label="Estado"><option value="">Todos os estados</option>${UFS.filter(u=>contagem(u)).map(u=>`<option value="${u}" ${uf===u?'selected':''}>${NOMES_UF[u]} (${u}) — ${contagem(u)}</option>`).join('')}</select></form>
 <p class="centro contador">${filtradas.length} lojas de skate encontradas</p>
 ${filtradas.length?`<div class="grade grade-3">${filtradas.map(cardLoja).join('')}</div>`:'<p class="centro">Nenhuma loja encontrada com esses filtros. Tenta outra cidade ou estado — ou cadastra a loja da sua cidade no Anuncie.</p>'}
 <div class="caixa-fonte centro"><h3>Antes de comprar, monta certo</h3><p>Vê o guia de como montar seu skate antes de fechar o carrinho.</p><a class="btn" href="#guia">Ver o guia</a> <a class="btn btn-outline" href="/lojas/">Lojas por cidade ›</a></div>`}
function paginaGuia(){
  const cards=[['1 · Shape — a alma do skate','É a tábua onde você pisa. Para street, os tamanhos mais usados vão de 8.0" a 8.5": shape menor gira mais fácil nas manobras técnicas; maior dá mais estabilidade para corrimão, gap e bowl. Maple canadense é o mais resistente e com melhor pop; marfim nacional é o custo-benefício de quem está começando. Criança e iniciante de pé pequeno: 7.5" a 7.75" facilita muito o aprendizado.'],
  ['2 · Truck — o eixo que vira','O truck precisa ter a mesma largura do shape: shape 8.0" pede truck 139mm (5.25"); 8.25" pede 144–149mm; 8.5" pede 149–159mm. Truck low deixa o skate mais perto do chão e o pop mais rápido; high dá espaço para roda maior sem travar (wheel bite). Não economize aqui: truck bom dura anos e atravessa vários shapes.'],
  ['3 · Rodas — tamanho e dureza','Street: 52–54mm e dureza 99A–101A (dura, desliza no slide e não gruda). Bowl e park: 54–58mm. Para rolê na rua esburacada e cruiser: 56mm+ e dureza 78A–90A (macia, absorve o asfalto). Roda maior anda mais rápido e passa por cima de pedra; menor acelera o pop e o giro.'],
  ['4 · Rolamento — o que faz andar','São 8 rolamentos (2 por roda). ABEC 5 já resolve para começar; ABEC 7 e 9 giram mais livres. Mais importante que o número: rolamento limpo e com espaçador dura o dobro. Se o skate não anda, quase nunca é a roda — é rolamento sujo ou truck apertado demais.'],
  ['5 · Lixa, parafusos e montagem','Lixa emborrachada dá mais grip para manobra; lixa comum é mais barata e dura bem. Parafuso de base: 7/8" para montar sem pad, 1" se usar pad elevador. Aperte o truck até a roda girar livre sem folga lateral, e a porca central (kingpin) no seu gosto: truck solto vira fácil, apertado dá estabilidade em velocidade.'],
  ['Completo ou montado peça por peça?','Começando do zero e com orçamento apertado: skate completo de loja especializada já vem equilibrado e sai mais barato. Já sabe seu tamanho e estilo: montar peça por peça entrega um skate muito superior pelo mesmo dinheiro. Fuja de skate de supermercado e loja de brinquedo — shape sem pop e roda de plástico ensinam o corpo errado e desanimam qualquer iniciante.']];
  const tabela=[['7.5" – 7.75"','Crianças e iniciantes de pé pequeno','Aprendizado e manobras técnicas'],['8.0"','O tamanho mais popular do street','Street técnico, flip tricks'],['8.25"','Equilíbrio entre giro e estabilidade','Street completo, corrimão e gap'],['8.5"','Skatistas maiores ou de park/bowl','Bowl, transição e velocidade'],['8.75"+','Old school e pool riders','Pool, bowl grande e cruiser']];
  const faq=[['Onde comprar skate no Brasil?','Nas lojas especializadas indicadas no Portal New Skateboards — Virtual Skate Shop, Skate dos Sonhos, Blunt, Maze, Your ID, Drop Dead, Retta, Urban Sports, QIX, CB Skate Shop e Wood — todas com site oficial verificado e envio para todo o Brasil. Fuja de skate de supermercado e loja de brinquedo: shape sem pop e roda de plástico ensinam o corpo errado.'],
  ['Como montar um skate para iniciante?','Para começar no street: shape 8.0" a 8.25", truck da mesma largura do shape (139mm para shape 8.0"), rodas 52–54mm com dureza 99A–101A, rolamentos ABEC 5 ou superior e lixa emborrachada. O guia completo do portal explica cada peça e a tabela de tamanhos de shape.'],
  ['Qual o tamanho de shape ideal para mim?','Crianças e iniciantes de pé pequeno: 7.5" a 7.75". Street técnico, o mais popular: 8.0". Equilíbrio entre giro e estabilidade: 8.25". Bowl, park e skatistas maiores: 8.5" ou mais. Shape menor gira mais fácil nas manobras; maior dá mais estabilidade em corrimão, gap e bowl.'],
  ['Onde andar de skate na minha cidade?','O mapa de pistas do Portal New Skateboards cataloga 1.766 pistas de skate em 791 cidades dos 27 estados do Brasil, com busca por cidade, filtro por estado e tipo de pista (street, bowl, park, vert, indoor e DIY) e botão para abrir no mapa e traçar a rota. Se a pista da sua cidade não estiver no guia, você pode cadastrá-la pelo formulário do portal.'],
  ['Skate completo ou montado peça por peça: qual vale mais a pena?','Começando do zero e com orçamento apertado, o skate completo de loja especializada já vem equilibrado e sai mais barato. Quem já sabe seu tamanho e estilo ganha um skate muito superior pelo mesmo dinheiro montando peça por peça: shape, truck, rodas, rolamentos e lixa escolhidos na medida.']];
  return `${titulo('Como montar seu skate','Shape, truck, roda, rolamento e lixa explicados do jeito que a cena fala — para você comprar certo na primeira vez.')}
  <div class="grade grade-2">${cards.map(c=>`<article class="card"><div class="card-corpo"><h3>${esc(c[0])}</h3><p class="resumo">${esc(c[1])}</p></div></article>`).join('')}</div>
  ${titulo('Tabela de tamanhos de shape')}
  <div class="tabela-wrap"><table><thead><tr><th>Largura</th><th>Para quem</th><th>Estilo</th></tr></thead><tbody>${tabela.map(l=>`<tr><td><strong>${esc(l[0])}</strong></td><td>${esc(l[1])}</td><td>${esc(l[2])}</td></tr>`).join('')}</tbody></table></div>
  <section class="faixa"><img class="personagem-faixa" src="assets/personagem-veredito.webp" alt="Juiz da New Skateboards comemorando o veredito"><div><h2>Veredito do juiz</h2>
  <p>Skate bom não é o mais caro: é o do seu tamanho, com truck na medida e rolamento girando livre. Monta certo, escolhe uma pista do guia e vai andar.</p>
  <p class="faixa-botoes"><a class="btn btn-amarelo" href="#lojas">Ver lojas recomendadas</a> <a class="btn btn-outline" href="#pistas">Achar uma pista de skate</a></p></div></section>
  ${titulo('Perguntas frequentes sobre skate')}${faq.map(f=>`<details><summary>${esc(f[0])}</summary><p>${esc(f[1])}</p></details>`).join('')}`;
}
function paginaVideos(){
  const canais=[['Facebook','Grade diária de vídeos','Ranking de quedas julgadas pela dor e Decisões Questionáveis, todo dia na página da New.','Seguir no Facebook','https://facebook.com/newskateboards'],
  ['TikTok','A maior audiência da New','Mais de 100 mil seguidores acompanhando rankings de quedas e o personagem julgando cada cena.','Seguir no TikTok','https://www.tiktok.com/@newskateboards'],
  ['YouTube','Shorts e vídeos longos','Shorts diários com o juiz da New e vídeos normais de ranking comentado em português, toda semana.','Inscrever-se no YouTube','https://www.youtube.com/@newskateboards'],
  ['Instagram','Bastidores e cena','Reels, fotos e o dia a dia da marca no Instagram da New Skateboards.','Seguir no Instagram','https://www.instagram.com/newskateboards']];
  return `${titulo('Vídeos de skate','A New Skateboards posta vídeo de skate todo dia: ranking de quedas e Decisões Questionáveis. Escolhe sua rede favorita — ou segue em todas.')}
  <div class="grade grade-2">${canais.map(c=>`<article class="card"><div class="card-corpo"><span class="canal-icone">${esc(c[0][0])}</span><span class="categoria">${esc(c[0])}</span>
  <p class="data">@newskateboards</p><h3 style="color:var(--red)">${esc(c[1])}</h3><p class="resumo">${esc(c[2])}</p>
  <p><a class="btn" href="${esc(c[4])}" target="_blank" rel="noopener">▶ ${esc(c[3])}</a></p></div></article>`).join('')}</div>
  <div class="caixa-fonte centro"><h3>🏆 Quer sua queda julgada pelo juiz?</h3>
  <p>Manda seu vídeo pela área Envie sua manobra. Se a queda for pesada de verdade, ela entra no ranking — e o juiz dá a nota de dor.</p>
  <a class="btn" href="#envie">Enviar meu vídeo</a></div>`;
}
function paginaEnvie(){
  const passos=[['1 · Grave','Filma sua manobra ou sua queda do celular mesmo, de preferência na vertical e com a cena inteira.'],
  ['2 · Envie aqui','Manda o vídeo pelo formulário abaixo com seu nome, cidade e Instagram.'],
  ['3 · A gente assiste','Nossa equipe assiste tudo e seleciona os melhores vídeos.'],
  ['4 · Você aparece','Os escolhidos entram nas páginas da New Skateboards marcando o seu @.']];
  return `${titulo('Envie sua manobra','Sua manobra — ou sua queda — pode aparecer nas páginas da New Skateboards.')}
  <section class="faixa faixa-envie"><img class="personagem-faixa" src="assets/personagem-envie.webp" alt="Juiz da New Skateboards apontando para você e convidando a enviar seu vídeo">
  <div><h2>Como funciona</h2><p>É simples: você manda o vídeo, a gente assiste e seleciona os melhores, e os escolhidos são postados nas redes da New marcando você. Sem custo nenhum.</p></div></section>
  <div class="grade grade-4 passos-envie">${passos.map(p=>`<article class="card"><div class="card-corpo"><h3>${esc(p[0])}</h3><p class="resumo">${esc(p[1])}</p></div></article>`).join('')}</div>
  <div class="caixa-fonte regras-envie"><h3>Regras rápidas</h3><ul>
  <li>O vídeo tem que ser seu ou você precisa ter autorização de quem filmou.</li>
  <li>Ao enviar, você autoriza a New Skateboards a editar e publicar o vídeo nas redes dela, marcando o seu @.</li>
  <li>Nem todo vídeo enviado é postado — a seleção é da equipe da New.</li>
  <li>Menor de idade só envia com autorização dos responsáveis.</li>
  <li>Nada de conteúdo ofensivo nem de se machucar de propósito pra aparecer: skate de verdade, com segurança.</li></ul></div>
  <article class="card"><div class="card-corpo"><h3>Manda seu vídeo</h3>
  <form class="form" id="form-envie" action="https://formsubmit.co/2dcecad32812f257c5c5c2d5255005e1" method="POST" enctype="multipart/form-data">
  <input type="hidden" name="_subject" value="[Portal] Envie sua manobra — vídeo novo">
  <input type="hidden" name="_template" value="table">
  <input type="hidden" name="_captcha" value="false">
  <input type="hidden" name="_next" value="https://portalnewskate.com.br/#envie-enviado">
  <input type="text" name="_honey" class="campo-oculto" tabindex="-1" autocomplete="off" aria-hidden="true">
  <label>Seu nome *<input name="nome" required minlength="2" placeholder="Como você se chama"></label>
  <label>Cidade *<input name="cidade" required minlength="2" placeholder="Sua cidade"></label>
  <label>Estado (UF) *<select name="uf" required><option value="">Selecione</option>${UFS.map(u=>`<option>${u}</option>`).join('')}</select></label>
  <label>Seu Instagram (@) *<input name="instagram" required minlength="2" placeholder="@seuusuario"></label>
  <label>Qual foi a manobra (ou a queda)? *<input name="manobra" required minlength="2" placeholder="Ex.: kickflip na escada, tombo no corrimão…"></label>
  <label>Vídeo (até 10 MB)<input type="file" name="attachment" id="envie-arquivo" accept="video/*"></label>
  <p class="resumo">Vídeo de celular maior que 10 MB? Sem problema: sobe ele no YouTube, TikTok, Instagram ou Google Drive e cola o link aqui embaixo. Vale um dos dois: arquivo ou link.</p>
  <label>Link do vídeo (se for maior que 10 MB)<input type="url" name="link_do_video" id="envie-link" placeholder="https://…"></label>
  <label>Conta mais (opcional)<textarea name="descricao" rows="3" placeholder="Onde foi, quantas tentativas, o que aconteceu…"></textarea></label>
  <label class="check-autorizacao"><input type="checkbox" name="autorizacao" value="Autorizo a New Skateboards a editar e publicar meu vídeo marcando meu @" required>
  <span>Confirmo que o vídeo é meu (ou tenho autorização de quem filmou) e autorizo a New Skateboards a editar e publicar o vídeo nas redes dela, marcando o meu @. Se eu for menor de idade, tenho autorização dos meus responsáveis. *</span></label>
  <button class="btn btn-amarelo" type="submit">Enviar meu vídeo 🛹</button>
  <p id="envie-msg" role="status"></p></form></div></article>`;
}
function paginaEnvieEnviado(){
  return `${titulo('Vídeo enviado! 🛹','Recebemos seu vídeo.')}
  <div class="caixa-fonte centro"><h3>Agora é com a gente</h3>
  <p>Nossa equipe vai assistir e selecionar os melhores. Se o seu for escolhido, ele entra nas páginas da New Skateboards marcando o seu @. Fica de olho nas redes!</p>
  <p><a class="btn" href="#videos">Ver os vídeos da New</a> <a class="btn btn-branco" href="#envie">Enviar outro vídeo</a></p></div>`;
}
async function paginaAnuncie(){
  const d=await carregar('lojas');
  const quem=[['🛍️ Lojas de skate','Skateshop física ou online que quer ser achada por quem procura onde comprar skate na cidade.'],
  ['🛹 Pistas e skateparks','Pista pública, particular ou indoor: entra no guia e no mapa para a galera chegar até você.'],
  ['❤️ Projetos sociais','Escolinha, ONG e projeto que usa o skate para mudar a vida da molecada.'],
  ['🎓 Professores e aulas','Aula de skate para iniciante, criança ou adulto, na sua cidade ou na pista.'],
  ['🏷️ Marcas','Marca de shape, tênis, roupa ou acessório feita por skatista, para skatista.'],
  ['🏆 Eventos e campeonatos','Campeonato, jam, best trick e encontro da cena: divulga aqui para lotar a pista.']];
  const passos=[['1 · Cadastra grátis','Preenche o formulário abaixo em 2 minutos. Nesta fase de lançamento o cadastro é gratuito — sem cartão, sem mensalidade.'],
  ['2 · A gente revisa','Nossa equipe confere os dados para o guia ficar confiável e sem spam. Se faltar algo, chamamos você no e-mail ou WhatsApp.'],
  ['3 · Entra no guia','Seu anúncio ganha uma página no Portal com descrição, cidade e contatos, do lado das lojas e pistas já cadastradas.'],
  ['4 · O skatista te encontra','Quem busca skate na sua cidade — no Portal e no Google — acha seu negócio e chama direto no seu WhatsApp ou Instagram.']];
  const beneficios=[['🔎 Achado no Google pela cidade','Cada anúncio vira conteúdo indexável com nome, categoria e cidade: é assim que skatista procura — “loja de skate em [cidade]”.'],
  ['📌 Vitrine permanente','Diferente de post que some no feed em 24h, seu anúncio fica no guia o tempo todo, do lado das notícias e do mapa de pistas.'],
  ['🎯 Público 100% skatista','Quem entra no Portal já anda ou quer começar a andar. Nada de anunciar para quem não tem nada a ver com skate.'],
  ['💸 Grátis no lançamento','Quem entra agora garante o cadastro gratuito nesta fase. Destaque pago é plano futuro — e quem já estiver no guia sai na frente.']];
  const categorias=['Loja de skate','Pista / skatepark','Projeto social / escolinha','Professor / aulas de skate','Marca','Evento / campeonato','Outro'];
  return `${titulo('Anuncie no Portal','Cadastro gratuito nesta fase de lançamento: sua loja, pista, projeto, aula, marca ou evento no guia do Portal New Skateboards.')}
  <section class="faixa faixa-anuncie"><img class="personagem-faixa" src="assets/personagem-anuncie.webp" alt="Juiz da New Skateboards apresentando a área de anúncios do Portal">
  <div><h2>Seu negócio na frente de quem anda de skate</h2>
  <p>O Portal reúne notícia de skate todo dia, o mapa com 1.766 pistas em 791 cidades e o guia de lojas. Agora qualquer negócio da cena pode entrar no guia: cadastra grátis, a gente revisa e publica — e o skatista da sua cidade te encontra pelo Portal e pelo Google.</p>
  <p class="faixa-botoes"><a class="btn btn-amarelo" href="#anuncie" data-rolar="form-anuncio-card">Cadastrar grátis agora</a>
  <a class="btn btn-outline" href="#anuncie" data-rolar="guia-anuncios">Ver quem já está no guia</a></p></div></section>
  ${titulo('Quem pode anunciar')}
  <div class="grade grade-3 anuncie-texto">${quem.map(q=>`<article class="card"><div class="card-corpo"><h3>${esc(q[0])}</h3><p class="resumo">${esc(q[1])}</p></div></article>`).join('')}</div>
  <p class="centro">Dá aula de skate? Veja a página de <a href="/professores/"><strong>Professores e escolinhas</strong></a> — é lá que seu cadastro aparece para quem quer aprender.</p>
  ${titulo('Como funciona')}
  <div class="grade grade-4 passos-anuncie anuncie-texto">${passos.map(p=>`<article class="card"><div class="card-corpo"><h3>${esc(p[0])}</h3><p class="resumo">${esc(p[1])}</p></div></article>`).join('')}</div>
  ${titulo('Por que vale a pena')}
  <div class="grade grade-2 anuncie-texto">${beneficios.map(b=>`<article class="card"><div class="card-corpo"><h3>${esc(b[0])}</h3><p class="resumo">${esc(b[1])}</p></div></article>`).join('')}</div>
  <section id="guia-anuncios">${titulo('Guia de anúncios','Negócios e projetos da cena já publicados no Portal — o seu pode ser o próximo')}
  <div class="grade grade-3">${d.lojas.slice(0,6).map(cardAnuncio).join('')}</div></section>
  <article class="card" id="form-anuncio-card"><div class="card-corpo"><h3>Cadastre seu anúncio — grátis no lançamento</h3>
  <p class="resumo">Preenche aí: cai direto na nossa equipe, a gente revisa e publica no guia. Sem custo nesta fase e sem compromisso.</p>
  <form class="form" id="form-anuncio" action="https://formsubmit.co/2dcecad32812f257c5c5c2d5255005e1" method="POST">
  <input type="hidden" name="_subject" id="anuncio-assunto" value="Anúncio Portal — novo cadastro">
  <input type="hidden" name="_template" value="table">
  <input type="hidden" name="_captcha" value="false">
  <input type="hidden" name="_next" value="https://portalnewskate.com.br/#anuncie-enviado">
  <input type="text" name="_honey" class="campo-oculto" tabindex="-1" autocomplete="off" aria-hidden="true">
  <label>Nome do negócio ou projeto *<input name="nome_do_negocio" id="anuncio-nome" required minlength="2" maxlength="80" placeholder="Ex.: Loja Skate da Vila, Projeto Skate Salva…"></label>
  <label>Categoria *<select name="categoria" required><option value="">Selecione</option>${categorias.map(c=>`<option>${c}</option>`).join('')}</select></label>
  <div class="form-dupla"><label>Cidade *<input name="cidade" required minlength="2" placeholder="Sua cidade"></label>
  <label>Estado (UF) *<select name="uf" required><option value="">Selecione</option>${UFS.map(u=>`<option>${u}</option>`).join('')}</select></label></div>
  <label>Descrição do anúncio *<textarea name="descricao" required minlength="20" maxlength="600" rows="4" placeholder="Conta o que você oferece, para quem, horários, endereço se tiver… É esse texto que o skatista vai ler no guia."></textarea></label>
  <label>WhatsApp (com DDD)<input name="whatsapp" id="anuncio-whatsapp" type="tel" inputmode="tel" placeholder="(11) 99999-9999"></label>
  <label>Instagram (@)<input name="instagram" id="anuncio-instagram" placeholder="@seunegocio"></label>
  <label>Site ou link<input name="site" id="anuncio-site" type="url" placeholder="https://…"></label>
  <p class="resumo">Informa pelo menos um canal para o skatista te chamar: WhatsApp, Instagram ou site.</p>
  <label>E-mail de contato *<input name="email" type="email" required placeholder="voce@email.com"></label>
  <label>Nome do responsável *<input name="responsavel" required minlength="2" placeholder="Quem está cadastrando"></label>
  <label class="check-autorizacao"><input type="checkbox" name="confirmacao" value="Confirmo que os dados são verdadeiros e autorizo a publicação do anúncio no Portal New Skateboards" required>
  <span>Confirmo que os dados são verdadeiros, que represento este negócio/projeto e autorizo a publicação do anúncio no Portal New Skateboards. *</span></label>
  <button class="btn btn-amarelo" type="submit" id="anuncio-botao">Publicar meu anúncio grátis 📣</button>
  <p id="anuncio-msg" role="status"></p></form></div></article>`;
}
function paginaAnuncieEnviado(){
  return `${titulo('Cadastro recebido! 📣','Seu anúncio chegou para a nossa equipe.')}
  <div class="caixa-fonte centro"><h3>Agora é com a gente</h3>
  <p>Vamos revisar os dados e publicar seu anúncio no guia do Portal. Se faltar alguma informação, chamamos você no e-mail ou WhatsApp que você informou. Bem-vindo à cena!</p>
  <p><a class="btn" href="#anuncie">Voltar para Anuncie no Portal</a> <a class="btn btn-branco" href="#lojas">Ver o guia de lojas</a></p></div>`;
}
function paginaContato(){
  return `${titulo('Contato','Parceria, divulgação de pista ou campeonato, envio de vídeo, imprensa ou só trocar ideia de skate: manda a mensagem.')}
  <div class="grade grade-contato"><article class="card"><div class="card-corpo"><img src="assets/logo-new.jpg" alt="New Skateboards" class="contato-logo">
  <h3>Redes sociais</h3><p class="resumo">Resposta mais rápida costuma ser pelas redes:</p>
  <p><a href="https://facebook.com/newskateboards" target="_blank" rel="noopener">Facebook · @newskateboards</a></p>
  <p><a href="https://www.instagram.com/newskateboards" target="_blank" rel="noopener">Instagram · @newskateboards</a></p>
  <p><a href="https://www.tiktok.com/@newskateboards" target="_blank" rel="noopener">TikTok · @newskateboards</a></p>
  <p><a href="https://www.youtube.com/@newskateboards" target="_blank" rel="noopener">YouTube · @newskateboards</a></p>
  <p class="resumo">✉️ Para parceria comercial e mídia, use o formulário com o assunto “Parceria” e conte a proposta.</p></div></article>
  <article class="card"><div class="card-corpo"><form class="form" id="form-contato">
  <label>Seu nome *<input name="nome" required minlength="2" placeholder="Como você se chama"></label>
  <label>Seu e-mail *<input name="email" type="email" required placeholder="voce@email.com"></label>
  <label>Assunto *<input name="assunto" required minlength="3" placeholder="Ex.: Parceria, pista nova, campeonato, vídeo…"></label>
  <label>Mensagem *<textarea name="mensagem" required minlength="10" rows="6" placeholder="Conta pra gente…"></textarea></label>
  <button class="btn" type="submit">Enviar mensagem</button><p id="contato-msg" role="status"></p></form></div></article></div>`;
}
function montarNav(ativa){
  const grupo=(chave,rotulo,links,ativas)=>{
    const aberto=ativas.includes(ativa);
    return `<span class="nav-grupo" data-nav-grupo="${chave}"><button type="button" class="nav-grupo-btn${aberto?' ativa':''}" aria-haspopup="true" aria-expanded="false" aria-controls="submenu-${chave}">${rotulo} <span aria-hidden="true">▾</span></button><span class="nav-sub" id="submenu-${chave}">${links.map(([id,nome,url])=>`<a href="${url}"${id===ativa?' aria-current="page"':''}>${nome}</a>`).join('')}</span></span>`;
  };
  const simples=(id,nome,extra='')=>`<a href="#${id}" class="nav-item${extra}${id===ativa?' ativa':''}"${id===ativa?' aria-current="page"':''}>${nome}</a>`;
  const links=[
    simples('inicio','Início'),
    simples('noticias','Notícias'),
    grupo('pistas','Pistas',[['pistas','Mapa das pistas','#pistas'],['pistas-cidades','Pistas por cidade','/pistas/'],['onde-andar','Onde andar por cidade','/onde-andar-de-skate/'],['cadastrar-pista','Cadastrar pista ou foto','#pistas?foto=1']],['pistas']),
    grupo('eventos','Eventos',[['eventos','Calendário e ao vivo','#eventos'],['resultados','Resultados','/resultados/'],['atletas','Atletas brasileiros','/atletas/'],['rankings','Rankings','/rankings/'],['carreira','Carreira do atleta','/carreira/'],['organize','Organize seu evento','/organize-seu-evento/']],['eventos']),
    grupo('aprenda','Aprenda',[['manobras','Manobras','/manobras/'],['ferramentas','Ferramentas do skatista','/ferramentas/'],['treino','Plano de treino','/plano-de-treino/'],['spots','Spots de rua','/spots-de-rua/'],['guia-montar','Como montar seu skate','/guia-montar-skate/'],['professores','Professores','/professores/'],['escolas','Escolas de skate','/escolas-de-skate/'],['historia','História do skate','/historia-do-skate/'],['modalidades','Modalidades','/modalidades/'],['glossario','Glossário','/glossario/'],['guia','Guia do Portal','#guia']],['guia']),
    grupo('lojas','Lojas',[['lojas','Onde comprar','#lojas'],['marcas','Marcas brasileiras','/marcas-brasileiras/'],['cupons','Cupons e ofertas','/cupons/'],['anuncie','Anuncie no Portal','#anuncie'],['midia-kit','Mídia kit','/midia-kit/']],['lojas','anuncie']),
    simples('envie','Envie sua manobra',' nav-cta')
  ].join('');
  const rotulos={inicio:'Início',pistas:'Pistas',noticias:'Notícias',eventos:'Eventos',lojas:'Lojas',guia:'Aprenda',videos:'Vídeos',envie:'Envie sua manobra',anuncie:'Lojas',contato:'Contato'};
  const atual=rotulos[ativa]||'Início';
  document.getElementById('nav').innerHTML=`<div class="nav-mobile"><span>${atual}</span><span class="nav-sociais"><a href="https://facebook.com/newskateboards" target="_blank" rel="noopener" aria-label="Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 21v-7h2.4l.4-3h-2.8V9.1c0-.9.3-1.5 1.6-1.5h1.3V4.9c-.3 0-1.1-.1-2-.1-2 0-3.4 1.2-3.4 3.5V11H8.5v3H11v7h2.5z"/></svg></a><a href="https://www.instagram.com/newskateboards" target="_blank" rel="noopener" aria-label="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 8.8A3.2 3.2 0 1 0 12 15.2 3.2 3.2 0 0 0 12 8.8zm0-2.1a5.3 5.3 0 1 1 0 10.6 5.3 5.3 0 0 1 0-10.6zm6.8-.3a1.2 1.2 0 1 1-2.4 0 1.2 1.2 0 0 1 2.4 0zM12 4.2c2.5 0 2.8 0 3.8.1 2.6.1 3.8 1.3 3.9 3.9 0 1 .1 1.3.1 3.8s0 2.8-.1 3.8c-.1 2.6-1.3 3.8-3.9 3.9-1 .1-1.3.1-3.8.1s-2.8 0-3.8-.1c-2.6-.1-3.8-1.3-3.9-3.9-.1-1-.1-1.3-.1-3.8s0-2.8.1-3.8c.1-2.6 1.3-3.8 3.9-3.9 1-.1 1.3-.1 3.8-.1zM12 2.5c-2.6 0-2.9 0-3.9.1-3.4.2-5.4 2.2-5.6 5.6 0 1-.1 1.3-.1 3.8s0 2.9.1 3.9c.2 3.4 2.2 5.4 5.6 5.6 1 .1 1.3.1 3.9.1s2.9 0 3.9-.1c3.4-.2 5.4-2.2 5.6-5.6.1-1 .1-1.3.1-3.9s0-2.9-.1-3.9c-.2-3.4-2.2-5.4-5.6-5.6-1-.1-1.3-.1-3.9-.1z"/></svg></a><a href="https://www.tiktok.com/@newskateboards" target="_blank" rel="noopener" aria-label="TikTok"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.6 3c.4 2 1.7 3.6 3.9 3.9v3c-1.5 0-2.9-.5-3.9-1.3v6.6c0 3.4-2.4 5.8-5.7 5.8A5.6 5.6 0 0 1 5.2 15c0-3.2 2.6-5.7 6-5.5v3.1c-1.6-.3-3 .8-3 2.4 0 1.4 1.1 2.6 2.6 2.6 1.6 0 2.8-1.2 2.8-3V3h3z"/></svg></a><a href="https://www.youtube.com/@newskateboards" target="_blank" rel="noopener" aria-label="YouTube"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 2.5 2.5 0 0 0 1.8 1.8c1.6.4 7.8.4 7.8.4s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8A26 26 0 0 0 22 12a26 26 0 0 0-.4-4.8zM10 15.2V8.8L15.5 12z"/></svg></a></span></div><div class="nav-inner">${links}</div>`;
  document.getElementById('nav-rodape').innerHTML=`<nav class="rodape-nav" aria-label="Mapa do Portal"><span class="rodape-grupo"><strong>Portal</strong><a href="#inicio">Início</a><a href="/noticias/">Notícias</a><a href="#videos">Vídeos</a><a href="/sobre/">Sobre</a><a href="#contato">Contato</a><a href="/privacidade/">Privacidade</a><a href="/termos/">Termos de uso</a></span><span class="rodape-grupo"><strong>Explore</strong><a href="#pistas">Mapa das pistas</a><a href="/pistas/">Pistas por cidade</a><a href="/onde-andar-de-skate/">Onde andar por cidade</a><a href="#eventos">Calendário e ao vivo</a><a href="/resultados/">Resultados</a><a href="/manobras/">Manobras</a><a href="/skate-para-iniciantes/">Skate para iniciantes</a><a href="/melhores-pistas-de-skate-do-brasil/">Melhores pistas do Brasil</a><a href="/quanto-custa-montar-um-skate/">Quanto custa montar skate</a><a href="/guia-montar-skate/">Como montar seu skate</a><a href="/professores/">Professores e escolinhas</a><a href="/escolas-de-skate/">Escolas de skate</a><a href="/atletas/">Atletas brasileiros</a><a href="/rankings/">Rankings</a><a href="/carreira/">Carreira do atleta</a><a href="/historia-do-skate/">História do skate</a><a href="/modalidades/">Modalidades</a><a href="/glossario/">Glossário</a><a href="/ferramentas/">Ferramentas do skatista</a><a href="/plano-de-treino/">Plano de treino</a><a href="/marcas-brasileiras/">Marcas brasileiras</a><a href="/spots-de-rua/">Spots de rua</a></span><span class="rodape-grupo"><strong>Participe</strong><a href="#envie">Envie sua manobra</a><a href="#lojas">Lojas</a><a href="#anuncie">Anuncie no Portal</a><a href="/cupons/">Cupons</a><a href="/organize-seu-evento/">Organize seu evento</a><a href="/midia-kit/">Mídia kit</a><a href="#guia">Guia do Portal</a></span></nav>`;
}
async function render(){
  const hash=location.hash.replace(/^#/,'')||'inicio';
  const [rota,query]=hash.split('?'); const params=new URLSearchParams(query||'');
  const app=document.getElementById('app');
  document.getElementById('nav').classList.remove('aberta');
  try{
    if(rota.startsWith('noticia/')){montarNav('noticias');app.innerHTML=await paginaMateria(rota.split('/')[1]);}
    else{
      const pagina={inicio:paginaInicio,pistas:()=>paginaPistas(params),noticias:paginaNoticias,eventos:()=>paginaEventos(params),lojas:()=>paginaLojas(params),guia:paginaGuia,videos:paginaVideos,envie:paginaEnvie,'envie-enviado':paginaEnvieEnviado,anuncie:paginaAnuncie,'anuncie-enviado':paginaAnuncieEnviado,contato:paginaContato}[rota]||paginaInicio;
      montarNav(rota==='envie-enviado'?'envie':rota==='anuncie-enviado'?'anuncie':ABAS.some(a=>a[0]===rota)?rota:'inicio');
      const seo=SEO[rota]||SEO.inicio; document.title=seo[0];
      document.querySelector('meta[name=description]').content=seo[1];
      app.innerHTML=await pagina();
    }
  }catch(e){app.innerHTML='<div class="aviso">Não consegui carregar os dados do Portal agora. Recarrega a página.</div>';}
  document.body.classList.toggle('rota-inicio',rota==='inicio');
  window.scrollTo(0,0); ligarFormularios();
}
function ligarFormularios(){
  const busca=document.getElementById('form-busca');
  if(busca&&!busca.dataset.ligado){busca.dataset.ligado='1';
    const irBuscar=()=>{const f=new FormData(busca);
      const p=new URLSearchParams();['q','uf','tipo'].forEach(k=>{if(f.get(k))p.set(k,f.get(k))});
      location.hash='#pistas'+(p.toString()?'?'+p:'');};
    busca.addEventListener('submit',e=>{e.preventDefault();irBuscar();});
    const campo=busca.querySelector('input[name=q]');let timerBusca=null;
    if(campo)campo.addEventListener('input',()=>{clearTimeout(timerBusca);
      if(campo.value.trim().length>=3)timerBusca=setTimeout(irBuscar,900);});}
  const fp=document.getElementById('form-pistas');
  if(fp) fp.addEventListener('change',()=>{const f=new FormData(fp);const p=new URLSearchParams();
    ['q','uf','tipo'].forEach(k=>{if(f.get(k))p.set(k,f.get(k))});
    location.hash='#pistas'+(p.toString()?'?'+p:'');});
  const fl=document.getElementById('form-lojas');
  if(fl) fl.addEventListener('change',()=>{const f=new FormData(fl);const p=new URLSearchParams();
    ['q','uf'].forEach(k=>{if(f.get(k))p.set(k,f.get(k))});
    location.hash='#lojas'+(p.toString()?'?'+p:'');});
  const mais=document.getElementById('btn-mais-noticias');
  if(mais) mais.addEventListener('click',async()=>{noticiasVisiveis+=12;document.getElementById('app').innerHTML=await paginaNoticias();ligarFormularios();});
  const atu=document.getElementById('btn-atualizar');
  if(atu) atu.addEventListener('click',async()=>{atu.textContent='↻ Atualizando…';delete DADOS.noticias;document.getElementById('app').innerHTML=await paginaNoticias();ligarFormularios();});
  const contato=document.getElementById('form-contato');
  if(contato) contato.addEventListener('submit',e=>{e.preventDefault();const f=new FormData(contato);
    const corpo=encodeURIComponent(`Nome: ${f.get('nome')}\nE-mail: ${f.get('email')}\n\n${f.get('mensagem')}`);
    document.getElementById('contato-msg').innerHTML='Abrindo seu e-mail para enviar a mensagem… Se não abrir, chama a New nas redes sociais @newskateboards.';
    location.href=`mailto:bonuscriativo@gmail.com?subject=${encodeURIComponent('[Portal New Skateboards] '+f.get('assunto'))}&body=${corpo}`;});
  const envie=document.getElementById('form-envie');
  if(envie) envie.addEventListener('submit',e=>{
    const arquivo=document.getElementById('envie-arquivo').files[0];
    const link=document.getElementById('envie-link').value.trim();
    const msg=document.getElementById('envie-msg');
    if(arquivo&&arquivo.size>10*1024*1024){e.preventDefault();
      msg.textContent='Esse vídeo passa de 10 MB. Cola o link dele no campo de link (YouTube, TikTok, Instagram ou Drive) que a gente recebe do mesmo jeito.';return;}
    if(!arquivo&&!link){e.preventDefault();
      msg.textContent='Falta o vídeo: anexa o arquivo (até 10 MB) ou cola o link dele.';return;}
    msg.textContent='Enviando seu vídeo… não fecha a página.';});
  const anuncio=document.getElementById('form-anuncio');
  if(anuncio) anuncio.addEventListener('submit',e=>{
    const msg=document.getElementById('anuncio-msg');
    const nome=document.getElementById('anuncio-nome').value.trim();
    const canais=['anuncio-whatsapp','anuncio-instagram','anuncio-site'].some(id=>document.getElementById(id).value.trim());
    if(!canais){e.preventDefault();
      msg.textContent='Informa pelo menos um canal de contato para o skatista te chamar: WhatsApp, Instagram ou site.';return;}
    document.getElementById('anuncio-assunto').value='Anúncio Portal — '+nome;
    msg.textContent='Enviando seu cadastro… não fecha a página.';});
  document.querySelectorAll('[data-rolar]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();document.getElementById(a.dataset.rolar)?.scrollIntoView({behavior:'smooth'});}));
  const cadastro=document.getElementById('form-cadastro-pista');
  if(cadastro) cadastro.addEventListener('submit',e=>{const f=new FormData(cadastro);
    const foto=document.getElementById('cadastro-foto').files[0];
    if(foto&&foto.size>10*1024*1024){e.preventDefault();
      document.getElementById('cadastro-msg').textContent='Essa foto passa de 10 MB. Reduz ela ou manda uma versão menor que a gente recebe.';return;}
    document.getElementById('cadastro-assunto').value=(foto?'Foto de pista — ':'Cadastro de pista — ')+f.get('nome')+' ('+f.get('cidade')+'/'+f.get('uf')+')';
    document.getElementById('cadastro-msg').textContent='Enviando… não fecha a página.';});
  if(location.hash.includes('foto=1')||location.hash.includes('enviada=1'))
    document.getElementById('cadastro-pista')?.scrollIntoView();
}
document.getElementById('btn-menu').addEventListener('click',e=>{
  const nav=document.getElementById('nav');const aberta=nav.classList.toggle('aberta');
  e.currentTarget.setAttribute('aria-expanded',aberta);});
const _dataHoje=document.getElementById('data-hoje');if(_dataHoje)_dataHoje.textContent=new Date().toLocaleDateString('pt-BR',{weekday:'long',day:'numeric',month:'long',year:'numeric'});
document.getElementById('ano').textContent=new Date().getFullYear();
window.addEventListener('hashchange',render); render();
