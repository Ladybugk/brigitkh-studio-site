#!/usr/bin/env python3
"""Builds the static site from tools/content.json into the repo root.
Run: python3 tools/build.py"""
import json, os, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, 'tools/content.json'), encoding='utf-8'))
IMG = json.load(open(os.path.join(ROOT, 'tools/images.json'), encoding='utf-8'))
S = C['site']; P = C['projects']
YEAR = datetime.date.today().year
e = html.escape
# BASE lets the site be previewed under a sub-path (e.g. /brigitkh-studio-site); empty for the real domain.
BASE = os.environ.get('BASE', '').rstrip('/')

LOGO = '''<svg class="logo-ring" viewBox="0 0 100 100" aria-hidden="true"><defs><path id="ring" d="M50,50 m-38,0 a38,38 0 1,1 76,0 a38,38 0 1,1 -76,0"/></defs><text><textPath href="#ring" textLength="236">STUDIO.BRIGIT.KH.</textPath></text></svg>'''

def media(page, stem, alt, sizes='(min-width: 900px) 50vw, 100vw', eager=False):
    r = IMG[page][stem]
    load = 'eager' if eager else 'lazy'
    w, h = r['w'], r['h']
    if r.get('video'):
        return (f'<video class="media" autoplay muted loop playsinline preload="{"auto" if eager else "none"}" '
                f'poster="/assets/img/{page}/{stem}-800.webp" width="{w}" height="{h}" aria-label="{e(alt)}">'
                f'<source src="/assets/img/{r["video"]}" type="video/mp4"></video>')
    srcset = f'/assets/img/{page}/{stem}-800.webp 800w'
    if os.path.exists(os.path.join(ROOT, f'assets/img/{page}/{stem}-1600.webp')):
        srcset += f', /assets/img/{page}/{stem}-1600.webp 1600w'
    return (f'<img class="media" src="/assets/img/{page}/{stem}-800.webp" srcset="{srcset}" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{e(alt)}" loading="{load}" decoding="async">')

def page(path, title, desc, body, og_image='/assets/img/home/01-1600.webp', cls=''):
    full = f'{title} — {S["name"]}' if title else f'{S["name"]} — {S["tagline"]}, {S["location"]}'
    url = S['url'] + path
    nav = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if path==h else ""}>{t}</a>' for h,t in
                  [('/', 'Work'), ('/about/', 'About'), ('/free-guidebook/', 'Free guidebook'), ('/contact/', 'Contact')])
    doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{S["name"]}">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{S["url"]}{og_image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/cormorant-garamond-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body class="{cls}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <a class="brand" href="/" aria-label="{S["name"]} home">{LOGO}<span class="brand-name">Brigit.KH.Studio</span></a>
  <nav class="nav" aria-label="Main">{nav}</nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div><p class="label">Studio</p><p>{S["tagline"]}<br>{S["location"]}</p></div>
  <div><p class="label">Contact</p><p><a href="mailto:{S["email"]}">{S["email"]}</a></p></div>
  <div><p class="label">Follow</p><p><a href="{S["instagram"]}" rel="noopener">Instagram</a></p></div>
  <p class="copy">© {YEAR} {S["name"]}</p>
</footer>
</body>
</html>
'''
    if BASE:
        import re as _re
        doc = _re.sub(r'(href|src|srcset|poster)="/(?!/)', lambda m: f'{m.group(1)}="{BASE}/', doc)
        doc = _re.sub(r'(, )/assets/', rf'\1{BASE}/assets/', doc)
    out = os.path.join(ROOT, path.strip('/'), 'index.html') if path != '/404.html' else os.path.join(ROOT, '404.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(doc)

# Home
cards = []
for i, p in enumerate(P):
    cards.append(f'''<a class="card" href="/{p["slug"]}/">
  <div class="card-media">{media("home", p["cover"], p["title"] + " — " + p["category"], eager=i < 2)}</div>
  <p class="card-meta"><span class="tag">{e(p["category"])}</span></p>
  <h2 class="card-title">{e(p["title"])}</h2>
</a>''')
home = f'''<section class="hero">
  <p class="tag">{e(S["tagline"])} · {e(S["location"])}</p>
  <h1>{e(S["intro"])}</h1>
</section>
<section class="grid" aria-label="Selected work">
{chr(10).join(cards)}
</section>'''
page('/', '', S['description'], home)

# Projects
for i, p in enumerate(P):
    imgs = sorted(IMG.get(p['slug'], {}).keys())
    gallery = '\n'.join(f'<figure>{media(p["slug"], s, p["title"] + ", image " + str(n+1), sizes="(min-width: 1200px) 1100px, 100vw", eager=n==0)}</figure>' for n, s in enumerate(imgs))
    facts = [('Client', p.get('client')), ('Services', p.get('services')), ('Recognition', p.get('recognition'))]
    dl = ''.join(f'<div><dt>{k}</dt><dd>{e(v)}</dd></div>' for k, v in facts if v)
    if p.get('link'):
        dl += f'<div><dt>Link</dt><dd><a href="{p["link"]}" rel="noopener">{e(p["link"].split("//")[1].removeprefix("www."))}</a></dd></div>'
    body_txt = ''.join(f'<p>{e(t)}</p>' for t in p['body'])
    nxt = P[(i + 1) % len(P)]
    body = f'''<article class="project">
  <header class="project-head">
    <p class="tag">{e(p["category"])}</p>
    <h1>{e(p["title"])}</h1>
    <dl class="facts">{dl}</dl>
    {f'<div class="prose">{body_txt}</div>' if body_txt else ''}
  </header>
  <div class="gallery">
{gallery}
  </div>
  <nav class="next" aria-label="Next project"><a href="/{nxt["slug"]}/"><span class="label">Next project</span><span class="next-title">{e(nxt["title"])}</span></a></nav>
