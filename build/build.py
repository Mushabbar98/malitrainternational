#!/usr/bin/env python3
"""Malitra International static site generator.

Reads  site/data/categories.json + site/data/products.json
Writes every page, sitemap.xml, robots.txt into site/.

Add a product: append an entry to site/data/products.json (article, name, slug,
section, category, cat_id, image, detail), put the photo in site/images/, then run
    python3 build/build.py
"""
import json, os, re, shutil, html, datetime, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = os.path.join(ROOT, 'site')
DATA = os.path.join(SITE, 'data')
DOMAIN = 'https://www.malitrainternational.com'
EMAIL = 'malitrainternational@gmail.com'
WA_PLACEHOLDER = '+92 305 7869086'
WA_HREF = 'https://wa.me/923057869086?text=Hello%20Malitra%2C%20I%27m%20interested%20in%20your%20products.'
LOGO = '/images/950482917b.jpg'
TODAY = datetime.date.today().isoformat()

SECTION_ORDER = ['sportswear', 'uniforms-regalia', 'ribbons', 'sashes', 'rosettes']
SECTIONS = {
    'sportswear': ('Sportswear', 'Sialkot manufacturer and exporter of custom sportswear: track suits, hoodies, fleece, technical jackets, soccer kits and teamwear. Sublimation, embroidery and screen print, low MOQ, worldwide export.'),
    'uniforms-regalia': ('Uniforms & Regalia', 'Sialkot manufacturer and exporter of military, police and ceremonial uniform accessories: bullion badges, epaulettes, shoulder boards, aiguillettes, caps and regalia. Custom design, low MOQ, worldwide export.'),
    'ribbons': ('Ribbons', 'Woven striped and moiré watered-silk ribbons for sashes, rosettes, medals and uniform use, produced in any colourway and supplied by the roll.'),
    'sashes': ('Sashes', 'Ceremonial and dress sashes in moiré silk, grosgrain and watered-silk weaves, produced to any colour specification for civic, fraternal and ceremonial use.'),
    'rosettes': ('Rosettes', 'Pleated rosettes, ribbon-bar rosettes and lapel pin rosettes, made in any colour combination for service, civic and presentation use.'),
}
SQUARE = {'sportswear'}          # sections whose cards are square (pcard); others are 3:4 (sash-card)

esc = html.escape
def E(s): return esc(s, quote=True)

cats = json.load(open(os.path.join(DATA, 'categories.json'), encoding='utf-8'))['categories']
prods = json.load(open(os.path.join(DATA, 'products.json'), encoding='utf-8'))['products']
CAT = {}
for c in cats:
    CAT[(c['sec'], c['cid'])] = c
by_cat = {}
for p in prods:
    by_cat.setdefault((p['section'], p['cat_id']), []).append(p)

def cat_url(c):
    return f"/{c['sec']}/" + (f"{c['slug']}/" if c['slug'] else '')
def prod_url(p):
    c = CAT[(p['section'], p['cat_id'])]
    return cat_url(c) + p['slug'] + '/'

# ---------------------------------------------------------------- shared pieces
def nav_html():
    def drop(sec, tid, label):
        items = [c for c in cats if c['sec'] == sec]
        links = ''.join(f'<a href="{cat_url(c)}">{E(c["name"])}</a>\n' for c in items)
        return (f'<div class="nav-drop"><a href="/{sec}/">{E(label)}</a>'
                f'<input class="nav-drop-check" id="{tid}" type="checkbox"/>'
                f'<label aria-label="Show {E(label)} categories" class="nav-drop-toggle" for="{tid}"></label>'
                f'<div class="nav-dropdown">\n{links}</div></div>')
    return ('<nav class="links" id="navlinks" aria-label="Main">'
            '<a href="/">Home</a><a href="/why-malitra/">Why Malitra</a>'
            + drop('sportswear', 'nd-toggle-sw', 'Sportswear')
            + drop('uniforms-regalia', 'nd-toggle', 'Uniforms & Regalia')
            + drop('ribbons', 'nd-toggle-rb', 'Ribbons')
            + '<a href="/sashes/">Sashes</a>'
            + drop('rosettes', 'nd-toggle-ro', 'Rosettes')
            + '<a href="/how-to-order/">How to Order</a><a href="/contact/">Contact</a></nav>')

