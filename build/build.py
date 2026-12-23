#!/usr/bin/env python3
"""Builds the IVIA Technologies static site from content.py. Run: python3 build/build.py"""
import json, os, re, subprocess, datetime
from collections import Counter
from html import escape as E
from content import *
import content_more  # noqa: F401  adds the later posts to BLOG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = 18  # bump on every CSS/JS change (cache-busting)
TODAY = datetime.date.today().isoformat()
MOTION = 'https://cdn.jsdelivr.net/npm/motion@15.0.1/dist/motion.js'
INDEXNOW = 'b7e4c19a2f6d48e0a3c5d1f9e8b27c64'
PP = {p: '/services#' + p for p in PRACTICES}  # link targets only: never a file name, canonical, sitemap or llms.txt entry
# Pages merged on 2026-12-24: old address -> new one. Each old file becomes a small redirect page.
REDIRECTS = {
    'ai-services': '/ai-agents', 'ai-strategy': '/ai-agents', 'ai-architecture': '/ai-agents', 'ml-mlops': '/ai-agents',
    'ai-evals': '/ai-agents#testing', 'ai-design': '/ux-design',
    'technology-services': '/services', 'digital-strategy': '/services', 'cloud-devops': '/services', 'cybersecurity': '/services',
    'iot-solutions': '/services', 'crm-martech': '/services', 'dedicated-teams': '/services', 'commerce-services': '/services#commerce',
    'architecture': '/product-engineering', 'app-modernization': '/product-engineering', 'enterprise-apps': '/product-engineering',
    'qa-testing': '/product-engineering', 'managed-support': '/product-engineering', 'sre-performance': '/product-engineering',
    'saas-development': '/product-engineering#saas', 'api-development': '/product-engineering#apis',
    'headless-commerce': '/commerce-experience#headless', 'marketplace-integration': '/commerce-operations#marketplaces',
    'blog/cloud-migration-checklist': '/blog/',
    'personalization': '/commerce-growth#loyalty', 'data-analytics': '/commerce-growth', 'bi-dashboards': '/commerce-growth',
}
# Hold: Google is reviewing the IVIA app, so no privacy page may change. Its address stays in the sitemap and llms.txt.
# Remove '/privacy' from this set when the review is over: the next build then gives the page the new menu and footer.
FROZEN = {'/privacy'}
ORG = SITE + '/#org'
PAGES = []  # (path, title, desc) for sitemap + llms.txt
LASTMOD = {}  # path -> real last-change date (blog posts set it explicitly; others fall back to git)

I = {
 'spark': '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 3v4M17 5h4"/>',
 'code': '<path d="M8 6l-6 6 6 6M16 6l6 6-6 6"/>',
 'cart': '<circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h7.8a2 2 0 0 0 2-1.5L21 8H6"/>',
 'compass': '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
 'layers': '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
 'bot': '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 4v4M9 13v2M15 13v2"/>',
 'shield-check': '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
 'chat': '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
 'pen': '<path d="M4 20l4-1 11-11-3-3L5 16z"/><path d="M14 6l3 3"/>',
 'phone': '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18h2"/>',
 'grid': '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
 'cloud': '<path d="M7 18a5 5 0 1 1 .9-9.9A6 6 0 0 1 19 10a4 4 0 0 1-1 8z"/>',
 'lock': '<rect x="4.5" y="10.5" width="15" height="10" rx="2"/><path d="M8 10.5V7a4 4 0 0 1 8 0v3.5"/>',
 'chart': '<path d="M4 20V4M4 20h16"/><path d="M8 16v-4M12 16V8M16 16v-6"/>',
 'check': '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.7 2.7L16 9.5"/>',
 'wrench': '<path d="M14.5 6.5a4 4 0 0 0 5 5L12 19a2.1 2.1 0 0 1-3-3z"/><path d="M14.5 6.5L17 4l3 3-2.5 2.5"/>',
 'trend': '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
 'box': '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/>',
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
 'mail': '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3.5 6.5l8.5 6 8.5-6"/>',
 'call': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
 'wa': '<path d="M3.5 20.5l1.3-4.4A8.5 8.5 0 1 1 8 19.3z"/><path d="M9 8.5c0 3.5 3 6.5 6.5 6.5l1-1.6-2-1-1 .8a5 5 0 0 1-2.6-2.6l.8-1-1-2z"/>',
 'plus': '<path d="M12 5v14M5 12h14"/>',
 'cpu': '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/>',
 'eye': '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
 'tryon': '<path d="M4 8V5.5A1.5 1.5 0 0 1 5.5 4H8M16 4h2.5A1.5 1.5 0 0 1 20 5.5V8M20 16v2.5a1.5 1.5 0 0 1-1.5 1.5H16M8 20H5.5A1.5 1.5 0 0 1 4 18.5V16"/><circle cx="12" cy="12" r="4.5"/><path d="M10.4 11v.01M13.6 11v.01M10.3 13.4c1 .9 2.4.9 3.4 0"/>',
 'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>',
}
def ic(n, cls='ic'): return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{I[n]}</svg>'

def fpath(p):
    if p == '/': return 'index.html'
    if p.endswith('/'): return p.strip('/') + '/index.html'
    return p.strip('/') + '.html'

def git_dates(rel):
    try:
        a = subprocess.run(['git', 'log', '--diff-filter=A', '--follow', '--format=%as', '--', rel], cwd=ROOT, capture_output=True, text=True).stdout.split()
        m = subprocess.run(['git', 'log', '-1', '--format=%as', '--', rel], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return (a[-1] if a else TODAY), (m or TODAY)
    except Exception:
        return TODAY, TODAY

def ld(graph):
    s = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':'))
    return '<script type="application/ld+json">' + s.replace('</', '<\\/') + '</script>'

def org_node():
    return {'@type': ['Organization', 'ProfessionalService'], '@id': ORG, 'name': NAME, 'url': SITE + '/',
            'logo': SITE + '/assets/logo.png', 'image': SITE + '/og-image.jpg', 'description': SUMMARY,
            'email': EMAIL, 'telephone': PHONE_E164, 'areaServed': ['India', 'Worldwide'],
            'address': {'@type': 'PostalAddress', 'addressCountry': 'IN'},
            'knowsAbout': [n for s in S for n in (s['name'], *s['aka'])],
            'parentOrganization': {'@type': 'Organization', 'name': 'IVIA Solutions', 'url': 'https://www.iviasolutions.in/'},
            'contactPoint': [{'@type': 'ContactPoint', 'contactType': 'sales', 'email': EMAIL, 'telephone': PHONE_E164, 'availableLanguage': ['English', 'Hindi']},
                             {'@type': 'ContactPoint', 'contactType': 'customer support', 'email': SUPPORT}]}

def crumbs_node(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + p} for i, (n, p) in enumerate(items)]}

def faq_node(faq):
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}

def page_node(path, title, desc, kind='WebPage'):
    return {'@type': kind, '@id': SITE + path + '#page', 'url': SITE + path, 'name': title, 'description': desc,
            'isPartOf': {'@id': SITE + '/#site'}, 'about': {'@id': ORG}, 'inLanguage': 'en-IN'}

# ------------------------------------------------------------------ chrome
def head(path, title, desc, graph, cls='inner', svc='', key='', robots='index,follow,max-image-preview:large'):
    assert len(title) <= 60, (len(title), title)
    assert len(desc) <= 155, (len(desc), desc)
    url = SITE + path
    return f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#05070b">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/og-image.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{SITE}/og-image.jpg">
