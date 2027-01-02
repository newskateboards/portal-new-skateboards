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
  function ligarTudo() { ligar(); ligarMenuPagina(); ligarBuscaTopo(); ligarRodapeAcoes(); }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', ligarTudo);
  } else {
    ligarTudo();
  }
  /* Home troca o menu a cada rota: observa e religa os grupos novos. */
  new MutationObserver(ligar).observe(document.documentElement, {
    childList: true, subtree: true
  });
})();