ICON_PHONE = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>'
ICON_MAIL = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>'
ICON_WA = '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M20.5 3.5A11.8 11.8 0 0 0 12 0C5.4 0 .1 5.3.1 11.9c0 2.1.6 4.2 1.6 6L0 24l6.3-1.7a11.9 11.9 0 0 0 5.7 1.5c6.6 0 11.9-5.3 11.9-11.9 0-3.2-1.2-6.2-3.4-8.4zM12 21.8a9.9 9.9 0 0 1-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4a9.9 9.9 0 0 1-1.5-5.3C2.2 6.4 6.6 2 12 2c2.6 0 5.1 1 7 2.9a9.8 9.8 0 0 1 2.9 7c0 5.4-4.4 9.9-9.9 9.9zm5.4-7.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1l-.9 1.1c-.2.2-.3.2-.6.1a8 8 0 0 1-4-3.5c-.3-.5.3-.5.9-1.6.1-.2 0-.4 0-.5l-.9-2.1c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.4s1 2.8 1.2 3c.1.2 2 3.1 4.9 4.3 1.8.8 2.5.8 3.4.7.5-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.2-.3-.2-.6-.4z"/></svg>'
ICON_CART = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M9 6h11l-1.2 8H9.6zM9 6 8 3H4"/><circle cx="10" cy="19" r="1.4"/><circle cx="17" cy="19" r="1.4"/></svg>'

def topbar():
    return ('<div class="topbar"><div class="wrap">'
            '<div class="tb-left"><span>★ Manufacturers &amp; Exporters — Sialkot, Pakistan</span><span>OEM · Private Label · Custom</span></div>'
            '<div class="tb-right">'
            f'<a data-c="whatsapp" href="{WA_HREF}" rel="noopener">{ICON_WA}<span data-c-text="whatsapp">{E(WA_PLACEHOLDER)}</span></a>'
            f'<a class="tb-email" data-c="email" href="mailto:{EMAIL}">{ICON_MAIL}<span data-c-text="email">{EMAIL}</span></a>'
            '</div></div></div>')

def header():
    return ('<header class="nav"><div class="wrap">'
            f'<a class="brand" href="/"><img alt="Malitra International emblem" src="{LOGO}" width="48" height="48"/><span><span class="bt">MALITRA</span><span class="bs">International</span></span></a>'
            + nav_html() +
            '<div class="nav-cta">'
            f'<a class="quote-link" href="/quote/" aria-label="Quote list">{ICON_CART}<span class="ql-text"><span class="ql-word">Quote List </span>(<span data-quote-count>0</span>)</span></a>'
            '<button aria-label="Menu" class="menu-toggle" id="mtoggle"><span></span><span></span><span></span></button></div>'
            '</div></header>')

def footer():
    explore = ''.join(f'<li><a href="/{s}/">{E(SECTIONS[s][0])}</a></li>' for s in SECTION_ORDER)
    return ('<footer><div class="wrap"><div class="foot-top">'
            '<div class="foot-col"><p>Manufacturers &amp; exporters of sportswear, army &amp; police uniforms, accoutrements and ceremonial regalia. Based in Sialkot — the craftsmanship capital of Pakistan.</p></div>'
            f'<div class="foot-col"><h5>Explore</h5><ul><li><a href="/why-malitra/">Why Malitra</a></li>{explore}<li><a href="/how-to-order/">How to Order</a></li><li><a href="/quote/">Quote List</a></li><li><a href="/contact/">Contact</a></li></ul></div>'
            '<div class="foot-col"><h5>Contact</h5><ul class="foot-contact">'
            f'<li>WhatsApp: <a data-c="whatsapp" href="{WA_HREF}"><span data-c-text="whatsapp">{E(WA_PLACEHOLDER)}</span></a></li>'
            f'<li>Email: <a data-c="email" href="mailto:{EMAIL}"><span data-c-text="email">{EMAIL}</span></a></li>'
            '<li>Muhammad Pura, Pasrur, Sialkot — Pakistan</li></ul></div></div>'
            '<div class="foot-bottom"><span>© <span id="yr"></span> Malitra International. All rights reserved.</span><span class="foot-tag">We Make. You Win.</span></div>'
            '</div></footer>')

def floating_wa():
    return (f'<a class="wa-float" data-c="wa-float" href="{WA_HREF}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">{ICON_WA.replace("14","28")}<span class="wa-tip">WhatsApp</span></a>'
            '<div class="lightbox" id="lightbox"><img alt="product preview"/></div>')

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'

