/* Visit counting. Does nothing at all until ANALYTICS is filled in at the top of _build/build.py.
   Only counts what was clicked. It never sends names, phone numbers, VINs, part lists or anything typed in a form. */
(function () {
  'use strict';
  var A = (window.SA_CONFIG || {}).analytics || {};
  if (!A.provider || !A.id) return;
  var send = function () {}, queue = [], ready = false;
  /* Clicks made before the visitor presses Allow are dropped, not saved up. */
  function track(name, data) { if (ready) send(name, data || {}); else if (A.provider !== 'ga4') queue.push([name, data || {}]); }
  function go(fn) { send = fn; ready = true; queue.splice(0).forEach(function (q) { send(q[0], q[1]); }); }
  function load(src, attrs, done) {
    var s = document.createElement('script'); s.async = true; s.src = src;
    Object.keys(attrs || {}).forEach(function (k) { s.setAttribute(k, attrs[k]); });
    s.onload = done || null; document.head.appendChild(s);
  }
  function startGA() {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    /* Send the page address without its query (so catalogue searches are not recorded); keep only campaign tags. */
    var keep = new URLSearchParams();
    new URLSearchParams(window.SA_LANDING_QUERY || '').forEach(function (v, k) { if (/^utm_/.test(k)) keep.set(k, v); });
    var clean = location.origin + location.pathname + (keep.toString() ? '?' + keep : '');
    var ref = document.referrer.split(/[?#]/)[0];
    window.gtag('config', A.id, { page_location: clean, page_referrer: ref, allow_google_signals: false, allow_ad_personalization_signals: false });
    load('https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(A.id));
    go(function (n, d) { window.gtag('event', n, d); });
  }
  function startGoat() {
    load('https://gc.zgo.at/count.js', { 'data-goatcounter': 'https://' + A.id + '.goatcounter.com/count' }, function () {
      go(function (n) { if (window.goatcounter && window.goatcounter.count) window.goatcounter.count({ path: 'event/' + n, title: n, event: true }); });
    });
  }
  function choice(v) { try { if (v) localStorage.setItem('sa-analytics', v); return localStorage.getItem('sa-analytics'); } catch (e) { return v || null; } }
  function ask() {
    var d = document.createElement('div'); d.className = 'consent'; d.setAttribute('role', 'region'); d.setAttribute('aria-label', 'Visit counting');
    d.innerHTML = '<p>May we count visits and clicks to improve this site? <a href="privacy.html">Privacy</a></p><div><button type="button" data-c="no">No thanks</button><button type="button" data-c="yes">Allow</button></div>';
    d.addEventListener('click', function (e) { var b = e.target.closest('[data-c]'); if (!b) return; choice(b.dataset.c); d.remove(); if (b.dataset.c === 'yes') { window['ga-disable-' + A.id] = false; if (!window.gtag) startGA(); } });
    document.body.appendChild(d);
  }
  document.addEventListener('click', function (e) {
    if (!e.target.closest('[data-consent-reset]')) return;
    try { localStorage.removeItem('sa-analytics'); } catch (x) { /* private mode */ }
    window['ga-disable-' + A.id] = true;
    document.cookie.split(';').forEach(function (c) { var n = c.split('=')[0].trim(); if (/^_ga/.test(n)) document.cookie = n + '=; Max-Age=0; path=/'; });
    if (!document.querySelector('.consent')) ask();
  });
  if (A.provider === 'goatcounter') startGoat();
  else if (A.provider === 'ga4') { var c = choice(); if (c === 'yes') startGA(); else if (c !== 'no' && navigator.doNotTrack !== '1') {
    // Ask once the visitor starts reading, so the notice never sits on the first screen.
    var later = function () { if (window.scrollY < window.innerHeight * 0.35) return; window.removeEventListener('scroll', later); if (!choice() && !document.querySelector('.consent')) ask(); };
    window.addEventListener('scroll', later, { passive: true });
  } }

  document.addEventListener('sa:event', function (e) { track(e.detail.name, e.detail.data); });
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href]'); if (!a) return;
    var h = a.getAttribute('href');
    if (h.indexOf('https://wa.me/') === 0) track('whatsapp_click');
    else if (h.indexOf('tel:') === 0) track('call_click');
    else if (h.indexOf('mailto:') === 0) track('email_click');
    else if (/^downloads\//.test(h)) track('download', { file: h.split('/').pop() });
    else if (/maps\/search/.test(h)) track('directions_click');
  });
})();