</article>'''
    desc = (p['body'][0][:155] if p['body'] else f'{p["category"]} for {p["client"]} by {S["name"]}, a San Francisco art and design studio.')
    page(f'/{p["slug"]}/', p['title'], desc, body, og_image=f'/assets/img/home/{p["cover"]}-800.webp')

# About
about = f'''<section class="text-page">
  <p class="tag">About</p>
  <h1>Hi, Brigit here.</h1>
  <div class="prose">
    <p>I’m a creative director and entrepreneur specializing in transformational brand experiences for businesses and individuals.</p>
    <h2>Who I work with</h2>
    <p>Businesses that believe in the power of their brand as a business asset, and want a partner they can trust to rebuild the brand experience that drives future sales. You know your industry well and have plenty of ideas, but never the time to carry them out. That’s where I come in.</p>
    <h2>Why work with me</h2>
    <p>After seven years of UI/UX design at several of Silicon Valley’s most innovative tech companies, I started my own design studio. I believe in the beauty of design and innovation, and I love using those skills to delight individuals and hard-working entrepreneurs.</p>
    <p><a class="button" href="/contact/">Start a project</a> <a class="button ghost" href="/">View work</a></p>
  </div>
</section>'''
page('/about/', 'About', 'Brigit Kang is a creative director and designer with seven years of Silicon Valley UI/UX experience, now running Brigit.KH.Studio in San Francisco.', about)

# Guidebook
guide = f'''<section class="split">
  <div class="split-media">{media("free-guidebook", "01", "Cover of the free guidebook How to Design a Brand That Takes Your Business to the Next Level", sizes="(min-width: 900px) 50vw, 100vw", eager=True)}</div>
  <div class="split-text">
    <p class="tag">Free guidebook</p>
    <h1>How to design a brand that takes your business to the next level</h1>
    <div class="prose">
      <p>A 22-page digital design guide with practical, straightforward tips you can use today to start building the brand you’re envisioning.</p>
      <ul>
        <li>Four building blocks of design for a successful online brand</li>
        <li>Step-by-step practices to apply those principles to your project</li>
        <li>Examples of well-crafted brands and how they use those principles</li>
        <li>Resources for building a brand from scratch</li>
      </ul>
      <p><a class="button" href="mailto:{S["email"]}?subject=Free%20guidebook">Email me for the guidebook</a></p>
    </div>
    <blockquote><p>“Brigit’s guide was SO helpful. I realized how I could use design to better resonate with my ideal clients. She rocks! Get the guide. It’s free.”</p><footer>Majo Molfino, Women’s Creative Leadership Coach</footer></blockquote>
    <blockquote><p>“Just wanted to send a quick thank you note that I love your free guide, thank you so much for sharing so many useful design tips. So glad I subscribed.”</p><footer>Annie L.</footer></blockquote>
  </div>
</section>'''
page('/free-guidebook/', 'Free guidebook', 'A free 22-page guide to designing a brand that takes your business to the next level.', guide)

# Contact
contact = f'''<section class="text-page">
  <p class="tag">Contact</p>
  <h1>Got a new project?</h1>
  <div class="prose">
    <p>Tell me a little about your business, what you need, and your timeline, and together we’ll figure out how to make it happen.</p>
    <p class="big-link"><a href="mailto:{S["email"]}?subject=New%20project">{S["email"]}</a></p>
    <p>Or say hi on <a href="{S["instagram"]}" rel="noopener">Instagram</a>.</p>
  </div>
</section>'''
page('/contact/', 'Contact', 'Start a branding, packaging or print project with Brigit.KH.Studio.', contact)

# Old Squarespace URLs that were linked from the footer
page('/contact-us/', 'Contact', 'Start a project with Brigit.KH.Studio.', contact)
page('/projects/', '', S['description'], home)

# 404
page('/404.html', 'Page not found', 'Page not found.', '<section class="text-page"><p class="tag">404</p><h1>That page has moved.</h1><p><a class="button" href="/">See the work</a></p></section>')

# sitemap + robots
urls = ['/', '/about/', '/free-guidebook/', '/contact/'] + [f'/{p["slug"]}/' for p in P]
open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{S["url"]}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {S["url"]}/sitemap.xml\n')
print('built', len(urls), 'pages')