<link rel="icon" type="image/png" href="/assets/favicon.png"><link rel="apple-touch-icon" href="/assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300..600&display=swap">
<link rel="stylesheet" href="/assets/site.css?v={V}">
<link rel="stylesheet" href="/assets/chat.css?v={V}">
<script>(function(d){{d.classList.add('js');try{{if(sessionStorage.getItem('bl'))d.classList.add('bl-in')}}catch(e){{}}setTimeout(function(){{if(!window.__tk)d.classList.remove('js','bl-in')}},3000)}})(document.documentElement)</script>
{ld(graph)}
<script src="/assets/tracking.js?v={V}" defer></script>
<script src="{MOTION}" defer></script>
<script src="/assets/site.js?v={V}" defer></script>
<script src="/assets/chat.js?v={V}" defer></script>
</head>
<body class="{cls}" data-persona="tech" data-service="{svc}" data-pagekey="{key}">
<a class="skip" href="#main">Skip to content</a>
{header()}
'''

def header():
    groups = ''
    for p, P in PRACTICES.items():
        tiles = ''.join(f'<li><a href="/{s["slug"]}">{ic(s["icon"])}<span><b>{E(s["name"])}</b></span></a></li>' for s in S if s['practice'] == p)
        groups += f'<div class="mg mg-{p}"><a class="mg-h" href="{PP[p]}">{ic(P["icon"])}{E(P["name"])}<span>{sum(1 for s in S if s["practice"] == p)}</span></a><ul>{tiles}</ul></div>'
    main = ''.join(f'<li><a href="{h}">{n}</a></li>' for n, h in [('Home', '/'), ('Services', '/services'), ('Work', '/work'), ('About', '/about'), ('Insights', '/blog/'), ('Contact', '/contact')])
    sis = ''.join(f'<a href="{u}">{E(n)}<small>{E(t)}</small></a>' for n, u, t in SISTERS)
    return f'''<header class="hdr" id="hdr"><div class="hdr-in">
<a class="brand" href="/" aria-label="{NAME} home"><img src="/assets/logo.png" width="58" height="36" alt="IVIA"><span>Technologies</span></a>
<nav class="hdr-nav" aria-label="Primary"><div class="hn-dd"><a href="/services" aria-haspopup="true">Services</a><div class="hn-pop"><div class="mgs eq">{groups}</div><a class="hn-all" href="/services">All services {ic("plus")}</a></div></div><a href="/work">Work</a><a href="/about">About</a><a href="/blog/">Insights</a></nav>
<a class="btn sm dk hdr-cta" href="/contact">Start a project {ic("plus")}</a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu"><span class="mb-l">Menu</span><span class="mb-i" aria-hidden="true"><i></i><i></i></span></button>
</div></header>
<div class="menu" id="menu" role="dialog" aria-modal="true" aria-label="Site menu" data-lenis-prevent><div class="menu-in">
<nav class="menu-main" aria-label="Main"><p class="mk">Pages</p><ul>{main}</ul>
<div class="menu-sis"><p class="mk">IVIA group</p>{sis}</div>
<div class="menu-ct"><a href="mailto:{EMAIL}">{EMAIL}</a><a href="https://wa.me/{WA}">WhatsApp {PHONE}</a></div></nav>
<nav class="menu-svc" aria-label="Services"><p class="mk">Services</p><div class="mgs eq">{groups}</div></nav>
</div></div>
<div class="blinds" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i></div>
'''

IVG = '<!--ivg--><details class="ivg"><summary><span class="ivg-d" aria-hidden="true"></span>IVIA group <small style="opacity:.8;font-weight:500">· 3 sites</small><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 15l6-6 6 6"/></svg></summary><div class="ivg-m" role="navigation" aria-label="IVIA group websites"><a class="ivg-h" href="https://www.iviasolutions.in/"><small>Parent company</small>IVIA Solutions<small>One group, three companies</small></a><p class="ivg-l">Our companies</p><a href="https://marketing.iviasolutions.in/">IVIA Marketing<small>Ads, SEO and growth</small></a><a href="https://studio.iviasolutions.in/">IVIA Studio<small>Websites, stores and AI assistants</small></a><a href="https://tech.iviasolutions.in/" aria-current="true">IVIA Technologies<small>AI agents, commerce, apps, AR and VR (you are here)</small></a></div></details><!--/ivg-->'
def footer():
    svc_links = ''.join(f'<li><a href="{PP[p]}">{E(P["name"])}</a></li>' for p, P in PRACTICES.items())
    return f'''<footer class="ft">
<div class="wrap">
<div class="ft-cols"><a class="brand" href="/" aria-label="{NAME} home"><img src="/assets/logo.png" width="58" height="36" alt="IVIA" loading="lazy"><span>Technologies</span></a>
<div><p class="fh">What we build</p><ul>{svc_links}</ul></div>
<div><p class="fh">Company</p><ul><li><a href="/about">About</a></li><li><a href="/work">Work</a></li><li><a href="/blog/">Insights</a></li><li><a href="/contact">Contact</a></li><li><a href="/privacy">Privacy</a></li></ul></div>
<div><p class="fh">Talk to us</p><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>Existing clients: <a href="mailto:{SUPPORT}">{SUPPORT}</a></li><li><a href="https://wa.me/{WA}">WhatsApp</a></li></ul></div>
</div>
<div class="ft-bot"><span>© {datetime.date.today().year} {NAME}, part of the IVIA Solutions group. India, working worldwide.</span></div>
</div></footer>
{IVG}
</body></html>
'''

def crumbs(items):
    out = []
    for i, (n, p) in enumerate(items):
        out.append(f'<span aria-current="page">{E(n)}</span>' if i == len(items) - 1 else f'<a href="{p}">{E(n)}</a>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<i>/</i>'.join(out) + '</nav>'

def phero(items, eyebrow, h1, answer, ctas=True, extra=''):
    c = f'<div class="cta-row" data-r><a class="btn pri" href="/contact">Start a project {ic("plus")}</a></div>' if ctas else ''
    return f'''<section class="phero"><canvas class="field" aria-hidden="true"></canvas><div class="wrap">
{crumbs(items)}<p class="eyebrow" data-r><span class="dot"></span>{E(eyebrow)}</p>
<h1 class="h1" data-words>{E(h1)}</h1>
<p class="answer" data-r>{E(answer)}</p>{extra}{c}</div></section>'''

def qas(faq):
    return '<div class="qas">' + ''.join(f'<details class="qa" data-r><summary><span>{E(q)}</span>{ic("plus")}</summary><div><p>{E(a)}</p></div></details>' for q, a in faq) + '</div>'

def cta_band():
    return f'<section class="band"><div class="wrap band-in"><h2 class="h2" data-words>Tell us what you want to build</h2><p>A short, free call. You leave with notes and a suggested first step.</p><div class="cta-row"><a class="btn pri" href="/contact">Start a project {ic("plus")}</a><a class="btn ghost" href="https://wa.me/{WA}">WhatsApp us</a></div></div></section>'

def svc_card(s, text='desc'):
    return f'<a class="card beam" href="/{s["slug"]}" data-r>{ic(s["icon"])}<h3>{E(s["name"])}</h3><p>{E(s[text])}</p><span class="more">{ic("arrow")}</span></a>'

def write(path, html, title, desc, sitemap=True):
    if path not in FROZEN:
        fp = os.path.join(ROOT, fpath(path))
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        open(fp, 'w').write(html)
    if sitemap: PAGES.append((path, title, desc))

def redirects():
    for old, new in REDIRECTS.items():
        page, _, frag = new.partition('#')
        # search part before the #, or campaign tags are lost
        js = f'"{page}"+location.search+' + (f'"#{frag}"' if frag else 'location.hash')
        name = {'/services': 'our services', '/blog/': 'our guides'}.get(page) or BY[page.strip('/')]['name']
        open(os.path.join(ROOT, old + '.html'), 'w').write(f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Moved | {NAME}</title>
<link rel="canonical" href="{SITE}{page}"><meta http-equiv="refresh" content="0; url={new}">
<script>location.replace({js})</script></head>
<body><p>This page moved to <a href="{new}">{E(name)}</a>.</p></body></html>
''')

