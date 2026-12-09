/* IVIA Technologies: motion and interaction. Uses Motion (motion.dev) when it loads; every effect has a plain fallback. */
(function () {
  'use strict';
  var D = document, H = D.documentElement, W = window, M = W.Motion || null;
  /* Reduce Motion (also switched on by Android battery saver): skip big movement, keep fades and small loops */
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var touch = matchMedia('(hover: none)').matches;
  var lite = innerWidth < 900; // by width, so 'Request desktop site' on a phone gets the desktop version
  if (lite) H.classList.add('lite');
  var $ = function (s, r) { return (r || D).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || D).querySelectorAll(s)); };
  var EASE = [0.2, 0.8, 0.2, 1];
  function safe(fn) { try { fn(); } catch (e) { if (W.console) console.warn('[ivia]', e); } }

  /* ---------- reveals (fade-rise + scan line), on phones too */
  safe(function () {
    var groups = new Map();
    $$('[data-r]').forEach(function (el) {
      var p = el.parentElement, n = groups.get(p) || 0;
      el.style.setProperty('--d', Math.min(n * 0.08, 0.48) + 's');
      groups.set(p, n + 1);
    });
    var done = function (el) { setTimeout(function () { el.removeAttribute('data-r'); el.removeAttribute('data-scan'); el.style.removeProperty('--d'); el.classList.remove('in'); }, 1500); };
    var show = function (el) { el.classList.add('in'); done(el); };
    var els = $$('[data-r],[data-scan]');
    if (!('IntersectionObserver' in W)) { els.forEach(show); return; }
    // a fully clipped element never "intersects" (Chrome applies its own clip-path), so scan items are watched through their parent
    var waits = new Map();
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); (waits.get(e.target) || []).forEach(show); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0 });
    els.forEach(function (el) {
      var t = el.hasAttribute('data-scan') ? el.parentElement : el, l = waits.get(t);
      if (l) l.push(el); else { waits.set(t, [el]); io.observe(t); }
    });
  });
  W.__tk = 1; // the 3-second safety net in <head> can stand down

  /* ---------- headlines: words slide up out of a line mask (h1 at load, h2 when scrolled to) */
  safe(function () {
    var heads = $$('[data-words]').filter(function (h) { return !h.children.length; }), seen = null; // text-only: never flatten cards or links
    var play = function (h) {
      var inner = $$('.w > span', h);
      if (M && M.animate) M.animate(inner, { y: ['105%', '0%'] }, { duration: 1.1, delay: M.stagger(0.07, { startDelay: h.tagName === 'H1' ? 0.2 : 0 }), ease: [0.76, 0, 0.24, 1] });
      else inner.forEach(function (s, i) { s.style.transition = 'transform 1.1s cubic-bezier(.76,0,.24,1) ' + (i * 0.07) + 's'; s.style.transform = 'none'; });
    };
    if (!calm && 'IntersectionObserver' in W) seen = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { seen.unobserve(e.target); play(e.target); } });
    }, { rootMargin: '0px 0px -6% 0px' });
    heads.forEach(function (h) {
      var words = h.textContent.trim().split(/\s+/);
      h.setAttribute('aria-label', h.textContent.trim());
      h.innerHTML = words.map(function (w) { return '<span class="w" aria-hidden="true"><span>' + w.replace(/&/g, '&amp;').replace(/</g, '&lt;') + '</span></span>'; }).join(' ');
      h.classList.add('split');
      if (calm) return;
      $$('.w > span', h).forEach(function (s) { s.style.transform = 'translateY(105%)'; });
      if (seen) seen.observe(h); else play(h);
    });
  });

  /* ---------- live India clock in the header */
  safe(function () {
    var c = $$('.clock b'); if (!c.length) return;
    var f = new Intl.DateTimeFormat('en-US', { hour: '2-digit', minute: '2-digit', hour12: true, timeZone: 'Asia/Kolkata' });
    var t = function () { var v = f.format(new Date()); c.forEach(function (e) { e.textContent = v; }); };
    t(); setInterval(t, 15000);
  });

  /* ---------- header condenses into a pill after the first scroll */
  var hdr = $('#hdr');
  safe(function () {
    var on = false;
    var tick = function () { var y = scrollY > 40; if (y !== on) { on = y; hdr.classList.toggle('pill', y); } };
    addEventListener('scroll', tick, { passive: true }); tick();
  });

  /* ---------- menu (same full menu on phone and desktop) */
  safe(function () {
    var btn = $('.menu-btn'), menu = $('#menu'), lab = $('.mb-l', btn), lastFocus = null;
    $$('li, .mg-h', menu).forEach(function (el, i) { el.style.setProperty('--i', i); });
    function set(open) {
      H.classList.toggle('menu-open', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      lab.textContent = open ? 'Close' : 'Menu';
      if (open) { lastFocus = D.activeElement; setTimeout(function () { var a = $('a', menu); a && a.focus({ preventScroll: true }); }, 60); }
      else if (lastFocus) { lastFocus.focus({ preventScroll: true }); }
    }
    btn.addEventListener('click', function () { set(!H.classList.contains('menu-open')); });
    D.addEventListener('keydown', function (e) {
      if (!H.classList.contains('menu-open')) return;
      if (e.key === 'Escape') set(false);
      if (e.key === 'Tab') { // keep focus inside the menu + its button
        var f = [btn].concat($$('a', menu)), i = f.indexOf(D.activeElement);
        if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
        else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus(); }
      }
    });
    menu.addEventListener('click', function (e) { if (e.target.closest('a')) setTimeout(function () { set(false); }, 10); });
  });

  /* ---------- blinds page transition */
  safe(function () {
    var SS = null; try { SS = W.sessionStorage; } catch (e) {}
    if (H.classList.contains('bl-in')) {
      try { SS && SS.removeItem('bl'); } catch (e) {}
      H.classList.add('bl-out');
      requestAnimationFrame(function () { requestAnimationFrame(function () { H.classList.remove('bl-in'); }); });
      setTimeout(function () { H.classList.remove('bl-out'); }, 900);
    }
    addEventListener('pageshow', function (e) { if (e.persisted) H.classList.remove('leaving', 'bl-in', 'bl-out'); });
    if (calm) return;
    D.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href]');
      if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      if (a.target && a.target !== '_self') return;
      if (a.hasAttribute('download')) return;
      var u; try { u = new URL(a.href, location.href); } catch (x) { return; }
      if (u.origin !== location.origin || !/^https?:$/.test(u.protocol)) return;
      if (u.pathname === location.pathname && u.search === location.search) return; // same page / hash
      e.preventDefault();
      try { SS && SS.setItem('bl', '1'); } catch (x) {}
      H.classList.add('leaving');
      setTimeout(function () { location.href = u.href; }, 470);
    });
  });

  /* ---------- circuit canvas: chip on home, trace field on inner heroes */
  function circuit(cv, mode) {
    var ctx = cv.getContext('2d'); if (!ctx) return;
    var host = cv.parentElement, Wd = 0, Ht = 0, traces = [], chip = null, raf = 0, last = 0, mx = -1e4, my = -1e4, flash = 0, visible = true;
    var N = mode === 'chip' ? (lite ? 28 : 56) : (lite ? 12 : 24), G = 12;
    var rnd = function (a, b) { return a + Math.floor(Math.random() * (b - a + 1)); };
    function mk(pts) {
      var L = [0];
      for (var i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
      var t = { pts: pts, L: L, len: L[L.length - 1], pulses: [], hot: 0, next: Math.random() * 3 };
      var d = 0; while (d < t.len) { var p = at(t, d); if (p[0] < -4 || p[1] < -4 || p[0] > Wd + 4 || p[1] > Ht + 4) break; d += 8; }
      t.vis = Math.max(20, Math.min(d, t.len));
      return t;
    }
    function at(t, d) {
      var p = t.pts, L = t.L;
      for (var i = 1; i < p.length; i++) if (d <= L[i]) { var k = (d - L[i - 1]) / ((L[i] - L[i - 1]) || 1); return [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * k]; }
      return p[p.length - 1];
    }
    function dist(t, x, y) {
      var best = 1e9, p = t.pts;
      for (var i = 1; i < p.length; i++) {
        var ax = p[i - 1][0], ay = p[i - 1][1], bx = p[i][0], by = p[i][1], dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy;
        var k = l ? Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / l)) : 0;
        var d = Math.hypot(x - ax - dx * k, y - ay - dy * k); if (d < best) best = d;
      }
      return best;
    }
    function build() {
      var r = cv.getBoundingClientRect(); Wd = r.width; Ht = r.height;
      var dpr = Math.min(W.devicePixelRatio || 1, lite ? 1.5 : 2);
      cv.width = Math.round(Wd * dpr); cv.height = Math.round(Ht * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      traces = [];
      if (mode === 'chip') {
        var small = Wd < 900;
        var s = small ? Math.min(118, Wd * 0.3) : Math.max(140, Math.min(230, Math.min(Wd, Ht) * 0.23));
        var cx = small ? Wd * 0.5 : Wd * 0.6, cy = small ? Ht * 0.24 : Ht * 0.32;
        chip = { x: cx, y: cy, s: s };
        var per = Math.ceil(N / 4);
        for (var side = 0; side < 4; side++) for (var i = 0; i < per; i++) {
          var t = (i + 1) / (per + 1), px, py, dx = 0, dy = 0;
          if (side === 0) { px = cx - s / 2 + t * s; py = cy - s / 2; dy = -1; }
          else if (side === 1) { px = cx + s / 2; py = cy - s / 2 + t * s; dx = 1; }
          else if (side === 2) { px = cx + s / 2 - t * s; py = cy + s / 2; dy = 1; }
          else { px = cx - s / 2; py = cy + s / 2 - t * s; dx = -1; }
          var pts = [[px, py]], x = px, y = py, a = 10 + rnd(0, 4) * G;
          x += dx * a; y += dy * a; pts.push([x, y]);
          var off = t - 0.5, sg = off < 0 ? -1 : 1, dl = Math.abs(off) * s * 1.3 + rnd(0, 3) * G;
          if (dx === 0) { x += sg * dl; y += dy * dl; } else { y += sg * dl; x += dx * dl; }
          pts.push([x, y]);
          if (Math.random() < 0.55) {
            var b = rnd(2, 9) * G; x += dx * b; y += dy * b; pts.push([x, y]);
            var d2 = rnd(1, 4) * G; if (dx === 0) { x += sg * d2; y += dy * d2; } else { y += sg * d2; x += dx * d2; } pts.push([x, y]);
          }
          var Lg = Math.max(Wd, Ht) * 1.5; x += dx * Lg; y += dy * Lg; pts.push([x, y]);
          traces.push(mk(pts));
        }
      } else {
        chip = null;
        for (var j = 0; j < N; j++) {
          var yy = rnd(2, Math.max(3, Math.floor(Ht / G) - 2)) * G, xx = Wd * (0.38 + Math.random() * 0.42), ps = [[xx, yy]];
          for (var k = 0, sn = rnd(3, 5); k < sn; k++) {
            xx += rnd(3, 12) * G; ps.push([xx, yy]);
            if (Math.random() < 0.6) { var dd = rnd(1, 4) * G * (Math.random() < 0.5 ? -1 : 1); xx += Math.abs(dd); yy += dd; ps.push([xx, yy]); }
          }
          xx += Wd; ps.push([xx, yy]);
          traces.push(mk(ps));
        }
      }
    }
    function rr(x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
    function draw(now, dt) {
      ctx.clearRect(0, 0, Wd, Ht);
      ctx.lineWidth = 1; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      var fieldFade = mode === 'field';
      for (var i = 0; i < traces.length; i++) {
        var t = traces[i], near = 0;
        if (mx > -1e3) { var d = dist(t, mx, my); near = d < 150 ? 1 - d / 150 : 0; }
        t.hot += (near - t.hot) * Math.min(1, dt * 8);
        var a = (mode === 'chip' ? 0.13 : 0.1) + t.hot * 0.45;
        if (fieldFade) ctx.globalAlpha = Math.max(0, Math.min(1, (t.pts[0][0] / Wd - 0.3) * 2.2));
        ctx.strokeStyle = 'rgba(142,197,255,' + a.toFixed(3) + ')';
        ctx.beginPath(); ctx.moveTo(t.pts[0][0], t.pts[0][1]);
        for (var k = 1; k < t.pts.length; k++) ctx.lineTo(t.pts[k][0], t.pts[k][1]);
        ctx.stroke();
        ctx.fillStyle = 'rgba(142,197,255,' + (0.25 + t.hot * 0.5).toFixed(3) + ')';
        ctx.beginPath(); ctx.arc(t.pts[0][0], t.pts[0][1], 1.8, 0, 6.283); ctx.fill();
        if (dt > 0) {
          t.next -= dt;
          if (t.next <= 0 && t.pulses.length < 2) { t.pulses.push({ d: mode === 'chip' ? t.vis : 0, v: 90 + Math.random() * 140 }); t.next = 1.2 + Math.random() * 4.5; }
        }
        for (var q = t.pulses.length - 1; q >= 0; q--) {
          var p = t.pulses[q];
          p.d += (mode === 'chip' ? -1 : 1) * p.v * dt * (1 + t.hot);
          if ((mode === 'chip' && p.d <= 0) || (mode !== 'chip' && p.d >= t.vis)) { t.pulses.splice(q, 1); if (mode === 'chip') flash = Math.min(1, flash + 0.22); continue; }
          var tail = mode === 'chip' ? Math.min(t.len, p.d + 46) : Math.max(0, p.d - 46);
          var h = at(t, p.d), e = at(t, tail);
          var g = ctx.createLinearGradient(e[0], e[1], h[0], h[1]);
          g.addColorStop(0, 'rgba(142,197,255,0)'); g.addColorStop(1, 'rgba(206,232,255,.95)');
          ctx.strokeStyle = g; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(e[0], e[1]);
          // follow the bend between tail and head
          var lo = Math.min(p.d, tail), hi = Math.max(p.d, tail);
          for (var z = 1; z < t.pts.length - 1; z++) if (t.L[z] > lo && t.L[z] < hi) ctx.lineTo(t.pts[z][0], t.pts[z][1]);
          ctx.lineTo(h[0], h[1]); ctx.stroke(); ctx.lineWidth = 1;
          ctx.fillStyle = 'rgba(142,197,255,.22)'; ctx.beginPath(); ctx.arc(h[0], h[1], 6, 0, 6.283); ctx.fill();
          ctx.fillStyle = '#e6f3ff'; ctx.beginPath(); ctx.arc(h[0], h[1], 1.7, 0, 6.283); ctx.fill();
        }
      }
      ctx.globalAlpha = 1;
      if (chip) {
        var x = chip.x, y = chip.y, s = chip.s, br = calm ? 0.5 : 0.5 + 0.5 * Math.sin(now / 900);
        flash *= Math.pow(0.08, dt);
        var halo = ctx.createRadialGradient(x, y, s * 0.2, x, y, s * 1.9);
        halo.addColorStop(0, 'rgba(91,140,255,' + (0.2 + 0.08 * br + flash * 0.35).toFixed(3) + ')'); halo.addColorStop(1, 'rgba(91,140,255,0)');
        ctx.fillStyle = halo; ctx.fillRect(x - s * 2, y - s * 2, s * 4, s * 4);
        var body = ctx.createLinearGradient(x - s / 2, y - s / 2, x + s / 2, y + s / 2);
        body.addColorStop(0, '#13244a'); body.addColorStop(1, '#070d1a');
        rr(x - s / 2, y - s / 2, s, s, s * 0.12); ctx.fillStyle = body; ctx.fill();
        ctx.strokeStyle = 'rgba(142,197,255,' + (0.5 + flash * 0.45).toFixed(3) + ')'; ctx.lineWidth = 1.2; ctx.stroke();
        var dsz = s * 0.56; rr(x - dsz / 2, y - dsz / 2, dsz, dsz, s * 0.05);
        ctx.fillStyle = 'rgba(142,197,255,' + (0.07 + flash * 0.22).toFixed(3) + ')'; ctx.fill();
        ctx.strokeStyle = 'rgba(142,197,255,.38)'; ctx.lineWidth = 1; ctx.stroke();
        ctx.save(); rr(x - dsz / 2, y - dsz / 2, dsz, dsz, s * 0.05); ctx.clip();
        ctx.strokeStyle = 'rgba(142,197,255,.1)';
        for (var gx = 1; gx < 6; gx++) { var ox = x - dsz / 2 + gx * dsz / 6; ctx.beginPath(); ctx.moveTo(ox, y - dsz / 2); ctx.lineTo(ox, y + dsz / 2); ctx.stroke(); ctx.beginPath(); ctx.moveTo(x - dsz / 2, y - dsz / 2 + gx * dsz / 6); ctx.lineTo(x + dsz / 2, y - dsz / 2 + gx * dsz / 6); ctx.stroke(); }
        if (!calm) {
          var sy = y - dsz / 2 + ((now / 2200) % 1) * dsz, sg = ctx.createLinearGradient(0, sy - 18, 0, sy);
          sg.addColorStop(0, 'rgba(142,197,255,0)'); sg.addColorStop(1, 'rgba(190,225,255,.45)');
          ctx.fillStyle = sg; ctx.fillRect(x - dsz / 2, sy - 18, dsz, 18);
        }
        ctx.restore();
        ctx.font = '500 ' + Math.round(s * 0.1) + 'px "Helvetica Neue", Helvetica, Arial, sans-serif';
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = 'rgba(238,242,248,' + (0.72 + flash * 0.28).toFixed(3) + ')';
        ctx.fillText('IVIA', x, y);
      }
    }
    function loop(now) {
      var dt = last ? Math.min(0.05, (now - last) / 1000) : 0; last = now;
      draw(now, dt);
      raf = requestAnimationFrame(loop);
    }
    function start() { if (!raf && visible && !D.hidden && !calm) { last = 0; raf = requestAnimationFrame(loop); } }
    function stop() { if (raf) cancelAnimationFrame(raf); raf = 0; }
    build();
    if (calm) { draw(0, 0); }
    else start();
    if ('IntersectionObserver' in W) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; visible ? start() : stop(); }).observe(cv);
    D.addEventListener('visibilitychange', function () { D.hidden ? stop() : start(); });
    var lw = innerWidth, rt = 0;
    addEventListener('resize', function () {
      if (Math.abs(innerWidth - lw) < 2 && lite) return; // ignore phone URL-bar height changes
      lw = innerWidth; clearTimeout(rt); rt = setTimeout(function () { build(); if (calm) draw(0, 0); }, 150);
    });
    if (!touch) {
      host.addEventListener('pointermove', function (e) { var r = cv.getBoundingClientRect(); mx = e.clientX - r.left; my = e.clientY - r.top; });
      host.addEventListener('pointerleave', function () { mx = my = -1e4; });
    }
  }
  /* ---------- chip hero: one pinned scene over three screens (also on phones)
     1 hero, chip whole  ->  2 camera zooms into the chip, text beside it  ->  3 chip tilts and splits into labelled layers */
  safe(function () {
    var hero = $('.hero.qh');
    if (!hero || !M || !M.scroll) return;
    var cam = $('.qh-cam'), obj = $('.qh-obj'), L = $$('.qh-l', hero), calls = $$('.qh-call li', hero),
        txt = [$('.hero-in', hero), $('.hero-bar', hero)], p2 = $('.qp2', hero), p3 = $('.qp3', hero), dots = $$('.qh-dots li', hero), callBox = $('.qh-call', hero);
    var small = matchMedia('(max-width: 899px)');
    var seg = function (p, a, b) { return Math.min(1, Math.max(0, (p - a) / (b - a))); };
    var ease = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
    var show = function (el, o, dy) { if (!el) return; el.style.opacity = o.toFixed(3); el.style.visibility = o < .01 ? 'hidden' : 'visible'; el.style.transform = 'translateY(' + ((1 - o) * dy).toFixed(1) + 'px)'; };
    var band = function (p, a, b, c, d) { return Math.min(seg(p, a, b), 1 - seg(p, c, d)); };
    var last = -1;
    function draw(p) {
      if (Math.abs(p - last) < .0004) return; last = p;
      var ph = small.matches;
      var zin = ease(seg(p, .08, .3)), zout = ease(seg(p, .48, .64)), tilt = ease(seg(p, .48, .68)), ex = ease(seg(p, .6, .82));
      // camera: desktop moves the chip left for screen 2 and to the centre for screen 3; phones keep it centred
      var x = ph ? 0 : (-28 * zin + 16 * zout), y = ph ? (3 * zin - 5 * zout) : (6 * zin + 4 * ex);
      var sc = ph ? (1 + .15 * zin - .35 * zout) : (1 + .7 * zin - .8 * zout);
      cam.style.transform = 'translate(' + x.toFixed(2) + 'vw,' + y.toFixed(2) + 'vh) scale(' + sc.toFixed(3) + ')';
      obj.style.transform = 'rotateX(' + (58 * tilt).toFixed(2) + 'deg) rotateZ(' + (-38 * tilt).toFixed(2) + 'deg)';
      var cs = obj.offsetWidth / 400, gap = ph ? 70 : 85;
      L.forEach(function (l, i) { l.style.transform = 'translateZ(' + (i * gap * cs * ex).toFixed(1) + 'px)'; });
      var f = seg(p, .02, .14);
      txt.forEach(function (t) { if (t) { t.style.opacity = (1 - f).toFixed(3); t.style.transform = 'translateY(' + (-60 * f).toFixed(1) + 'px)'; t.style.visibility = f > .99 ? 'hidden' : ''; } });
      show(p2, band(p, .24, .32, .44, .52), 40);
      show(p3, seg(p, .72, .82), 40);
      if (ph) {
        hero.style.setProperty('--callh', callBox.offsetHeight + 16 + 'px');
        calls.forEach(function (c, i) { var o = seg(p, .74 + i * .03, .82 + i * .03); c.style.opacity = o.toFixed(3); c.style.transform = 'translateY(' + ((1 - o) * 14).toFixed(1) + 'px)'; });
      } else {
        var right = 0; L.forEach(function (l) { right = Math.max(right, l.getBoundingClientRect().right); });
        calls.forEach(function (c, i) {
          var o = seg(p, .7 + i * .04, .78 + i * .04);
          c.style.opacity = o.toFixed(3);
          if (o > 0) { var r = L[i].getBoundingClientRect(); c.style.transform = 'translate(' + Math.round(right + 24 + 20 * (1 - o)) + 'px,' + Math.round(r.top + r.height / 2 - 8) + 'px)'; }
        });
      }
      var step = p < .2 ? 0 : p < .58 ? 1 : 2;
      dots.forEach(function (d, i) { d.classList.toggle('on', i === step); });
    }
    M.scroll(draw, { target: hero, offset: ['start start', 'end end'] });
    small.addEventListener && small.addEventListener('change', function () { last = -1; });
  });
  safe(function () { $$('.phero .field').forEach(function (c) { circuit(c, 'field'); }); });


  /* ---------- velocity marquee: speeds up with scroll speed, reverses with scroll direction */
  safe(function () {
    var rows = $$('.mq-row'); if (!rows.length || calm) return;
    var st = rows.map(function (r) { var t = $('.mq-track', r); t.classList.add('driven'); return { t: t, dir: +r.dataset.dir || 1, x: 0, w: 0 }; });
    var vel = 0, lastY = scrollY, lastT = performance.now(), sgn = 1, raf = 0, vis = false;
    function measure() { st.forEach(function (s) { s.w = s.t.scrollWidth / 2; }); }
    measure(); addEventListener('resize', measure);
    addEventListener('scroll', function () {
      var now = performance.now(), dy = scrollY - lastY, dt = Math.max(16, now - lastT);
      vel = Math.min(2400, Math.abs(dy) / dt * 1000); if (dy) sgn = dy > 0 ? 1 : -1; lastY = scrollY; lastT = now;
    }, { passive: true });
    var prev = 0;
    function frame(now) {
      var dt = prev ? Math.min(0.05, (now - prev) / 1000) : 0; prev = now;
      vel *= Math.pow(0.04, dt);
      var sp = 38 + vel * 0.22;
      st.forEach(function (s) {
        s.x -= s.dir * sgn * sp * dt;
        if (s.w) { if (s.x <= -s.w) s.x += s.w; if (s.x > 0) s.x -= s.w; }
        s.t.style.transform = 'translate3d(' + s.x.toFixed(2) + 'px,0,0)';
      });
      raf = requestAnimationFrame(frame);
    }
    new IntersectionObserver(function (es) {
      vis = es[0].isIntersecting;
      if (vis && !raf) { prev = 0; raf = requestAnimationFrame(frame); }
      else if (!vis && raf) { cancelAnimationFrame(raf); raf = 0; }
    }).observe($('.mq'));
  });

  /* ---------- practice switchboard: tabs with a spring indicator */
  safe(function () {
    var tl = $('.sw-tabs'); if (!tl) return;
    var tabs = $$('[role=tab]', tl), ind = $('.sw-ind', tl), first = true;
    function place(btn) {
      var r = btn.getBoundingClientRect(), pr = tl.getBoundingClientRect();
      var to = { x: r.left - pr.left, y: r.top - pr.top - 5, width: r.width, height: r.height };
      if (first || calm || !M) { ind.style.transform = 'translate(' + to.x + 'px,' + to.y + 'px)'; ind.style.width = to.width + 'px'; ind.style.height = to.height + 'px'; first = false; return; }
      M.animate(ind, { x: to.x, y: to.y, width: to.width, height: to.height }, { type: M.spring, stiffness: 420, damping: 34 });
    }
    function select(btn, focus) {
      tabs.forEach(function (b) {
        var on = b === btn, pan = D.getElementById(b.getAttribute('aria-controls'));
        b.setAttribute('aria-selected', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1;
        pan.hidden = !on;
        if (on) {
          var cards = $$('.card', pan);
          cards.forEach(function (c) { c.removeAttribute('data-r'); c.classList.remove('in'); });
          if (M && !calm) M.animate(cards, { opacity: [0, 1], y: [24, 0] }, { duration: 0.6, delay: M.stagger(0.05), ease: EASE });
        }
      });
      place(btn); if (focus) btn.focus();
    }
    tabs.forEach(function (b, i) {
      b.addEventListener('click', function () { select(b); });
      b.addEventListener('keydown', function (e) {
        var k = e.key, n = k === 'ArrowRight' ? 1 : k === 'ArrowLeft' ? -1 : 0;
        if (k === 'Home') select(tabs[0], true); else if (k === 'End') select(tabs[tabs.length - 1], true);
        else if (n) { e.preventDefault(); select(tabs[(i + n + tabs.length) % tabs.length], true); }
      });
    });
    var cur = function () { return tabs.filter(function (b) { return b.getAttribute('aria-selected') === 'true'; })[0] || tabs[0]; };
    place(cur());
    addEventListener('resize', function () { first = true; place(cur()); });
    if (D.fonts && D.fonts.ready) D.fonts.ready.then(function () { first = true; place(cur()); });
  });

  /* ---------- process rail: line draws with scroll, steps light up as it passes */
  safe(function () {
    $$('.rail').forEach(function (rail) {
      var fill = $('.rail-line i', rail), steps = $$('.st', rail);
      function upd(p) {
        fill.style.setProperty('--p', p.toFixed(4));
        var rr = rail.getBoundingClientRect(), edge = rr.top + 10 + (rr.height - 20) * p;
        steps.forEach(function (s) { s.classList.toggle('lit', s.getBoundingClientRect().top + 20 <= edge + 1); });
      }
      if (calm) { upd(1); return; }
      if (M && M.scroll) { M.scroll(upd, { target: rail, offset: ['start 75%', 'end 55%'] }); return; }
      var f = function () { var r = rail.getBoundingClientRect(), vh = innerHeight; upd(Math.max(0, Math.min(1, (vh * 0.75 - r.top) / (r.height + vh * 0.2)))); };
      addEventListener('scroll', f, { passive: true }); f();
    });
  });

  /* ---------- dot-grid spotlight follows the pointer (drifts by itself on touch screens) */
  safe(function () {
    var sec = $('.spot'); if (!sec) return;
    var dots = $('.spot-dots', sec);
    var setP = function (x, y) { dots.style.setProperty('--mx', x + 'px'); dots.style.setProperty('--my', y + 'px'); };
    if (!touch) {
      sec.addEventListener('pointermove', function (e) { var r = sec.getBoundingClientRect(); setP(e.clientX - r.left, e.clientY - r.top); });
      return;
    }
    if (calm) return;
    var raf = 0, t0 = 0;
    function f(now) { if (!t0) t0 = now; var t = (now - t0) / 1000, r = sec.getBoundingClientRect(); setP(r.width * (0.5 + 0.38 * Math.sin(t * 0.55)), r.height * (0.5 + 0.32 * Math.sin(t * 0.9 + 1))); raf = requestAnimationFrame(f); }
    new IntersectionObserver(function (es) { if (es[0].isIntersecting) { if (!raf) raf = requestAnimationFrame(f); } else if (raf) { cancelAnimationFrame(raf); raf = 0; } }).observe(sec);
  });

  /* ---------- border beam: runs on hover; on touch screens it runs on the card in the middle of the screen */
  safe(function () {
    if (!touch || calm || !('IntersectionObserver' in W)) return;
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { e.target.classList.toggle('beaming', e.isIntersecting); }); }, { rootMargin: '-42% 0px -42% 0px' });
    $$('.beam').forEach(function (c) { io.observe(c); });
  });

  /* ---------- buttons give under the finger (Motion press gesture) */
  safe(function () {
    if (!M || !M.press || calm) return;
    M.press('.btn, .menu-btn, .sw-tabs button', function (el) {
      M.animate(el, { scale: 0.96 }, { type: M.spring, stiffness: 600, damping: 30 });
      return function () { M.animate(el, { scale: 1 }, { type: M.spring, stiffness: 500, damping: 22 }); };
    });
  });

  /* ---------- contact form -> the same lead endpoint the chat uses */
  safe(function () {
    var f = $('#lead'); if (!f) return;
    var msg = $('.f-msg', f), btn = $('button[type=submit]', f);
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var bad = null;
      $$('[required]', f).forEach(function (i) {
        var ok = i.value.trim() && (i.type !== 'email' || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(i.value.trim()));
        i.setAttribute('aria-invalid', ok ? 'false' : 'true'); if (!ok && !bad) bad = i;
      });
      if (bad) { msg.className = 'f-msg err'; msg.textContent = 'Please fill in your name, a valid email and a short message.'; bad.focus(); return; }
      var fd = new FormData(f), email = fd.get('email');
      fd.append('_subject', 'IVIA Technologies enquiry'); fd.append('contact', email);
      fd.append('source', 'IVIA Technologies contact form'); fd.append('page', location.pathname);
      try { var at = W.ivAttribution ? W.ivAttribution() : {}; Object.keys(at).forEach(function (k) { if (at[k] != null && at[k] !== '') fd.append(k, at[k]); }); } catch (x) {}
      var url = (W.IVIA_CHAT && W.IVIA_CHAT.LEAD_FORM) || 'https://ivia-chat.bhavay0011.workers.dev/lead';
      btn.disabled = true; msg.className = 'f-msg'; msg.textContent = 'Sending…';
      fetch(url, { method: 'POST', body: fd, headers: { Accept: 'application/json' } }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        msg.className = 'f-msg ok'; msg.textContent = 'Thanks, your brief is with the team. A senior engineer will reply soon.';
        f.reset(); try { W.ivTrack && W.ivTrack('generate_lead', { method: 'contact_form' }); } catch (x) {}
      }).catch(function () {
        msg.className = 'f-msg err'; msg.innerHTML = 'That did not send. Please email <a href="mailto:connect@iviasolutions.in">connect@iviasolutions.in</a> or WhatsApp us.';
      }).then(function () { btn.disabled = false; });
    });
  });
})();
