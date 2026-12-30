'use strict';
/* ===== Portal New Skateboards — indicador AO VIVO no topo =====
   Ideia do Marcos (29/12): botão ao vivo no topo da página.
   - Sem transmissão: apagado (cinza), clique leva ao calendário de eventos.
   - Live oficial programada para hoje/amanhã (<=24h): âmbar "HOJE 13:00".
   - Transmissão oficial rolando: vermelho pulsante, clique vai direto
     para a página do evento (player oficial).
   Fonte de verdade: data/eventos.json, campo live. Só transmissão oficial
   do organizador (embed YouTube/Twitch ou watchUrl oficial) acende o botão;
   sem live oficial, sem piscar. Strings em PT/ES/EN aqui e no i18n.js. */
const LIVE_TOPO_TXT={
  pt:{rotulo:'AO VIVO',hoje:'HOJE',amanha:'AMANHÃ',
      apagado:'Nenhuma transmissão ao vivo agora — ver calendário de eventos',
      aoVivo:t=>`Ao vivo agora: ${t} — assistir à transmissão oficial`,
      programada:t=>`Transmissão oficial em breve: ${t} — ver onde assistir`},
  es:{rotulo:'EN VIVO',hoje:'HOY',amanha:'MAÑANA',
      apagado:'Sin transmisión en vivo ahora — ver calendario de eventos',
      aoVivo:t=>`En vivo ahora: ${t} — ver la transmisión oficial`,
      programada:t=>`Transmisión oficial pronto: ${t} — ver dónde verla`},
  en:{rotulo:'LIVE',hoje:'TODAY',amanha:'TOMORROW',
      apagado:'No live stream right now — see the event calendar',
      aoVivo:t=>`Live now: ${t} — watch the official stream`,
      programada:t=>`Official stream coming up: ${t} — see where to watch`},
};
function liveTopoLang(){
  if(window.PortalI18n&&['pt','es','en'].includes(window.PortalI18n.lang))return window.PortalI18n.lang;
  try{const q=new URLSearchParams(location.search).get('lang');
    const salvo=q||localStorage.getItem('portal-lang');
    if(['pt','es','en'].includes(salvo))return salvo;}catch(e){}
  return 'pt';
}
function liveTopoTemTransmissao(e){
  const l=e&&e.live;if(!l)return false;
  return Boolean(l.embedId||l.watchUrl);
}
function liveTopoAoVivo(e,agora){
  const l=e&&e.live;if(!l||!liveTopoTemTransmissao(e))return false;
  if(l.status==='ao-vivo')return true;
  if(l.status!=='programada'||!l.startsAt)return false;
  const ini=new Date(l.startsAt);
  const fim=l.endsAt?new Date(l.endsAt):new Date(ini.getTime()+12*3600e3);
  return agora>=ini&&agora<=fim;
}
function liveTopoProgramada(e,agora){
  /* live oficial começando em até 24h (hoje ou amanhã) */
  const l=e&&e.live;if(!l||l.status!=='programada')return null;
  if(l.startsAt){
    const ini=new Date(l.startsAt);
    if(ini>agora&&ini-agora<=24*3600e3)return ini;
    return null;
  }
  /* sem horário, mas evento é hoje e há transmissão oficial anunciada */
  if(liveTopoTemTransmissao(e)&&e.start){
    const hoje=agora.toLocaleDateString('en-CA'); /* AAAA-MM-DD local */
    if(e.start===hoje)return agora;
  }
  return null;
}
function liveTopoEstado(eventos,agora){
  agora=agora||new Date();
  const lista=Array.isArray(eventos)?eventos:[];
  const aoVivo=lista.find(e=>liveTopoAoVivo(e,agora));
  if(aoVivo)return{estado:'ao-vivo',evento:aoVivo,inicio:null};
  let melhor=null;
  for(const e of lista){
    const ini=liveTopoProgramada(e,agora);
    if(ini&&(!melhor||ini<melhor.inicio))melhor={estado:'programada',evento:e,inicio:ini};
  }
  return melhor||{estado:'apagado',evento:null,inicio:null};
}
function liveTopoHref(estado,evento){
  const naHome=['/','/index.html'].includes(location.pathname);
  if(estado==='apagado'||!evento||!evento.slug)return naHome?'#eventos':'/#eventos';
  return `/eventos/${evento.slug}/${estado==='ao-vivo'?'#ao-vivo':''}`;
}
function liveTopoRenderizar(resultado){
  const lang=liveTopoLang(),txt=LIVE_TOPO_TXT[lang];
  const{estado,evento,inicio}=resultado;
  let rotulo=txt.rotulo,descricao=txt.apagado;
  if(estado==='ao-vivo'){
    descricao=txt.aoVivo(evento.title);
  }else if(estado==='programada'){
    descricao=txt.programada(evento.title);
    const agora=new Date();
    const mesmoDia=inicio.toDateString()===agora.toDateString();
    const hora=inicio.toLocaleTimeString(
      lang==='es'?'es-ES':lang==='en'?'en-US':'pt-BR',
      {hour:'2-digit',minute:'2-digit'});
    rotulo=`${mesmoDia?txt.hoje:txt.amanha} · ${hora}`;
  }
  document.querySelectorAll('.live-slot').forEach(slot=>{
    slot.innerHTML=`<a class="live-topo estado-${estado}" href="${liveTopoHref(estado,evento)}" aria-label="${descricao.replace(/"/g,'&quot;')}" title="${descricao.replace(/"/g,'&quot;')}"><span class="live-ponto" aria-hidden="true"></span>${rotulo}</a>`;
  });
}
async function liveTopoAtualizar(){
  try{
    const r=await fetch('/data/eventos.json',{cache:'no-cache'});
    if(!r.ok)throw new Error(r.status);
    liveTopoRenderizar(liveTopoEstado(await r.json()));
  }catch(e){
    /* sem dados: mantém o estado apagado (link para o calendário) */
    liveTopoRenderizar({estado:'apagado',evento:null,inicio:null});
  }
}
window.PortalLiveTopo={estado:liveTopoEstado,renderizar:liveTopoRenderizar,atualizar:liveTopoAtualizar};
function liveTopoIniciar(){
  liveTopoAtualizar();
  /* vira vermelho sozinho quando a live começa, sem recarregar a página */
  setInterval(liveTopoAtualizar,5*60e3);
  document.addEventListener('visibilitychange',()=>{
    if(document.visibilityState==='visible')liveTopoAtualizar();});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',liveTopoIniciar);
else liveTopoIniciar();
