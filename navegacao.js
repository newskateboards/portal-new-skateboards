'use strict';
/* Submenus do Portal: clique/teclado no desktop e acordeão no mobile.
   Hover/foco também abrem (CSS), mantendo aria-expanded sincronizado. */
(function () {
  function grupos() {
    return Array.prototype.slice.call(document.querySelectorAll('.nav-grupo'));
  }
  function fechar(grupo) {
    grupo.classList.remove('aberto');
    var btn = grupo.querySelector('.nav-grupo-btn');
    if (btn) btn.setAttribute('aria-expanded', 'false');
  }
  function abrir(grupo) {
    grupos().forEach(function (outro) { if (outro !== grupo) fechar(outro); });
    grupo.classList.add('aberto');
    var btn = grupo.querySelector('.nav-grupo-btn');
    if (btn) btn.setAttribute('aria-expanded', 'true');
  }
  /* Link "Ver tudo" no topo de cada submenu: um toque no item abre o
     submenu; "Ver tudo" leva direto à página da seção. Injetado aqui
     para valer em todas as páginas sem regenerar o site inteiro. */
  var SECOES = {
    pistas: ['Ver tudo em Pistas', '/pistas/'],
    eventos: ['Ver tudo em Eventos', '/eventos/'],
    aprenda: ['Ver tudo em Aprenda', '/manobras/'],
    lojas: ['Ver tudo em Lojas', '/lojas/']
  };
  function verTudo(grupo) {
    var sub = grupo.querySelector('.nav-sub');
    var secao = SECOES[grupo.dataset.navGrupo];
    if (!sub || !secao || sub.querySelector('.nav-ver-tudo')) return;
    var a = document.createElement('a');
    a.className = 'nav-ver-tudo';
    a.href = secao[1];
    a.textContent = secao[0] + ' →';
    sub.insertBefore(a, sub.firstChild);
  }
  function ligar() {
    grupos().forEach(function (grupo) {
      verTudo(grupo);
      if (grupo.dataset.navLigado) return;
      grupo.dataset.navLigado = '1';
      var btn = grupo.querySelector('.nav-grupo-btn');
      if (!btn) return;
      btn.addEventListener('click', function () {
        if (grupo.classList.contains('aberto')) fechar(grupo);
        else abrir(grupo);
      });
      grupo.addEventListener('mouseenter', function () {
        if (window.matchMedia('(min-width: 768px)').matches) abrir(grupo);
      });
      grupo.addEventListener('mouseleave', function () {
        if (window.matchMedia('(min-width: 768px)').matches) fechar(grupo);
      });
      /* Foco NÃO abre o submenu: no toque, o focusin disparava antes do
         click, abria, e o click em seguida fechava — exigia 2 toques
         (bug reportado pelo Marcos, 01/01/2027). Quem usa teclado abre
         com Enter/Espaço no botão (dispara click), padrão de disclosure. */
      grupo.addEventListener('focusout', function (ev) {
        if (!grupo.contains(ev.relatedTarget)) fechar(grupo);
      });
      grupo.addEventListener('keydown', function (ev) {
        if (ev.key === 'Escape') { fechar(grupo); btn.focus(); }
      });
    });
  }
  document.addEventListener('click', function (ev) {
    if (!ev.target.closest('.nav-grupo')) grupos().forEach(fechar);
  });
  /* Páginas internas: menu recolhido atrás do hambúrguer no celular,
     igual à home. A classe menu-recolhivel só entra com JS rodando,
     então sem JS o menu continua visível. */
  function ligarMenuPagina() {
    var nav = document.querySelector('.nav .nav-pagina');
    if (!nav) return;
    var barra = nav.closest('.nav');
    if (!barra || barra.dataset.menuPaginaLigado) return;
    barra.dataset.menuPaginaLigado = '1';
    barra.classList.add('menu-recolhivel');
    var btn = document.getElementById('btn-menu');
    if (!btn) {
      btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'hamburguer';
      btn.id = 'btn-menu';
      btn.setAttribute('aria-label', 'Abrir menu');
      btn.setAttribute('aria-expanded', 'false');
      btn.innerHTML = '<span class="barra"></span>' +
        '<span class="barra"></span><span class="barra"></span>';
      var topo = document.querySelector('.topo-inner');
      if (topo) topo.appendChild(btn);
    }
    btn.addEventListener('click', function () {
      var aberta = barra.classList.toggle('aberta');
      btn.setAttribute('aria-expanded', aberta ? 'true' : 'false');
      btn.setAttribute('aria-label', aberta ? 'Fechar menu' : 'Abrir menu');
    });
  }

  /* Busca de pistas dentro do cabeçalho nas páginas internas
     (referência do Marcos, 02/01/2027): campo único cidade/pista,
     injetado aqui para valer em todas as páginas sem regenerar o site. */
  function ligarBuscaTopo() {
    var topo = document.querySelector('header.topo');
    if (!topo || topo.querySelector('.busca-topo')) return;
    var form = document.createElement('form');
    form.className = 'busca-topo busca-topo-pagina';
    form.setAttribute('role', 'search');
    form.setAttribute('aria-label', 'Buscar pistas de skate');
    form.innerHTML = '<input name="q" placeholder="Digite sua cidade ou o nome da pista…" aria-label="Cidade ou pista">';
    var nav = topo.querySelector('.nav');
    if (nav) topo.insertBefore(form, nav); else topo.appendChild(form);
    var campo = form.querySelector('input[name=q]');
    var timerBusca = null;
    function irBuscar() {
      var q = campo.value.trim();
      location.href = '/#pistas' + (q ? '?q=' + encodeURIComponent(q) : '');
    }
    form.addEventListener('submit', function (ev) { ev.preventDefault(); irBuscar(); });
    campo.addEventListener('input', function () {
      clearTimeout(timerBusca);
      if (campo.value.trim().length >= 3) timerBusca = setTimeout(irBuscar, 900);
    });
  }
  /* AO VIVO e idiomas saíram do cabeçalho (referência do Marcos):
   vivem no rodapé, injetados aqui para valer em todas as páginas. */
  function ligarRodapeAcoes() {
    var rodape = document.querySelector('footer.rodape');
    if (!rodape || rodape.querySelector('.rodape-acoes')) return;
    var div = document.createElement('div');
    div.className = 'rodape-acoes';
    div.innerHTML = '<div class="live-slot"></div>' +
      '<div class="idiomas-slot idiomas-rodape"></div>';
    rodape.appendChild(div);
    var slot = div.querySelector('.idiomas-slot');
    var atual = 'pt';
    try {
      atual = new URLSearchParams(location.search).get('lang') ||
        localStorage.getItem('portal-lang') || 'pt';
    } catch (e) {}
    slot.dataset.montado = '1';
    slot.classList.add('idiomas');
    slot.setAttribute('role', 'group');
    slot.setAttribute('aria-label', 'Idioma');
    slot.innerHTML = [['pt','🇧🇷','PT','Português'],['es','🇪🇸','ES','Español'],
      ['en','🇺🇸','EN','English']].map(function (i) {
        return '<button type="button" class="idioma-btn' +
          (i[0] === atual ? ' ativo' : '') + '" data-lang="' + i[0] +
          '" aria-pressed="' + (i[0] === atual) + '" aria-label="' + i[3] +
          '" title="' + i[3] + '"><span aria-hidden="true">' + i[1] +
          '</span> ' + i[2] + '</button>';
      }).join('');
    slot.querySelectorAll('.idioma-btn').forEach(function (b) {
      b.addEventListener('click', function () {
        try { localStorage.setItem('portal-lang', b.dataset.lang); } catch (e) {}
        location.reload();
      });
    });
  }

  /* Redes + AO VIVO + idiomas de volta DENTRO do bloco do cabeçalho
     (Marcos, 02/01/2027): linha discreta sob a busca, sem faixa
     separada, injetada aqui para valer em todas as páginas. */
  function ligarAcoesTopo() {
    var topo = document.querySelector('header.topo');
    if (!topo || topo.querySelector('.topo-acoes-linha')) return;
    var div = document.createElement('div');
    div.className = 'topo-acoes-linha';
    div.innerHTML = '<span class="topo-sociais"><a href="https://facebook.com/newskateboards" target="_blank" rel="noopener" aria-label="Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 21v-7h2.4l.4-3h-2.8V9.1c0-.9.3-1.5 1.6-1.5h1.3V4.9c-.3 0-1.1-.1-2-.1-2 0-3.4 1.2-3.4 3.5V11H8.5v3H11v7h2.5z"/></svg></a><a href="https://www.instagram.com/newskateboards" target="_blank" rel="noopener" aria-label="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 8.8A3.2 3.2 0 1 0 12 15.2 3.2 3.2 0 0 0 12 8.8zm0-2.1a5.3 5.3 0 1 1 0 10.6 5.3 5.3 0 0 1 0-10.6zm6.8-.3a1.2 1.2 0 1 1-2.4 0 1.2 1.2 0 0 1 2.4 0zM12 4.2c2.5 0 2.8 0 3.8.1 2.6.1 3.8 1.3 3.9 3.9 0 1 .1 1.3.1 3.8s0 2.8-.1 3.8c-.1 2.6-1.3 3.8-3.9 3.9-1 .1-1.3.1-3.8.1s-2.8 0-3.8-.1c-2.6-.1-3.8-1.3-3.9-3.9-.1-1-.1-1.3-.1-3.8s0-2.8.1-3.8c.1-2.6 1.3-3.8 3.9-3.9 1-.1 1.3-.1 3.8-.1zM12 2.5c-2.6 0-2.9 0-3.9.1-3.4.2-5.4 2.2-5.6 5.6 0 1-.1 1.3-.1 3.8s0 2.9.1 3.9c.2 3.4 2.2 5.4 5.6 5.6 1 .1 1.3.1 3.9.1s2.9 0 3.9-.1c3.4-.2 5.4-2.2 5.6-5.6.1-1 .1-1.3.1-3.9s0-2.9-.1-3.9c-.2-3.4-2.2-5.4-5.6-5.6-1-.1-1.3-.1-3.9-.1z"/></svg></a><a href="https://www.tiktok.com/@newskateboards" target="_blank" rel="noopener" aria-label="TikTok"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.6 3c.4 2 1.7 3.6 3.9 3.9v3c-1.5 0-2.9-.5-3.9-1.3v6.6c0 3.4-2.4 5.8-5.7 5.8A5.6 5.6 0 0 1 5.2 15c0-3.2 2.6-5.7 6-5.5v3.1c-1.6-.3-3 .8-3 2.4 0 1.4 1.1 2.6 2.6 2.6 1.6 0 2.8-1.2 2.8-3V3h3z"/></svg></a><a href="https://www.youtube.com/@newskateboards" target="_blank" rel="noopener" aria-label="YouTube"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 2.5 2.5 0 0 0 1.8 1.8c1.6.4 7.8.4 7.8.4s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8A26 26 0 0 0 22 12a26 26 0 0 0-.4-4.8zM10 15.2V8.8L15.5 12z"/></svg></a></span>' +
      '<div class="live-slot"></div>' +
      '<div class="idiomas-slot idiomas-topo"></div>';
    var nav = topo.querySelector('.nav');
    if (nav) topo.insertBefore(div, nav); else topo.appendChild(div);
    var slot = div.querySelector('.idiomas-slot');
    var atual = 'pt';
    try {
      atual = new URLSearchParams(location.search).get('lang') ||
        localStorage.getItem('portal-lang') || 'pt';
    } catch (e) {}
    slot.dataset.montado = '1';
    slot.classList.add('idiomas');
    slot.setAttribute('role', 'group');
    slot.setAttribute('aria-label', 'Idioma');
    slot.innerHTML = [['pt','🇧🇷','PT','Português'],['es','🇪🇸','ES','Español'],
      ['en','🇺🇸','EN','English']].map(function (i) {
        return '<button type="button" class="idioma-btn' +
          (i[0] === atual ? ' ativo' : '') + '" data-lang="' + i[0] +
          '" aria-pressed="' + (i[0] === atual) + '" aria-label="' + i[3] +
          '" title="' + i[3] + '"><span aria-hidden="true">' + i[1] +
          '</span> ' + i[2] + '</button>';
      }).join('');
    slot.querySelectorAll('.idioma-btn').forEach(function (b) {
      b.addEventListener('click', function () {
        try { localStorage.setItem('portal-lang', b.dataset.lang); } catch (e) {}
        location.reload();
      });
    });
    /* AO VIVO imediato (live-topo.js atualiza o estado depois) */
    var live = div.querySelector('.live-slot');
    live.innerHTML = '<a class="live-topo estado-apagado" href="/#eventos" ' +
      'aria-label="Nenhuma transmissão ao vivo agora — ver calendário de eventos">' +
      '<span class="live-ponto" aria-hidden="true"></span>AO VIVO</a>';
    if (window.PortalLiveTopo) window.PortalLiveTopo.atualizar();
  }

  /* Páginas internas (referência do Marcos, 02/01/2027): cabeçalho-bloco
     com título da página grande centralizado e caminho Início → Seção,
     foto das pernas discreta atrás, tudo no mesmo bloco sem divisão.
     Vale para as páginas estáticas E para as rotas internas da home
     (#envie, #anuncie, #noticias…), que trocam sem recarregar — por isso
     a função roda de novo a cada troca de rota/conteúdo e atualiza o
     título em vez de montar uma vez só. */
  var ROTAS_SPA = {
    noticias: ['Notícias de skate', 'Notícias de skate'],
    pistas: ['Mapa de pistas de skate do Brasil', 'Pistas de skate'],
    eventos: ['Campeonatos e eventos de skate', 'Eventos de skate'],
    lojas: ['Onde comprar skate', 'Lojas de skate'],
    guia: ['Como montar seu skate', 'Guia'],
    videos: ['Vídeos de skate', 'Vídeos'],
    envie: ['Envie sua manobra', 'Envie sua manobra'],
    'envie-enviado': ['Vídeo enviado! 🛹', 'Envie sua manobra'],
    anuncie: ['Anuncie no Portal', 'Anuncie no Portal'],
    'anuncie-enviado': ['Cadastro recebido! 📣', 'Anuncie no Portal'],
    contato: ['Contato', 'Contato']
  };
  function ligarTituloPagina() {
    var topo = document.querySelector('header.topo');
    if (!topo) return;
    var existente = topo.querySelector('.topo-pagina-hero');
    var ehHome = location.pathname === '/' ||
      location.pathname === '/index.html';
    var rota = (location.hash.replace(/^#/, '').split('?')[0]) || 'inicio';
    var titulo = '', secao = '', caminho = null;
    if (ehHome) {
      if (rota === 'inicio' || !ROTAS_SPA[rota] &&
          rota.indexOf('noticia/') !== 0) {
        if (existente) existente.remove();
        document.body.classList.remove('pagina-interna-bloco');
        document.querySelectorAll('.titulo-duplicado').forEach(
          function (el) { el.classList.remove('titulo-duplicado'); });
        return;
      }
      if (rota.indexOf('noticia/') === 0) {
        var h1Artigo = document.querySelector('main .artigo h1');
        titulo = h1Artigo ? h1Artigo.textContent.trim() : 'Notícias de skate';
        secao = 'Notícias de skate';
      } else {
        titulo = ROTAS_SPA[rota][0];
        secao = ROTAS_SPA[rota][1];
        /* título dinâmico da rota (ex.: pistas por estado) */
        var primeiro = document.querySelector('main .titulo-secao h2');
        if (primeiro && primeiro.textContent.trim()) {
          titulo = primeiro.textContent.trim();
        }
      }
      caminho = ['Início', secao];
    } else {
      var h1 = document.querySelector('main .conteudo-hero h1, main h1');
      titulo = h1 ? h1.textContent.trim() :
        document.title.split('|')[0].trim();
      if (!titulo) return;
      var secoes = {noticias: 'Notícias de skate', pistas: 'Pistas de skate',
        eventos: 'Eventos de skate', lojas: 'Lojas de skate',
        manobras: 'Manobras', 'escolas-de-skate': 'Escolas de skate',
        professores: 'Professores', atletas: 'Atletas',
        ferramentas: 'Ferramentas do skatista',
        'plano-de-treino': 'Plano de treino', sobre: 'Sobre'};
      var seg = location.pathname.split('/').filter(Boolean)[0] || '';
      caminho = ['Início', secoes[seg] || titulo];
      var mig = document.querySelector('.migalhas');
      if (mig) {
        var itens = Array.prototype.map.call(
          mig.querySelectorAll('li'), function (li) {
            return li.textContent.trim();
          }).filter(Boolean);
        if (itens.length) caminho = itens;
        mig.style.display = 'none';
      }
    }
    /* esconde só o título duplicado no conteúdo (o primeiro), sem
       apagar os títulos das subseções da página */
    var dup = document.querySelector(
      'main .titulo-secao, main .conteudo-hero h1');
    document.querySelectorAll('.titulo-duplicado').forEach(function (el) {
      el.classList.remove('titulo-duplicado');
    });
    if (dup && dup.classList.contains('titulo-secao')) {
      var dupTitulo = dup.querySelector('h2');
      if (!dupTitulo || dupTitulo.textContent.trim() === titulo ||
          ehHome) dup.classList.add('titulo-duplicado');
    }
    if (existente && existente.dataset.titulo === titulo &&
        existente.dataset.caminho === caminho.join('>')) {
      document.body.classList.add('pagina-interna-bloco');
      return;
    }
    if (existente) existente.remove();
    var div = document.createElement('div');
    div.className = 'topo-pagina-hero';
    div.dataset.titulo = titulo;
    div.dataset.caminho = caminho.join('>');
    var h = document.createElement('p');
    h.className = 'topo-pagina-titulo';
    h.setAttribute('aria-hidden', 'true');
    h.textContent = titulo;
    var nav2 = document.createElement('nav');
    nav2.className = 'topo-pagina-caminho';
    nav2.setAttribute('aria-label', 'Você está aqui');
    caminho.forEach(function (item, i) {
      if (i) {
        var seta = document.createElement('span');
        seta.className = 'caminho-seta';
        seta.setAttribute('aria-hidden', 'true');
        seta.textContent = '→';
        nav2.appendChild(seta);
      }
      if (i === 0) {
        var a = document.createElement('a');
        a.href = '/';
        a.textContent = item;
        nav2.appendChild(a);
      } else {
        var s = document.createElement('span');
        if (i === caminho.length - 1) s.setAttribute('aria-current', 'page');
        s.textContent = item;
        nav2.appendChild(s);
      }
    });
    div.appendChild(h);
    div.appendChild(nav2);
    var hero = topo.querySelector('.topo-hero');
    var busca = topo.querySelector('.busca-topo');
    var navEl = topo.querySelector('.nav');
    if (hero) topo.insertBefore(div, hero);
    else if (busca) topo.insertBefore(div, busca);
    else if (navEl) topo.insertBefore(div, navEl);
    else topo.appendChild(div);
    document.body.classList.add('pagina-interna-bloco');
  }
  function ligarTudo() { ligar(); ligarMenuPagina(); ligarBuscaTopo(); ligarTituloPagina(); ligarAcoesTopo(); ligarRodapeAcoes(); }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', ligarTudo);
  } else {
    ligarTudo();
  }
  /* Home troca o menu a cada rota: observa e religa os grupos novos. */
  new MutationObserver(ligar).observe(document.documentElement, {
    childList: true, subtree: true
  });
  /* Rotas internas da home (#envie, #anuncie, #noticias…) trocam o
     conteúdo sem recarregar: o título do cabeçalho acompanha a rota. */
  var timerTitulo = null;
  function agendarTitulo() {
    clearTimeout(timerTitulo);
    timerTitulo = setTimeout(ligarTituloPagina, 60);
  }
  window.addEventListener('hashchange', agendarTitulo);
  var mainEl = document.querySelector('main');
  if (mainEl) {
    new MutationObserver(agendarTitulo).observe(mainEl, {
      childList: true, subtree: false
    });
  }
})();
