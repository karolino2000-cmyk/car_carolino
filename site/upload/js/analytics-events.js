/* Цели GA4 и Яндекс Метрики: звонок, фото, отправленная заявка, почта. */
(function () {
  'use strict';

  var METRIKA_ID = 109160425;

  function track(goal, params) {
    if (typeof window.gtag === 'function') window.gtag('event', goal, params || {});
    if (typeof window.ym === 'function') window.ym(METRIKA_ID, 'reachGoal', goal, params || {});
  }

  document.addEventListener('click', function (event) {
    var link = event.target.closest && event.target.closest('a[href]');
    if (!link) return;
    var href = link.getAttribute('href');
    if (href.indexOf('tel:+375336225222') === 0) track('phone_click', { page: location.pathname });
    if (href.indexOf('mailto:') === 0) track('email_click', { page: location.pathname });
  });

  document.addEventListener('change', function (event) {
    var field = event.target;
    if (field.name === 'upload' && field.files && field.files.length) {
      track('photo_attach', { page: location.pathname });
    }
  });

  // Заявка засчитывается только после ответа сервера «1», а не по клику на кнопку.
  if (window.jQuery) {
    window.jQuery(document).ajaxSuccess(function (event, xhr, settings) {
      if (/mail\.php/.test(settings.url) && String(xhr.responseText).trim() === '1') {
        track('generate_lead', { page: location.pathname });
      }
    });
  }
})();