def breadcrumb_ld(trail):
    return ld({"@context": "https://schema.org", "@type": "BreadcrumbList",
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + u}
                                   for i, (n, u) in enumerate(trail)]})

def page(path, title, desc, body, ldjson='', extra_head='', robots=None, og_image=None):
    if len(desc) > 160: desc = desc[:157].rsplit(' ', 1)[0].rstrip(',;:.') + '...'
    canon = DOMAIN + path
    og = og_image or LOGO
    head = (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"/>'
            '<meta name="viewport" content="width=device-width, initial-scale=1.0"/>'
            f'<title>{E(title)}</title><meta name="description" content="{E(desc)}"/>'
            f'<link rel="canonical" href="{canon}"/>'
            + (f'<meta name="robots" content="{robots}"/>' if robots else '') +
            f'<meta property="og:type" content="website"/><meta property="og:site_name" content="Malitra International"/>'
            f'<meta property="og:title" content="{E(title)}"/><meta property="og:description" content="{E(desc)}"/>'
            f'<meta property="og:url" content="{canon}"/><meta property="og:image" content="{DOMAIN}{og}"/>'
            '<link rel="icon" href="' + LOGO + '"/>'
            '<link href="https://fonts.googleapis.com" rel="preconnect"/><link crossorigin="" href="https://fonts.gstatic.com" rel="preconnect"/>'
            '<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,600;0,9..144,700;1,9..144,500&amp;family=Archivo:wght@400;500;600;700;800&amp;display=swap" rel="stylesheet"/>'
            '<link rel="stylesheet" href="/css/site.css"/><link rel="stylesheet" href="/css/extra.css"/>'
            '<noscript><style>.reveal{opacity:1!important;transform:none!important}</style></noscript>'
            + extra_head + ldjson + '</head><body>\n')
    tail = ('\n<script src="/js/config.js"></script><script src="/js/site.js"></script></body></html>')
    out = head + topbar() + header() + '<main class="page active">' + body + '</main>' + footer() + floating_wa() + tail
    fp = os.path.join(SITE, path.lstrip('/'), 'index.html') if path != '/404.html' else os.path.join(SITE, '404.html')
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(out)

def hero(crumbs, h1, lead, ctas='', compact=False):
    cr = ' / '.join(f'<a href="{u}">{E(n)}</a>' for n, u in crumbs[:-1])
    cr = (cr + ' / ' if cr else '') + E(crumbs[-1][0])
    return (f'<section class="page-hero{" compact" if compact else ""}"><div class="wrap">'
            f'<div class="crumb reveal" aria-label="Breadcrumb">{cr}</div>'
            f'<h1 class="reveal">{h1}</h1>'
            + (f'<p class="reveal">{E(lead)}</p>' if lead else '') +
            f'<div class="hero-ctas reveal">{ctas}</div></div></section>')

CTA_QUOTE = '<a class="btn btn-gold" href="/quote/">View Quote List</a><a class="btn btn-ghost" href="/contact/">Contact Us</a>'

# ---------------------------------------------------------------- cards
def card(p):
    sq = p['section'] in SQUARE
    u = prod_url(p)
    cls = 'pcard' if sq else 'sash-card'
    sub = f'<span class="card-art">{E(p["article"])}</span>'
    return (f'<div class="card-wrap"><a class="{cls}" href="{u}" aria-label="{E(p["name"])}"><img alt="{E(p["name"])} — Malitra International" loading="lazy" src="{img_src(p)}"/></a>'
            f'<a class="card-label" href="{u}">{E(p["name"])}<br/>{sub}</a>'
            f'<div class="card-actions"><button type="button" class="card-add" data-add="{E(p["article"])}">Add to Quote</button>'
            f'<a class="card-inquire" href="/contact/?product={E(p["article"])}" rel="nofollow">Inquire</a></div></div>')

def img_src(p):
    s = p['image']
    return s if s.startswith('/') else '/' + s

def grid(items, sec):
    sq = sec in SQUARE
    return f'<div class="{"pgrid" if sq else "sash-grid"}">' + ''.join(card(p) for p in items) + '</div>'