def marquee():
    names = sorted((t for t, n in Counter(t for s in S for t in s['stack']).items() if n > 1), key=str.lower)
    inner = ''.join(f'<span>{E(n)}</span>' for n in names)
    dup = f'<span aria-hidden="true" class="mq-dup">{inner}</span>'  # four copies: each half of the loop must be wider than the screen
    return f'<section class="mq" aria-label="Tools we use most"><div class="mq-row" data-dir="1"><div class="mq-track">{inner}{dup * 3}</div></div></section>'

def rail(steps, dark=True):
    lis = ''.join(f'<li class="st" data-r><span class="st-n">{n}</span><div><h3>{E(t)}</h3><p>{E(d)}</p></div></li>' for n, t, d in steps)
    return f'<ol class="rail"><span class="rail-line" aria-hidden="true"><i></i></span>{lis}</ol>'

# ------------------------------------------------------------------ pages
def home():
    path = '/'
    title = 'IVIA Technologies | AI Agents, Commerce, Apps & Try-On'
    desc = 'We build AI agents, online commerce, websites, web and mobile apps, and virtual try-on, AR and VR. The engineering company of IVIA Solutions.'
    tabs, panels = '', ''
    for i, (p, P) in enumerate(PRACTICES.items()):
        sel = 'true' if i == 0 else 'false'
        tabs += f'<button role="tab" id="tab-{p}" aria-controls="pan-{p}" aria-selected="{sel}" tabindex="{0 if i == 0 else -1}">{ic(P["icon"])}<span>{E(P["name"])}</span></button>'
        cards = ''.join(svc_card(s, 'short') for s in S if s['practice'] == p)
        panels += f'<div class="sw-panel" role="tabpanel" id="pan-{p}" aria-labelledby="tab-{p}"{"" if i == 0 else " hidden"}><div class="sw-head"><p class="sw-ans">{E(P["answer"])}</p></div><div class="cards">{cards}</div></div>'
    work = ''.join(work_card(w) for w in WORK[:3])
    posts = ''.join(post_card(b) for b in BLOG[:3])
    graph = [org_node(), {'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': NAME, 'publisher': {'@id': ORG}, 'inLanguage': 'en-IN'},
             page_node(path, title, desc), faq_node(HOME_FAQ)]
    html = head(path, title, desc, graph, cls='home', key='home') + f'''<main id="main">
<section class="hero qh"><div class="qh-pin"><div class="qh-stage" aria-hidden="true"><div class="qh-cam"><div class="qh-drop"><div class="qh-obj"><div class="qh-l l1"></div><div class="qh-l l2"><svg viewBox="0 0 200 200"><path d="M150.0 100.0L186.0 100.0"/><circle cx="186.0" cy="100.0" r="2.2"/><path d="M148.7 111.1L170.2 116.0"/><circle cx="170.2" cy="116.0" r="2.2"/><path d="M145.0 121.7L177.5 137.3"/><circle cx="177.5" cy="137.3" r="2.2"/><path d="M139.1 131.2L156.3 144.9"/><circle cx="156.3" cy="144.9" r="2.2"/><path d="M131.2 139.1L153.6 167.2"/><circle cx="153.6" cy="167.2" r="2.2"/><path d="M121.7 145.0L131.2 164.9"/><circle cx="131.2" cy="164.9" r="2.2"/><path d="M111.1 148.7L119.1 183.8"/><circle cx="119.1" cy="183.8" r="2.2"/><path d="M100.0 150.0L100.0 172.0"/><circle cx="100.0" cy="172.0" r="2.2"/><path d="M88.9 148.7L80.9 183.8"/><circle cx="80.9" cy="183.8" r="2.2"/><path d="M78.3 145.0L68.8 164.9"/><circle cx="68.8" cy="164.9" r="2.2"/><path d="M68.8 139.1L46.4 167.2"/><circle cx="46.4" cy="167.2" r="2.2"/><path d="M60.9 131.2L43.7 144.9"/><circle cx="43.7" cy="144.9" r="2.2"/><path d="M55.0 121.7L22.5 137.3"/><circle cx="22.5" cy="137.3" r="2.2"/><path d="M51.3 111.1L29.8 116.0"/><circle cx="29.8" cy="116.0" r="2.2"/><path d="M50.0 100.0L14.0 100.0"/><circle cx="14.0" cy="100.0" r="2.2"/><path d="M51.3 88.9L29.8 84.0"/><circle cx="29.8" cy="84.0" r="2.2"/><path d="M55.0 78.3L22.5 62.7"/><circle cx="22.5" cy="62.7" r="2.2"/><path d="M60.9 68.8L43.7 55.1"/><circle cx="43.7" cy="55.1" r="2.2"/><path d="M68.8 60.9L46.4 32.8"/><circle cx="46.4" cy="32.8" r="2.2"/><path d="M78.3 55.0L68.8 35.1"/><circle cx="68.8" cy="35.1" r="2.2"/><path d="M88.9 51.3L80.9 16.2"/><circle cx="80.9" cy="16.2" r="2.2"/><path d="M100.0 50.0L100.0 28.0"/><circle cx="100.0" cy="28.0" r="2.2"/><path d="M111.1 51.3L119.1 16.2"/><circle cx="119.1" cy="16.2" r="2.2"/><path d="M121.7 55.0L131.2 35.1"/><circle cx="131.2" cy="35.1" r="2.2"/><path d="M131.2 60.9L153.6 32.8"/><circle cx="153.6" cy="32.8" r="2.2"/><path d="M139.1 68.8L156.3 55.1"/><circle cx="156.3" cy="55.1" r="2.2"/><path d="M145.0 78.3L177.5 62.7"/><circle cx="177.5" cy="62.7" r="2.2"/><path d="M148.7 88.9L170.2 84.0"/><circle cx="170.2" cy="84.0" r="2.2"/><circle cx="100" cy="100" r="50" fill="none" stroke-width="3"/><circle cx="100" cy="100" r="34" fill="none" stroke-width="1" opacity=".6"/></svg></div><div class="qh-l l3"></div><div class="qh-l l4"></div></div></div></div><ul class="qh-call"><li><b>01</b>AI agents</li><li><b>02</b>Stores, payments &amp; stock</li><li><b>03</b>Websites &amp; apps</li><li><b>04</b>Try-on, AR &amp; VR</li></ul></div>
<div class="wrap hero-in">
<h1 class="h-xl" data-words>AI agents, stores, apps &amp; try-ons</h1>
<p class="hero-sub" data-r>We build AI agents that do everyday work, online stores with payments and stock, websites and mobile apps, and virtual try-on, AR and VR for your shoppers.</p>
</div>
<div class="wrap hero-bar"><a class="cue" href="#what">[ Scroll to explore ]</a><a class="btn wh" href="/contact">Start a project {ic("plus")}</a>
<nav class="hero-soc" aria-label="Quick contact"><a href="mailto:{EMAIL}">Email</a><a href="https://wa.me/{WA}">WhatsApp</a></nav></div><div class="qh-panel qp2"><p class="kicker">Inside the system</p><h2 class="h2">Every layer built by one team</h2><p>The shop, the payment, the stock and the agent that answers customers all depend on each other. We plan and build them together, so the parts fit.</p><a class="link" href="/services">See all services</a></div><div class="qh-panel qp3"><p class="kicker">What we build</p><h2 class="h2">Taken apart, layer by layer</h2><p>AI agents, commerce, websites and apps, try-on. Pick one layer, or hand us all four.</p></div><ol class="qh-dots" aria-hidden="true"><li class="on"></li><li></li><li></li></ol></div></section>
{marquee()}
<section class="sec dark" id="what"><div class="wrap two">
<div><p class="kicker">In one paragraph</p><h2 class="h2" data-words>What is IVIA Technologies?</h2></div>
<div><p class="big">{E(SUMMARY)}</p><p class="muted"><a href="/about#process">See how a project runs</a></p></div></div></section>
<section class="sec dark sw" id="practices"><div class="wrap">
<div class="sec-head"><p class="kicker">What we do</p><h2 class="h2" data-words>One team for all of it</h2></div>
<div class="sw-tabs" role="tablist" aria-label="What we do">{tabs}<span class="sw-ind" aria-hidden="true"></span></div>
<div class="sw-panels">{panels}</div></div></section>
<section class="sec dark"><div class="wrap">
<div class="sec-head row"><div><p class="kicker">Work</p><h2 class="h2" data-words>Things we have built</h2></div><a class="link" href="/work">All work {ic("arrow")}</a></div>
<div class="cards three">{work}</div></div></section>
<section class="sec dark"><div class="wrap">
<div class="sec-head row"><div><p class="kicker">Insights</p><h2 class="h2" data-words>Practical guides from our engineers</h2></div><a class="link" href="/blog/">All insights {ic("arrow")}</a></div>
<div class="cards three">{posts}</div></div></section>
<section class="sec dark"><div class="wrap two"><div><p class="kicker">FAQ</p><h2 class="h2" data-words>Questions people ask us</h2></div>
{qas(HOME_FAQ)}</div></section>
{cta_band()}
</main>
''' + footer()
    write(path, html, title, desc)

