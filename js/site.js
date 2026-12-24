/* Malitra International: site behaviour (menu, reveal, contact settings, quote list, quote form) */
(function () {
  'use strict';
  var C = window.MALITRA || {};
  var KEY = 'malitra_quote_v1';
  var mem = [];                         // fallback if localStorage is blocked
  var single = null;                    // single-product inquiry (not saved to the list)

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }

  /* ---------- basic page behaviour ---------- */
  var mt = $('#mtoggle'), nl = $('#navlinks');
  if (mt && nl) mt.addEventListener('click', function () { nl.classList.toggle('open'); });
  var yr = $('#yr'); if (yr) yr.textContent = new Date().getFullYear();

  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { threshold: .08 });
    $$('.reveal').forEach(function (el) { io.observe(el); });
  } else { $$('.reveal').forEach(function (el) { el.classList.add('in'); }); }

  var lb = $('#lightbox');
  if (lb) {
    lb.addEventListener('click', function () { lb.classList.remove('open'); });
    $$('[data-zoom]').forEach(function (a) {
      a.addEventListener('click', function (e) { e.preventDefault(); $('img', lb).src = a.getAttribute('data-zoom'); lb.classList.add('open'); });
    });
  }

  /* ---------- contact settings ---------- */
  function digits(s) { return String(s || '').replace(/[^\d+]/g, ''); }
  function isPlaceholder(s) { return !s || /X|\[/i.test(s); }
  function applyContact() {
    var wa = C.whatsapp, ph = C.phone, em = C.email;
    $$('[data-c-text="whatsapp"]').forEach(function (n) { n.textContent = wa; });
    $$('[data-c-text="phone"]').forEach(function (n) { n.textContent = ph; });
    $$('[data-c-text="email"]').forEach(function (n) { if (em) n.textContent = em; });
    var waReady = !isPlaceholder(wa);
    var waHref = waReady ? 'https://wa.me/' + digits(wa).replace('+', '') + '?text=' + encodeURIComponent(C.waMessage || '') : '/contact/';
    $$('[data-c="whatsapp"],[data-c="wa-float"]').forEach(function (a) {
      a.setAttribute('href', waHref);
      if (!waReady) { a.removeAttribute('target'); a.setAttribute('title', 'WhatsApp number not set yet'); }
    });
    $$('[data-c="phone"]').forEach(function (a) { a.setAttribute('href', isPlaceholder(ph) ? '/contact/' : 'tel:' + digits(ph)); });
    $$('[data-c="email"]').forEach(function (a) { if (em) a.setAttribute('href', 'mailto:' + em); });
    // add telephone to the Organization structured data once a real number is set
    var ldEl = $('#ld-org');
    if (ldEl && !isPlaceholder(ph)) {
      try { var o = JSON.parse(ldEl.textContent); o.telephone = ph; if (em) o.email = em; ldEl.textContent = JSON.stringify(o); } catch (e) { }
    }
  }
  applyContact();

  /* ---------- quote list storage ---------- */
  function load() {
    try { var v = JSON.parse(localStorage.getItem(KEY)); return Array.isArray(v) ? v : []; } catch (e) { return mem; }
  }
  function save(list) {
    mem = list;
    try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) { }
    updateCount();
  }
  function totalQty(list) { return list.reduce(function (n, i) { return n + (parseInt(i.qty, 10) || 1); }, 0); }
  function updateCount() {
    var n = load().length;
    $$('[data-quote-count]').forEach(function (el) { el.textContent = n; });
  }
  function toast(msg) {
    var t = document.createElement('div'); t.className = 'toast';
    t.innerHTML = msg + '<a href="/quote/">View list</a>';
    document.body.appendChild(t); setTimeout(function () { t.remove(); }, 2600);
  }
  function addItem(it) {
    var list = load(), found = null;
    list.forEach(function (x) { if (x.art === it.art) found = x; });
    if (found) found.qty = (parseInt(found.qty, 10) || 1) + (it.qty || 1);
    else list.push({ art: it.art, name: it.name, img: it.img, url: it.url, qty: it.qty || 1, note: it.note || '' });
    save(list);
  }

  /* ---------- product lookup (data file) ---------- */
  var DB = null;
  function getDB(cb) {
    if (DB) return cb(DB);
    fetch('/data/products.json').then(function (r) { return r.json(); }).then(function (d) {
      DB = {}; (d.products || []).forEach(function (p) { DB[p.article] = p; }); cb(DB);
    }).catch(function () { cb({}); });
  }
  function productUrl(p, cats) {
    var c = cats[p.section + ':' + p.cat_id];
    return '/' + p.section + '/' + (c ? c + '/' : '') + p.slug + '/';
  }
  var CATSLUG = null;
  function getCats(cb) {
    if (CATSLUG) return cb(CATSLUG);
    fetch('/data/categories.json').then(function (r) { return r.json(); }).then(function (d) {
      CATSLUG = {}; d.categories.forEach(function (c) { CATSLUG[c.sec + ':' + c.cid] = c.slug; }); cb(CATSLUG);
    }).catch(function () { cb({}); });
  }

  /* ---------- Add to Quote buttons (cards + product pages) ---------- */
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-add]') : null;
    if (!b) return;
    e.preventDefault();
    var art = b.getAttribute('data-add');
    var qtyEl = $('#pq');
    var qty = b.classList.contains('card-add-lg') && qtyEl ? Math.max(1, parseInt(qtyEl.value, 10) || 1) : 1;
    function done(name, img, url) {
      addItem({ art: art, name: name, img: img, url: url, qty: qty });
      var old = b.textContent; b.textContent = 'Added ✓'; b.classList.add('done');
      setTimeout(function () { b.textContent = old; b.classList.remove('done'); }, 1500);
      toast('Added to quote list: ' + name);
    }
    if (b.getAttribute('data-name')) {
      done(b.getAttribute('data-name'), b.getAttribute('data-img'), b.getAttribute('data-url'));
    } else {
      // card on a category page: take name / image / url from the card itself
      var card = b.closest('.card-wrap');
      var link = card ? $('a.card-label', card) : null;
      var im = card ? $('img', card) : null;
      var nm = link ? link.childNodes[0].textContent : art;
      done(nm, im ? im.getAttribute('src') : '', link ? link.getAttribute('href') : '');
    }
  });

  window.MalitraQuote = { add: function (it) { addItem(it); toast('Added to quote list: ' + it.name); } };

  /* ---------- WhatsApp links with a prepared message ---------- */
  $$('[data-wa]').forEach(function (a) {
    if (!isPlaceholder(C.whatsapp)) a.href = 'https://wa.me/' + digits(C.whatsapp).replace('+', '') + '?text=' + encodeURIComponent(a.getAttribute('data-wa'));
  });

  /* ---------- product search ---------- */
  var dlg = $('#search-dlg'), sq = $('#sd-q'), sr = $('#sd-r'), IDX = null;
  function norm(s) { return s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); }
  function show() {
    if (!IDX) return;
    var w = norm(sq.value).split(/[^a-z0-9]+/).filter(Boolean);
    sr.textContent = '';
    if (!w.length) return;
    var hit = IDX.filter(function (x) { return w.every(function (t) { return x.s.indexOf(t.replace(/(.{3,})s$/, '$1')) > -1; }); });
    hit.sort(function (a, b) { return (a.a ? 1 : 0) - (b.a ? 1 : 0); });
    if (!hit.length) { var p = document.createElement('p'); p.textContent = 'No match. We make custom items too, so send us a photo of what you need.'; sr.appendChild(p); return; }
    hit.slice(0, 24).forEach(function (x) {
      var a = document.createElement('a'); a.href = x.u;
      var im = document.createElement('img'); im.src = x.i; im.alt = '';
      var t = document.createElement('span'), b = document.createElement('b'), k = document.createElement('small');
      b.textContent = x.n; k.textContent = x.k + (x.a ? ' \u00b7 ' + x.a : ''); t.appendChild(b); t.appendChild(k); a.appendChild(im); a.appendChild(t); sr.appendChild(a);
    });
  }
  if (dlg && dlg.showModal) {
    $$('[data-search]').forEach(function (b) { b.addEventListener('click', function () {
      dlg.showModal(); sq.focus();
      if (!IDX) fetch('/data/search.json').then(function (r) { return r.json(); }).then(function (d) { d.forEach(function (x) { x.s = norm([x.a, x.n, x.k, x.d].join(' ')); }); IDX = d; show(); });
    }); });
    sq.addEventListener('input', show);
    sq.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); var f = $('a', sr); if (f) location.href = f.href; } });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
  } else { $$('[data-search]').forEach(function (b) { b.hidden = true; }); }

  /* ---------- quote form ---------- */
  var form = $('#quote-form');
  if (!form) { updateCount(); return; }

  var itemsBox = $('#q-items'), emptyBox = $('#q-empty'), singleBox = $('#q-single');
  var errBox = $('#q-error'), thanks = $('#q-thanks'), submitBtn = $('#q-submit');
  var startedAt = Date.now();

  function currentItems() { return single ? [single] : load(); }

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  function render() {
    var list = currentItems();
    itemsBox.innerHTML = list.map(function (it, i) {
      return '<div class="q-item" data-i="' + i + '">' +
        '<a href="' + esc(it.url || '#') + '"><img src="' + esc(it.img || '') + '" alt=""/></a>' +
        '<div><div class="qi-name">' + esc(it.name) + '</div><div class="qi-art">' + esc(it.art) + '</div>' +
        '<input class="qi-note" type="text" placeholder="Note (colour, size, artwork...)" value="' + esc(it.note) + '" aria-label="Note for ' + esc(it.name) + '"/></div>' +
        '<div class="qi-side"><input class="qi-qty" type="number" min="1" value="' + (parseInt(it.qty, 10) || 1) + '" aria-label="Quantity"/>' +
        (single ? '' : '<button type="button" class="qi-rm">Remove</button>') + '</div></div>';
    }).join('');
    emptyBox.hidden = list.length > 0;
    $('.q-list-head', form).hidden = list.length === 0;
    $('#q-clear').hidden = !!single || list.length === 0;
    updateCount();
  }

  itemsBox.addEventListener('input', function (e) {
    var row = e.target.closest('.q-item'); if (!row) return;
    var i = +row.getAttribute('data-i');
    var list = single ? [single] : load();
    if (e.target.classList.contains('qi-qty')) list[i].qty = Math.max(1, parseInt(e.target.value, 10) || 1);
    if (e.target.classList.contains('qi-note')) list[i].note = e.target.value;
    if (single) single = list[0]; else save(list);
  });
  itemsBox.addEventListener('click', function (e) {
    if (!e.target.classList.contains('qi-rm')) return;
    var i = +e.target.closest('.q-item').getAttribute('data-i');
    var list = load(); list.splice(i, 1); save(list); render();
  });
  $('#q-clear').addEventListener('click', function () { save([]); render(); });

  // single-product inquiry: /contact/?product=EP-003
  var params = new URLSearchParams(location.search);
  var pid = (params.get('product') || '').toUpperCase();
  function start() { render(); }
  if (pid) {
    getDB(function (db) {
      getCats(function (cs) {
        var p = db[pid];
        if (p) {
          var img = p.image.charAt(0) === '/' ? p.image : '/' + p.image;
          single = { art: p.article, name: p.name, img: img, url: productUrl(p, cs), qty: 1, note: '' };
          singleBox.hidden = false;
          singleBox.innerHTML = 'Single-product inquiry about <b>' + esc(p.name) + '</b> (' + esc(p.article) + '). ' +
            '<a href="/quote/">Use my full quote list instead</a>';
          var msg = $('#f-message');
          if (msg && !msg.value) msg.value = 'Hello, I would like a quote for ' + p.name + ' (' + p.article + ').';
        }
        start();
      });
    });
  } else { start(); }

  function showError(m) { errBox.textContent = m; errBox.hidden = false; errBox.scrollIntoView({ block: 'center', behavior: 'smooth' }); }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    errBox.hidden = true;
    var f = form.elements;
    var name = f.name.value.trim(), email = f.email.value.trim(), country = f.country.value.trim();
    if (!name || !email || !country) return showError('Please fill in Name, Email and Country.');
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return showError('Please enter a valid email address.');
    var items = currentItems();
    if (!items.length && !f.message.value.trim()) return showError('Add at least one product to your quote list, or write a message.');

    // spam protection: honeypot fields + minimum fill time
    var bot = (f.website && f.website.value) || (f.botcheck && f.botcheck.checked) || (Date.now() - startedAt < 2500);
    if (bot) { return finish(true); }

    var key = C.web3formsKey;
    if (!key || /KEY_PLACEHOLDER|\[/.test(key)) {
      return showError('The quote form is not connected yet (form key missing). Please email ' + (C.email || 'us') + ' for now.');
    }
    var lines = items.map(function (it, i) {
      return (i + 1) + '. [' + it.art + '] ' + it.name + ' — Qty: ' + (parseInt(it.qty, 10) || 1) + (it.note ? ' — Note: ' + it.note : '') + ' — ' + location.origin + it.url;
    });
    var payload = {
      access_key: key,
      subject: 'Quote request from ' + name + (items.length ? ' (' + items.length + ' item' + (items.length > 1 ? 's' : '') + ')' : ''),
      from_name: 'Malitra website',
      replyto: email,
      name: name, email: email, company: f.company.value.trim(), country: country,
      phone: f.phone.value.trim(), message: f.message.value.trim(),
      items: lines.length ? lines.join('\n') : '(no items — general message)',
      total_quantity: totalQty(items),
      page: location.href
    };
    submitBtn.disabled = true; var old = submitBtn.textContent; submitBtn.textContent = 'Sending…';
    fetch('https://api.web3forms.com/submit', {
      method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(payload)
    }).then(function (r) { return r.json(); }).then(function (d) {
      submitBtn.disabled = false; submitBtn.textContent = old;
      if (d && d.success) finish(false); else showError('Sorry, the request could not be sent' + (d && d.message ? ' (' + d.message + ')' : '') + '. Please email ' + (C.email || 'us') + '.');
    }).catch(function () {
      submitBtn.disabled = false; submitBtn.textContent = old;
      showError('Network error. Please try again or email ' + (C.email || 'us') + '.');
    });
  });

  function finish() {
    if (!single) save([]);
    form.reset(); single = null;
    form.hidden = true; thanks.hidden = false; thanks.scrollIntoView({ block: 'center', behavior: 'smooth' });
    updateCount();
  }
  updateCount();
})();