# ---------------------------------------------------------------- category intro
def intro_paragraphs(c):
    n = c['name']
    p1 = (f'{c["what"]} Malitra International is a manufacturer and exporter based in Sialkot, Pakistan, '
          f'and we make {n.lower()} directly in our own factory rather than trading them, which keeps quality, pricing and delivery in one place.')
    p2 = f'<strong>Materials and construction.</strong> {c["mat"]}'
    p3 = f'<strong>Custom options.</strong> {c["custom"]}'
    pw = (f'<strong>Who we supply.</strong> Our {n.lower()} are ordered by uniform suppliers, distributors, retailers, clubs, schools, '
          'government and corporate buyers, and by private-label brands who want a reliable factory behind their own name. '
          'We handle both small trial orders and repeat production runs.')
    ph = ('<strong>How ordering works.</strong> Send us your artwork, a sample or a clear photograph, together with the quantity and destination. '
          'We confirm the specification and quote, make a pre-production sample for your approval where the design needs one, '
          'then move into bulk production and arrange packing and shipping.')
    p5 = ('<strong>Order quantities and lead time.</strong> We work with low minimum order quantities, so new buyers can place a trial order before committing to larger runs. '
          'Minimum quantity and delivery time depend on the design, materials and order size, and we confirm both in your quote. '
          'We ship worldwide by air and sea, and we can pack to your distributor or retail requirements. '
          'Tell us your design, quantity and destination and we will reply with a price and delivery plan, normally within one business day.')
    return [p1, p2, p3, pw, ph, p5]

def word_count(c):
    return len(re.sub(r'<[^>]+>', ' ', ' '.join(intro_paragraphs(c))).split())

def meta_desc_cat(c):
    d = f'{c["kw"]} manufacturer and exporter in Sialkot, Pakistan. {c["matshort"]}. Custom design, low MOQ, worldwide export. Request a quote.'
    if len(d) > 160:
        d = f'{c["kw"]} manufacturer and exporter in Sialkot, Pakistan. Custom design, low MOQ, worldwide export. Request a quote from Malitra International.'
    return d

# ---------------------------------------------------------------- category pages
def build_category(c):
    items = by_cat.get((c['sec'], c['cid']), [])
    sec_name = SECTIONS[c['sec']][0]
    url = cat_url(c)
    crumbs = [('Home', '/'), (sec_name, f'/{c["sec"]}/'), (c['name'], url)] if c['slug'] else [('Home', '/'), (sec_name, url)]
    trail = [('Home', '/')] + ([(sec_name, f'/{c["sec"]}/')] if c['slug'] else []) + [(c['name'], url)]
    paras = ''.join(f'<p>{x}</p>' for x in intro_paragraphs(c))
    body = (hero(crumbs, E(c['name']), c['what'], CTA_QUOTE)
            + '<section class="block"><div class="wrap">'
            + f'<div class="cat-intro reveal"><span class="cr">{E(c["tag"])}</span><h2>{E(c["kw"])} Manufacturer in Sialkot, Pakistan</h2>{paras}</div>'
            + f'<div class="cat-count">{len(items)} products — add items to your quote list or inquire about a single piece.</div>'
            + grid(items, c['sec'])
            + '</div></section>'
            + '<section class="cta-band"><div class="wrap"><h2>Need a custom design?</h2><p>Send your artwork, quantities and target market and we will reply with pricing and lead times.</p>'
            '<div class="hero-ctas" style="justify-content:center"><a class="btn btn-gold" href="/contact/">Request a Quote</a></div></div></section>')
    itemlist = ld({"@context": "https://schema.org", "@type": "CollectionPage", "name": c['kw'] + ' — Malitra International',
                   "url": DOMAIN + url,
                   "mainEntity": {"@type": "ItemList", "numberOfItems": len(items),
                                  "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": DOMAIN + prod_url(p), "name": p['name']} for i, p in enumerate(items)]}})
    page(url, f'{c["kw"]} Manufacturer in Pakistan | Malitra International', meta_desc_cat(c), body,
         breadcrumb_ld(trail) + itemlist, og_image=img_src(items[0]) if items else None)

