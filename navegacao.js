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
  function ligar() {
    grupos().forEach(function (grupo) {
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
      grupo.addEventListener('focusin', function () { abrir(grupo); });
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
      btn.innerHTML = '<span class="barra amarela"></span>' +
        '<span class="barra vermelha"></span><span class="barra azul"></span>';
      var topo = document.querySelector('.topo-inner');
      if (topo) topo.appendChild(btn);
    }
    btn.addEventListener('click', function () {
      var aberta = barra.classList.toggle('aberta');
      btn.setAttribute('aria-expanded', aberta ? 'true' : 'false');
      btn.setAttribute('aria-label', aberta ? 'Fechar menu' : 'Abrir menu');
    });
  }
  function ligarTudo() { ligar(); ligarMenuPagina(); }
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