def group_strip():
    cards = ''.join(f'<a class="sis-card" href="{u}" data-r><small>{E(t)}</small><b>{E(n)}</b>{ic("arrow")}</a>' for n, u, t in SISTERS)
    return f'<section class="sec dark group"><div class="wrap"><div class="sec-head"><p class="kicker">The IVIA group</p><h2 class="h2" data-words>One group, three specialist companies</h2><p class="muted">IVIA Marketing runs ads and growth, IVIA Studio builds marketing websites and stores, and IVIA Technologies builds AI agents, commerce systems, apps and try-on. Use one, or all three.</p></div><div class="sis-row">{cards}</div></div></section>'

def work_card(w):
    badge = f'<span class="badge{"" if w["badge"] == "Sample engagement" else " live"}">{w["badge"]}</span>'
    link = f'<a class="link" href="{w["url"]}">{"Open the prototype" if w["badge"] == "Prototype" else "See it live"} {ic("arrow")}</a>' if w.get('url') else ''
    tags = ''.join(f'<li>{E(t)}</li>' for t in w['tags'])
    return f'<article class="card work" data-r>{badge}<p class="wk">{E(w["kind"])}</p><h3>{E(w["name"])}</h3><p>{E(w["text"])}</p><ul class="tags">{tags}</ul>{link}</article>'

def post_card(b):
    return f'<a class="card post" href="/blog/{b["slug"]}" data-r><p class="wk">{E(b["tag"])} · {b["mins"]} min read</p><h3>{E(b["title"])}</h3><p>{E(b["desc"])}</p><span class="more">Read {ic("arrow")}</span></a>'

def offers_html(offers):
    return '<ol class="offers">' + ''.join(f'<li class="offer" data-r><span class="on">{i + 1:02d}</span><h3>{E(t)}</h3><p>{E(d)}</p></li>' for i, (t, d) in enumerate(offers)) + '</ol>'

def service_page(s):
    P = PRACTICES[s['practice']]
    path = '/' + s['slug']
    items = [('Home', '/'), ('Services', '/services'), (s['name'], path)]
    note = f'<p class="muted">{s["note"]}</p>' if s['note'] else ''
    rel = [f'<a href="/{r}">{E(BY[r]["name"])}</a>' for r in s['related']]
    groups = ''
    for i, (gid, name, answer, offers, link) in enumerate(s['groups']):
        more = f'<div class="cta-row"><a class="btn pri" href="{link[0]}">{E(link[1])} {ic("plus")}</a></div>' if link else ''
        groups += f'''<section class="sec light{" alt" if i % 2 else ""}" id="{gid}"><div class="wrap">
<div class="sec-head"><h2 class="h2" data-words>{E(name)}</h2><p class="muted">{E(answer)}</p></div>
{offers_html(offers)}{more}</div></section>
'''
    def offer(t, d): return {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': t, 'description': d}}
    catalog = [offer(t, d) for t, d in s['offers']] + [offer(g[1], g[2]) for g in s['groups']]
    service = {'@type': 'Service', '@id': SITE + path + '#service', 'name': s['name'], 'serviceType': s['name'], 'alternateName': list(s['aka']), 'description': s['answer'],
               'provider': {'@id': ORG}, 'areaServed': ['India', 'Worldwide'], 'url': SITE + path,
               'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': s['name'], 'itemListElement': catalog}}
    graph = [org_node(), page_node(path, s['title'], s['desc']), crumbs_node(items), faq_node(s['faq']), service]
    html = head(path, s['title'], s['desc'], graph, svc=s['slug'], key=s['practice']) + f'''<main id="main">
{phero(items, P['name'], s['name'], s['answer'])}
<section class="sec light"><div class="wrap two">
<div><p class="kicker">At a glance</p><h2 class="h2" data-words>{E(s['short'])}</h2></div>
<div><p class="big">{E(s['intro'])}</p>{note}
<dl class="glance" data-r><div><dt>Tools</dt><dd>{E(', '.join(s['stack']))}</dd></div><div><dt>How we work</dt><dd>A fixed-scope project, after a free discovery call. <a href="/about#process">See the steps</a></dd></div></dl></div></div></section>
<section class="sec light alt"><div class="wrap">
<div class="sec-head"><p class="kicker">What we do</p><h2 class="h2" data-words>What you get</h2></div>
{offers_html(s['offers'])}</div></section>
{groups}<section class="sec light{" alt" if len(s['groups']) % 2 else ""}"><div class="wrap two"><div><p class="kicker">FAQ</p><h2 class="h2" data-words>Common questions</h2><p class="muted">Works well with {rel[0]}, {rel[1]} and {rel[2]}.</p></div>{qas(s['faq'])}</div></section>
{cta_band()}
</main>
''' + footer()
    write(path, html, s['title'], s['desc'])