# ---------------------------------------------------------------- section pages
def build_section(sec):
    name, blurb = SECTIONS[sec]
    cl = [c for c in cats if c['sec'] == sec]
    if sec == 'sashes':
        return  # sashes: the single category page IS the section page
    tiles = ''
    for c in cl:
        its = by_cat.get((c['sec'], c['cid']), [])
        sq = sec in SQUARE
        tiles += (f'<a class="cat-tile" href="{cat_url(c)}"><div class="{"pcard" if sq else "sash-card"}"><img alt="{E(c["name"])}" loading="lazy" src="{img_src(its[0])}"/></div>'
                  f'<span class="ct-name">{E(c["name"])}</span><span class="ct-n">{len(its)} products</span></a>')
    body = (hero([('Home', '/'), (name, f'/{sec}/')], E(name), blurb, CTA_QUOTE)
            + '<section class="block"><div class="wrap"><h2 class="sec-h">Browse ' + E(name) + ' by category</h2>'
            + f'<div class="tile-grid {"sq" if sec in SQUARE else ""}">{tiles}</div></div></section>'
            + '<section class="cta-band"><div class="wrap"><h2>Looking for something specific?</h2><p>Send us a sample or drawing and we will quote it.</p>'
            '<div class="hero-ctas" style="justify-content:center"><a class="btn btn-gold" href="/contact/">Request a Quote</a></div></div></section>')
    desc = f'{name} manufacturer and exporter in Sialkot, Pakistan. {blurb}'
    if len(desc) > 160: desc = blurb[:157].rsplit(' ', 1)[0] + '...'
    page(f'/{sec}/', f'{name} Manufacturer & Exporter in Pakistan | Malitra International', desc, body,
         breadcrumb_ld([('Home', '/'), (name, f'/{sec}/')]))

# ---------------------------------------------------------------- product pages
def build_product(p):
    c = CAT[(p['section'], p['cat_id'])]
    sec_name = SECTIONS[p['section']][0]
    cu = cat_url(c); pu = prod_url(p)
    crumbs = [('Home', '/')] + ([(sec_name, f'/{c["sec"]}/')] if c['slug'] else []) + [(c['name'], cu), (p['name'], pu)]
    detail = p.get('detail') or ''
    desc = p.get('description') or (f'{p["name"]}. {c["short"]}' + (f' Details: {detail}.' if detail else '')
                                    + ' Made to order by Malitra International, Sialkot, with custom design, OEM and private label available.')
    specs = [('Article number', p['article']), ('Category', c['name'])]
    if detail: specs.append(('Details', detail))
    specs += [('Material', c['matshort']), ('Customisation', c['tag'])]
    if p.get('specs'):
        specs = [(k, v) for k, v in p['specs'].items()]
    rows = ''.join(f'<tr><th>{E(k)}</th><td>{E(v)}</td></tr>' for k, v in specs)
    related = [q for q in by_cat[(p['section'], p['cat_id'])] if q is not p]
    # next 4 products after this one (wrap-around) for stable related links
    allc = by_cat[(p['section'], p['cat_id'])]
    i = allc.index(p)
    rel = [allc[(i + k) % len(allc)] for k in range(1, min(5, len(allc)))]
    relhtml = (f'<section class="block rel"><div class="wrap"><h2 class="sec-h">More {E(c["name"])}</h2>' + grid(rel, p['section']) + '</div></section>') if rel else ''
    img = img_src(p)
    add = (f'data-add="{E(p["article"])}"')
    body = (hero(crumbs, E(p['name']), '', '', compact=True).replace('<h1 class="reveal">', '<h1 class="reveal prod-h1">')
            + '<section class="block"><div class="wrap"><div class="prod-grid">'
            f'<div class="prod-photo"><a href="{img}" class="pcard big" data-zoom="{img}"><img alt="{E(p["name"])} — Malitra International" src="{img}" width="560" height="560"/></a></div>'
            '<div class="prod-info">'
            f'<span class="art-badge">Article No. {E(p["article"])}</span>'
            f'<p class="prod-desc">{E(desc)}</p>'
            f'<table class="spec-table"><tbody>{rows}</tbody></table>'
            f'<div class="prod-buy"><label class="qty-l">Qty <input type="number" min="1" value="1" id="pq" inputmode="numeric"/></label>'
            f'<button type="button" class="btn btn-gold card-add-lg" {add}>Add to Quote</button>'
            f'<a class="btn btn-dark" href="/contact/?product={E(p["article"])}" rel="nofollow">Inquire About This Item</a></div>'
            f'<p class="prod-note">Price depends on quantity, materials and customisation. Add items to your quote list and we reply within one business day. <a href="{cu}">Back to {E(c["name"])}</a></p>'
            '</div></div></div></section>' + relhtml)
    product_ld = ld({"@context": "https://schema.org", "@type": "Product", "name": p['name'], "sku": p['article'],
                     "mpn": p['article'], "image": [DOMAIN + img], "description": desc,
                     "category": f'{sec_name} > {c["name"]}',
                     "brand": {"@type": "Brand", "name": "Malitra International"},
                     "manufacturer": {"@type": "Organization", "name": "Malitra International", "url": DOMAIN + '/'}})
    # inject data attributes for quote script (name/img/url) on the add buttons
    body = body.replace(f'data-add="{E(p["article"])}"', f'data-add="{E(p["article"])}" data-name="{E(p["name"])}" data-img="{img}" data-url="{pu}"', 1)
    ptitle = f'{p["name"]} ({p["article"]}) | {c["kw"]} | Malitra International, Sialkot'
    if len(ptitle) > 70: ptitle = f'{p["name"]} ({p["article"]}) | Malitra International, Sialkot'
    if len(ptitle) > 70: ptitle = f'{p["name"]} ({p["article"]}) | Malitra International'
    page(pu, ptitle, (desc[:157] + '...') if len(desc) > 160 else desc,
         body, breadcrumb_ld([(n, u) for n, u in crumbs]) + product_ld, og_image=img)

