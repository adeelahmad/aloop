/* aloop's feature walkthrough: an apple.com-style scroll story through the product, one feature per pinned scene.
   Ported from the ManagedAgentExecutionEnvironment /features/ page (same engine), in the Aladdin brand.

   Scroll is the timeline: every visual is a pure function of a scene's scroll progress (chapterLook(), tileLook(),
   zoomFor()). Scrolling down puts each screen together, scrolling up takes it apart, and when the scroll stops
   everything stops. No clocks, no auto-play, no snapping; a light requestAnimationFrame loop only lerps scrollY so a
   mouse wheel feels as smooth as a trackpad. Transforms and opacity only.

   Each chapter: the terminal window's parts join (frame, title bar), the real screen flies in as tiles and locks
   together (one image replaces the tiles once they land, so there are no seams), then the lines that prove the
   feature are spotlit and zoomed. Every screen is a real aloop run, recorded and drawn by
   scripts/site/walkthrough_shots.py, which also measures each spotlight (data-spot: x, y, w, h as fractions).

   The page is plain HTML first (index.html): without JavaScript, or without position:sticky and
   requestAnimationFrame, it is a stacked article. prefers-reduced-motion keeps the scroll story but only fades:
   no tiles flying, no zoom, no translate or scale (?motion=full forces full motion). */
