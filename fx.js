/* Spare Autos — motion layer: part drawings + scroll-linked UI.
   No dependencies. Everything here is progressive: without this file or with
   reduced motion the page stays fully usable and static. */
(function () {
  'use strict';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia('(pointer: fine)').matches;
  var docEl = document.documentElement;
  docEl.classList.add('fx');
  if (reduce) docEl.classList.add('fx-reduce');

  /* ================================================================
     1. PART DRAWINGS. Each one traces itself in once (CSS), then moves
        the way the real part does. No words inside a drawing: the
        movement explains it. Everything speeds up a little while you
        scroll or point at the drawing.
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
      var q = function (s) { return svg.querySelector(s); };
      var rotor = q('[data-rotor]'), slow = q('[data-rotor-slow]'), rev = q('[data-rotor-rev]'), par = q('[data-par]');
      var spring = q('[data-spring]'), lower = q('[data-lower]'), vib = q('[data-vib]'), clamp_ = q('[data-clamp]'), heat = svg.querySelectorAll('[data-heat]');
      var signal = q('[data-signal]'), teeth = rotor ? parseFloat(rotor.dataset.teeth || 0) : 0;
      var wheels = svg.querySelectorAll('[data-wheel]'), bob = q('[data-bob]'), road = q('.bp-road');
      var len = spring ? parseFloat(spring.dataset.len) : 0, top = spring ? parseFloat(spring.dataset.top) : 0;
      if (spring) spring.style.transformOrigin = '0px ' + top + 'px';
      var hero = svg.closest('.hero, .page-hero'), card = svg.closest('.tcard');
      var angle = 0, boost = 0, hover = 0, brake = 0, tBrake = 0, tx = 0, ty = 0, px = 0, py = 0, onScreen = false;
      var base = teeth ? 0.05 : clamp_ ? 0.22 : 0.08;
      if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { onScreen = es[0].isIntersecting; }).observe(svg);
      else onScreen = true;
      if (finePointer && hero) {
        hero.addEventListener('pointermove', function (ev) {
          var r = hero.getBoundingClientRect();
          tx = ((ev.clientX - r.left) / r.width - .5) * 2; ty = ((ev.clientY - r.top) / r.height - .5) * 2;
        }, { passive: true });
        hero.addEventListener('pointerleave', function () { tx = 0; ty = 0; }, { passive: true });
      }
      if (card) { card.addEventListener('pointerenter', function () { hover = 1; }); card.addEventListener('pointerleave', function () { hover = 0; }); }
      tasks.push(function (d, k) {
        if (!onScreen || document.hidden || stagePaused) return;
        if (inStage && !svg.classList.contains('is-on') && !svg.classList.contains('was-on')) { tBrake = 0; brake = 0; return; }
        var t = (performance.now() - t0) / 1000;
        boost += (Math.min(Math.abs(d), 80) * 0.05 + hover * 0.5 - boost) * 0.06;
        if (clamp_) {                                    // brake: runs free, then the caliper closes and the disc stops
          tBrake += k / 60;
          var c = tBrake % 7, want = c > 3.4 && c < 5.2 ? 1 : 0;
          brake += (want - brake) * (want ? 0.035 : 0.05);
          clamp_.style.transform = 'translate(' + (-brake * 7).toFixed(2) + 'px,0px)';
          heat.forEach(function (h) { h.style.opacity = (brake * (h.classList.contains('bp-padglow') ? 0.85 : 0.2)).toFixed(3); });
        }
        var step = (base + boost) * (1 - brake * 0.985);
        angle += step * k;
        if (rotor) rotor.style.transform = 'rotate(' + (angle % 360).toFixed(3) + 'deg)';
        if (slow) slow.style.transform = 'rotate(' + ((angle * 0.35) % 360).toFixed(3) + 'deg)';
        if (rev) rev.style.transform = 'rotate(' + ((-angle * 0.6) % 360).toFixed(3) + 'deg)';
        if (signal) {                                    // one full wave for every tooth that passes the sensor tip
          var ph = angle * teeth / 360 * 2 * Math.PI, w = 'M36,-452 L96,-452';
          for (var x = 98; x <= 400; x += 5) w += ' L' + x + ',' + (-452 - 26 * Math.sin((x - 96) / 52 * 2 * Math.PI - ph) * Math.min(1, (x - 96) / 90)).toFixed(1);
          signal.setAttribute('d', w);
        }
        if (spring && lower) {
          var dd = Math.sin(t * 1.7) * 20 + Math.sin(t * 4.1) * 4 + boost * 6;   // road input: slow swell plus a little chatter
          lower.style.transform = 'translate(0px,' + (-dd).toFixed(2) + 'px)';
          spring.style.transform = 'scale(1,' + ((len - dd) / len).toFixed(4) + ')';
        }
        if (vib) vib.style.transform = 'translate(' + (Math.sin(t * 9) * 1.4).toFixed(2) + 'px,' + (Math.sin(t * 13.5) * 3).toFixed(2) + 'px)';
        if (wheels.length) {
          var va = angle * 14;
          wheels.forEach(function (w2) { w2.style.transform = 'rotate(' + (va % 360).toFixed(2) + 'deg)'; });
          if (bob) bob.style.transform = 'translate(0px,' + (Math.sin(t * 5.2) * 1.6 + Math.sin(t * 2.1) * 1.4).toFixed(2) + 'px)';
          if (road) road.style.strokeDashoffset = (va * 0.62).toFixed(1);
        }
        if (hero) {
          px += (tx - px) * 0.05; py += (ty - py) * 0.05;
          par.style.transform = 'translate(' + (px * 14).toFixed(2) + 'px,' + (py * 10).toFixed(2) + 'px)';
        }
      });
    });
  }

  /* Hero stage: the drawings take turns. The outgoing one retracts, the next one traces in.
     The bars pick a drawing; the pause button stops everything on the page that moves by itself. */
  var stagePaused = false;
  function initCycle() {
    var stage = document.querySelector('[data-cycle]');
    if (!stage) return;
    var items = stage.querySelectorAll('svg.bp'), nav = document.querySelector('.stage-nav');
    var btns = nav.querySelectorAll('[data-show]'), pauseBtn = nav.querySelector('[data-stage-pause]');
    var cur = 0, timer = 0, HOLD = 7000, visible = true;
    nav.style.setProperty('--cycle', HOLD + 'ms');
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
      var stop = reduce || stagePaused || !visible || document.hidden;
      nav.classList.toggle('paused', stop);
      docEl.classList.toggle('motion-paused', stagePaused);
      if (!stop) timer = setTimeout(function () { show((cur + 1) % items.length); }, HOLD);
    }
    btns.forEach(function (b, i) { b.addEventListener('click', function () { show(i); }); });
    pauseBtn.addEventListener('click', function () {
      stagePaused = !stagePaused;
      pauseBtn.setAttribute('aria-pressed', stagePaused ? 'true' : 'false');
      if (!stagePaused) mark();
      schedule();
    });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible && !stagePaused) mark(); schedule(); }).observe(stage);
    document.addEventListener('visibilitychange', function () { if (!document.hidden && !stagePaused) mark(); schedule(); });
    // first drawing traces in on load
    requestAnimationFrame(function () { items[0].classList.add('is-on'); });
    mark(); schedule();
  }

  /* Mumbai to Delhi: the van crosses as the section scrolls past; its wheels roll the distance it covers. */
  function initRoute() {
    var el = document.querySelector('[data-route]');
    if (!el) return;
    var van = el.querySelector('.route-van'), line = el.querySelector('.route-line s'), wheels = el.querySelectorAll('[data-wheel]'), bob = el.querySelector('[data-bob]');
    var cur = 0, x = 0, back = false;
    function paint(p) {
      var span = el.clientWidth - van.offsetWidth, nx = p * span;
      if (Math.abs(nx - x) > 0.2) { back = nx < x; van.classList.toggle('back', back); }
      x = nx;
      var turn = x / (van.offsetWidth * 70 / 848) * 180 / Math.PI;       // wheel radius is 70 of the 848-unit wide van
      van.style.transform = 'translate3d(' + x.toFixed(2) + 'px,0,0)';
      line.style.transform = 'scaleX(' + ((x + van.offsetWidth / 2) / (el.clientWidth || 1)).toFixed(4) + ')';
      wheels.forEach(function (w) { w.style.transform = 'rotate(' + ((back ? -turn : turn) % 360).toFixed(2) + 'deg)'; });
    }
    if (reduce) { paint(1); return; }
    tasks.push(function () {
      var r = el.getBoundingClientRect();
      if (r.bottom < -40 || r.top > vh + 40) return;
      var target = clamp((vh * 0.9 - r.top) / (vh * 0.62), 0, 1);
      cur += (target - cur) * 0.07;
      if (Math.abs(target - cur) < 0.0004) cur = target;
      paint(cur);
      if (bob) bob.style.transform = 'translate(0px,' + (Math.sin(performance.now() / 90) * Math.min(5, Math.abs(target - cur) * 60)).toFixed(2) + 'px)';
    });
  }

  /* Brand marks: one slow, endless row. Everything is grey except the mark nearest the middle,
     which fades into colour as it arrives and back to grey as it leaves. The row eases to a stop
     under the pointer, a finger or keyboard focus, and with the pause button on the hero. */
  function initLogos() {
    var view = document.querySelector('.ls-row');
    if (!view || reduce) return;
    var SPEED = 22;                                      // pixels a second
    var set = view.querySelector('.ls-set'), track = document.createElement('div'), marks = [], setW = 0, x = null, v = 0, hold = false, seen = true;
    track.className = 'ls-track'; view.appendChild(track); track.appendChild(set); view.classList.add('moving');
    function build() {
      while (track.children.length > 1) track.removeChild(track.lastChild);
      setW = set.offsetWidth; if (!setW) return;
      var copies = Math.ceil(view.clientWidth / setW) + 1;
      for (var c = 0; c < copies; c++) {
        var dup = set.cloneNode(true); dup.setAttribute('aria-hidden', 'true');
        dup.querySelectorAll('a').forEach(function (a) { a.tabIndex = -1; });
        track.appendChild(dup);
      }
      marks = [].map.call(track.querySelectorAll('a'), function (a) { return { el: a, at: a.offsetLeft + a.offsetWidth / 2, c: -1 }; });
      if (x === null) x = marks[0].at + setW - view.clientWidth / 2;       // start with the first mark in the middle
      x = ((x % setW) + setW) % setW;
      paint();
    }
    function paint() {
      track.style.transform = 'translate3d(' + (-x).toFixed(2) + 'px,0,0)';
      var mid = x + view.clientWidth / 2, near = 0, i;
      for (i = 1; i < marks.length; i++) if (Math.abs(marks[i].at - mid) < Math.abs(marks[near].at - mid)) near = i;
      for (i = 0; i < marks.length; i++) {
        var c = 0;
        if (i === near) {                                // colour is zero exactly half way to the neighbour, so two marks are never lit together
          var nb = marks[near + (mid > marks[near].at ? 1 : -1)], half = nb ? Math.abs(nb.at - marks[near].at) / 2 : 90;
          c = clamp((1 - Math.abs(marks[near].at - mid) / half) * 1.5, 0, 1); c = c * c * (3 - 2 * c);
        }
        if (Math.abs(c - marks[i].c) > 0.004 || (c === 0 && marks[i].c !== 0)) { marks[i].c = c; marks[i].el.style.setProperty('--c', c.toFixed(3)); }
      }
    }
    view.addEventListener('pointerenter', function () { hold = true; }); view.addEventListener('pointerleave', function () { hold = false; });
    view.addEventListener('pointercancel', function () { hold = false; });
    view.addEventListener('focusin', function () { hold = true; }); view.addEventListener('focusout', function () { hold = false; });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; }).observe(view);
    build(); window.addEventListener('load', build); window.addEventListener('resize', build);
    tasks.push(function (d, k) {
      if (!seen || document.hidden || !setW) return;
      v += ((hold || stagePaused ? 0 : SPEED) - v) * Math.min(1, 0.04 * k);
      if (v < 0.05) return;
      x = (x + v * k / 60) % setW;
      paint();
    });
  }

  /* Exploded brake corner: scroll position pulls the assembly apart along its axis. */
  function initExplode() {
    var sec = document.querySelector('[data-explode]');
    if (!sec) return;
    var svg = sec.querySelector('.xv'), parts = sec.querySelectorAll('.xp'), all = sec.querySelector('[data-xall]'), links = sec.querySelectorAll('[data-hl]');
    var cur = 0;
    var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) { if (es[0].isIntersecting) { svg.classList.add('is-on'); io.disconnect(); } }, { threshold: 0.3 }) : null;
    if (io) io.observe(svg); else svg.classList.add('is-on');
    function paint(p) {
      var e = p * p * (3 - 2 * p);
      parts.forEach(function (g) { g.style.transform = 'translate(' + (parseFloat(g.dataset.x) * e).toFixed(2) + 'px,' + (parseFloat(g.dataset.y) * e).toFixed(2) + 'px)'; });
      if (all) all.style.transform = 'translate(' + (250 - 280 * e).toFixed(2) + 'px,0px)';
      svg.classList.toggle('exploded', e > 0.62);
    }
    links.forEach(function (a) {
      function on() { svg.dataset.hl = a.dataset.hl; } function off() { delete svg.dataset.hl; }
      a.addEventListener('pointerenter', on); a.addEventListener('pointerleave', off); a.addEventListener('focus', on); a.addEventListener('blur', off);
    });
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
      docEl.classList.toggle('past-hero', sy > vh * 0.6);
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

  var lastT = performance.now();
  function loop() {
    var now = performance.now(), k = Math.min(3, (now - lastT) / 16.67);   // 1 at 60 frames a second, so speed is the same on every screen
    lastT = now;
    sy = window.scrollY;
    var d = sy - lastSy;
    for (var i = 0; i < tasks.length; i++) tasks[i](d, k);
    lastSy = sy;
    requestAnimationFrame(loop);
  }

  function boot() {
    initBlueprint(); initCycle(); initExplode(); initOdometer(); initHeader(); initTracks(); initDraw(); initDepth(); initCounts(); initMagnet(); initRoute(); initLogos();
    window.addEventListener('resize', function () { vh = window.innerHeight; });
    requestAnimationFrame(function () { docEl.classList.add('fx-ready'); });
    requestAnimationFrame(loop);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
