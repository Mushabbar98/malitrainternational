/* Ribbon designer: a design is a list of [hex colour, relative width] from edge to edge */
(function () {
  'use strict';
  var N = [['Navy', '#1b2747'], ['Royal blue', '#1f4ea3'], ['Sky blue', '#6fb0dc'], ['Teal', '#1f7f86'], ['Dark green', '#174a34'], ['Green', '#23894b'], ['Olive', '#5d6238'], ['Yellow', '#f2c52e'], ['Gold', '#c79a44'], ['Orange', '#e2711d'], ['Red', '#c4202f'], ['Maroon', '#722530'], ['Pink', '#dd8fa6'], ['Purple', '#5b3a8e'], ['Magenta', '#a3207f'], ['Brown', '#6a4528'], ['Black', '#17181a'], ['Grey', '#8d9296'], ['Silver', '#c9ced2'], ['White', '#f7f6f1']];
  var c = {}; N.forEach(function (x) { c[x[0]] = x[1]; });
  var presets = [
    { n: 'Red, white and blue', s: [[c['Red'], 1], [c['White'], 1], [c['Royal blue'], 1]] },
    { n: 'Royal blue with gold stripes', s: [[c['Royal blue'], 3], [c['Gold'], 1], [c['Royal blue'], 3], [c['Gold'], 1], [c['Royal blue'], 3]] },
    { n: 'Maroon edged in navy and gold', s: [[c['Navy'], 2], [c['Gold'], 1], [c['Maroon'], 7], [c['Gold'], 1], [c['Navy'], 2]] },
    { n: 'Green with a gold centre', s: [[c['Dark green'], 4], [c['Gold'], 3], [c['Dark green'], 4]] },
    { n: 'Purple with white edges', s: [[c['White'], 1], [c['Purple'], 8], [c['White'], 1]] },
    { n: 'Black and white', s: [[c['Black'], 2], [c['White'], 2], [c['Black'], 2], [c['White'], 2], [c['Black'], 2]] }];
  function name(h) { h = h.toLowerCase(); for (var i = 0; i < N.length; i++) if (N[i][1] === h) return N[i][0]; return h.toUpperCase(); }
  function tot(s) { return s.reduce(function (a, x) { return a + x[1]; }, 0); }
  function css(s) { var t = tot(s), p = 0; return 'linear-gradient(90deg,' + s.map(function (x) { var a = p; p += x[1] / t * 100; return x[0] + ' ' + a.toFixed(2) + '% ' + p.toFixed(2) + '%'; }).join(',') + ')'; }
  function f(n) { return n.toFixed(1); }
  function band(s, w, h) { var t = tot(s), x = -w / 2; return s.map(function (q) { var d = q[1] / t * w, r = '<rect x="' + f(x) + '" y="0" width="' + f(d + .4) + '" height="' + h + '" fill="' + q[0] + '"/>'; x += d; return r; }).join(''); }
  function zig(w, h) { var p = 'M' + (-w / 2) + ' 0H' + (w / 2) + 'V' + h, n = 8; for (var i = 1; i <= n; i++) p += 'L' + f(w / 2 - w * (i - .5) / n) + ' ' + (h - 6) + 'L' + f(w / 2 - w * i / n) + ' ' + h; return p + 'Z'; }
  // ribbon + sash + rosette in one picture
  function scene(s, fin, id) {
    var W = 62, tx = fin === 'moire' ? '<filter id="' + id + 'm" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".012 .11" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  2.6 0 0 0 -1.15"/></filter>' : '';
    var tex = fin === 'moire' ? function (w, h) { return '<rect x="' + (-w / 2) + '" width="' + w + '" height="' + h + '" filter="url(#' + id + 'm)" opacity=".34"/>'; } : function (w, h) { return '<rect x="' + (-w / 2) + '" width="' + w + '" height="' + h + '" fill="url(#' + id + 'g)"/>'; };
    function strip(w, h, tr, k) { return '<g transform="' + tr + '"><clipPath id="' + id + k + '"><path d="' + zig(w, h) + '"/></clipPath><g clip-path="url(#' + id + k + ')">' + band(s, w, h) + tex(w, h) + '<rect x="' + (-w / 2) + '" width="' + w + '" height="' + h + '" fill="url(#' + id + 's)"/></g></g>'; }
    var t = tot(s), R = 74, r = R, rings = s.map(function (q) { var o = '<circle r="' + f(r) + '" fill="' + q[0] + '"/>'; r -= q[1] / t * R; return o; }).join('');
    var pl = ''; for (var i = 0; i < 24; i++) { var a = i / 24 * Math.PI * 2, b = a + Math.PI / 24; pl += '<path d="M0 0L' + f(Math.cos(a) * R) + ' ' + f(Math.sin(a) * R) + 'A' + R + ' ' + R + ' 0 0 1 ' + f(Math.cos(b) * R) + ' ' + f(Math.sin(b) * R) + 'Z"/>'; }
    var bw = 40, bow = '<g transform="translate(400 300)">' + [90, -90].map(function (q, i) { return '<g transform="rotate(' + q + ')"><clipPath id="' + id + 'b' + i + '"><path d="M-13 0L-30 66Q0 76 30 66L13 0Z"/></clipPath><g clip-path="url(#' + id + 'b' + i + ')">' + band(s, 60, 76) + tex(60, 76) + '<rect x="-30" width="60" height="26" fill="#000" opacity=".22"/></g></g>'; }).join('') + '<rect x="-13" y="-17" width="26" height="34" rx="4" fill="' + s[Math.floor(s.length / 2)][0] + '"/><rect x="-13" y="-17" width="26" height="34" rx="4" fill="#000" opacity=".12"/></g>';
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 440"><defs>' + tx + '<pattern id="' + id + 'g" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.6" fill="#000" opacity=".2"/></pattern><linearGradient id="' + id + 's"><stop offset="0" stop-color="#000" stop-opacity=".2"/><stop offset=".14" stop-color="#000" stop-opacity="0"/><stop offset=".6" stop-color="#fff" stop-opacity=".1"/><stop offset="1" stop-color="#000" stop-opacity=".16"/></linearGradient></defs>' +
      strip(116, 400, 'translate(100 20)', 'a') +
      strip(W, 412, 'translate(500 24) rotate(20)', 'c') + strip(W, 412, 'translate(300 24) rotate(-20)', 'd') + bow +
      '<g transform="translate(626 250)"><circle r="' + (R + 6) + '" fill="#b98a35"/><circle r="' + (R + 2) + '" fill="#8f6622"/>' + rings + '<g fill="#000" opacity=".2">' + pl + '</g><circle r="5" fill="#000" opacity=".35"/></g></svg>';
  }
  window.RibbonArt = { presets: presets, scene: scene, css: css };

  var root = document.getElementById('rd'); if (!root) return;
  var $ = function (i) { return document.getElementById(i); }, S = presets[2].s.map(function (x) { return x.slice(); }), sel = 2, mir = true;
  var q = new URLSearchParams(location.search);
  if (q.get('d')) { var u = q.get('d').split('-').map(function (p) { var m = /^([0-9a-f]{6})x(\d{1,2})$/i.exec(p); return m ? ['#' + m[1].toLowerCase(), Math.max(1, +m[2])] : null; }).filter(Boolean).slice(0, 15); if (u.length) { S = u; sel = 0; mir = isSym(); if (+q.get('w')) $('rd-w').value = Math.min(150, Math.max(6, +q.get('w'))); if (q.get('f') === 'grosgrain') $('rd-fin').value = 'grosgrain'; } }
  function isSym() { return S.every(function (x, i) { var y = S[S.length - 1 - i]; return x[0] === y[0] && x[1] === y[1]; }); }
  function mirror(i) { if (mir) S[S.length - 1 - i] = S[i].slice(); }
  function mm() { return Math.min(150, Math.max(6, parseFloat($('rd-w').value) || 38)); }
  function spec() { var t = tot(S), w = mm(); return S.map(function (x) { return name(x[0]) + ' ' + (Math.round(x[1] / t * w * 10) / 10) + ' mm'; }).join(', '); }
  function link() { return '/ribbon-designer/?d=' + S.map(function (x) { return x[0].slice(1) + 'x' + x[1]; }).join('-') + '&w=' + mm() + '&f=' + $('rd-fin').value; }
  function full() { return $('rd-item').value + ', ' + mm() + ' mm, ' + $('rd-fin').selectedOptions[0].text.toLowerCase() + '. Stripes: ' + spec(); }
  function draw() {
    if (sel >= S.length) sel = S.length - 1;
    $('rd-stage').innerHTML = scene(S, $('rd-fin').value, 'r'); $('rd-spec').textContent = spec();
    var box = $('rd-stripes'); box.textContent = '';
    S.forEach(function (x, i) {
      var d = document.createElement('div'); d.className = 'rs' + (i === sel ? ' on' : '');
      d.innerHTML = '<button type="button" class="rs-c" aria-pressed="' + (i === sel) + '"><i style="background:' + x[0] + '"></i>' + name(x[0]) + '</button><button type="button" class="rs-b" data-d="-1" aria-label="Narrower">\u2212</button><b>' + x[1] + '</b><button type="button" class="rs-b" data-d="1" aria-label="Wider">+</button><button type="button" class="rs-x" aria-label="Remove stripe">\u00d7</button>';
      d.onclick = function (e) {
        var b = e.target.closest('button'); if (!b) return; sel = i;
        if (b.dataset.d) { S[i][1] = Math.min(30, Math.max(1, S[i][1] + +b.dataset.d)); mirror(i); }
        else if (b.className === 'rs-x' && S.length > 1) { var j = S.length - 1 - i; if (mir && j !== i && S.length > 2) { S.splice(Math.max(i, j), 1); S.splice(Math.min(i, j), 1); } else S.splice(i, 1); }
        draw();
      };
      box.appendChild(d);
    });
    [].forEach.call($('rd-pal').children, function (b) { b.setAttribute('aria-pressed', b.dataset.h === S[sel][0]); });
    $('rd-mirror').setAttribute('aria-pressed', mir); $('rd-any').value = S[sel][0];
    var C = window.MALITRA || {}; $('rd-wa').href = 'https://wa.me/' + String(C.whatsapp || '').replace(/\D/g, '') + '?text=' + encodeURIComponent('Hello Malitra, please quote this design. ' + full() + ' ' + location.origin + link());
  }
  function paint(h) { S[sel][0] = h; mirror(sel); draw(); }
  N.forEach(function (x) { var b = document.createElement('button'); b.type = 'button'; b.dataset.h = x[1]; b.style.background = x[1]; b.title = x[0]; b.setAttribute('aria-label', x[0]); b.onclick = function () { paint(x[1]); }; $('rd-pal').appendChild(b); });
  presets.forEach(function (p) { var b = document.createElement('button'); b.type = 'button'; b.title = p.n; b.setAttribute('aria-label', p.n); b.style.background = css(p.s); b.onclick = function () { S = p.s.map(function (x) { return x.slice(); }); mir = isSym(); sel = 0; draw(); }; $('rd-presets').appendChild(b); });
  $('rd-any').oninput = function () { paint(this.value); };
  $('rd-mirror').onclick = function () { mir = !mir; if (mir) for (var i = 0; i < Math.floor(S.length / 2); i++) S[S.length - 1 - i] = S[i].slice(); draw(); };
  $('rd-add').onclick = function () { if (S.length > 13) return; var n = [c['Gold'], 1]; if (S[sel][0] === n[0]) n[0] = c['White']; if (mir) { var m = Math.floor(S.length / 2), i = Math.min(sel, S.length - 1 - sel); if (i === m && S.length % 2) { var mid = S[m]; S.splice(m, 1, mid.slice(), n, mid.slice()); sel = m + 1; } else { S.splice(S.length - 1 - i, 0, n.slice()); S.splice(i + 1, 0, n.slice()); sel = i + 1; } } else { S.splice(sel + 1, 0, n); sel++; } draw(); };
  $('rd-rand').onclick = function () { var k = 2 + Math.floor(Math.random() * 2), h = [], last = ''; for (var i = 0; i <= k; i++) { var p; do { p = N[Math.floor(Math.random() * N.length)][1]; } while (p === last); last = p; h.push([p, 1 + Math.floor(Math.random() * 5)]); } S = h.concat(h.slice(0, -1).reverse().map(function (x) { return x.slice(); })); mir = true; sel = 0; draw(); };
  ['rd-w', 'rd-fin', 'rd-item'].forEach(function (i) { $(i).addEventListener('input', draw); });
  $('rd-quote').onclick = function () {
    var id = 'CUSTOM-' + (Date.now() % 1e6).toString(36).toUpperCase(), t = tot(S), x = 0;
    var img = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">' + S.map(function (s) { var w = s[1] / t * 64, r = '<rect x="' + f(x) + '" width="' + f(w + .4) + '" height="64" fill="' + s[0] + '"/>'; x += w; return r; }).join('') + '</svg>');
    window.MalitraQuote.add({ art: id, name: 'Custom ' + $('rd-item').value.toLowerCase() + ' design', img: img, url: link(), qty: 1, note: full() });
  };
  draw();
})();