def services_hub():
    path = '/services'
    title = 'AI, Commerce, App & Try-On Services | IVIA Technologies'
    desc = f'All {len(S)} IVIA Technologies services: AI agents, commerce, websites and apps, UX design, and virtual try-on, AR and VR, each with its own page.'
    items = [('Home', '/'), ('Services', path)]
    groups = ''
    for i, (p, P) in enumerate(PRACTICES.items()):
        groups += f'<section class="sec light{" alt" if i % 2 else ""}" id="{p}"><div class="wrap"><div class="sec-head"><h2 class="h2" data-words>{E(P["name"])}</h2><p class="muted">{E(P["answer"])}</p></div><div class="cards">{"".join(svc_card(s) for s in S if s["practice"] == p)}</div></div></section>'
    graph = [org_node(), page_node(path, title, desc, 'CollectionPage'), crumbs_node(items),
             {'@type': 'ItemList', 'name': 'IVIA Technologies services', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': SITE + '/' + s['slug'], 'name': s['name']} for i, s in enumerate(S)]}]
    html = head(path, title, desc, graph, key='services') + f'''<main id="main">
{phero(items, 'Services', 'What we build', f'{len(S)} services in three groups. Pick one, or tell us the problem and we will point you to the right one.', ctas=False, extra='<div class="jump" data-r>' + ''.join(f'<a href="#{p}">{ic(P["icon"])}{E(P["name"])}</a>' for p, P in PRACTICES.items()) + '</div>')}
{groups}
{cta_band()}
</main>
''' + footer()
    write(path, html, title, desc)

def work_page():
    path = '/work'
    title = 'Work: Products & Sample Engagements | IVIA Technologies'
    desc = 'Products the IVIA group has built and run, plus sample engagements that show how we approach AI and commerce projects.'
    items = [('Home', '/'), ('Work', path)]
    cards = ''.join(work_card(w) for w in WORK)
    graph = [org_node(), page_node(path, title, desc, 'CollectionPage'), crumbs_node(items)]
    html = head(path, title, desc, graph, key='work') + f'''<main id="main">
{phero(items, 'Work', 'Built and run by us', 'Products and prototypes the IVIA group built itself, plus sample engagements that show how we would approach common projects.', ctas=False)}
<section class="sec light"><div class="wrap"><p class="note" data-r>Sample engagements are illustrations of our approach, not client case studies. Ask us for references relevant to your project.</p><div class="cards three">{cards}</div></div></section>
{cta_band()}
</main>
''' + footer()
    write(path, html, title, desc)

def about_page():
    path = '/about'
    title = 'About IVIA Technologies | Part of the IVIA Solutions Group'
    desc = 'Who we are, how we work and how IVIA Technologies fits with IVIA Marketing and IVIA Studio in the IVIA Solutions group.'
    items = [('Home', '/'), ('About', path)]
    prin = ''.join(f'<li data-r><h3>{E(t)}</h3><p>{E(d)}</p></li>' for t, d in PRINCIPLES)
    graph = [org_node(), page_node(path, title, desc, 'AboutPage'), crumbs_node(items)]
    html = head(path, title, desc, graph, key='about') + f'''<main id="main">
{phero(items, 'About', 'Engineers who stay for the running, not just the launch', SUMMARY, ctas=False)}
<section class="sec light"><div class="wrap two"><div><p class="kicker">Principles</p><h2 class="h2" data-words>How we work with you</h2></div><ul class="prin light-prin">{prin}</ul></div></section>
<section class="sec dark proc" id="process"><div class="wrap two"><div class="sticky"><p class="kicker">Process</p><h2 class="h2" data-words>Five steps, every project</h2></div>{rail(PROCESS_HOME)}</div></section>
{group_strip()}
{cta_band()}
</main>
''' + footer()
    write(path, html, title, desc)

def contact_page():
    path = '/contact'
    title = 'Contact IVIA Technologies | Start a Project'
    desc = 'Tell us what you want to build. Email, WhatsApp or the form: a senior engineer replies with questions and a suggested first step.'
    items = [('Home', '/'), ('Contact', path)]
    opts = ''.join(f'<option>{E(s["name"])}</option>' for s in S)
    graph = [org_node(), page_node(path, title, desc, 'ContactPage'), crumbs_node(items)]
    html = head(path, title, desc, graph, key='contact') + f'''<main id="main">
{phero(items, 'Contact', 'Tell us what you want to build', 'Send a short brief by form, email or WhatsApp. A senior engineer replies with questions and a suggested first step. Discovery calls are free.', ctas=False)}
<section class="sec light"><div class="wrap two contact">
<div class="ways" data-r>
<a href="mailto:{EMAIL}">{ic('mail')}<span><small>New projects</small><b>{EMAIL}</b></span></a>
<a href="https://wa.me/{WA}?text=Hi%20IVIA%20Technologies%2C%20I%20want%20to%20discuss%20a%20project.">{ic('wa')}<span><small>WhatsApp</small><b>{PHONE}</b></span></a>
<a href="mailto:{SUPPORT}">{ic('wrench')}<span><small>Existing clients and privacy requests</small><b>{SUPPORT}</b></span></a>
<p class="muted">We work remotely with teams in India and worldwide, over video calls, WhatsApp and email.</p></div>
<form class="form" id="lead" data-r novalidate>
<div class="f2"><label>Your name<input name="name" autocomplete="name" required></label><label>Work email<input name="email" type="email" autocomplete="email" required></label></div>
<div class="f2"><label>Company<input name="brand" autocomplete="organization"></label><label>Phone or WhatsApp (optional)<input name="phone" type="tel" autocomplete="tel"></label></div>
<label>What do you need?<select name="service"><option value="">Choose a service (optional)</option>{opts}<option>Not sure yet</option></select></label>
<label>Tell us about the project<textarea name="message" rows="5" required placeholder="Goal, users, systems involved, timing"></textarea></label>
<div class="f-row"><button class="btn pri" type="submit">Send brief {ic('arrow')}</button><p class="f-msg" role="status" aria-live="polite"></p></div>
<p class="fine">We use your details only to reply. See our <a href="/privacy">privacy notice</a>.</p>
</form></div></section>
</main>
''' + footer()
    write(path, html, title, desc)

def blog_index():
    path = '/blog/'
    title = 'Insights: AI, Commerce & Software Guides | IVIA Technologies'
    desc = 'Practical guides from IVIA Technologies engineers on AI agents, online commerce, data rules and building software.'
    items = [('Home', '/'), ('Insights', path)]
    graph = [org_node(), page_node(path, title, desc, 'CollectionPage'), crumbs_node(items),
             {'@type': 'Blog', 'name': 'IVIA Technologies Insights', 'url': SITE + path, 'publisher': {'@id': ORG},
              'blogPost': [{'@type': 'BlogPosting', 'headline': b['title'], 'url': SITE + '/blog/' + b['slug']} for b in BLOG]}]
    html = head(path, title, desc, graph, key='blog') + f'''<main id="main">
{phero(items, 'Insights', 'Practical guides from our engineers', 'Short, plain-language articles on choosing, building and running software, AI and online stores.', ctas=False)}
<section class="sec light"><div class="wrap"><div class="cards three">{"".join(post_card(b) for b in BLOG)}</div></div></section>
{cta_band()}
</main>
''' + footer()
    write(path, html, title, desc)

def blog_post(b):
    path = '/blog/' + b['slug']
    title = (b['title'] + ' | IVIA Technologies') if len(b['title']) <= 39 else b['title']
    title = b.get('seo_title') or (title if len(title) <= 60 else b['title'][:60])
    items = [('Home', '/'), ('Insights', '/blog/'), (b['title'], path)]
    pub, mod = git_dates(fpath(path))
    if b.get('date_published'): pub = mod = b['date_published']  # explicit date beats git (template copies break --follow)
    if b.get('date_modified'): mod = b['date_modified']  # schema dateModified matches the sitemap lastmod
    LASTMOD[path] = b.get('date_modified') or b.get('date_published') or mod
    body = ''
    for kind, v in b['body']:
        if kind == 'p': body += f'<p>{E(v)}</p>'
        elif kind == 'h2': body += f'<h2>{E(v)}</h2>'
        elif kind == 'ul': body += '<ul>' + ''.join(f'<li>{E(x)}</li>' for x in v) + '</ul>'
        elif kind == 'html': body += v.replace('<!--ic-plus-->', ic('plus'))  # pre-rendered from the blog drafts (build/posts-*.json)
    others = ''.join(post_card(x) for x in [y for y in BLOG if y is not b][:3])
    graph = [org_node(), page_node(path, title, b['desc']), crumbs_node(items),
             {'@type': 'BlogPosting', '@id': SITE + path + '#post', 'headline': b['title'], 'description': b['desc'], 'url': SITE + path,
              'datePublished': pub, 'dateModified': mod, 'author': {'@id': ORG}, 'publisher': {'@id': ORG},
              'image': SITE + '/og-image.jpg', 'mainEntityOfPage': SITE + path, 'articleSection': b['tag'], 'inLanguage': 'en-IN'}]
    if b.get('faq'): graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in b['faq']]})
    meta = f'<p class="post-meta" data-r>{E(b["tag"])} · {b["mins"]} min read · <time datetime="{pub}">{datetime.date.fromisoformat(pub).strftime("%-d %B %Y")}</time></p>'
    html = head(path, title, b['desc'], graph, key='blog') + f'''<main id="main">
{phero(items, 'Insights', b['title'], b['desc'], ctas=False, extra=meta)}
<section class="sec light"><div class="wrap"><article class="prose" data-r>{body}</article></div></section>
<section class="sec light alt"><div class="wrap"><div class="sec-head"><p class="kicker">More insights</p><h2 class="h2" data-words>Keep reading</h2></div><div class="cards three">{others}</div></div></section>
{cta_band()}
</main>
''' + footer()
    write(path, html, title, b['desc'])