# ---------------------------------------------------------------- quote form
FORM = f'''
<div class="qform-wrap">
<div id="q-thanks" class="q-thanks" hidden><h3>Thank you — your request has been sent.</h3><p>We reply within one business day. If it is urgent, message us on WhatsApp.</p><p><a class="btn btn-gold" href="/">Back to Home</a></p></div>
<form id="quote-form" class="qform" novalidate>
<div id="q-single" class="q-single" hidden></div>
<div class="q-list-head"><h3>Your Quote List</h3></div>
<div id="q-items" class="q-items"></div>
<div id="q-empty" class="q-empty" hidden>Your quote list is empty. Browse the <a href="/sportswear/">categories</a> and press <b>Add to Quote</b> on the items you want, or send a general message below.</div>
<div class="cf-row"><div class="cf-field"><label for="f-name">Name *</label><input id="f-name" name="name" type="text" required autocomplete="name"/></div>
<div class="cf-field"><label for="f-company">Company</label><input id="f-company" name="company" type="text" autocomplete="organization"/></div></div>
<div class="cf-row"><div class="cf-field"><label for="f-email">Email *</label><input id="f-email" name="email" type="email" required autocomplete="email"/></div>
<div class="cf-field"><label for="f-country">Country *</label><input id="f-country" name="country" type="text" required autocomplete="country-name"/></div></div>
<div class="cf-field"><label for="f-phone">WhatsApp / Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"/></div>
<div class="cf-field"><label for="f-message">Message</label><textarea id="f-message" name="message" placeholder="Quantities, colours, deadlines, links to artwork..."></textarea></div>
<div class="hp" aria-hidden="true"><label>Leave this empty <input type="text" name="website" tabindex="-1" autocomplete="off"/></label><input type="checkbox" name="botcheck" tabindex="-1"/></div>
<div id="q-error" class="q-error" role="alert" hidden></div>
<div class="cf-actions"><button class="btn-gold-form" type="submit" id="q-submit">Send Quote Request</button><button type="button" class="btn-clear" id="q-clear">Clear list</button></div>
<p class="cf-note">We reply within one business day. Prefer email? Write to <a data-c="email" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</form></div>'''

def build_quote():
    body = (hero([('Home', '/'), ('Quote List', '/quote/')], 'Your Quote List',
                 'Review the items you selected, set quantities, add notes and send one request to our sales team.', '')
            + '<section class="contact-block quote-block"><div class="wrap">' + FORM + '</div></section>')
    page('/quote/', 'Quote List & Request a Quote | Malitra International, Sialkot',
         'Review your selected products, set quantities and send one quote request to Malitra International, Sialkot.', body,
         breadcrumb_ld([('Home', '/'), ('Quote List', '/quote/')]), robots='noindex,follow')

