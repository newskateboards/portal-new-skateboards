'use strict';
/* Tempo no rolê — previsão Open-Meteo (gratuito, sem chave) nas páginas de
   pista com coordenada. Cache de 1h no cliente; falha = bloco some sem
   quebrar a página. Crédito Open-Meteo exibido no bloco. */
(function () {
  var el = document.querySelector('[data-tempo-pista]');
  if (!el) return;
  var lat = el.getAttribute('data-lat'), lon = el.getAttribute('data-lon');
  if (!lat || !lon) { el.remove(); return; }
  var lang = (localStorage.getItem('portal-lang') || 'pt').slice(0, 2);
  var T = {
    pt: { hoje: 'Hoje', amanha: 'Amanhã', chuva: 'chuva', vento: 'vento', carregando: 'Carregando previsão…', credito: 'Previsão: Open-Meteo', vereditoSeco: 'Pista seca no rolê — só vai! 🛹', vereditoChuva: 'Chance de chuva — confere antes de sair e leva pano pra secar a pista.' },
    es: { hoje: 'Hoy', amanha: 'Mañana', chuva: 'lluvia', vento: 'viento', carregando: 'Cargando pronóstico…', credito: 'Pronóstico: Open-Meteo', vereditoSeco: 'Pista seca — ¡a patinar! 🛹', vereditoChuva: 'Posible lluvia — revisa antes de salir.' },
    en: { hoje: 'Today', amanha: 'Tomorrow', chuva: 'rain', vento: 'wind', carregando: 'Loading forecast…', credito: 'Forecast: Open-Meteo', vereditoSeco: 'Dry park — go skate! 🛹', vereditoChuva: 'Rain possible — check before you go.' }
  }[lang] || null;
  if (!T) T = { hoje: 'Hoje', amanha: 'Amanhã', chuva: 'chuva', vento: 'vento', carregando: 'Carregando previsão…', credito: 'Previsão: Open-Meteo', vereditoSeco: 'Pista seca no rolê — só vai! 🛹', vereditoChuva: 'Chance de chuva — confere antes de sair.' };
  var ICONES = { 0: '☀️', 1: '🌤️', 2: '⛅', 3: '☁️', 45: '🌫️', 48: '🌫️', 51: '🌦️', 53: '🌦️', 55: '🌦️', 61: '🌧️', 63: '🌧️', 65: '🌧️', 80: '🌦️', 81: '🌧️', 82: '⛈️', 95: '⛈️', 96: '⛈️', 99: '⛈️' };
  function render(d) {
    try {
      var dias = d.daily, html = '';
      for (var i = 0; i < 2; i++) {
        var chuva = dias.precipitation_probability_max[i];
        html += '<div class="tempo-dia"><strong>' + (i === 0 ? T.hoje : T.amanha) + '</strong>' +
          '<span class="tempo-icone" aria-hidden="true">' + (ICONES[dias.weather_code[i]] || '🌡️') + '</span>' +
          '<span>' + Math.round(dias.temperature_2m_min[i]) + '°–' + Math.round(dias.temperature_2m_max[i]) + '°C</span>' +
          '<span>💧 ' + (chuva == null ? '—' : chuva + '%') + ' ' + T.chuva + '</span>' +
          '<span>💨 ' + Math.round(dias.wind_speed_10m_max[i]) + ' km/h</span></div>';
      }
      var choveHoje = (dias.precipitation_probability_max[0] || 0) >= 50;
      el.innerHTML = '<h2>🌦️ ' + el.getAttribute('data-titulo') + '</h2><div class="tempo-grade">' + html + '</div>' +
        '<p class="tempo-veredito">' + (choveHoje ? T.vereditoChuva : T.vereditoSeco) + '</p>' +
        '<p class="credito">' + T.credito + ' · <a href="https://open-meteo.com/" target="_blank" rel="noopener">open-meteo.com</a></p>';
      el.hidden = false;
    } catch (e) { el.remove(); }
  }
  var chave = 'tempo-pista:' + lat + ',' + lon;
  try {
    var cache = JSON.parse(localStorage.getItem(chave) || 'null');
    if (cache && Date.now() - cache.t < 3600000) { render(cache.d); return; }
  } catch (e) { /* sem cache */ }
  el.innerHTML = '<p class="tempo-carregando">' + T.carregando + '</p>';
  el.hidden = false;
  var url = 'https://api.open-meteo.com/v1/forecast?latitude=' + encodeURIComponent(lat) +
    '&longitude=' + encodeURIComponent(lon) +
    '&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max' +
    '&timezone=America%2FSao_Paulo&forecast_days=2';
  fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) {
      try { localStorage.setItem(chave, JSON.stringify({ t: Date.now(), d: d })); } catch (e) {}
      render(d);
    })
    .catch(function () { el.remove(); });
})();
