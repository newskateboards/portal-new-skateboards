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
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', ligar);
  } else {
    ligar();
  }
  /* Home troca o menu a cada rota: observa e religa os grupos novos. */
  new MutationObserver(ligar).observe(document.documentElement, {
    childList: true, subtree: true
  });
})();