def contact_info():
    return (f'''<div class="contact-info reveal"><span class="eyebrow">Get in Touch</span>
<p class="lead">Send the form and it goes straight to our sales team, or contact us directly using the details below.</p>
<div class="contact-items">
<div class="contact-item"><span class="icon-circle"><svg fill="none" stroke="currentColor" stroke-width="1.6" viewBox="0 0 24 24"><path d="M3 21V9l9-6 9 6v12"/><path d="M9 21v-8h6v8"/></svg></span><div><span class="ci-label">Factory &amp; Head Office</span><span class="ci-value">Muhammad Pura, Pasrur, Sialkot — Pakistan</span></div></div>
<div class="contact-item"><span class="icon-circle">{ICON_WA}</span><div><span class="ci-label">WhatsApp</span><a class="ci-value" data-c="whatsapp" href="{WA_HREF}"><span data-c-text="whatsapp">{E(WA_PLACEHOLDER)}</span></a></div></div>
<div class="contact-item"><span class="icon-circle">{ICON_MAIL}</span><div><span class="ci-label">Email</span><a class="ci-value" data-c="email" href="mailto:{EMAIL}"><span data-c-text="email">{EMAIL}</span></a></div></div>
<div class="contact-item"><span class="icon-circle"><svg fill="none" stroke="currentColor" stroke-width="1.6" viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg></span><div><span class="ci-label">Contact Person</span><span class="ci-value">Muhammad Ali Noor<br/>Sales &amp; Marketing Manager<br/>Malitra International</span></div></div>
</div></div>''')

def build_contact():
    body = (hero([('Home', '/'), ('Contact', '/contact/')], 'Request a quote or a sample.',
                 "Tell us what you need and we'll respond promptly, usually within one business day. New to importing from Pakistan? We'll guide you through every step.", '')
            + '<section class="contact-block"><div class="wrap"><div class="contact-grid">' + contact_info()
            + '<div class="contact-form-panel reveal">' + FORM + '</div></div></div></section>')
    page('/contact/', 'Contact & Request a Quote | Malitra International, Sialkot',
         'Contact Malitra International, Sialkot: WhatsApp, email and a quote form for uniforms, regalia, sashes, rosettes, ribbons and sportswear.',
         body, breadcrumb_ld([('Home', '/'), ('Contact', '/contact/')]))

# ---------------------------------------------------------------- fragments (home / why / how)
def frag(name):
    t = open(os.path.join(HERE, 'fragments', name + '.html'), encoding='utf-8').read()
    return t.replace('send an inquiry by email with your designs and quantities', 'send a quote request with your designs and quantities')

def browse_block():
    cols = ''
    for sec in SECTION_ORDER:
        cl = [c for c in cats if c['sec'] == sec]
        lis = ''.join(f'<li><a href="{cat_url(c)}">{E(c["name"])}</a></li>' for c in cl)
        cols += f'<div class="browse-col"><h4><a href="/{sec}/">{E(SECTIONS[sec][0])}</a></h4><ul>{lis}</ul></div>'
    return ('<section class="block browse"><div class="wrap"><span class="eyebrow">Browse the range</span>'
            '<h2 class="sec-h">Every category, one click away.</h2>'
            f'<div class="browse-grid">{cols}</div></div></section>')

REDIRECT_JS = None
def build_redirect_js():
    m = {}
    for sec in SECTION_ORDER:
        m[sec] = f'/{sec}/'
    for c in cats:
        m[f'{c["sec"]}:{c["cid"]}'] = cat_url(c)
    m['sashes:moiré'] = '/sashes/'
    for k in ('why-malitra', 'how-to-order', 'contact'):
        m[k] = f'/{k}/'
    m['home'] = '/'
    return ('<script>(function(){var h=location.hash;if(!h||h.length<2)return;try{h=decodeURIComponent(h.slice(1))}catch(e){h=h.slice(1)}'
            'var M=' + json.dumps(m, ensure_ascii=False) + ';var t=M[h]||M[h.split(":")[0]];'
            'if(t&&t!=="/"&&t!==location.pathname)location.replace(t);})();</script>')

ORG_LD = {"@context": "https://schema.org", "@type": ["LocalBusiness", "Organization"],
          "@id": DOMAIN + "/#organization", "name": "Malitra International", "url": DOMAIN + "/",
          "logo": DOMAIN + LOGO, "image": DOMAIN + LOGO, "email": EMAIL,
          "description": "Manufacturer and exporter of uniforms, regalia, ribbons, sashes, rosettes and sportswear in Sialkot, Pakistan.",
          "address": {"@type": "PostalAddress", "streetAddress": "Muhammad Pura, Pasrur", "addressLocality": "Sialkot",
                      "addressCountry": "PK"},
          "areaServed": "Worldwide", "priceRange": "$$"}

