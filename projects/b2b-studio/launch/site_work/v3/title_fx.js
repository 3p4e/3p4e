/* v3 hero title: a cycle of 25 animation styles with splash effects, for "AI video for your business" (#h1), in every language.

   Seamless by construction: every style is an excursion that leaves the letters' rest pose (the static title) and comes back to it.
   Each style's first and last keyframe is that rest pose, so wherever one style ends the next one starts from the same frame.
   The next style is timed per letter: it starts only when the last letter has landed from the previous one (plus a short breath),
   so no letter is ever handed between two animations mid-flight. All transforms use one function list (see T), so spins keep
   their direction instead of being matrix-interpolated.

   Runs only while the hero is on screen and the tab is visible. Off under prefers-reduced-motion. Screen readers get the plain
   title (aria-label on the h1; the letter spans are aria-hidden). home.js calls BD3TFX.refresh() after it redraws the title
   (language switch). Web Animations API only; no library. */
(function () {
  'use strict';
  var W = window, D = document;
  if (!D.querySelector || !Element.prototype.animate) return;
  if (W.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  var h1 = null, layer = null, chars = [], live = [], timers = [], idx = 0, running = false, onScreen = true, pending = null, cls = {};
  var BREATH = 420;                                    // pause at rest between two styles (ms)
  var rnd = Math.random, R = function (a, b) { return a + rnd() * (b - a); };

  // ---------- one transform function list for every frame, so all styles interpolate component by component
  function T(o) {
    o = o || {};
    return 'perspective(700px) translate3d(' + (o.x || 0) + ',' + (o.y || 0) + ',0) rotateX(' + (o.rx || 0) + 'deg) rotateY(' + (o.ry || 0) +
      'deg) rotateZ(' + (o.rz || 0) + 'deg) skewX(' + (o.sk || 0) + 'deg) scale(' + (o.sx != null ? o.sx : (o.s != null ? o.s : 1)) + ',' +
      (o.sy != null ? o.sy : (o.s != null ? o.s : 1)) + ')';
  }
  function F(b, g) { return 'blur(' + (b || 0) + 'px) brightness(' + (g == null ? 1 : g) + ')'; }
  var NOSH = '0 0 0 transparent, 0 0 0 transparent';
  function em(v) { return v.toFixed(3) + 'em'; }

  // the rest frame for one letter, for exactly the properties a style uses
  function rest(c, props) {
    var f = {};
    props.forEach(function (p) {
      f[p] = p === 'transform' ? T() : p === 'filter' ? F() : p === 'opacity' ? 1 : p === 'color' ? c.col : p === 'textShadow' ? NOSH : p === 'clipPath' ? 'inset(0% 0% 0% 0%)' : '';
    });
    return f;
  }

  // ---------- the styles. frames(c, k) returns the in-between keyframes (with offsets) for letter c; k = run context.
  // order: 'ltr' | 'rtl' | 'mid' | 'rnd' | 'same' | 'line'; step = ms between letters in that order.
  var S = [
    { n: 'rise', dur: 1500, order: 'ltr', step: 34, ease: 'cubic-bezier(.2,.7,.2,1)', frames: function () {
      return [{ offset: .38, transform: T({ y: '-.7em' }), opacity: 0, filter: F(6) }, { offset: .39, transform: T({ y: '.55em' }), opacity: 0, filter: F(6) }]; } },
    { n: 'glitch', dur: 1100, order: 'rnd', step: 6, ease: 'linear', frames: function (c, k) {
      var f = [], i; for (i = 1; i < 9; i++) f.push({ offset: i / 10, transform: T({ x: em(R(-.08, .08)), sk: R(-14, 14) }), textShadow: (i % 2 ? '-.05em 0 ' + k.red + ', .05em 0 ' + k.cyan : '.04em 0 ' + k.red + ', -.04em 0 ' + k.cyan), opacity: i === 5 ? .35 : 1, easing: 'steps(1,end)' });
      return f; } },
    { n: 'flip', dur: 1300, order: 'ltr', step: 40, ease: 'cubic-bezier(.5,0,.3,1)', end: { transform: T({ rx: 360 }) }, frames: function () {
      return [{ offset: .5, transform: T({ rx: 180, y: '-.08em' }), filter: F(0, .7) }]; }, fixedEnd: true },
    { n: 'stamp', dur: 1250, order: 'same', step: 0, ease: 'cubic-bezier(.3,0,.2,1)', splash: [['ring', .66], ['dust', .68]], frames: function () {
      return [{ offset: .3, transform: T({ s: 2.3, y: '-.2em' }), opacity: 0, filter: F(8) }, { offset: .66, transform: T({ s: .9 }), opacity: 1, filter: F(0, 1.4) }, { offset: .8, transform: T({ s: 1.05 }), filter: F(0, 1) }]; } },
    { n: 'wave', dur: 2000, order: 'ltr', step: 55, ease: 'linear', frames: function () {
      var f = [], i; for (i = 1; i < 8; i++) f.push({ offset: i / 8, transform: T({ y: em(-.2 * Math.sin(i / 8 * Math.PI * 2)), rz: -4 * Math.sin(i / 8 * Math.PI * 2) }) });
      return f; } },
    { n: 'decode', dur: 1500, order: 'ltr', step: 45, ease: 'linear', scramble: true, frames: function (c, k) {
      return [{ offset: .1, color: k.heat, filter: F(0, 1.5) }, { offset: .85, color: k.heat, filter: F(0, 1.2) }]; } },
    { n: 'scatter', dur: 1900, order: 'rnd', step: 10, ease: 'cubic-bezier(.6,0,.25,1)', frames: function () {
      return [{ offset: .42, transform: T({ x: em(R(-2.6, 2.6)), y: em(R(-1.6, 1.6)), rz: R(-200, 200), s: R(.4, 1.4) }), opacity: 0, filter: F(5) }]; } },
    { n: 'neon', dur: 1700, order: 'rnd', step: 14, ease: 'linear', frames: function (c, k) {
      var g = '0 0 .08em ' + k.heat + ', 0 0 .45em ' + k.heat, f = [], i, o = [.08, .12, .2, .24, .5, .56, .62, .78];
      for (i = 0; i < o.length; i++) f.push({ offset: o[i], opacity: i % 2 ? .25 : 1, textShadow: i % 2 ? NOSH : g, color: k.light, easing: 'steps(1,end)' });
      return f; } },
    { n: 'zoom', dur: 1500, order: 'mid', step: 22, ease: 'cubic-bezier(.4,0,.2,1)', splash: [['ring', .62]], frames: function () {
      return [{ offset: .34, transform: T({ s: 2.8 }), opacity: 0, filter: F(9) }, { offset: .35, transform: T({ s: .2 }), opacity: 0, filter: F(4) }, { offset: .78, transform: T({ s: 1.07 }), opacity: 1, filter: F(0, 1.25) }]; } },
    { n: 'slice', dur: 1300, order: 'rtl', step: 26, ease: 'cubic-bezier(.7,0,.3,1)', frames: function () {
      return [{ offset: .4, transform: T({ x: '.9em', sk: -35 }), opacity: 0, clipPath: 'inset(0% 0% 0% 60%)' }, { offset: .41, transform: T({ x: '-.9em', sk: 35 }), opacity: 0, clipPath: 'inset(0% 60% 0% 0%)' }]; } },
    { n: 'elastic', dur: 1400, order: 'ltr', step: 30, ease: 'ease-in-out', frames: function () {
      return [{ offset: .22, transform: T({ sx: 1.7, sy: .45, y: '.12em' }) }, { offset: .46, transform: T({ sx: .7, sy: 1.35, y: '-.14em' }) }, { offset: .68, transform: T({ sx: 1.12, sy: .92 }) }, { offset: .84, transform: T({ sx: .97, sy: 1.03 }) }]; } },
    { n: 'heat', dur: 2200, order: 'ltr', step: 25, ease: 'ease-in-out', frames: function (c, k) {
      var f = [], i; for (i = 1; i < 6; i++) f.push({ offset: i / 6, transform: T({ y: em(-.04 * Math.sin(i * 2.1)), sk: 3 * Math.sin(i * 1.7) }), color: k.heat, filter: F(i % 2 ? 1.6 : .6, 1.35) });
      return f; } },
    { n: 'spin', dur: 1400, order: 'mid', step: 34, ease: 'cubic-bezier(.45,0,.25,1)', end: { transform: T({ ry: 360 }) }, frames: function () {
      return [{ offset: .5, transform: T({ ry: 180, s: .82 }), filter: F(0, .6) }]; }, fixedEnd: true },
    { n: 'sparks', dur: 1100, order: 'mid', step: 28, ease: 'ease-out', splash: [['sparks', .05], ['sparks', .35]], frames: function (c, k) {
      return [{ offset: .18, transform: T({ y: '-.09em', s: 1.08 }), color: k.light, filter: F(0, 2.3), textShadow: '0 0 .1em ' + k.heat + ', 0 0 .6em ' + k.heat }]; } },
    { n: 'smoke', dur: 2300, order: 'rnd', step: 16, ease: 'cubic-bezier(.5,0,.3,1)', frames: function () {
      return [{ offset: .44, transform: T({ y: '-.55em', x: em(R(.05, .45)), sk: -22, s: 1.25 }), opacity: 0, filter: F(12) }, { offset: .45, transform: T({ y: '.25em', s: .9 }), opacity: 0, filter: F(10) }]; } },
    { n: 'tracking', dur: 1700, order: 'same', step: 0, ease: 'cubic-bezier(.6,0,.3,1)', frames: function (c) {
      return [{ offset: .5, transform: T({ x: em((c.li - c.lc) * .3) }), opacity: .55, filter: F(1.2) }]; } },
    { n: 'typewriter', dur: 1700, order: 'same', step: 0, ease: 'linear', frames: function (c) {
      // backspace the line from the right, then type it again: no frame where the whole title blinks out at once
      var t = c.li / Math.max(1, c.ln - 1), on = .34 + .6 * t, off = .02 + .26 * (1 - t);
      return [{ offset: off, opacity: 1, filter: F(0, 1), easing: 'steps(1,end)' }, { offset: off + .01, opacity: 0, filter: F(0, 1), easing: 'steps(1,end)' }, { offset: on, opacity: 0, filter: F(0, 1), easing: 'steps(1,end)' }, { offset: Math.min(.98, on + .02), opacity: 1, filter: F(0, 2.4) }]; } },
    { n: 'pendulum', dur: 1800, order: 'ltr', step: 30, ease: 'ease-in-out', origin: '50% 0%', frames: function () {
      return [{ offset: .2, transform: T({ rz: 26 }) }, { offset: .42, transform: T({ rz: -18 }) }, { offset: .62, transform: T({ rz: 10 }) }, { offset: .8, transform: T({ rz: -4 }) }]; } },
    { n: 'shockwave', dur: 1000, order: 'mid', step: 38, ease: 'ease-out', splash: [['ring', 0], ['ring', .15]], frames: function () {
      return [{ offset: .28, transform: T({ s: 1.32, y: '-.16em' }), filter: F(0, 1.6) }]; } },
    { n: 'hologram', dur: 1800, order: 'rnd', step: 8, ease: 'linear', frames: function (c, k) {
      var f = [], i; for (i = 1; i < 10; i++) f.push({ offset: i / 10, opacity: i % 3 ? .9 : .35, transform: T({ x: em(R(-.03, .03)), sk: i % 4 ? 0 : R(-8, 8) }), color: k.cyan, textShadow: '0 0 .15em ' + k.cyan + ', 0 .04em 0 ' + k.dim, easing: 'steps(1,end)' });
      return f; } },
    { n: 'magnet', dur: 1700, order: 'same', step: 0, ease: 'cubic-bezier(.7,0,.25,1)', frames: function (c) {
      return [{ offset: .45, transform: T({ x: em((c.lc - c.li) * .52), s: .55 }), opacity: .35, filter: F(1.5) }, { offset: .78, transform: T({ x: em((c.li - c.lc) * .05), s: 1.04 }), opacity: 1, filter: F(0) }]; } },
    { n: 'lines', dur: 1600, order: 'line', step: 7, ease: 'cubic-bezier(.75,0,.25,1)', frames: function (c) {
      var d = c.line % 2 ? 1 : -1;
      return [{ offset: .42, transform: T({ x: (d * 70) + 'vw', sk: d * -18 }), filter: F(4) }, { offset: .43, transform: T({ x: (-d * 70) + 'vw', sk: d * 18 }), filter: F(4) }]; } },
    { n: 'drop', dur: 1600, order: 'rnd', step: 18, ease: 'cubic-bezier(.5,0,.4,1)', splash: [['dust', .74]], frames: function () {
      return [{ offset: .36, transform: T({ y: '.8em', rz: R(-25, 25) }), opacity: 0 }, { offset: .37, transform: T({ y: '-1.3em' }), opacity: 0 }, { offset: .74, transform: T({ y: '.06em', sy: .86 }), opacity: 1 }, { offset: .86, transform: T({ y: '-.05em' }) }]; } },
    { n: 'blinds', dur: 1300, order: 'ltr', step: 22, ease: 'cubic-bezier(.6,0,.4,1)', frames: function () {
      return [{ offset: .45, transform: T({ ry: 90 }), filter: F(0, .5) }, { offset: .46, transform: T({ ry: -90 }), filter: F(0, .5) }]; } },
    { n: 'scan', dur: 1400, order: 'ltr', step: 20, ease: 'cubic-bezier(.6,0,.3,1)', frames: function (c, k) {
      return [{ offset: .4, clipPath: 'inset(0% 0% 0% 100%)', filter: F(0, 1) }, { offset: .41, clipPath: 'inset(0% 100% 0% 0%)', filter: F(0, 2.6) }, { offset: .8, filter: F(0, 1.6) }]; } }
  ];

  // ---------- splash layer: ring, sparks and dust behind the title
  function splashAt(kind, delay, k) {
    if (!layer) return;
    var box = h1.getBoundingClientRect(), cx = box.width / 2, cy = box.height / 2, i, n, el, a, d;
    var add = function (css, frames, dur, easing) {
      el = D.createElement('i'); el.style.cssText = css; layer.appendChild(el);
      var an = el.animate(frames, { duration: dur, delay: delay, easing: easing, fill: 'both' });
      live.push(an); an.onfinish = function () { if (this.el.parentNode) this.el.parentNode.removeChild(this.el); }.bind({ el: el });
    };
    if (kind === 'ring') {
      var r = Math.max(box.width, box.height) * .55;
      add('left:' + (cx - r / 2) + 'px;top:' + (cy - r / 2) + 'px;width:' + r + 'px;height:' + r + 'px;border:2px solid ' + k.heat + ';border-radius:50%',
        [{ transform: 'scale(.05)', opacity: .9 }, { transform: 'scale(1.6)', opacity: 0 }], 900, 'cubic-bezier(.1,.6,.3,1)');
    } else if (kind === 'sparks' || kind === 'dust') {
      n = kind === 'sparks' ? 26 : 18;
      for (i = 0; i < n; i++) {
        a = R(0, 360); d = R(.25, .7) * box.width * (kind === 'dust' ? .5 : 1);
        var w = kind === 'sparks' ? R(10, 34) : R(6, 16), hgt = kind === 'sparks' ? 2 : w;
        var sx = kind === 'dust' ? R(0, box.width) : cx, sy = kind === 'dust' ? box.height * .9 : cy;
        add('left:' + sx + 'px;top:' + sy + 'px;width:' + w + 'px;height:' + hgt + 'px;background:' + (kind === 'sparks' ? k.heat : k.dust) +
          ';border-radius:' + (kind === 'dust' ? '50%' : '1px') + ';transform-origin:0 50%' + (kind === 'dust' ? ';filter:blur(3px)' : ''),
          [{ transform: 'rotate(' + a + 'deg) translateX(0) scaleX(1)', opacity: 1 },
            { transform: 'rotate(' + a + 'deg) translateX(' + d + 'px) scaleX(' + (kind === 'sparks' ? .2 : 1.6) + ')', opacity: 0 }],
          kind === 'sparks' ? R(500, 900) : R(700, 1200), 'cubic-bezier(.1,.7,.3,1)');
      }
    }
  }

  // ---------- split the title into word and letter spans, keeping the .ln / .k structure
  function split() {
    chars = [];
    h1 = D.getElementById('h1'); if (!h1 || !h1.textContent.trim()) return false;
    h1.setAttribute('aria-label', [].map.call(h1.querySelectorAll('.ln'), function (l) { return l.textContent; }).join(' ').replace(/\s+/g, ' ').trim() || h1.textContent.trim());   // lines are blocks: join them with a space
    var seg = W.Intl && Intl.Segmenter ? new Intl.Segmenter(D.documentElement.lang || undefined, { granularity: 'grapheme' }) : null;
    var walk = D.createTreeWalker(h1, NodeFilter.SHOW_TEXT, null), nodes = [], t;
    while ((t = walk.nextNode())) nodes.push(t);
    nodes.forEach(function (tn) {
      var frag = D.createDocumentFragment();
      tn.nodeValue.split(/(\s+)/).forEach(function (part) {
        if (!part) return;
        if (/^\s+$/.test(part)) { frag.appendChild(D.createTextNode(' ')); return; }
        var w = D.createElement('span'); w.className = 'tfw'; w.setAttribute('aria-hidden', 'true');
        (seg ? Array.from(seg.segment(part), function (s) { return s.segment; }) : Array.from(part)).forEach(function (g) {
          var c = D.createElement('span'); c.className = 'tch'; c.textContent = g; w.appendChild(c);
        });
        frag.appendChild(w);
      });
      tn.parentNode.replaceChild(frag, tn);
    });
    var lines = Array.prototype.slice.call(h1.querySelectorAll('.ln')); if (!lines.length) lines = [h1];
    var spans = h1.querySelectorAll('.tch'), all = spans.length;
    Array.prototype.forEach.call(spans, function (el, i) {
      var ln = el.closest('.ln'), line = Math.max(0, lines.indexOf(ln || h1));
      chars.push({ el: el, i: i, n: all, ch: el.textContent, line: line });
    });
    // index inside its line, for the styles that work per line
    lines.forEach(function (l, li) {
      var inLine = chars.filter(function (c) { return c.line === li; });
      inLine.forEach(function (c, j) { c.li = j; c.ln = inLine.length; c.lc = (inLine.length - 1) / 2; });
    });
    if (!layer || !h1.contains(layer)) {
      layer = D.createElement('span'); layer.className = 'tfx-sp'; layer.setAttribute('aria-hidden', 'true'); h1.appendChild(layer);
    }
    return chars.length > 0;
  }

  function ctx() {
    var cs = getComputedStyle(D.documentElement), v = function (n, d) { return (cs.getPropertyValue(n) || '').trim() || d; };
    chars.forEach(function (c) { c.col = getComputedStyle(c.el).color; });
    return { heat: v('--heat', '#FF9F2E'), light: v('--bone', '#F2F0EA'), gold: v('--gold', '#F2C14E'), cyan: '#5CE1FF', red: '#FF3B5C', dim: 'rgba(92,225,255,.35)', dust: 'rgba(236,231,218,.35)' };
  }

  function order(st) {
    var n = chars.length, mid = (n - 1) / 2, perm;
    if (st.order === 'rnd') { perm = chars.map(function (c, i) { return i; }).sort(function () { return rnd() - .5; }); }
    return chars.map(function (c, i) {
      switch (st.order) {
        case 'rtl': return (n - 1 - i) * st.step;
        case 'mid': return Math.abs(i - mid) * st.step;
        case 'rnd': return perm.indexOf(i) * st.step;
        case 'line': return (c.line * 140) + c.li * st.step;
        case 'same': return 0;
        default: return i * st.step;
      }
    });
  }

  // decode: letters flick through glyphs of the title itself (so the same script and width class), then settle
  function scramble(c, delay, dur) {
    var pool = chars.map(function (x) { return x.ch; }).filter(function (g) { return g.trim(); }).concat(['#', '/', '0', '1', '7', '%']);
    var w = c.el.getBoundingClientRect().width, stop = delay + dur * R(.45, .8), t0 = performance.now();
    c.el.style.minWidth = w + 'px'; c.el.style.textAlign = 'center';
    var id = setInterval(function () {
      var e = performance.now() - t0;
      if (e < delay) return;
      if (e >= stop) { clearInterval(id); c.el.textContent = c.ch; c.el.style.minWidth = ''; c.el.style.textAlign = ''; return; }
      c.el.textContent = pool[(rnd() * pool.length) | 0];
    }, 55);
    timers.push({ clear: function () { clearInterval(id); c.el.textContent = c.ch; c.el.style.minWidth = ''; c.el.style.textAlign = ''; } });
  }

  function play(st, pre) {
    var k = ctx(), delays = pre || order(st), last = 0, props = {};
    var built = chars.map(function (c) { var f = st.frames(c, k); f.forEach(function (fr) { for (var p in fr) if (p !== 'offset' && p !== 'easing') props[p] = 1; }); return f; });
    if (st.end) for (var p in st.end) props[p] = 1;
    var plist = Object.keys(props);
    h1.classList.add('tfx-on'); h1.setAttribute('data-tfx', st.n);
    chars.forEach(function (c, i) {
      var r0 = rest(c, plist), r1 = rest(c, plist), fr = built[i], e;
      if (st.end) for (e in st.end) r1[e] = st.end[e];
      // every intermediate frame carries every property, so nothing jumps back to its rest value mid-way
      var full = [r0].concat(fr.map(function (x) { var o = {}, q; for (q in r0) o[q] = r0[q]; for (q in x) o[q] = x[q]; return o; }), [r1]);
      // properties a frame leaves out keep the value of the frame before (not the rest value)
      for (var j = 1; j < full.length - 1; j++) plist.forEach(function (q) { if (!(q in fr[j - 1])) full[j][q] = full[j - 1][q]; });
      if (st.origin) c.el.style.transformOrigin = st.origin;
      var an = c.el.animate(full, { duration: st.dur, delay: delays[i], easing: st.ease, fill: 'none' });
      live.push(an);
      if (st.scramble) scramble(c, delays[i], st.dur);
      last = Math.max(last, delays[i] + st.dur);
    });
    (st.splash || []).forEach(function (s) { splashAt(s[0], s[1] * st.dur, k); });
    return { delays: delays, end: last };
  }

  function clearRun() {
    live.forEach(function (a) { try { a.cancel(); } catch (e) {} }); live = [];
    timers.forEach(function (t) { t.clear ? t.clear() : clearTimeout(t); }); timers = [];
    if (layer) layer.textContent = '';
    chars.forEach(function (c) { c.el.style.transformOrigin = ''; });
    if (h1) { h1.classList.remove('tfx-on'); h1.removeAttribute('data-tfx'); }
  }

  // start the next style at the first moment every letter is at rest (per letter), plus a breath
  // pre = the letter delays of this style, worked out by the previous step (random orders must match the timing that was planned)
  function next(pre) {
    if (!running) return;
    if (!onScreen || D.hidden) { pending = function () { next(pre); }; return; }
    var st = S[idx % S.length]; idx++;
    var run = play(st, pre);
    var nst = S[idx % S.length], nd = order(nst), wait = 0;
    chars.forEach(function (c, i) { wait = Math.max(wait, run.delays[i] + st.dur - nd[i]); });
    var tm = setTimeout(function () {
      chars.forEach(function (c) { c.el.style.transformOrigin = ''; });
      next(nd);
    }, Math.max(wait, run.end * .6) + BREATH);
    timers.push(tm);
  }

  function start(delay) {
    stop();
    if (D.querySelector('.hero > .tv')) return;   // the video title (v3/title_video.js) is playing
    if (!split()) return;
    running = true;
    var tm = setTimeout(function () { next(null); }, delay == null ? 2600 : delay); timers.push(tm);
  }
  function stop() { running = false; pending = null; clearRun(); }

  // pause off screen / in a background tab; resume where the cycle was
  function wake() { if (running && pending && onScreen && !D.hidden) { var p = pending; pending = null; p(); } }
  D.addEventListener('visibilitychange', wake);
  function watch() {
    var hero = D.querySelector('.hero') || D.getElementById('h1');
    if (!hero || !W.IntersectionObserver) return;
    new IntersectionObserver(function (es) { onScreen = es[0].isIntersecting; wake(); }, { threshold: .15 }).observe(hero);
  }

  // the boot screen and the title "lock" run first; the cycle starts after them
  function go() {
    var H = D.documentElement;
    if (H.classList.contains('boot')) { var mo = new MutationObserver(function () { if (!H.classList.contains('boot')) { mo.disconnect(); start(2200); } }); mo.observe(H, { attributes: true, attributeFilter: ['class'] }); }
    else start(2600);
    watch();
  }

  W.BD3TFX = { refresh: function () { if (h1 || D.getElementById('h1')) start(1400); }, stop: stop, styles: S.map(function (s) { return s.n; }),
    // ?tfx=<name> shows one style on a loop (for review)
    only: function (name) { var i = S.map(function (s) { return s.n; }).indexOf(name); if (i >= 0) { S = [S[i]]; idx = 0; start(600); } } };
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', go); else go();
  var q = (location.search.match(/[?&]tfx=([a-z]+)/) || [])[1]; if (q) setTimeout(function () { W.BD3TFX.only(q); }, 50);
})();