def privacy_page():
    path = '/privacy'
    title = 'Privacy Notice | IVIA Technologies'
    desc = 'How IVIA Technologies collects, uses and protects personal data from this website, the chat assistant and the contact form.'
    items = [('Home', '/'), ('Privacy', path)]
    secs = [
        ('Who we are', f'{NAME} (tech.iviasolutions.in) is part of the IVIA Solutions group. For any privacy question or request, email {SUPPORT}.'),
        ('What we collect', 'Details you send us through the contact form, the chat assistant, email or WhatsApp, such as your name, email, phone number, company and message. We also collect usage data through analytics tools: pages viewed, device, approximate location and how you arrived.'),
        ('Analytics and advertising tools', 'This site uses Google Analytics 4, Microsoft Clarity and the Meta Pixel to understand visits and measure enquiries. These tools set cookies or similar identifiers. You can block them in your browser settings or with a content blocker.'),
        ('The chat assistant', 'The assistant first answers from a knowledge base in your browser. Questions it cannot answer may be sent, with the page you are on, to an AI model through our server so it can reply. Do not share sensitive personal data in the chat. If you ask us to contact you, your details and the conversation are sent to our team.'),
        ('How we use your data', 'To reply to you, prepare proposals, deliver work you ask for, improve this website and keep it secure. We do not sell personal data.'),
        ('How long we keep it', 'Enquiries are kept for as long as needed to respond and for a reasonable period after, unless you become a client, in which case contract and legal retention rules apply.'),
        ('Your rights', f'Depending on where you live, including under India\'s Digital Personal Data Protection Act and the EU GDPR, you can ask to access, correct or delete your personal data, or withdraw consent. Email {SUPPORT} and we will respond.'),
        ('Changes', 'We will update this page when our practices change. The date below shows the last update.'),
    ]
    body = ''.join(f'<h2>{E(h)}</h2><p>{E(t)}</p>' for h, t in secs) + f'<p class="muted">Last updated 9 December 2026.</p>'
    graph = [org_node(), page_node(path, title, desc), crumbs_node(items)]
    html = head(path, title, desc, graph, key='privacy') + f'''<main id="main">
{phero(items, 'Legal', 'Privacy notice', 'What we collect on this website, why, and how to ask us to change or delete it.', ctas=False)}
<section class="sec light"><div class="wrap"><article class="prose" data-r>{body}</article></div></section>
</main>
''' + footer()
    write(path, html, title, desc)

def not_found():
    path = '/404'
    title = 'Page not found | IVIA Technologies'
    desc = 'This page does not exist. Find our services, work and contact details from here.'
    html = head(path, title, desc, [org_node()], key='404', robots='noindex,follow') + f'''<main id="main">
{phero([('Home', '/'), ('Not found', path)], 'Error 404', 'This page is not here', 'The link may be old or mistyped. These pages will get you back on track.', ctas=False, extra='<div class="jump" data-r><a href="/">Home</a><a href="/services">Services</a><a href="/work">Work</a><a href="/contact">Contact</a></div>')}
</main>
''' + footer()
    write(path, html, title, desc, sitemap=False)

# ------------------------------------------------------------------ SEO/GEO files + chat KB
def seo_files():
    def lastmod(p):
        d = LASTMOD.get(p) or git_dates(fpath(p))[1]  # git: last commit touching the page's output file; uncommitted/new file = today
        if not LASTMOD.get(p) and subprocess.run(['git', 'status', '--porcelain', '--', fpath(p)], cwd=ROOT, capture_output=True, text=True).stdout.strip():
            d = TODAY  # this build changed the file and it is not committed yet
        return min(d, TODAY)  # never in the future
    urls = ''.join(f'<url><loc>{SITE}{p}</loc><lastmod>{lastmod(p)}</lastmod></url>' for p, _, _ in PAGES)
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    lines = [f'# {NAME}', '', f'> {SUMMARY}', '',
             f'Contact: {EMAIL} (new projects) · {SUPPORT} (existing clients) · WhatsApp {PHONE}',
             'Group: IVIA Solutions (https://www.iviasolutions.in) · IVIA Marketing (https://marketing.iviasolutions.in) · IVIA Studio (https://studio.iviasolutions.in)', '']
    for sec, test in [('Pages', lambda p: not p.startswith('/blog/') or p == '/blog/'), ('Articles', lambda p: p.startswith('/blog/') and p != '/blog/')]:
        lines += [f'## {sec}', '']
        for p, t, d in PAGES:
            if test(p): lines.append(f'- [{t.replace(" | IVIA Technologies", "")}]({SITE}{p}): {d}')
        lines.append('')
    open(os.path.join(ROOT, 'llms.txt'), 'w').write('\n'.join(lines))
    open(os.path.join(ROOT, INDEXNOW + '.txt'), 'w').write(INDEXNOW)
    open(os.path.join(ROOT, 'CNAME'), 'w').write('tech.iviasolutions.in\n')
    open(os.path.join(ROOT, '.nojekyll'), 'w').write('')