(function (root) {
  'use strict';

  /* ---------------- pure helpers (unit tested in node) ---------------- */
  function clamp01(x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
  function seg(p, a, b) { return clamp01((p - a) / (b - a)); }
  function lerp(a, b, f) { return a + (b - a) * f; }
  function ease(t) { return 1 - Math.pow(1 - t, 3); }
  function easeIO(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function progress(y, top, len) { return len > 0 ? clamp01((y - top) / len) : (y >= top ? 1 : 0); }
  function rnd(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }  // deterministic 0..1
  function grid(w, h) { return w < 700 || w < h ? [4, 3] : [6, 4]; }  // phones and portrait get fewer, bigger tiles
  var STYLES = ['explode', 'rain', 'sweep'];
  var T = {  // the chapter timeline, in scene progress (0..1)
    copyIn: [0.02, 0.16], frame: [0.0, 0.2], tiles: [0.06, 0.46], tileLen: 0.2, whole: 0.47,
    dim: [0.52, 0.62], zoomIn: [0.54, 0.7], zoomOut: [0.84, 0.92], out: [0.9, 1]
  };
  function order(style, c, r, cols, rows) {  // 0..1: when this tile starts, relative to the others
    if (style === 'rain') return (r * cols + c) / (cols * rows - 1 || 1);
    if (style === 'sweep') return c / (cols - 1 || 1) * 0.8 + rnd(c * 7 + r * 13) * 0.2;
    var dx = c - (cols - 1) / 2, dy = r - (rows - 1) / 2, max = Math.sqrt(Math.pow((cols - 1) / 2, 2) + Math.pow((rows - 1) / 2, 2)) || 1;
    return Math.sqrt(dx * dx + dy * dy) / max;  // explode: from the centre out
  }
  function tileFrom(style, c, r, cols, rows, seed) {  // where a tile starts: px offsets, depth, rotation
    var n = seed * 97 + r * cols + c, a = rnd(n), b = rnd(n + 31), e = rnd(n + 59);
    if (style === 'rain') return { x: (a - 0.5) * 60, y: -260 - b * 260, z: 120, rx: 70 + e * 30, ry: 0, rz: (a - 0.5) * 16 };
    if (style === 'sweep') { var dir = r % 2 ? 1 : -1; return { x: dir * (420 + a * 320), y: (b - 0.5) * 80, z: -200, rx: 0, ry: dir * -55, rz: 0 }; }
    var dx = c - (cols - 1) / 2, dy = r - (rows - 1) / 2;
    return { x: dx * (90 + a * 120), y: dy * (90 + b * 120), z: 380 + e * 420, rx: (b - 0.5) * 50, ry: (a - 0.5) * 60, rz: (e - 0.5) * 30 };
  }
  function tileLook(p, style, c, r, cols, rows, seed) {  // -> { f: 0..1 landed, o, tr }
    var s = lerp(T.tiles[0], T.tiles[1] - T.tileLen, order(style, c, r, cols, rows));
    var f = ease(seg(p, s, s + T.tileLen)), from = tileFrom(style, c, r, cols, rows, seed), k = 1 - f;
    return { f: f, o: clamp01(f * 1.6),
      tr: 'translate3d(' + (from.x * k).toFixed(1) + 'px,' + (from.y * k).toFixed(1) + 'px,' + (from.z * k).toFixed(1) + 'px) rotateX(' +
        (from.rx * k).toFixed(1) + 'deg) rotateY(' + (from.ry * k).toFixed(1) + 'deg) rotateZ(' + (from.rz * k).toFixed(1) + 'deg)' };
  }
  function zoomFor(spot) {  // spotlight [x, y, w, h] (fractions) -> { s, tx, ty } (tx/ty in % of the screen)
    if (!spot || spot.length !== 4) return { s: 1, tx: 0, ty: 0 };
    var s = Math.max(1, Math.min(1.85, 0.84 / Math.max(spot[2], 0.01), 0.74 / Math.max(spot[3], 0.01)));
    var cx = spot[0] + spot[2] / 2, cy = spot[1] + spot[3] / 2;
    var cl = function (v) { return Math.max(100 * (1 - s), Math.min(0, v)); };  // never show past the image's edge
    return { s: s, tx: cl(100 * (0.5 - cx * s)), ty: cl(100 * (0.5 - cy * s)) };
  }
  function chapterLook(p, reduced) {  // -> what each part of a chapter shows at progress p
    var inC = ease(seg(p, T.copyIn[0], T.copyIn[1])), out = easeIO(seg(p, T.out[0], T.out[1]));
    var frame = ease(seg(p, T.frame[0], T.frame[1]));
    var zoom = easeIO(seg(p, T.zoomIn[0], T.zoomIn[1])) * (1 - easeIO(seg(p, T.zoomOut[0], T.zoomOut[1])));
    var dim = ease(seg(p, T.dim[0], T.dim[1])) * (1 - easeIO(seg(p, T.zoomOut[0], T.zoomOut[1])));
    return { copy: Math.min(inC, 1 - out), copyY: reduced ? 0 : (1 - inC) * 36 - out * 24,
      frame: frame, barY: reduced ? 0 : (1 - frame) * -46, shellS: reduced ? 1 : lerp(0.9, 1, frame) - out * 0.06,
      dev: 1 - out, whole: reduced ? ease(seg(p, T.tiles[0], T.whole)) : (p >= T.whole ? 1 : 0),
      zoom: reduced ? 0 : zoom, dim: dim, cap: ease(seg(p, 0.6, 0.7)) * (1 - out) };
  }
  function parseSpot(s) {
    var v = String(s || '').split(',').map(Number);
    return v.length === 4 && v.every(function (n) { return n >= 0 && n <= 1; }) ? v : null;
  }
  function reducedFor(prefers, search) { return !!prefers && !/[?&]motion=full\b/.test(String(search || '')); }
  function capable(env) { return !!(env.raf && env.sticky); }

  var api = { clamp01: clamp01, seg: seg, progress: progress, grid: grid, order: order, tileFrom: tileFrom, tileLook: tileLook,
    zoomFor: zoomFor, chapterLook: chapterLook, parseSpot: parseSpot, reducedFor: reducedFor, capable: capable, T: T, STYLES: STYLES };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }

  /* ---------------- the page ---------------- */
  var doc = root.document, html = doc.documentElement;
  var S = { cur: 0, tgt: 0, loop: 0, chs: [], end: null, rail: [], vh: 1 }, R = false;

  var env = { raf: typeof root.requestAnimationFrame === 'function',
    sticky: !!(root.CSS && CSS.supports && (CSS.supports('position', 'sticky') || CSS.supports('position', '-webkit-sticky'))) };
  var on = capable(env);  // otherwise the stacked article stays
  if (on) {  // before first paint, so the article never flashes
    R = reducedFor(root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches, root.location.search);
    html.classList.add('ft-on');
    if (R) html.classList.add('ft-reduced');
  }

  function el(tag, cls, parent) { var n = doc.createElement(tag); if (cls) n.className = cls; if (parent) parent.appendChild(n); return n; }
  function put(o, key, tr, op) {  // write a part's transform and opacity, only when they changed
    var k = tr + '|' + op;
    if (o[key + 'k'] === k) return;
    o[key + 'k'] = k;
    var n = o[key];
    if (tr !== null) n.style.transform = tr;
    n.style.opacity = op;
  }

  function build() {
    var rail = el('nav', 'ft-rail', doc.body);
    rail.setAttribute('aria-label', 'Features');
    Array.prototype.forEach.call(doc.querySelectorAll('.ft-ch'), function (sec, i) {
      var img = sec.querySelector('img'), cap = sec.querySelector('figcaption'), copy = sec.querySelector('.ft-copy');
      var id = sec.getAttribute('data-id'), style = STYLES[i % STYLES.length];
      var ch = { sec: sec, id: id, i: i, style: style, src: img.getAttribute('src'), spot: parseSpot(sec.getAttribute('data-spot')),
        tiles: [], loaded: false, grid: null };
      ch.zoomTo = zoomFor(ch.spot);
      var pin = el('div', 'ft-pin');
      var eb = copy.querySelector('.ft-eyebrow');
      eb.insertAdjacentHTML('afterbegin', '<span class="ft-num">' + ('0' + (i + 1)).slice(-2) + '</span> ');
      pin.appendChild(copy);
      var dev = el('div', 'ft-dev', pin);
      var shell = el('div', 'ft-win', dev);
      var bar = el('div', 'ft-bar', shell);
      bar.innerHTML = '<i></i><i></i><i></i><span class="ft-addr"></span>';
      bar.querySelector('.ft-addr').textContent = sec.getAttribute('data-addr') || '';
      var screen = el('div', 'ft-screen', shell);
      screen.setAttribute('role', 'img');
      screen.setAttribute('aria-label', img.getAttribute('alt'));
      var zoom = el('div', 'ft-zoom', screen);
      var tiles = el('div', 'ft-tiles', zoom);
      var whole = el('div', 'ft-whole', zoom);
      var spot = el('div', 'ft-spot', zoom);
      if (ch.spot) {
        spot.style.left = ch.spot[0] * 100 + '%'; spot.style.top = ch.spot[1] * 100 + '%';
        spot.style.width = ch.spot[2] * 100 + '%'; spot.style.height = ch.spot[3] * 100 + '%';
      } else spot.hidden = true;
      var fc = el('p', 'ft-cap', dev);
      fc.textContent = cap ? cap.textContent : '';
      sec.querySelector('figure').remove();
      sec.appendChild(pin);
      ch.els = { copy: copy, dev: dev, shell: shell, bar: bar, tiles: tiles, whole: whole, spot: spot, cap: fc, zoom: zoom };
      S.chs.push(ch);
      var dot = el('button', 'ft-dot', rail);
      dot.type = 'button';
      dot.setAttribute('aria-label', (i + 1) + ': ' + eb.textContent.replace(/^\d+\s*/, ''));
      dot.innerHTML = '<span>' + eb.textContent.replace(/^\d+\s*/, '') + '</span>';
      dot.addEventListener('click', function () { root.scrollTo({ top: ch.top + ch.len * 0.64, behavior: R ? 'auto' : 'smooth' }); });
      S.rail.push(dot);
    });
    var end = doc.querySelector('.ft-end');
    if (end) {
      var pinE = el('div', 'ft-pin ft-pin-end');
      while (end.firstChild) pinE.appendChild(end.firstChild);
      end.appendChild(pinE);
      var mosaic = end.querySelector('.ft-mosaic');
      S.end = { sec: end, thumbs: S.chs.map(function (ch) {
        var t = el('div', 'ft-thumb', mosaic);
        t.style.backgroundImage = 'url("' + ch.src + '")';
        return { el: t };
      }), head: end.querySelector('.ft-endh'), rest: Array.prototype.slice.call(end.querySelectorAll('.ft-lede, .ft-ctas, .ft-note')) };
    }
  }

  function makeTiles(ch) {  // (re)build the tile grid for this screen shape
    var g = grid(root.innerWidth, root.innerHeight);
    if (ch.grid && ch.grid[0] === g[0] && ch.grid[1] === g[1]) return;
    ch.grid = g; ch.els.tiles.innerHTML = ''; ch.tiles = [];
    if (R) return;  // reduced motion: the whole image fades in, no tiles
    var cols = g[0], rows = g[1];
    for (var r = 0; r < rows; r++) for (var c = 0; c < cols; c++) {
      var t = el('div', 'ft-t', ch.els.tiles);
      t.style.left = (c / cols * 100) + '%'; t.style.top = (r / rows * 100) + '%';
      t.style.width = 'calc(' + (100 / cols) + '% + 1px)'; t.style.height = 'calc(' + (100 / rows) + '% + 1px)';
      t.style.backgroundSize = (cols * 100) + '% ' + (rows * 100) + '%';
      t.style.backgroundPosition = (cols > 1 ? c / (cols - 1) * 100 : 0) + '% ' + (rows > 1 ? r / (rows - 1) * 100 : 0) + '%';
      if (ch.loaded) t.style.backgroundImage = 'url("' + ch.src + '")';
      ch.tiles.push({ el: t, c: c, r: r });
    }
  }
  function load(ch) {  // set the image once the chapter is near
    if (ch.loaded) return;
    ch.loaded = true;
    var u = 'url("' + ch.src + '")';
    ch.els.whole.style.backgroundImage = u;
    ch.tiles.forEach(function (t) { t.el.style.backgroundImage = u; });
  }

  function layout() {
    S.vh = root.innerHeight;
    var y = root.scrollY;
    S.chs.forEach(function (ch) {
      makeTiles(ch);
      var b = ch.sec.getBoundingClientRect();
      ch.top = b.top + y; ch.len = ch.sec.offsetHeight - S.vh;
      ch.k = {};  // forget cached writes: sizes changed
      ch.tiles.forEach(function (t) { t.k = {}; });
    });
    if (S.end) { var e = S.end.sec.getBoundingClientRect(); S.end.top = e.top + y; S.end.len = S.end.sec.offsetHeight - S.vh; }
    render(S.cur);
  }

  function renderChapter(ch, p) {
    var L = chapterLook(p, R), e = ch.els, k = ch.k;
    k.copy = e.copy; k.dev = e.dev; k.bar = e.bar; k.whole = e.whole; k.spot = e.spot; k.cap = e.cap; k.zoom = e.zoom;
    put(k, 'copy', R ? null : 'translate3d(0,' + L.copyY.toFixed(1) + 'px,0)', L.copy.toFixed(3));
    put(k, 'dev', R ? null : 'scale(' + L.shellS.toFixed(4) + ')', L.dev.toFixed(3));
    put(k, 'bar', R ? null : 'translate3d(0,' + L.barY.toFixed(1) + 'px,0)', L.frame.toFixed(3));
    put(k, 'whole', null, L.whole.toFixed(3));
    put(k, 'spot', null, L.dim.toFixed(3));
    put(k, 'cap', null, L.cap.toFixed(3));
    var z = ch.zoomTo, f = L.zoom;
    put(k, 'zoom', R ? null : 'translate3d(' + (z.tx * f).toFixed(2) + '%,' + (z.ty * f).toFixed(2) + '%,0) scale(' + lerp(1, z.s, f).toFixed(4) + ')', 1);
    var cols = ch.grid ? ch.grid[0] : 1, rows = ch.grid ? ch.grid[1] : 1, show = L.whole < 1;
    if (ch.open !== show) {  // while the tiles fly they may cross the window's edge; once whole, the window clips again
      ch.open = show;
      e.tiles.style.visibility = show ? 'visible' : 'hidden';
      e.shell.classList.toggle('ft-open', show && !R);
    }
    if (!show) return;
    for (var i = 0; i < ch.tiles.length; i++) {
      var t = ch.tiles[i], tl = tileLook(p, ch.style, t.c, t.r, cols, rows, ch.i + 1);
      t.k.el = t.el;
      put(t.k, 'el', tl.tr, tl.o.toFixed(3));
    }
  }
  function render(y) {
    var active = -1;
    S.chs.forEach(function (ch, i) {
      var near = y > ch.top - 2 * S.vh && y < ch.top + ch.len + S.vh;
      if (near) load(ch);
      if (y < ch.top - S.vh || y > ch.top + ch.len + S.vh) return;  // off screen: leave it as it was
      var p = progress(y, ch.top, ch.len);
      renderChapter(ch, p);
      if (p > 0 && p < 1) active = i;
    });
    S.rail.forEach(function (d, i) { d.classList.toggle('on', i === active); });
    doc.body.classList.toggle('ft-rail-on', active >= 0);
    if (S.end && y > S.end.top - S.vh) {
      var p = progress(y, S.end.top, S.end.len);
      S.end.thumbs.forEach(function (t, i) {
        var f = ease(seg(p, 0.05 + i * 0.045, 0.35 + i * 0.045));
        t.k = t.k || {}; t.k.el = t.el;
        put(t.k, 'el', R ? null : 'translate3d(0,' + ((1 - f) * 120).toFixed(1) + 'px,0) scale(' + lerp(0.8, 1, f).toFixed(3) + ')', f.toFixed(3));
      });
    }
  }

  function tick() {
    S.loop = 0;
    var d = S.tgt - S.cur;
    S.cur = Math.abs(d) < 0.5 ? S.tgt : S.cur + d * 0.2;
    render(S.cur);
    if (S.cur !== S.tgt) S.loop = root.requestAnimationFrame(tick);
  }
  function onScroll() { S.tgt = root.scrollY; if (!S.loop) S.loop = root.requestAnimationFrame(tick); }
  var rz = 0;
  function onResize() { if (rz) return; rz = root.requestAnimationFrame(function () { rz = 0; layout(); S.cur = S.tgt = root.scrollY; render(S.cur); }); }

  function start() {
    if (!on) return;
    build();
    S.cur = S.tgt = root.scrollY;
    layout();
    root.addEventListener('scroll', onScroll, { passive: true });
    root.addEventListener('resize', onResize);
    root.addEventListener('load', onResize);
    root.AloopWalk = { sync: function () { layout(); S.cur = S.tgt = root.scrollY; render(S.cur); } };  // tests and debugging
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', start); else start();
})(typeof window !== 'undefined' ? window : this);
