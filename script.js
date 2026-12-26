/* Spare Autos — shared behaviour for every page. No dependencies, no build step. */
(function () {
  'use strict';
  var SA = window.SA_CONFIG || {};
  window.SA_LANDING_QUERY = location.search; // kept for campaign tags; the catalogue rewrites the address later
  var WA = SA.whatsapp || '919810136444';
  var EMAIL = SA.email || 'spareautos2025@gmail.com';
  var ROOT = document.documentElement;
  ROOT.classList.add('js');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var norm = function (s) { return String(s || '').toLowerCase().replace(/[\s.\-\/]/g, ''); };
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } }
  };
  var waLink = function (text) { return 'https://wa.me/' + WA + '?text=' + encodeURIComponent(text); };
  /* Every WhatsApp message and email started here ends with this line, so website enquiries are easy to
     spot and count: search WhatsApp for "from the website". No account or tracking is involved. */
  var pageName = (document.title.split(/[:|]/)[0] || 'Home').trim();
  var SOURCE = '\n\n(Sent from the website: ' + (/^spare autos$/i.test(pageName) ? 'Home' : pageName) + ')';
  var event = function (name, detail) { document.dispatchEvent(new CustomEvent('sa:event', { detail: { name: name, data: detail || {} } })); };
  var openWA = function (text) { window.open(waLink(text + SOURCE), '_blank', 'noopener'); };
  var openMail = function (subject, body) { window.location.href = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent('[Website] ' + subject) + '&body=' + encodeURIComponent(body + SOURCE); };
  $$('a[href^="https://wa.me/"]').forEach(function (a) {
    var u = new URL(a.href), t = u.searchParams.get('text') || 'Hello Spare Autos, ';
    a.href = 'https://wa.me' + u.pathname + '?text=' + encodeURIComponent(t + SOURCE);
  });
  /* The map is loaded from Google only when someone asks for it */
  $$('[data-load-map]').forEach(function (b) {
    b.addEventListener('click', function () {
      var box = b.closest('[data-map]'), f = document.createElement('iframe');
      f.src = box.dataset.map; f.title = box.dataset.title; f.referrerPolicy = 'no-referrer-when-downgrade'; f.allowFullscreen = true;
      box.textContent = ''; box.classList.add('on'); box.appendChild(f);
      event('map_open');
    });
  });

  /* ---------- Toast ---------- */
  var toastEl = $('#toast'), toastT;
  function toast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg; toastEl.classList.add('show');
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove('show'); }, 2600);
  }

  /* ---------- Scrim shared by drawers ---------- */
  var scrim = $('#scrim');
  var openLayer = null;
  function showScrim(on) {
    if (!scrim) return;
    if (on) { scrim.hidden = false; requestAnimationFrame(function () { scrim.classList.add('show'); }); }
    else { scrim.classList.remove('show'); setTimeout(function () { if (!openLayer) scrim.hidden = true; }, 250); }
  }
  function closeLayers() {
    if (openLayer) { openLayer.classList.remove('open'); openLayer.setAttribute('aria-hidden', 'true'); openLayer = null; }
    showScrim(false);
  }
  function openDrawer(el) {
    if (!el) return;
    if (openLayer && openLayer !== el) openLayer.classList.remove('open');
    el.classList.add('open'); el.setAttribute('aria-hidden', 'false'); openLayer = el; showScrim(true);
    setTimeout(function () { el.focus(); }, 50);
  }
  if (scrim) scrim.addEventListener('click', closeLayers);

  /* ---------- Mobile nav ---------- */
  var mnav = $('#mnav');
  $$('[data-open-menu]').forEach(function (b) { b.addEventListener('click', function () { openDrawer(mnav); }); });
  $$('[data-close-layer]').forEach(function (b) { b.addEventListener('click', closeLayers); });
  // Touch-friendly dropdown toggle
  $$('.dd > button').forEach(function (b) {
    b.addEventListener('click', function (e) {
      var dd = b.parentElement, isOpen = dd.classList.toggle('open');
      b.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
      e.stopPropagation();
    });
  });
  document.addEventListener('click', function () { $$('.dd.open').forEach(function (d) { d.classList.remove('open'); var b = $('button', d); if (b) b.setAttribute('aria-expanded', 'false'); }); });

  /* ---------- Reveal on scroll ---------- */
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -6% 0px' });
    $$('.reveal').forEach(function (el) { io.observe(el); });
  } else { $$('.reveal').forEach(function (el) { el.classList.add('in'); }); }

  var yr = $('#yr'); if (yr) yr.textContent = new Date().getFullYear();

  /* ---------- Quote list (kept in this browser only) ---------- */
  var QKEY = 'sa-quote-v2';
  var quote = store.get(QKEY, []);
  if (!Array.isArray(quote)) quote = [];
  var drawer = $('#drawer');
  function saveQuote() { store.set(QKEY, quote); renderQuote(); }
  function addToQuote(item, silent) {
    var pn = String(item.pn || '').trim();
    if (!pn) return;
    var found = quote.filter(function (q) { return norm(q.pn) === norm(pn) && (q.b || '') === (item.b || ''); })[0];
    if (found) found.qty = Math.min(999, (found.qty || 1) + (item.qty || 1));
    else quote.push({ pn: pn, b: item.b || '', d: item.d || '', qty: item.qty || 1 });
    saveQuote();
    event('quote_add', { brand: item.b || 'unlisted' });
    if (!silent) toast((item.b ? item.b + ' ' : '') + pn + ' added to your quote list');
  }
  window.SA_addToQuote = addToQuote;
  function quoteText() {
    var lines = quote.map(function (q) { return '• ' + [q.b, q.pn].filter(Boolean).join(' ') + (q.d ? ' (' + q.d + ')' : '') + ' × ' + (q.qty || 1); });
    return lines.join('\n');
  }
  function renderQuote() {
    var n = quote.reduce(function (a, q) { return a + 1; }, 0);
    $$('.q-count[data-qcount]').forEach(function (el) { el.textContent = n; el.classList.toggle('has', n > 0); });
    $$('[data-add]').forEach(function (b) {
      var on = quote.some(function (q) { return norm(q.pn) === norm(b.dataset.pn) && (q.b || '') === (b.dataset.brand || ''); });
      b.classList.toggle('added', on);
      var lab = $('.lab', b); if (lab) lab.textContent = on ? 'Added' : 'Add';
    });
    if (!drawer) return;
    var list = $('#q-lines'), empty = $('#q-empty');
    list.innerHTML = quote.map(function (q, i) {
      return '<li><div><div class="q-pn">' + esc(q.pn) + '</div><div class="q-meta">' + esc([q.b, q.d].filter(Boolean).join(' · ')) + '</div></div>' +
        '<div class="qty" aria-label="Quantity"><button type="button" data-qminus="' + i + '" aria-label="Fewer">−</button><input type="number" min="1" max="999" value="' + (q.qty || 1) + '" data-qinput="' + i + '" aria-label="Quantity for ' + esc(q.pn) + '"><button type="button" data-qplus="' + i + '" aria-label="More">+</button></div>' +
        '<button class="q-del" type="button" data-qdel="' + i + '" aria-label="Remove ' + esc(q.pn) + '">✕</button></li>';
    }).join('');
    empty.hidden = quote.length > 0;
    $('#drawer .drawer-foot').hidden = quote.length === 0;
  }
  if (drawer) {
    drawer.addEventListener('click', function (e) {
      var t = e.target.closest('button'); if (!t) return;
      if (t.dataset.qminus) { var a = quote[+t.dataset.qminus]; a.qty = Math.max(1, (a.qty || 1) - 1); saveQuote(); }
      else if (t.dataset.qplus) { var b = quote[+t.dataset.qplus]; b.qty = Math.min(999, (b.qty || 1) + 1); saveQuote(); }
      else if (t.dataset.qdel) { quote.splice(+t.dataset.qdel, 1); saveQuote(); }
    });
    drawer.addEventListener('change', function (e) {
      if (e.target.dataset.qinput) { var q = quote[+e.target.dataset.qinput]; q.qty = Math.max(1, Math.min(999, parseInt(e.target.value, 10) || 1)); saveQuote(); }
    });
    $('#q-whatsapp').addEventListener('click', function () {
      if (!quote.length) return;
      event('quote_send', { lines: quote.length });
      openWA('Hello Spare Autos, please quote price and availability for:\n' + quoteText() + '\n\nBusiness:\nCity:');
    });
    $('#q-form').addEventListener('click', function () {
      var onContact = !!$('#enquiry-form');
      if (onContact) { closeLayers(); prefillEnquiry(true); $('#enquiry').scrollIntoView(); }
      else window.location.href = (SA.root || '') + 'contact.html#enquiry';
    });
    $('#q-clear').addEventListener('click', function () { quote = []; saveQuote(); });
  }
  $$('[data-open-quote]').forEach(function (b) { b.addEventListener('click', function () { openDrawer(drawer); }); });
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-add]'); if (!b) return;
    e.preventDefault();
    addToQuote({ pn: b.dataset.pn, b: b.dataset.brand, d: b.dataset.desc });
  });
  renderQuote();

  /* ---------- Generic forms → email or WhatsApp (no server) ---------- */
  function collect(form) {
    var out = [], ok = true, first = null;
    $$('.field', form).forEach(function (f) {
      var inputs = $$('input, select, textarea', f);
      if (!inputs.length) return;
      var label = (f.dataset.label || ($('label', f) || {}).textContent || '').replace('*', '').replace(/\(.*\)/, '').trim();
      var val;
      if (inputs[0].type === 'checkbox') val = inputs.filter(function (i) { return i.checked; }).map(function (i) { return i.value; }).join(', ');
      else val = inputs[0].value.trim();
      var req = inputs[0].hasAttribute('required');
      var bad = req && !val;
      if (!bad && val && inputs[0].type === 'email') bad = !/^\S+@\S+\.\S+$/.test(val);
      if (!bad && val && inputs[0].type === 'tel') bad = val.replace(/\D/g, '').length < 8;
      f.classList.toggle('invalid', bad);
      if (bad) { ok = false; if (!first) first = inputs[0]; }
      if (val) out.push([label, val]);
    });
    if (first) first.focus();
    return ok ? out : null;
  }
  function message(form, pairs) {
    var intro = form.dataset.intro || 'Hello Spare Autos,';
    return intro + '\n\n' + pairs.map(function (p) { return p[0] + ': ' + p[1]; }).join('\n');
  }
  $$('form[data-form]').forEach(function (form) {
    var note = $('.form-note', form);
    var send = function (via) {
      var pairs = collect(form);
      if (!pairs) { if (note) note.textContent = 'Please fill in the highlighted fields.'; return; }
      var text = message(form, pairs);
      event('form_send', { form: form.dataset.subject || 'enquiry', via: via });
      if (via === 'wa') { openWA(text); if (note) note.textContent = 'WhatsApp opened with your message. Press send in WhatsApp to deliver it.'; }
      else { openMail(form.dataset.subject || 'Website enquiry', text); if (note) note.textContent = 'Your email app opened with the message filled in. Press send to deliver it.'; }
      if (form.id === 'enquiry-form') store.set('sa-last-enquiry', Date.now());
    };
    form.addEventListener('submit', function (e) { e.preventDefault(); send(form.dataset.default === 'wa' ? 'wa' : 'mail'); });
    $$('[data-send]', form).forEach(function (b) { b.addEventListener('click', function () { send(b.dataset.send); }); });
    form.addEventListener('input', function (e) { var f = e.target.closest('.field'); if (f) f.classList.remove('invalid'); });
  });

  /* Enquiry form prefill from the quote list */
  function prefillEnquiry(force) {
    var ta = $('#f-parts'); if (!ta || !quote.length) return;
    if (ta.value.trim() && !force) return;
    ta.value = quote.map(function (q) { return [q.b, q.pn].filter(Boolean).join(' ') + ' × ' + (q.qty || 1); }).join('\n');
  }
  prefillEnquiry(false);

  /* ---------- Call-back modal ---------- */
  var cb = $('#callback');
  function openModal(m) { if (!m) return; m.hidden = false; var f = $('input, select, textarea', m); if (f) setTimeout(function () { f.focus(); }, 30); }
  function closeModal(m) { if (m) m.hidden = true; }
  $$('[data-callback]').forEach(function (b) { b.addEventListener('click', function (e) { e.preventDefault(); closeLayers(); openModal(cb); }); });
  $$('.modal').forEach(function (m) {
    m.addEventListener('click', function (e) { if (e.target === m || e.target.closest('[data-close-modal]')) closeModal(m); });
  });

  /* ---------- Parts data (loaded on demand) ---------- */
  var partsReady = null;
  function loadParts() {
    if (window.SA_PARTS) return Promise.resolve(window.SA_PARTS);
    if (partsReady) return partsReady;
    partsReady = new Promise(function (res) {
      var s = document.createElement('script');
      s.src = (SA.root || '') + 'data/parts.js?v=' + (SA.v || '1');
      s.onload = function () { res(window.SA_PARTS || []); };
      s.onerror = function () { res([]); };
      document.head.appendChild(s);
    });
    return partsReady;
  }
  // Row format: [partNo, brand, description, group, make, fits, oe, stocked(1/0)]
  function searchParts(parts, q, limit) {
    var nq = norm(q), words = q.toLowerCase().split(/\s+/).filter(Boolean), out = [];
    if (!nq) return out;
    for (var i = 0; i < parts.length; i++) {
      var p = parts[i];
      var hitPn = norm(p[0]).indexOf(nq) > -1 || norm(p[6]).indexOf(nq) > -1;
      var hay = (p[1] + ' ' + p[2] + ' ' + p[3] + ' ' + p[4] + ' ' + p[5]).toLowerCase();
      var hitText = words.length && words.every(function (w) { return hay.indexOf(w) > -1; });
      // our own number that starts with what was typed comes first, then numbers containing it, then cross-references
      var at = norm(p[0]).indexOf(nq);
      if (hitPn || hitText) out.push([at === 0 ? 0 : at > 0 ? 1 : hitPn ? 2 : 3, i, p]);
    }
    out.sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
    return out.slice(0, limit || 8).map(function (r) { return r[2]; });
  }

  /* ---------- Search palette (Ctrl K) ---------- */
  var pal = $('#palette'), palQ = $('#pal-q'), palR = $('#pal-results');
  var PAGES = SA.pages || [];
  function renderPalette() {
    var q = palQ.value.trim();
    var ql = q.toLowerCase();
    var pages = PAGES.filter(function (p) { return !ql || (p.t + ' ' + p.k).toLowerCase().indexOf(ql) > -1; }).slice(0, q ? 5 : 8);
    var html = '';
    if (pages.length) html += '<li class="grp">Pages</li>' + pages.map(function (p) { return '<li><a href="' + (SA.root || '') + p.u + '"><span class="t">' + esc(p.t) + '</span><span class="s">' + esc(p.s || '') + '</span><span class="k">Page</span></a></li>'; }).join('');
    palR.innerHTML = html + (q ? '<li class="grp">Parts</li><li><span class="s" style="padding:8px 12px;display:block">Searching…</span></li>' : '');
    if (!q) return;
    loadParts().then(function (parts) {
      if (palQ.value.trim() !== q) return;
      var hits = searchParts(parts, q, 8);
      var phtml = hits.length ? hits.map(function (p) {
        return '<li><button type="button" data-padd="' + esc(p[0]) + '" data-pb="' + esc(p[1]) + '" data-pd="' + esc(p[2]) + '"><span class="t mono">' + esc(p[1]) + ' ' + esc(p[0]) + '</span><span class="s">' + esc(p[2]) + (p[4] ? ' · ' + esc(p[4]) : '') + '</span><span class="k">Add</span></button></li>';
      }).join('') : '<li><button type="button" data-padd="' + esc(q) + '" data-pb="" data-pd="Requested part"><span class="t">Not listed: add “' + esc(q) + '” to your quote list</span><span class="s">We check our brands and European suppliers for you</span><span class="k">Add</span></button></li>';
      palR.innerHTML = html + '<li class="grp">Parts</li>' + phtml + '<li><a href="' + (SA.root || '') + 'catalogue.html?q=' + encodeURIComponent(q) + '"><span class="t">See all results in the catalogue</span><span class="s">Filter by brand, part group and make</span><span class="k">↵</span></a></li>';
    });
  }
  function openPalette() { if (!pal) return; closeLayers(); pal.hidden = false; palQ.value = ''; renderPalette(); setTimeout(function () { palQ.focus(); }, 20); }
  function closePalette() { if (pal) pal.hidden = true; }
  if (pal) {
    $$('[data-open-search]').forEach(function (b) { b.addEventListener('click', openPalette); });
    palQ.addEventListener('input', renderPalette);
    pal.addEventListener('click', function (e) {
      if (e.target === pal) return closePalette();
      var b = e.target.closest('[data-padd]');
      if (b) { addToQuote({ pn: b.dataset.padd, b: b.dataset.pb, d: b.dataset.pd }); }
    });
    palQ.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { var first = $('a, button', palR.querySelector('li:not(.grp) + li, li:not(.grp)')); var go = palR.querySelector('a[href*="catalogue.html?q="]'); if (palQ.value.trim() && go) window.location.href = go.href; else if (first) first.click(); }
    });
  }
  document.addEventListener('keydown', function (e) {
    var typing = /input|textarea|select/i.test((e.target || {}).tagName || '');
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); openPalette(); }
    else if (e.key === '/' && !typing) { e.preventDefault(); openPalette(); }
    else if (e.key === 'Escape') { closePalette(); closeLayers(); $$('.modal').forEach(closeModal); }
  });

  /* ---------- Open now / closed, in India time ---------- */
  var H = SA.hours, stat = $$('[data-open-status]');
  if (H && stat.length) {
    var DAY = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
    var h12 = function (h) { return (h % 12 || 12) + (h < 12 ? ' am' : ' pm'); };
    var openOn = function (d) { return H.days.indexOf(d.getUTCDay()) > -1 && (H.closed || []).indexOf(d.toISOString().slice(0, 10)) < 0; };
    var tellHours = function () {
      var now = new Date(Date.now() + 5.5 * 3600e3), hr = now.getUTCHours(), open = openOn(now) && hr >= H.from && hr < H.to, txt;   // UTC fields now read as India time
      if (open) txt = 'Open now, until ' + h12(H.to);
      else if (openOn(now) && hr < H.from) txt = 'Closed now, opens at ' + h12(H.from);
      else {
        var d = new Date(now), n = 0;
        do { d.setUTCDate(d.getUTCDate() + 1); n++; } while (!openOn(d) && n < 14);
        txt = 'Closed now, opens ' + (n === 1 ? 'tomorrow' : DAY[d.getUTCDay()]) + ' at ' + h12(H.from);
      }
      stat.forEach(function (el) { el.textContent = txt; el.classList.add('open-stat'); el.classList.toggle('is-open', open); });
    };
    tellHours(); setInterval(tellHours, 60000);
  }

  /* ---------- Home: part finder ---------- */
  var finder = $('#finder');
  if (finder) {
    var tabs = $$('[role="tab"]', finder);
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(i); });
      t.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { var n = (i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length; select(n); tabs[n].focus(); }
      });
    });
    function select(i) {
      tabs.forEach(function (t, j) { t.setAttribute('aria-selected', i === j ? 'true' : 'false'); t.tabIndex = i === j ? 0 : -1; $('#' + t.getAttribute('aria-controls')).hidden = i !== j; });
    }
    var V = SA.vehicles || {};
    var mk = $('#v-make'), md = $('#v-model'), yy = $('#v-year'), gp = $('#v-group');
    Object.keys(V).forEach(function (m) { mk.add(new Option(m, m)); });
    mk.addEventListener('change', function () {
      md.length = 1; yy.length = 1;
      (V[mk.value] || []).forEach(function (m) { md.add(new Option(m, m)); });
      md.disabled = !mk.value; yy.disabled = true;
    });
    md.addEventListener('change', function () {
      yy.length = 1; var now = new Date().getFullYear();
      for (var y = now; y >= 2008; y--) yy.add(new Option(y, y));
      yy.disabled = !md.value;
    });
    $('#v-add').addEventListener('click', function () {
      if (!mk.value) { mk.focus(); toast('Choose a make first'); return; }
      var veh = [mk.value, md.value, yy.value].filter(Boolean).join(' ');
      addToQuote({ pn: (gp.value || 'Parts') + ' for ' + veh, b: '', d: 'Vehicle request · we confirm part numbers' });
      store.set('sa-vehicle', { make: mk.value, model: [md.value, yy.value].filter(Boolean).join(', ') });
      openDrawer(drawer);
    });
    var pnIn = $('#pn-input'), sug = $('#pn-suggest');
    pnIn.addEventListener('input', function () {
      var q = pnIn.value.trim();
      if (q.length < 2) { sug.innerHTML = ''; return; }
      loadParts().then(function (parts) {
        var hits = searchParts(parts, q, 6);
        sug.innerHTML = hits.map(function (p) {
          return '<li><button type="button" data-pick="' + esc(p[0]) + '" data-pb="' + esc(p[1]) + '" data-pd="' + esc(p[2]) + '"><span class="pn">' + esc(p[0]) + '</span><span>' + esc(p[1]) + '</span><span class="meta">' + esc(p[2]) + (p[4] ? ' · ' + esc(p[4]) : '') + (p[7] ? ' · usually stocked' : ' · sourced to order') + '</span></button></li>';
        }).join('');
      });
    });
    sug.addEventListener('click', function (e) {
      var b = e.target.closest('[data-pick]'); if (!b) return;
      addToQuote({ pn: b.dataset.pick, b: b.dataset.pb, d: b.dataset.pd }); pnIn.value = ''; sug.innerHTML = '';
    });
    $('#pn-add').addEventListener('click', function () {
      var q = pnIn.value.trim(); if (!q) { pnIn.focus(); return; }
      loadParts().then(function (parts) {
        var exact = parts.filter(function (p) { return norm(p[0]) === norm(q); })[0];
        addToQuote(exact ? { pn: exact[0], b: exact[1], d: exact[2] } : { pn: q, b: '', d: 'Requested part' });
        pnIn.value = ''; sug.innerHTML = '';
      });
    });
    pnIn.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); $('#pn-add').click(); } });
    $('#bulk-add').addEventListener('click', function () {
      var raw = $('#bulk-input').value.split(/\n+/).map(function (l) { return l.trim(); }).filter(Boolean);
      if (!raw.length) { $('#bulk-input').focus(); return; }
      loadParts().then(function (parts) {
        raw.forEach(function (l) {
          var m = l.match(/^(.*?)(?:\s*[x×,;\t]\s*|\s+)(\d{1,3})\s*$/i);
          var pn = m ? m[1].trim() : l, qty = m ? parseInt(m[2], 10) : 1;
          if (!pn) return;
          var hit = parts.filter(function (p) { return norm(p[0]) === norm(pn); })[0];
          addToQuote(hit ? { pn: hit[0], b: hit[1], d: hit[2], qty: qty } : { pn: pn, b: '', d: 'From bulk list', qty: qty }, true);
        });
        toast(raw.length + ' line' + (raw.length > 1 ? 's' : '') + ' added to your quote list');
        $('#bulk-input').value = ''; openDrawer(drawer);
      });
    });
  }

  /* Contact page: vehicle from finder */
  var vSaved = store.get('sa-vehicle', null);
  if (vSaved && $('#f-make') && !$('#f-make').value) { $('#f-make').value = vSaved.make; if ($('#f-model') && !$('#f-model').value) $('#f-model').value = vSaved.model || ''; }

  /* ---------- Catalogue page ---------- */
  var app = $('#catalogue-app');
  if (app) {
    var rows = $$('#parts-body tr');
    var data = rows.map(function (r) {
      return { el: r, pn: norm(r.dataset.pn) + ' ' + norm(r.dataset.oe || ''), text: (r.dataset.pn + ' ' + r.dataset.brand + ' ' + r.textContent).toLowerCase(), brand: r.dataset.brand, group: r.dataset.group, makes: (r.dataset.make || '').split('|'), stock: r.dataset.stock };
    });
    var fq = $('#f-q'), fb = $('#f-brand'), fg = $('#f-group'), fm = $('#f-make-c'), fa = $('#f-avail');
    var countEl = $('#cat-count'), pager = $('#pager'), emptyEl = $('#cat-empty'), chips = $('#active-chips');
    var PER = 25, page = 1, matches = data;
    var params = new URLSearchParams(window.location.search);
    if (params.get('q')) fq.value = params.get('q');
    if (params.get('brand')) fb.value = params.get('brand');
    if (params.get('group')) fg.value = params.get('group');
    if (params.get('make')) fm.value = params.get('make');
    if (params.get('avail')) fa.value = params.get('avail');
    function apply(keepPage) {
      // "words in quotes" are matched together, so "brake disc" does not also find a pad set for a Discovery
      var q = fq.value.trim(), nq = norm(q), quoted = /^"(.+)"$/.exec(q.toLowerCase()), words = quoted ? [quoted[1]] : q.toLowerCase().split(/\s+/).filter(Boolean);
      matches = data.filter(function (d) {
        if (fb.value && d.brand !== fb.value) return false;
        if (fg.value && d.group !== fg.value) return false;
        if (fm.value && d.makes.indexOf(fm.value) < 0) return false;
        if (fa.value && d.stock !== fa.value) return false;
        if (q && !(d.pn.indexOf(nq) > -1 || words.every(function (w) { return d.text.indexOf(w) > -1; }))) return false;
        return true;
      });
      if (!keepPage) page = 1;
      var pages = Math.max(1, Math.ceil(matches.length / PER));
      if (page > pages) page = pages;
      data.forEach(function (d) { d.el.hidden = true; });
      matches.slice((page - 1) * PER, page * PER).forEach(function (d, k) { d.el.hidden = false; d.el.style.setProperty('--r', k); });
      var tb = $('#parts-body'); if (tb) { tb.classList.remove('deal'); void tb.offsetWidth; tb.classList.add('deal'); }
      countEl.innerHTML = '<b>' + matches.length + '</b> of ' + data.length + ' part lines';
      emptyEl.hidden = matches.length > 0;
      $('#parts-table').hidden = matches.length === 0;
      $('#cat-empty-q').textContent = q || 'this part';
      // pager
      var html = '';
      if (pages > 1) {
        html += '<button type="button" data-pg="' + (page - 1) + '"' + (page === 1 ? ' disabled' : '') + ' aria-label="Previous page">‹</button>';
        for (var i = 1; i <= pages; i++) {
          if (i === 1 || i === pages || Math.abs(i - page) <= 1) html += '<button type="button" data-pg="' + i + '"' + (i === page ? ' aria-current="true"' : '') + '>' + i + '</button>';
          else if (Math.abs(i - page) === 2) html += '<span aria-hidden="true">…</span>';
        }
        html += '<button type="button" data-pg="' + (page + 1) + '"' + (page === pages ? ' disabled' : '') + ' aria-label="Next page">›</button>';
      }
      pager.innerHTML = html;
      // chips + URL
      var c = [];
      [[fq, 'Search: '], [fb, ''], [fg, ''], [fm, ''], [fa, '']].forEach(function (pair) {
        var el = pair[0]; if (!el.value) return;
        var lab = el.tagName === 'SELECT' ? el.options[el.selectedIndex].text : el.value;
        c.push('<button type="button" data-clear="' + el.id + '">' + esc(pair[1] + lab) + '</button>');
      });
      chips.innerHTML = c.join('');
      var p = new URLSearchParams();
      if (q) p.set('q', q); if (fb.value) p.set('brand', fb.value); if (fg.value) p.set('group', fg.value); if (fm.value) p.set('make', fm.value); if (fa.value) p.set('avail', fa.value);
      var qs = p.toString();
      try { history.replaceState(null, '', qs ? '?' + qs : window.location.pathname); } catch (e) { /* file:// */ }
    }
    [fb, fg, fm, fa].forEach(function (el) { el.addEventListener('change', function () { apply(); }); });
    var t; fq.addEventListener('input', function () { clearTimeout(t); t = setTimeout(apply, 120); });
    pager.addEventListener('click', function (e) { var b = e.target.closest('[data-pg]'); if (!b || b.disabled) return; page = +b.dataset.pg; apply(true); app.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' }); });
    chips.addEventListener('click', function (e) { var b = e.target.closest('[data-clear]'); if (!b) return; $('#' + b.dataset.clear).value = ''; apply(); });
    $('#f-reset').addEventListener('click', function () { [fq, fb, fg, fm, fa].forEach(function (el) { el.value = ''; }); apply(); });
    $('#cat-empty-add').addEventListener('click', function () { var q = fq.value.trim(); if (q) addToQuote({ pn: q, b: fb.value, d: 'Requested part' }); else openDrawer(drawer); });
    var ft = $('#filter-toggle'); if (ft) ft.addEventListener('click', function () { var f = $('#cat-filters'); var o = f.classList.toggle('open'); ft.setAttribute('aria-expanded', o ? 'true' : 'false'); });
    apply();
  }
})();
