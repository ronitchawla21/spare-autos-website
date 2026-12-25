/* Spare Autos — motion layer: hero technical drawing + scroll-linked UI.
   No dependencies. Everything here is progressive: without WebGL or with
   reduced motion the page stays fully usable and static. */
(function () {
  'use strict';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia('(pointer: fine)').matches;
  var docEl = document.documentElement;
  docEl.classList.add('fx');
  if (reduce) docEl.classList.add('fx-reduce');

  /* ================================================================
     1. HERO DRAWING — a technical line drawing of a brake disc and
        caliper. It draws itself in once (CSS), then the rotor turns
        slowly like a wheel at walking pace, a little faster while you
        scroll, and the drawing leans gently toward the pointer.
     ================================================================ */
  function initBlueprint() {
    var svgs = document.querySelectorAll('svg.bp');
    if (!svgs.length) return;
    var t0 = performance.now();
    svgs.forEach(function (svg) {
      var inStage = !!svg.closest('[data-cycle]');
      // Drawings outside the hero stage trace themselves in when they scroll into view.
      if (!inStage) {
        if (reduce || !('IntersectionObserver' in window)) svg.classList.add('is-on');
        else {
          var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { svg.classList.add('is-on'); io.disconnect(); } }, { threshold: 0.2 });
          io.observe(svg);
        }
      }
      if (reduce) return;
      var rotor = svg.querySelector('[data-rotor]'), rev = svg.querySelector('[data-rotor-rev]'), par = svg.querySelector('[data-par]');
      var spring = svg.querySelector('[data-spring]'), lower = svg.querySelector('[data-lower]'), vib = svg.querySelector('[data-vib]');
      var len = spring ? parseFloat(spring.dataset.len) : 0, top = spring ? parseFloat(spring.dataset.top) : 0;
      if (spring) spring.style.transformOrigin = '0px ' + top + 'px';
      var hero = svg.closest('.hero, .page-hero');
      var host = hero || svg.closest('.tcard') || svg.parentElement;
      var angle = 0, boost = 0, tx = 0, ty = 0, px = 0, py = 0, onScreen = false;
      var base = svg.classList.contains('bp-hero') ? 0.06 : svg.classList.contains('bp-card') ? 0.05 : 0.035;
      if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { onScreen = es[0].isIntersecting; }).observe(svg);
      else onScreen = true;
      if (finePointer && hero) {
        host.addEventListener('pointermove', function (ev) {
          var r = host.getBoundingClientRect();
          tx = ((ev.clientX - r.left) / r.width - .5) * 2; ty = ((ev.clientY - r.top) / r.height - .5) * 2;
        }, { passive: true });
        host.addEventListener('pointerleave', function () { tx = 0; ty = 0; }, { passive: true });
      }
      tasks.push(function (d) {
        if (!onScreen || document.hidden) return;
        if (inStage && !svg.classList.contains('is-on') && !svg.classList.contains('was-on')) return;
        var t = (performance.now() - t0) / 1000;
        boost += (Math.min(Math.abs(d), 80) * 0.05 - boost) * 0.06;
        angle = (angle + base + boost) % 360;
        if (rotor) rotor.style.transform = 'rotate(' + angle.toFixed(3) + 'deg)';
        if (rev) rev.style.transform = 'rotate(' + (-angle * 0.6).toFixed(3) + 'deg)';
        if (spring && lower) {
          var dd = Math.sin(t * 1.7) * 20 + Math.sin(t * 4.1) * 4 + boost * 6;   // road input: slow swell plus a little chatter
          lower.style.transform = 'translate(0px,' + (-dd).toFixed(2) + 'px)';
          spring.style.transform = 'scale(1,' + ((len - dd) / len).toFixed(4) + ')';
        }
        if (vib) vib.style.transform = 'translate(' + (Math.sin(t * 9) * 1.2).toFixed(2) + 'px,' + (Math.sin(t * 13.5) * 2.6).toFixed(2) + 'px)';
        if (hero) {
          px += (tx - px) * 0.05; py += (ty - py) * 0.05;
          par.style.transform = 'translate(' + (px * 14).toFixed(2) + 'px,' + (py * 10).toFixed(2) + 'px)';
        }
      });
    });
  }

  /* Hero stage: the five part groups take turns. The outgoing drawing retracts, the next one traces in. */
  function initCycle() {
    var stage = document.querySelector('[data-cycle]');
    if (!stage) return;
    var items = stage.querySelectorAll('svg.bp'), btns = document.querySelectorAll('.bp-caption [data-show]');
    var cap = document.querySelector('.bp-caption');
    var cur = 0, timer = 0, HOLD = 7000, visible = true;
    if (cap) cap.style.setProperty('--cycle', HOLD + 'ms');
    function mark() {
      btns.forEach(function (b, i) {
        b.setAttribute('aria-pressed', i === cur ? 'true' : 'false');
        b.classList.remove('run');
        if (i === cur && !reduce) { void b.offsetWidth; b.classList.add('run'); }
      });
    }
    function show(i) {
      if (i === cur) return;
      var prev = items[cur];
      prev.classList.remove('is-on'); prev.classList.add('was-on');
      setTimeout(function () { prev.classList.remove('was-on'); }, 900);
      cur = i;
      setTimeout(function () { items[cur].classList.add('is-on'); }, reduce ? 0 : 380);
      mark(); schedule();
    }
    function schedule() {
      clearTimeout(timer);
      if (reduce || !visible || document.hidden) { if (cap) cap.classList.add('paused'); return; }
      if (cap) cap.classList.remove('paused');
      timer = setTimeout(function () { show((cur + 1) % items.length); }, HOLD);
    }
    btns.forEach(function (b, i) { b.addEventListener('click', function () { show(i); }); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; schedule(); }).observe(stage);
    document.addEventListener('visibilitychange', schedule);
    // first drawing traces in on load
    requestAnimationFrame(function () { items[0].classList.add('is-on'); });
    mark(); schedule();
  }

  /* Exploded brake corner: scroll position pulls the assembly apart along its axis. */
  function initExplode() {
    var sec = document.querySelector('[data-explode]');
    if (!sec) return;
    var svg = sec.querySelector('.xv'), parts = sec.querySelectorAll('.xp'), all = sec.querySelector('[data-xall]'), meter = sec.querySelector('[data-x-meter]');
    var cur = 0;
    var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) { if (es[0].isIntersecting) { svg.classList.add('is-on'); io.disconnect(); } }, { threshold: 0.3 }) : null;
    if (io) io.observe(svg); else svg.classList.add('is-on');
    function paint(p) {
      var e = p * p * (3 - 2 * p);
      parts.forEach(function (g) { g.style.transform = 'translate(' + (parseFloat(g.dataset.x) * e).toFixed(2) + 'px,' + (parseFloat(g.dataset.y) * e).toFixed(2) + 'px)'; });
      if (all) all.style.transform = 'translate(' + (250 - 280 * e).toFixed(2) + 'px,0px)';
      svg.classList.toggle('exploded', e > 0.62);
      if (meter) meter.style.transform = 'scaleX(' + p.toFixed(4) + ')';
    }
    if (reduce) { svg.classList.add('is-on'); paint(1); return; }
    paint(0);
    tasks.push(function () {
      var r = sec.getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return;
      var target = clamp((-r.top + vh * 0.15) / ((sec.offsetHeight - vh) * 0.8 || 1), 0, 1);
      cur += (target - cur) * 0.12;
      if (Math.abs(target - cur) < 0.0005) cur = target;
      paint(cur);
    });
  }

  /* Odometer: the year rolls with the timeline, digits carry like a real drum counter. */
  function initOdometer() {
    var odo = document.querySelector('[data-odo]');
    if (!odo) return;
    var sec = odo.closest('[data-draw]') || odo;
    var drums = odo.querySelectorAll('.drum > span'), label = odo.querySelector('[data-odo-label]');
    var stops = [[0, 1961], [0.18, 1961], [0.5, 2025], [0.72, 2026], [1, 2026]];
    var cur = reduce ? 2026 : 1961;
    function yearAt(p) {
      for (var i = 1; i < stops.length; i++) {
        if (p <= stops[i][0]) {
          var a = stops[i - 1], b = stops[i], k = (p - a[0]) / ((b[0] - a[0]) || 1);
          k = k * k * (3 - 2 * k);
          return a[1] + (b[1] - a[1]) * k;
        }
      }
      return 2026;
    }
    function paint(v) {
      var pos = [], n = drums.length;
      for (var i = 0; i < n; i++) {               // i = 0 is the units drum
        var p = (v / Math.pow(10, i)) % 10;
        if (i > 0) { var lower = pos[i - 1]; p = Math.floor(p) + (lower > 9 ? lower - 9 : 0); }
        pos[i] = p;
      }
      for (var j = 0; j < n; j++) drums[n - 1 - j].style.transform = 'translateY(' + (-pos[j] * 100 / 11).toFixed(3) + '%)';
      var y = Math.round(v); if (label.textContent !== String(y)) label.textContent = y;
    }
    paint(cur);
    if (reduce) return;
    tasks.push(function () {
      var r = sec.getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return;
      var target = yearAt(progressOf(sec, 0.75, 0.45));
      cur += (target - cur) * 0.12;
      if (Math.abs(target - cur) < 0.01) cur = target;
      paint(cur);
    });
  }

  /* ================================================================
     2. SCROLL-LINKED UI — one rAF loop, values eased toward targets.
        Native scrolling is never hijacked.
     ================================================================ */
  var vh = window.innerHeight, sy = window.scrollY, lastSy = sy;
  var tasks = [];
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function progressOf(el, startAt, endAt) { // 0 when el top hits startAt*vh, 1 when el bottom hits endAt*vh
    var r = el.getBoundingClientRect();
    var total = r.height + vh * (startAt - endAt);
    return clamp((vh * startAt - r.top) / (total || 1), 0, 1);
  }

  // Header: hide on the way down, return on the way up; hairline progress bar.
  function initHeader() {
    var h = document.querySelector('.site-header');
    if (!h) return;
    var bar = document.createElement('div'); bar.className = 'scroll-bar'; bar.setAttribute('aria-hidden', 'true'); h.appendChild(bar);
    var acc = 0;
    tasks.push(function () {
      var d = sy - lastSy;
      if (d !== 0) acc = (d > 0) === (acc > 0) ? acc + d : d;
      if (sy < 140) h.classList.remove('tuck');
      else if (acc > 60 && !document.body.classList.contains('lock')) h.classList.add('tuck');
      else if (acc < -30) h.classList.remove('tuck');
      h.classList.toggle('scrolled', sy > 8);
      var max = document.documentElement.scrollHeight - vh;
      bar.style.transform = 'scaleX(' + (max > 0 ? sy / max : 0).toFixed(4) + ')';
    });
  }

  // Pinned horizontal track (part groups). On small screens or reduced
  // motion it falls back to a native swipeable row.
  function initTracks() {
    document.querySelectorAll('[data-track]').forEach(function (sec) {
      var inner = sec.querySelector('[data-track-inner]'), counter = sec.querySelector('[data-track-count]');
      var meter = sec.querySelector('[data-track-meter]');
      var cards = inner ? inner.children : [];
      var x = 0, on = false, dist = 0;
      function layout() {
        on = !reduce && window.innerWidth >= 900;
        sec.classList.toggle('pinned', on);
        if (!on) { sec.style.height = ''; inner.style.transform = ''; return; }
        dist = Math.max(0, inner.scrollWidth - inner.parentElement.clientWidth);
        sec.style.height = (vh + dist) + 'px';
      }
      layout(); window.addEventListener('resize', layout);
      window.addEventListener('load', layout);
      tasks.push(function () {
        if (!on) return;
        var r = sec.getBoundingClientRect();
        var p = clamp(-r.top / ((sec.offsetHeight - vh) || 1), 0, 1);
        var target = -p * dist;
        x += (target - x) * 0.14;
        if (Math.abs(target - x) < 0.1) x = target;
        inner.style.transform = 'translate3d(' + x.toFixed(2) + 'px,0,0)';
        if (meter) meter.style.transform = 'scaleX(' + (dist ? -x / dist : 0).toFixed(4) + ')';
        if (counter && cards.length) {
          var idx = Math.min(cards.length, Math.round((dist ? -x / dist : 0) * (cards.length - 1)) + 1);
          if (counter.textContent !== String(idx)) counter.textContent = idx;
        }
      });
    });
  }

  // Brake disc: turns with scroll distance, spins up with scroll speed.
  function initSpin() {
    document.querySelectorAll('[data-spin]').forEach(function (el) {
      var angle = 0, speed = 0;
      tasks.push(function (d) {
        var r = el.getBoundingClientRect();
        if (r.bottom < -100 || r.top > vh + 100) return;
        speed += (d * 0.22 - speed) * 0.08;
        angle += speed + 0.04;
        el.style.transform = 'rotate(' + angle.toFixed(2) + 'deg)';
      });
    });
  }

  // Timeline / journey: a line draws with section progress; steps light up as it passes them.
  function initDraw() {
    document.querySelectorAll('[data-draw]').forEach(function (sec) {
      var line = sec.querySelector('[data-draw-line]'), steps = sec.querySelectorAll('[data-draw-step]');
      var cur = 0;
      tasks.push(function () {
        var target = reduce ? 1 : progressOf(sec, 0.75, 0.45);
        cur += (target - cur) * 0.12;
        if (line) line.style.setProperty('--p', cur.toFixed(4));
        steps.forEach(function (s, i) { s.classList.toggle('on', cur >= (i + 0.35) / steps.length || reduce); });
      });
    });
  }

  // Parallax for media marked [data-depth] (small amounts only).
  function initDepth() {
    var els = document.querySelectorAll('[data-depth]');
    if (reduce || !els.length) return;
    tasks.push(function () {
      els.forEach(function (el) {
        var r = el.parentElement.getBoundingClientRect();
        if (r.bottom < 0 || r.top > vh) return;
        var c = (r.top + r.height / 2 - vh / 2) / vh;
        el.style.transform = 'translate3d(0,' + (c * parseFloat(el.dataset.depth) * -100).toFixed(1) + 'px,0) scale(1.08)';
      });
    });
  }

  // Count-ups for real figures (part lines, stock).
  function initCounts() {
    var els = document.querySelectorAll('[data-count]');
    if (!els.length) return;
    function run(el) {
      var to = parseFloat(el.dataset.count), from = parseFloat(el.dataset.from || 0), t0 = performance.now(), dur = 1400;
      if (reduce) { el.textContent = to; return; }
      (function tick(now) {
        var k = clamp((now - t0) / dur, 0, 1); k = 1 - Math.pow(1 - k, 4);
        el.textContent = Math.round(from + (to - from) * k);
        if (k < 1) requestAnimationFrame(tick);
      })(t0);
    }
    if (!('IntersectionObserver' in window)) { els.forEach(run); return; }
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { run(e.target); io.unobserve(e.target); } }); }, { threshold: 0.6 });
    els.forEach(function (el) { io.observe(el); });
  }

  // Pointer-following light on cards (answers the pointer, not decoration on load).
  function initSpot() {
    if (!finePointer) return;
    document.addEventListener('pointermove', function (ev) {
      var el = ev.target.closest && ev.target.closest('.spot');
      if (!el) return;
      var r = el.getBoundingClientRect();
      el.style.setProperty('--mx', (ev.clientX - r.left) + 'px');
      el.style.setProperty('--my', (ev.clientY - r.top) + 'px');
    }, { passive: true });
  }

  // Magnetic primary buttons (desktop only, small pull).
  function initMagnet() {
    if (!finePointer || reduce) return;
    document.querySelectorAll('.magnet').forEach(function (b) {
      b.addEventListener('pointermove', function (ev) {
        var r = b.getBoundingClientRect();
        var mx = (ev.clientX - r.left - r.width / 2) / r.width, my = (ev.clientY - r.top - r.height / 2) / r.height;
        b.style.transform = 'translate(' + (mx * 10).toFixed(1) + 'px,' + (my * 8).toFixed(1) + 'px)';
      });
      b.addEventListener('pointerleave', function () { b.style.transform = ''; });
    });
  }

  // Card tilt for brand tiles and part cards: follows the pointer within a few degrees.
  function initTilt() {
    if (!finePointer || reduce) return;
    document.querySelectorAll('[data-tilt]').forEach(function (el) {
      el.addEventListener('pointermove', function (ev) {
        var r = el.getBoundingClientRect();
        var px = (ev.clientX - r.left) / r.width - .5, py = (ev.clientY - r.top) / r.height - .5;
        el.style.transform = 'perspective(900px) rotateX(' + (-py * 5).toFixed(2) + 'deg) rotateY(' + (px * 6).toFixed(2) + 'deg)';
      });
      el.addEventListener('pointerleave', function () { el.style.transform = ''; });
    });
  }

  function loop() {
    sy = window.scrollY;
    var d = sy - lastSy;
    for (var i = 0; i < tasks.length; i++) tasks[i](d);
    lastSy = sy;
    requestAnimationFrame(loop);
  }

  function boot() {
    initBlueprint(); initCycle(); initExplode(); initOdometer(); initHeader(); initTracks(); initSpin(); initDraw(); initDepth(); initCounts(); initSpot(); initMagnet(); initTilt();
    window.addEventListener('resize', function () { vh = window.innerHeight; });
    requestAnimationFrame(function () { docEl.classList.add('fx-ready'); });
    requestAnimationFrame(loop);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
