/* Home page: interactive dress uniform and ribbon teaser */
(function () {
  'use strict';
  var D = JSON.parse(document.getElementById('uni-data').textContent), svg = document.querySelector('.uni'), card = document.getElementById('uni-card');
  var spots = [].slice.call(svg.querySelectorAll('.hs')), cur = null, timer = null;
  function set(k) {
    if (k === cur) return; cur = k; var d = D[k];
    spots.forEach(function (s) { s.classList.toggle('on', s.getAttribute('data-k') === k); });
    card.href = d.u; card.querySelector('img').src = d.img; card.querySelector('b').textContent = d.n;
    card.querySelector('.uc-t').textContent = d.t; card.querySelector('.uc-c').textContent = d.c;
  }
  function stop() { clearInterval(timer); card.setAttribute('aria-live', 'polite'); }
  spots.forEach(function (s) {
    var k = s.getAttribute('data-k');
    s.addEventListener('mouseenter', function () { stop(); set(k); });
    s.addEventListener('focus', function () { stop(); set(k); });
    s.addEventListener('click', function (e) { if (matchMedia('(hover: none)').matches) { e.preventDefault(); stop(); set(k); } });
  });
  set('aiguillettes');
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var order = ['epaulettes', 'badges', 'sashes', 'sword-knots', 'chevrons', 'miniature-medals', 'caps-hats', 'aiguillettes'], i = 0;
    card.setAttribute('aria-live', 'off');
    timer = setInterval(function () { set(order[i++ % order.length]); if (i > 15) stop(); }, 3200);
  }
  var pv = document.querySelector('[data-rd-prev]'), pr = document.querySelector('[data-rd-presets]');
  if (pv && window.RibbonArt) {
    var P = RibbonArt.presets;
    var pick = function (n) { pv.innerHTML = RibbonArt.scene(P[n].s, 'moire', 't'); [].forEach.call(pr.children, function (b, j) { b.setAttribute('aria-pressed', j === n); }); };
    P.forEach(function (p, n) { var b = document.createElement('button'); b.type = 'button'; b.title = p.n; b.setAttribute('aria-label', p.n); b.style.background = RibbonArt.css(p.s); b.onclick = function () { pick(n); }; pr.appendChild(b); });
    pick(2);
  }
})();