def build_home():
    h = frag('home')
    h = h.replace('Request a quote by email.', 'Request a quote online.')
    # insert the category browse block before the "Explore Malitra" dark block
    h = h.replace('<section class="dark-block">', browse_block() + '<section class="dark-block">', 1)
    page('/', 'Uniforms, Regalia & Sportswear Manufacturer in Pakistan | Malitra International',
         'Sialkot manufacturer and exporter of military, police and ceremonial uniform accessories, ribbons, sashes, rosettes and sportswear. Custom design, OEM, worldwide export.',
         h, f'<script type="application/ld+json" id="ld-org">{json.dumps(ORG_LD, ensure_ascii=False)}</script>', extra_head=build_redirect_js())

def build_simple(slug, title, desc):
    body = frag(slug)
    page(f'/{slug}/', title, desc, body, breadcrumb_ld([('Home', '/'), (title.split(' |')[0], f'/{slug}/')]))

def build_404():
    body = ('<section class="page-hero"><div class="wrap"><h1>Page not found</h1><p>That page has moved or does not exist. Try the links below.</p>'
            '<div class="hero-ctas"><a class="btn btn-gold" href="/">Home</a><a class="btn btn-ghost" href="/uniforms-regalia/">Uniforms &amp; Regalia</a><a class="btn btn-ghost" href="/sportswear/">Sportswear</a></div></div></section>')
    page('/404.html', 'Page not found | Malitra International', 'Page not found.', body, robots='noindex')

# ---------------------------------------------------------------- assets
def write_assets():
    css = open(os.path.join(HERE, 'site_orig.css'), encoding='utf-8').read()
    css = css.replace("url('images/", "url('/images/").replace('url("images/', 'url("/images/')
    os.makedirs(os.path.join(SITE, 'css'), exist_ok=True)
    open(os.path.join(SITE, 'css', 'site.css'), 'w', encoding='utf-8').write(css)
    for f, d in (('extra.css', 'css'), ('site.js', 'js')):
        os.makedirs(os.path.join(SITE, d), exist_ok=True)
        shutil.copy(os.path.join(HERE, f), os.path.join(SITE, d, f))
    cfg = os.path.join(SITE, 'js', 'config.js')
    if not os.path.exists(cfg):           # never overwrite the owner's edited config
        shutil.copy(os.path.join(HERE, 'config.js'), cfg)

def write_seo(urls):
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, pr in urls:
        sm.append(f'<url><loc>{DOMAIN}{u}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>')
    sm.append('</urlset>')
    open(os.path.join(SITE, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm) + '\n')
    open(os.path.join(SITE, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /quote/\n\nSitemap: {DOMAIN}/sitemap.xml\n')
    # GitHub Pages: custom domain file + disable Jekyll processing
    open(os.path.join(SITE, 'CNAME'), 'w').write(DOMAIN.replace('https://', '') + '\n')
    open(os.path.join(SITE, '.nojekyll'), 'w').write('')
    h = os.path.join(SITE, '_headers')
    if os.path.exists(h): os.remove(h)

def main():
    # clear previously generated page folders
    for d in SECTION_ORDER + ['why-malitra', 'how-to-order', 'contact', 'quote']:
        shutil.rmtree(os.path.join(SITE, d), ignore_errors=True)
    write_assets()
    urls = [('/', '1.0')]
    build_home()
    build_simple('why-malitra', 'Why Malitra | Malitra International, Sialkot', 'Why distributors and procurement teams source uniforms, regalia and sportswear directly from Malitra International in Sialkot, Pakistan.')
    build_simple('how-to-order', 'How to Order | Malitra International, Sialkot', 'A clear four-step path from first message to delivered goods when you order from Malitra International, Sialkot.')
    build_contact(); build_quote(); build_404()
    urls += [('/why-malitra/', '0.7'), ('/how-to-order/', '0.7'), ('/contact/', '0.7')]
    for sec in SECTION_ORDER:
        build_section(sec)
        if sec != 'sashes': urls.append((f'/{sec}/', '0.9'))
    for c in cats:
        build_category(c); urls.append((cat_url(c), '0.9' if c['sec'] == 'sashes' else '0.8'))
    for p in prods:
        build_product(p); urls.append((prod_url(p), '0.6'))
    write_seo(urls)
    print('pages:', len(urls) + 2, '| products:', len(prods), '| categories:', len(cats))

if __name__ == '__main__':
    main()