STOP = ('a an the is are am i me my we our us you your yours to of in on for and or it its this that these those what whats how do does did can could would should will shall be been being with about at as by from have has had any there their them they please tell know want need get some much many which who whom when where why ya hai kya ka ki ke mein ho hain se ko bhi aur also just really very so then than if but not no yes ok okay hmm like into out up down here more most other such only own same too s t now one two help pls plz kindly today currently right')

def chat_kb():
    E2 = []
    def add(id, title, k, q, a, chips=(), link='', lt='', act=''):
        e = {'id': id, 'title': title, 'k': k, 'q': list(q), 'a': a, 'chips': list(chips)}
        if link: e['link'], e['lt'] = link, lt or 'Open page'
        if act: e['act'] = act
        E2.append(e)
    for s in S:
        kw = ' '.join([s['name'], s['slug'].replace('-', ' '), s['short'], ' '.join(t for t, _ in s['offers']), ' '.join(s['stack']), ' '.join(s['aka']),
                       ' '.join(g[1] + ' ' + ' '.join(t for t, _ in g[3]) for g in s['groups'])]).lower()
        add('svc_' + s['slug'], s['name'], kw, ['what is ' + s['name'].lower(), s['name'].lower(), 'do you do ' + s['name'].lower()],
            f"{s['answer']}\n{s['intro']}\nWhat it includes: " + '; '.join([t for t, _ in s['offers']] + [g[1] for g in s['groups']]) + f".\nMore on the [{s['name']}](/{s['slug']}) page.",
            [s['faq'][0][0], s['faq'][1][0], 'lead:Talk to the team'], '/' + s['slug'], s['name'])
        E2[-1]['svc'] = s['slug']
        for i, (q, a) in enumerate(s['faq']):
            add(f"faq_{s['slug']}_{i}", '', q.lower() + ' ' + s['name'].lower(), [q.lower().rstrip('?')], a, [s['name'] + ' details', 'lead:Talk to the team'], '/' + s['slug'], s['name'])
            E2[-1]['svc'] = s['slug']
    for p, P in PRACTICES.items():
        names = ', '.join(s['name'] for s in S if s['practice'] == p)
        add('pr_' + p, P['name'], P['name'].lower() + ' ' + names.lower(), [P['name'].lower(), P['name'].lower() + ' services'],
            f"{P['answer']} Services: {names}.", [s['name'] for s in S if s['practice'] == p][:3], PP[p], P['name'])
    add('about', 'About IVIA Technologies', 'about who are you company what do you do services offer ivia technologies tech',
        ['what do you do', 'who are you', 'what is ivia technologies', 'what services do you offer'],
        SUMMARY + '\nSee [all services](/services).',
        ['AI agents', 'Virtual try-on', 'How do projects work?', 'lead:Talk to the team'], '/services', 'All services')
    for q, a in HOME_FAQ:
        add('home_' + re.sub(r'\W+', '_', q.lower())[:30], '', q.lower(), [q.lower().rstrip('?')], a, ['What services do you offer?', 'lead:Talk to the team'])
    add('pricing', 'Pricing', 'pricing cost price quote budget how much rates estimate fixed',
        ['how much does it cost', 'what are your prices', 'pricing'],
        'Every project is scoped and quoted after a free discovery call, because cost depends on scope and timeline. We work as a **fixed-scope project**. Share a short brief and we will reply with questions and a first idea of scope.',
        ['How do projects work?', 'lead:Get a quote'], '/contact', 'Contact', 'lead')
    add('process', 'How we work', 'process how work engagement steps timeline sprint demo discovery start',
        ['how do projects work', 'what is your process', 'how do we start'],
        'Five steps: ' + '; '.join(f'**{t}**: {d}' for _, t, d in PROCESS_HOME), ['How much does it cost?', 'lead:Start a project'], '/about', 'About us')
    add('contact', 'Contact', 'contact email phone whatsapp call reach talk human team support existing client',
        ['how do i contact you', 'phone number', 'email address', 'support', 'i need support', 'how do i get support', 'customer support', 'contact support', 'i need support with my site', 'i need support with my website', 'existing client', 'i am an existing client', 'help with my project'],
        f'Email **{EMAIL}** for new projects, **{SUPPORT}** if you are an existing client, or WhatsApp/call **{PHONE}**. You can also use the [contact form](/contact).',
        ['lead:Leave my details', 'wa:Chat on WhatsApp'], '/contact', 'Contact')
    add('group', 'IVIA group', 'ivia solutions group marketing studio sister companies ads website store seo',
        ['are you related to ivia marketing', 'what is ivia studio', 'ivia solutions'],
        'IVIA Technologies is part of the **IVIA Solutions** group ([iviasolutions.in](https://www.iviasolutions.in)). **IVIA Marketing** ([marketing.iviasolutions.in](https://marketing.iviasolutions.in)) runs ads, SEO and growth. **IVIA Studio** ([studio.iviasolutions.in](https://studio.iviasolutions.in)) builds marketing websites, Shopify and WooCommerce stores, and chat, voice and WhatsApp assistants. We build AI agents, commerce systems, custom websites and apps, and virtual try-on, AR and VR.',
        ['What do you do?', 'Do you run ads?'])
    add('ads', 'Ads and marketing', 'ads advertising marketing meta google amazon campaigns social media seo geo ranking',
        ['do you run ads', 'do you do seo', 'do you do marketing'],
        'Ad campaigns, SEO and GEO programmes are run by our sister company **IVIA Marketing** ([marketing.iviasolutions.in](https://marketing.iviasolutions.in)). We build the sales dashboards, recommendations and loyalty features behind the shop. See [Commerce Data & Personalisation](/commerce-growth).',
        ['Commerce data', 'Are you related to IVIA Marketing?'])
    add('website', 'Websites', 'website site landing page wordpress shopify small business store',
        ['can you build a website', 'i need a website', 'do you build websites', 'do you make websites', 'website', 'shopify store'],
        'Yes. For a marketing website, a landing page or a Shopify or WooCommerce store, our sister **IVIA Studio** ([studio.iviasolutions.in/build](https://studio.iviasolutions.in/build)) is the best fit. For custom websites, customer portals, web apps and SaaS, see [Websites & Web Apps](/product-engineering). For large or connected shops, see [Online Stores & Storefronts](/commerce-experience).',
        ['Websites & Web Apps', 'Online Stores & Storefronts'])
    add('assistants', 'Chat, voice and WhatsApp assistants', 'whatsapp bot chatbot voice agent phone call answer website assistant widget',
        ['whatsapp bot', 'do you build whatsapp bots', 'voice agent', 'website chatbot', 'chatbot for my website'],
        'Chat, voice and WhatsApp assistants for a website are built by our sister **IVIA Studio** ([studio.iviasolutions.in/ai](https://studio.iviasolutions.in/ai)). We build assistants that work inside your own app or company documents: see [Generative AI Apps & Chatbots](/generative-ai).',
        ['AI agents', 'lead:Talk to the team'])
    add('crm', 'Custom CRMs', 'crm customer relationship leads bookings follow up pipeline contacts database',
        ['do you do crm', 'crm', 'can you build a crm', 'do you build crms', 'custom crm', 'i need a crm', 'crm for my restaurant'],
        'Yes. We build custom CRMs shaped around how your team works: customers, bookings, orders and follow-ups on one screen, on web and phone, and linked to WhatsApp if you need it. We do not set up Salesforce or HubSpot.',
        ['lead:Tell us what you need', 'wa:Ask on WhatsApp'], '/product-engineering', 'Websites & Web Apps')
    # merged on 24 Dec 2026: people still ask for these, so the chat must say no plainly
    add('not_offered', 'Work we do not offer', 'cloud migration hosting move aws azure gcp devops cloudops kubernetes terraform server infrastructure cybersecurity security audit penetration iso soc compliance salesforce hubspot zoho erp sap odoo dynamics implementation helpdesk managed enterprise architecture legacy modernisation iot sensors devices sre dedicated team developers programmers staff augmentation outsourcing fractional cto qa testing only',
        ['do you do cloud', 'do you do cloud migration', 'cloud migration', 'cloud services', 'do you do devops', 'devops', 'do you do security', 'do you do cybersecurity', 'cybersecurity', 'penetration testing',
         'do you do salesforce', 'salesforce', 'do you do erp', 'do you do iot', 'do you do it support', 'it support', 'it support services', 'do you offer it support', 'do you offer it support services', 'dedicated teams', 'can you give us a dedicated team',
         'can you migrate us to aws', 'can you move us to aws', 'aws migration', 'can you set up hubspot', 'hubspot setup', 'can you set up salesforce', 'devops engineer', 'i need a devops engineer', 'do you do cloud and security', 'do you do cloud security'],
        'No, that is not a service we offer. We build AI agents, online commerce, websites and apps, and virtual try-on, AR and VR. Hosting, testing and safe set-up come with the things we build, but we do not sell cloud, security, Salesforce, ERP or IT support work by itself. Tell us what you need and we will say honestly if we can help.',
        ['What do you do?', 'lead:Tell us what you need', 'wa:Ask on WhatsApp'], '/services', 'All services')
    add('data_safety', 'How we handle your data', 'data protection protect safe private privacy',
        ['data security', 'is our data safe', 'how do you protect our data', 'how do you keep our data safe', 'how is our data protected'],
        'In AI work we use business versions of the models that do not train on your data, and we mask sensitive details. AI agents get the least access they need, risky actions need approval, and every step is logged. In checkout work, card data never touches your servers. We are happy to sign an NDA before you share details. We do not sell security work by itself.',
        ['Can our data stay private?', 'lead:Talk to the team'], '/ai-agents', 'AI Agents')
    add('prototype', 'Jewellery try-on prototype', 'try on demo prototype jewellery earrings necklace ring camera live see example vto',
        ['can i try the jewellery try on', 'try on demo', 'show me the try on', 'jewellery try on'],
        'Yes. We built our own jewellery try-on: earrings, necklaces and rings on your own camera, with no app. It is a working prototype with sample pieces, not a finished product. [Open the prototype](https://projects.iviasolutions.in/jewellery).',
        ['Does virtual try-on show the right size and fit?', 'lead:Talk to the team'], '/virtual-try-on', 'Virtual Try-On, AR & VR')
    add('work', 'Work', 'work portfolio case studies examples clients projects built references',
        ['show me your work', 'case studies', 'who are your clients'],
        'See the [work page](/work): products the IVIA group built (BidVista, the Ivvy assistant, the IVIA websites), our jewellery try-on prototype, and clearly labelled sample engagements. Ask us for references relevant to your project.',
        ['lead:Ask for references'], '/work', 'Work')
    add('location', 'Location', 'where located based india office city country remote worldwide usa uk uae timezone',
        ['where are you based', 'do you work with international clients'],
        'We are based in India and work remotely with teams in India and worldwide, over video calls, WhatsApp and email.', ['How do projects work?'])
    add('ownership', 'Ownership', 'own code ip intellectual property source code handover nda confidentiality',
        ['who owns the code', 'will you sign an nda'],
        'You own the code, data, designs and accounts from day one, and we hand over documentation. We are happy to sign an NDA before you share details.', ['How do projects work?'])
    add('hiring', 'Careers', 'job jobs career careers hiring vacancy internship join work for you',
        ['are you hiring', 'jobs'],
        f'Send your CV and a line about what you would like to work on to **{EMAIL}** with "Careers" in the subject.', [])
    kb = {'v': 1, 'stop': STOP,
          'syn': {'genai': 'generative ai', 'llm': 'generative ai model', 'gpt': 'generative ai', 'chatgpt': 'generative ai chatbot', 'bot': 'chatbot agent',
                  'agentic': 'agent', 'agents': 'agent', 'rag': 'retrieval rag', 'ml': 'machine learning', 'bi': 'dashboard analytics',
                  'aws': 'cloud', 'azure': 'cloud', 'gcp': 'cloud', 'k8s': 'kubernetes', 'vto': 'try', 'tryon': 'try', 'ar': 'augmented reality', 'vr': 'virtual reality', 'spectacles': 'glasses', 'jewelry': 'jewellery', 'makeup': 'make try',
                  'app': 'mobile app', 'ios': 'mobile app', 'android': 'mobile app', 'saas': 'saas platform', 'mvp': 'mvp',
                  'erp': 'erp', 'crm': 'crm', 'ecommerce': 'commerce', 'shop': 'commerce store',
                  'security': 'cybersecurity security', 'cyber': 'cybersecurity', 'pentest': 'penetration', 'ux': 'ux design', 'ui': 'ui design',
                  'price': 'pricing', 'cost': 'pricing', 'costs': 'pricing', 'quote': 'pricing', 'budget': 'pricing', 'kitna': 'pricing'},
          'entries': E2,
          'start': {'default': ['What do you do?', 'AI agents', 'Virtual try-on', 'How much does it cost?'],
                    **{s['slug']: [s['faq'][0][0], s['faq'][1][0], 'lead:Talk to the team'] for s in S},
                    **{p: [s['name'] for s in S if s['practice'] == p][:3] for p in PRACTICES},
                    'contact': ['How do projects work?', 'Who owns the code?', 'lead:Leave my details']},
          'fallback': {'tech': 'I am not sure about that one. I can explain any of our services (AI agents, commerce, websites and apps, try-on, AR and VR), how projects work, or pass your question to the team.',
                       'ivia': 'I am not sure about that one. Ask me about our services, or talk to the team on WhatsApp.'},
          'svcNames': {s['slug']: s['name'] for s in S}}
    js = '/* IVIA Technologies chat knowledge base. Generated by build/build.py: edit content.py, not this file. */\nwindow.IVIA_KB = ' + json.dumps(kb, ensure_ascii=False) + ';\n'
    open(os.path.join(ROOT, 'assets', 'chat-kb.js'), 'w').write(js)

if __name__ == '__main__':
    home(); services_hub()
    for s in S: service_page(s)
    work_page(); about_page(); contact_page(); blog_index()
    for b in BLOG: blog_post(b)
    privacy_page(); not_found(); redirects(); seo_files(); chat_kb()
    print(len(PAGES), 'pages,', len(REDIRECTS), 'redirects')
