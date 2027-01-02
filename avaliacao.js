// Avaliação de pista: nota fica no navegador; comentário vai p/ moderação.
(function(){
  var box=document.querySelector('[data-avaliacao-pista]'); if(!box) return;
  var chave='portal-avaliacao:'+location.pathname;
  var nota=parseInt(localStorage.getItem(chave)||'0',10);
  var campo=box.querySelector('input[name="nota"]');
  var msg=box.querySelector('.avaliacao-msg');
  function pintar(){
    box.querySelectorAll('.estrela').forEach(function(b){
      var ativa=parseInt(b.dataset.nota,10)<=nota;
      b.classList.toggle('ativa',ativa);
      b.setAttribute('aria-pressed',ativa?'true':'false');
    });
    if(campo) campo.value=nota||'';
    if(msg) msg.textContent=nota?('Sua nota: '+nota+' de 5 (guardada neste aparelho).'):'Toque numa estrela para avaliar.';
  }
  box.querySelectorAll('.estrela').forEach(function(b){
    b.addEventListener('click',function(){
      nota=parseInt(b.dataset.nota,10);
      localStorage.setItem(chave,String(nota));
      pintar();
    });
  });
  pintar();
})();
