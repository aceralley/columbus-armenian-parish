"""Render the parish's public pages from its shared content file."""
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
from urllib.parse import quote, urlsplit
from zoneinfo import ZoneInfo
import json
import os
import re
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'docs'
DATA = json.loads((ROOT / 'content/parish.json').read_text())
SITE = json.loads((ROOT / 'content/site.json').read_text())
IMAGE_DIMENSIONS = json.loads((ROOT / 'content/image-dimensions.json').read_text())
PHOTOS = json.loads((ROOT / 'content/photos.json').read_text())
PARISH = 'Armenian Church of Columbus'
ORIGIN = os.environ.get('PUBLIC_SITE_ORIGIN', SITE['canonical_origin']).rstrip('/')
origin_parts = urlsplit(ORIGIN)
if origin_parts.scheme != 'https' or not origin_parts.netloc or origin_parts.path or origin_parts.query or origin_parts.fragment:
    raise ValueError('The canonical origin must be an HTTPS origin without a path, query, or fragment.')
INDEXABLE = os.environ.get('SITE_INDEXABLE', str(int(SITE['indexable']))) == '1'
PAGE_URLS = []
EVENTS = sorted(DATA['events'], key=lambda event: event['date'])
STORIES = sorted(DATA['stories'], key=lambda story: story['date'], reverse=True)
LOCAL = ZoneInfo('America/New_York')
IMAGE_ALTS = {p['image'] + '.webp': p['alt'] for p in PHOTOS}
for story in STORIES:
    IMAGE_ALTS[story['image']] = story['alt']
    IMAGE_ALTS.update({p['image']: p['alt'] for p in story.get('gallery', [])})
IMAGE_ALTS['worship-nave.webp'] = 'The Armenian Church of Columbus congregation gathered for worship at St. James.'
ICONS = {
    'pin': '<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.7"/>',
    'heart': '<path d="M20.8 4.7a5.1 5.1 0 0 0-7.2 0L12 6.2l-1.6-1.5a5.1 5.1 0 1 0-7.2 7.2L12 21l8.8-9.1a5.1 5.1 0 0 0 0-7.2Z"/>',
    'calendar': '<rect x="3.5" y="5.5" width="17" height="15.5" rx="1.7"/><path d="M7.5 3v5m9-5v5m-13 3h17"/>',
    'mail': '<rect x="2.5" y="4.5" width="19" height="15" rx="1.7"/><path d="m3 6 9 7 9-7"/>',
    'menu': '<path d="M3 6.5h18M3 12h18M3 17.5h18"/>',
    'photo': '<rect x="3" y="3" width="18" height="18" rx="1.8"/><circle cx="9" cy="9" r="1.7"/><path d="m5 19 5-5 3 2 3-5 4 6"/>',
}
def icon(name):
    return f'<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'

def a(url, label, cls='', symbol=''):
    return f'<a href="{escape(url, quote=True)}" class="{cls}">{icon(symbol) if symbol else ""}{label}</a>'

def mail(subject):
    return 'mailto:' + DATA['email'] + '?subject=' + quote(subject)

def brand():
    return '<a class="brand" href="/" aria-label="Armenian Church of Columbus home"><img src="/assets/parish-cross.svg" alt="" width="41" height="52"><span>Armenian Church<small>of Columbus</small></span></a>'

def nav(active, section_only=False):
    items = [('visit','Visit &amp; events'),('parish-life','Parish life'),('journal','Journal'),('photos','Photos'),('contact','Contact')]
    current = 'location' if section_only else 'page'
    links = ''.join(f'<a href="/{slug}/"'+(f' aria-current="{current}"' if slug==active else '')+f'>{label}</a>' for slug,label in items)
    give = '<a href="/give/" class="give-link"'+(' aria-current="page"' if active=='give' else '')+'>'+icon('heart')+'Donate</a>'
    return f'<header class="mast"><div class="wrap mast-inner">{brand()}<button class="menu-toggle" type="button" aria-controls="main-nav" aria-expanded="false">{icon("menu")}Menu</button><nav id="main-nav" aria-label="Main navigation">{links}{a(DATA["subscribe"],"Sign up for the newsletter","mobile-subscribe")}{give}</nav></div></header>'

def actions(*items):
    return '<div class="actions">'+''.join(items)+'</div>'

def newsletter():
    return f'<aside class="mailband"><div class="wrap mail-inner"><div class="mail-copy"><span class="mail-icon">{icon("mail")}</span><div><h2>Parish newsletter</h2><p>Service dates, family gatherings, and news from Central Ohio.</p></div></div>{actions(a(DATA["subscribe"],"Subscribe by email","btn light"),a(DATA["facebook"],"Follow on Facebook","hero-link"))}</div></aside>'

def footer():
    return f'<footer><div class="wrap foot"><div>{brand()}<p>A mission parish of the Eastern Diocese<br>of the Armenian Church of America.</p></div><div><span class="foot-head">Community</span>{a("/visit/","Visit &amp; events")}{a("/parish-life/","Parish life")}{a("/journal/","Parish journal")}{a("/photos/","Parish photo album")}{a("/history/","Community history")}</div><div><span class="foot-head">Connect</span>{a("/contact/","Contact the parish")}{a("/contact/#directory","Family directory updates")}{a(DATA["facebook"],"Facebook")}{a("/give/","Giving")}</div><div><span class="foot-head">Our church</span>{a(DATA["diocese"],"Eastern Diocese")}{a(DATA["diocesan_parishes"],"Diocesan parish directory")}{a(DATA["parish_archive"],"St. Gregory of Narek")}</div></div><div class="wrap foot-base"><span>© 2026 Armenian Church of Columbus</span>{a("/privacy/","Privacy, photo permissions &amp; terms","text-link")}</div></footer>'

def portable_page_links(markup, path):
    """Make navigation work on a custom domain and below a Pages project path."""
    if path == '404':
        # A missing URL may have any depth. This Pages address also redirects
        # to the custom domain after it is connected in the repository settings.
        prefix = 'https://aceralley.github.io/columbus-armenian-parish/'
    else:
        depth = len(Path(path).parts)
        prefix = '../' * depth if depth else './'

    def asset_candidates(match):
        candidates = match[1].split(', ')
        return 'srcset="' + ', '.join(
            prefix + value[1:] if value.startswith('/') else value
            for value in candidates
        ) + '"'

    markup = re.sub(r'(?P<attribute>\b(?:src|href)=")/(?!/)',
                    lambda match: match['attribute'] + prefix, markup)
    return re.sub(r'\bsrcset="([^"]+)"', asset_candidates, markup)


def page(path, title, description, active, body, home=False, share='worship-nave.webp', noindex=False):
    headtitle = f'{PARISH} · Central Ohio' if home else f'{title} · {PARISH}'
    meta = escape(description,quote=True)
    url = ORIGIN + '/' + (path.strip('/') + '/' if path else '')
    if not noindex:
        PAGE_URLS.append(url)
    robots = 'index,follow' if INDEXABLE and not noindex else 'noindex,follow'
    canonical = f'<link rel="canonical" href="{escape(url,quote=True)}">' if not noindex else ''
    parish_id, website_id = ORIGIN + '/#parish', ORIGIN + '/#website'
    image_url = ORIGIN + '/assets/' + share
    image_size = IMAGE_DIMENSIONS[share]
    image_alt = escape(IMAGE_ALTS[share], quote=True)
    entity = {'@type': 'WebPage', '@id':url + '#page', 'name': PARISH if home else title, 'description':description, 'url':url,
              'inLanguage':'en-US', 'isPartOf':{'@id':website_id}, 'about':{'@id':parish_id}}
    graph = [entity]
    if path.startswith('journal/'):
        story = next(s for s in STORIES if path == 'journal/' + s['slug'])
        story_entity = {'@type':'Article', '@id':url+'#article', 'headline':title, 'description':description,
                        'image':{'@type':'ImageObject','url':image_url,**image_size}, 'inLanguage':'en-US',
                        'mainEntityOfPage':{'@id':entity['@id']}, 'articleSection':story['category'],
                        'publisher':{'@type':'Organization','@id':parish_id,'name':PARISH,'url':ORIGIN+'/'}}
        # Event dates are not publication dates. Emit these fields only when recorded explicitly.
        for source, target in [('published_at','datePublished'), ('modified_at','dateModified')]:
            if story.get(source):
                story_entity[target] = story[source]
        graph.append(story_entity)
    if home:
        graph.extend([
            {'@type':'WebSite','@id':website_id,'name':PARISH,'url':ORIGIN+'/', 'inLanguage':'en-US','publisher':{'@id':parish_id}},
            {'@type':'Organization','@id':parish_id,'name':PARISH,'url':ORIGIN+'/', 'logo':ORIGIN+'/assets/apple-touch-icon.png',
             'description':'A mission parish of the Eastern Diocese of the Armenian Church of America, serving Columbus and Central Ohio.',
             'areaServed':'Central Ohio','sameAs':[DATA['facebook']],'email':DATA['email'],
             'parentOrganization':{'@type':'Organization','name':'Eastern Diocese of the Armenian Church of America','url':DATA['diocese']},
             'location':{'@type':'Place','name':'St. James Episcopal Church — usual worship location',
                         'address':{'@type':'PostalAddress','streetAddress':'3400 Calumet Street','addressLocality':'Columbus',
                                    'addressRegion':'OH','postalCode':'43214','addressCountry':'US'}}}
        ])
    structured = json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<',r'\u003c')
    def linked_image(match):
        tag = match['image']
        asset = re.search(r'src="([^"]+)"', tag)[1]
        alt = re.search(r'alt="([^"]*)"', tag)[1]
        return f'{match["parent"]}<a data-photo href="{asset}" aria-label="Enlarge photo. {alt}">{tag}</a>'

    body = re.sub(r'(?P<parent><figure[^>]*>|<div class="hero-photo">|<div class="wrap history-feature">)(?P<image><img [^>]+>)', linked_image, body)
    if 'data-photo' in body:
        body += PHOTO_VIEWER
    markup = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(headtitle)}</title><meta name="description" content="{meta}"><meta name="theme-color" content="#4c252e">
<meta name="robots" content="{robots}">{canonical}<meta property="og:url" content="{url}"><meta property="og:site_name" content="{PARISH}"><meta property="og:title" content="{escape(headtitle,quote=True)}"><meta property="og:description" content="{meta}"><meta property="og:type" content="{'article' if path.startswith('journal/') else 'website'}"><meta property="og:locale" content="en_US"><meta property="og:image" content="{image_url}"><meta property="og:image:type" content="image/webp"><meta property="og:image:width" content="{image_size['width']}"><meta property="og:image:height" content="{image_size['height']}"><meta property="og:image:alt" content="{image_alt}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(headtitle,quote=True)}"><meta name="twitter:description" content="{meta}"><meta name="twitter:image" content="{image_url}"><meta name="twitter:image:alt" content="{image_alt}"><script type="application/ld+json">{structured}</script>
<link rel="icon" href="/assets/favicon.png" type="image/png" sizes="96x96"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml" sizes="any"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" sizes="180x180"><link rel="preload" href="/assets/serif.woff" as="font" type="font/woff" crossorigin><link rel="stylesheet" href="/site.css"><script src="/site.js" defer></script></head>
<body><a href="#main" class="skip">Skip to content</a>{nav(active, bool(active) and path != active)}<main id="main" tabindex="-1">{body}</main>{newsletter()}{footer()}</body></html>'''
    def image_dimensions(match):
        tag = match.group(0)
        src = re.search(r'src="/assets/([^"]+)"', tag)
        if not src or src.group(1) not in IMAGE_DIMENSIONS:
            return tag
        size = IMAGE_DIMENSIONS[src.group(1)]
        tag = re.sub(r'\s(?:width|height)="[^"]*"', '', tag)
        return tag[:-1] + f' width="{size["width"]}" height="{size["height"]}">'
    markup = re.sub(r'<img\b[^>]*>', image_dimensions, markup)
    folder=DIST/path
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'index.html').write_text(portable_page_links(markup, path))

def display_date(value,weekday=False):
    return date.fromisoformat(value).strftime('%A, %B %-d, %Y' if weekday else '%B %-d, %Y')

def event_panel(event, detail):
    when = date.fromisoformat(event['date'])
    place = ' · '.join(x for x in (event.get('time') and ' '.join([datetime.strptime(event['time'],'%H:%M').strftime('%-I:%M %p'),'Eastern']),event.get('venue')) if x)
    missing = []
    if not event.get('time'): missing.append('time')
    if not event.get('venue'): missing.append('location')
    pending = (' and '.join(missing) + ' to follow').capitalize() if missing else ''
    status = ' · '.join(part for part in (place, pending) if part)
    title, eid = escape(event['title']), escape(event['id'],quote=True)
    details = (f'<p>{escape(event["description"])}</p>'+actions(a(f'/calendar/{eid}.ics','Save the date','text-link','calendar'),'' if event['source'] == DATA['directions'] else a(event['source'],event.get('source_label','Parish announcement'),'text-link'))) if detail else a('/visit/#gatherings','Event details','btn outline')
    layout = 'detail' if detail else 'compact'
    kicker = 'Upcoming gathering' if detail else 'Next gathering'
    return f'<div class="event-inner {layout}" data-gathering="{when.isoformat()}"><div class="date-tile" aria-hidden="true"><span>{when.strftime("%b")}</span><strong>{when.day}</strong></div><div class="event-text"><p class="label">{kicker}</p><h2>{title}</h2><p class="event-meta"><time datetime="{when}">{display_date(event["date"],True)}</time><span>{escape(status)}</span></p></div><div class="event-more">{details}</div></div>'

def calendar(detail=False):
    fallback = '<div class="empty-event"><div><p class="label">Upcoming gatherings</p><h2>Watch for the next parish date</h2><p>We share service dates and family events in the parish newsletter.</p></div>'+a(DATA['subscribe'],'Get parish dates','btn outline')+'</div>'
    upcoming=[e for e in EVENTS if date.fromisoformat(e['date'])>=datetime.now(LOCAL).date()]
    items = upcoming
    return '<section id="gatherings" class="eventband" aria-label="Upcoming gatherings"><div class="wrap">'+''.join(event_panel(e,detail) for e in items)+f'<div class="event-fallback"{" hidden" if items else ""}>{fallback}</div></div></section>'

def credit_line(photo):
    if photo.get('courtesy'):
        return 'Photo courtesy of ' + photo['courtesy'] + '.'
    if photo.get('credit'):
        return 'Photograph © ' + photo['credit'] + '.'
    return ''

def cover_photo(story, css):
    thumb = story.get('thumbnail', story['image'])
    photo = next((p for p in story.get('gallery', []) if p['image'] == Path(thumb).name), story)
    alt = escape(photo['alt'], quote=True)
    caption = escape(photo['caption'], quote=True)
    credit = escape(credit_line(photo), quote=True)
    return (f'<a class="{css}" data-photo href="/assets/{photo["image"]}" aria-label="Enlarge photo. {alt}" '
            f'data-caption="{caption}" data-credit="{credit}"><img src="/assets/{thumb}" alt="{alt}" loading="lazy"></a>')

def card(story, heading='h3'):
    u='/journal/'+story['slug']+'/'
    return f'<article class="story-card">{cover_photo(story, "story-image")}<a class="story-link" href="{u}"><div class="story-meta"><span>{escape(story["category"])}</span><i aria-hidden="true"></i><time datetime="{story["date"]}">{display_date(story["date"])}</time></div><{heading}>{escape(story["title"])}</{heading}></a><p>{escape(story["summary"])}</p></article>'

def intro(kicker,title,desc):
    return f'<section class="intro"><div class="wrap"><p class="label"><span class="dash"></span>{kicker}</p><h1>{title}</h1><p class="lead">{desc}</p></div></section>'

photo_notice = '<p class="photo-permissions">Photo reuse requires <a href="/privacy/#photo-permissions">written permission</a>, except where permitted by law. Sharing a link to this page is welcome.</p>'

PHOTO_VIEWER = """
<dialog class="photo-viewer" aria-label="Photo viewer">
  <div class="viewer-top"><span class="viewer-count" aria-live="polite" aria-atomic="true"></span>
    <button type="button" class="viewer-close" autofocus>Close <span aria-hidden="true">×</span></button></div>
  <div class="viewer-stage">
    <button type="button" class="photo-step previous" aria-label="Previous photo">‹</button>
    <img class="viewer-image" alt="">
    <button type="button" class="photo-step next" aria-label="Next photo">›</button>
  </div>
  <div class="viewer-text" aria-live="polite" aria-atomic="true"></div>
</dialog><script src="/photos/album.js" defer></script>"""

def photo_album():
    photos = list(PHOTOS)
    photos.sort(key=lambda photo: photo['date'])
    years = {}
    figures = []
    for photo in photos:
        year = photo['date'][:4]
        filename = photo['image'] + '.webp'
        source = '/assets/' + filename
        preview = '/assets/photo-previews/' + filename
        for path in (source, preview):
            if not (DIST / path.lstrip('/')).is_file():
                raise FileNotFoundError(path)
        title = escape(photo['title'])
        alt = escape(photo['alt'], quote=True)
        credit = ''
        if credit_line(photo):
            credit = f'<small class="photo-credit">{escape(credit_line(photo))}</small>'
        years.setdefault(year, photo['image'])
        loading = 'eager' if not figures else 'lazy'
        figures.append(f'''<figure class="album-photo" id="{photo['image']}">
          <a class="photo-open" data-photo href="{source}" aria-label="View full size. {alt}">
            <img src="{preview}" width="{photo['width']}" height="{photo['height']}" alt="{alt}" loading="{loading}">
          </a>
          <figcaption>
            <time datetime="{photo['date']}">{display_date(photo['date'])}</time>
            <h2>{title}</h2>
            <p>{escape(photo['caption'])}</p>{credit}
          </figcaption>
        </figure>''')
    for story in sorted((s for s in STORIES if s.get('gallery')), key=lambda s: s['date']):
        year = story['date'][:4]
        anchor = story['slug']
        years.setdefault(year, anchor)
        figures.append(f'<figure class="album-photo" id="{anchor}">{cover_photo(story, "photo-open")}<figcaption><time datetime="{story["date"]}">{display_date(story["date"])}</time><h2>{escape(story["title"])}</h2>{a("/journal/"+anchor+"/#photographs", "View all "+str(len(story["gallery"]))+" photographs", "text-link")}</figcaption></figure>')
    jumps = ''.join(a('#' + anchor, year) for year, anchor in years.items())
    return (
        intro('Armenian Church of Columbus', 'Parish photo album',
              'Christmas pageants, Easter egg hunts, and meals around the parish table. These photographs are part of our community’s shared memory.')
        + f'''<div class="wrap">
          <div class="album-tools"><nav class="album-years" aria-label="Jump to a year in the photo album"><span>Jump to a year</span>{jumps}</nav><p>Select a photo to enlarge it.</p>{photo_notice}</div>
          <div class="album-grid">{''.join(figures)}</div>
          <section class="album-contribute"><h2>Add to our parish album</h2>
            <p>If you recognize someone in a photograph or have a parish memory of your own, we’d love to hear from you.</p>
            {a(mail('A photograph or memory for the parish album'), 'Share a photograph or a memory', 'text-link', 'mail')}
          </section>
        </div>
'''
    )

def faq(q,body):
    return f'<details><summary>{q}</summary><div>{body}</div></details>'

def article(s):
    if s.get('gallery'):
        figures = []
        links = []
        for number, photo in enumerate(s['gallery'], 1):
            asset = '/assets/' + photo['image']
            alt = escape(photo['alt'], quote=True)
            loading = 'eager' if number == 1 else 'lazy'
            credit = f'<small class="photo-credit">{escape(credit_line(photo))}</small>' if credit_line(photo) else ''
            figures.append(f'<figure id="photo-{number}"><a data-photo href="{asset}" aria-label="Enlarge photo {number}. {alt}"><img src="{asset}" srcset="/assets/photo-previews/{photo["image"]} {min(720, round(800 * photo["width"] / photo["height"]))}w, {asset} {photo["width"]}w" sizes="(max-width: 880px) 95vw, 848px" alt="{alt}" width="{photo["width"]}" height="{photo["height"]}" loading="{loading}"></a><figcaption>{escape(photo["caption"])}{credit}</figcaption></figure>')
            links.append(f'<a href="#photo-{number}" aria-label="Show photo {number}">{number}</a>')
        gallery = f'<section id="photographs" class="event-gallery" aria-label="Event photographs"><div class="event-strip" tabindex="0" aria-label="Scrollable photographs">{"".join(figures)}</div><nav aria-label="Choose a photograph"><span>Photos</span>{"".join(links)}</nav>{photo_notice}</section>'
        paragraphs = ''.join('<p>' + escape(p) + '</p>' for p in s['paragraphs'])
        return f'<article class="article"><div class="wrap"><a class="crumb" href="/journal/">Parish journal</a><div class="article-top"><p class="label">{escape(s["category"])}</p><h1>{escape(s["title"])}</h1><p><time datetime="{s["date"]}">{display_date(s["date"])}</time></p></div>{gallery}<div class="prose">{paragraphs}</div></div></article>'
    extra=a(s['album'],'View the photo album','btn primary','photo') if s['album'] else ''
    return f'''<article class="article"><div class="wrap"><a class="crumb" href="/journal/">Parish journal</a><div class="article-top"><p class="label">{escape(s['category'])}</p><h1>{escape(s['title'])}</h1><p><time datetime="{s['date']}">{display_date(s['date'])}</time></p></div><figure class="article-fig"><img src="/assets/{s['image']}" alt="{escape(s['alt'],quote=True)}"><figcaption>{escape(s['caption'])}</figcaption></figure><div class="prose">{photo_notice}</div><div class="prose">{''.join('<p>'+escape(p)+'</p>' for p in s['paragraphs'])}{actions(extra,a(s['source'],s['source_label'],'text-link'))}</div></div></article>'''

hero=f'''<section class="hero"><div class="hero-photo"><img src="/assets/worship-nave.webp" width="867" height="684" fetchpriority="high" alt="Our congregation gathered for the Divine Liturgy at St. James in Clintonville."><span class="hero-caption">{icon("pin")}St. James Episcopal Church · Clintonville</span></div><div class="wrap"><div class="hero-copy"><p class="welcome"><span class="dash"></span><span lang="hy">Բարի գալուստ</span><span class="welcome-rule"></span>Welcome</p><h1>An Armenian home<br><em>in Central Ohio.</em></h1><p class="hero-summary">Everyone is welcome to worship with us. We gather at St. James Episcopal Church in Clintonville for Badarak, the Armenian Divine Liturgy.</p>{actions(a('/visit/','Plan your visit','btn light','pin'),a('/give/','Donate','btn light','heart'),a('#gatherings','Upcoming gatherings','hero-link'))}</div></div></section>'''
home_journal='<section class="wrap home-journal"><div class="section-head"><div><p class="label"><span class="dash"></span>Stories &amp; photographs</p><h2>The parish journal</h2></div>'+a('/journal/','View all stories','text-link')+'</div><div class="cards">'+''.join(card(s) for s in STORIES[:3])+'</div></section>'
home_life=f'''<section class="life-promo"><div class="wrap history-feature"><img class="memorial-portrait" src="/assets/khachkar-april-24-2025.webp" width="1152" height="1536" alt="Flowers at the foot of the carved Armenian cross-stone in the garden at St. James." loading="lazy"><div><p class="label"><span class="dash"></span>Our parish</p><h2>Roots in Central Ohio</h2><p>In the garden at St. James stands a <i>khachkar</i>, a carved cross-stone brought here from Armenia. It is one place where our community gathers to remember.</p>{actions(a('/history/','Explore our community’s history','text-link'),a('/photos/','Browse parish photos','text-link'))}</div></div></section>'''
page('',PARISH,'Find the next Armenian parish gathering, plan a visit to St. James in Clintonville, and explore Armenian faith and community life in Central Ohio.','',hero+calendar()+home_journal+home_life,True)

visit=intro('Worship &amp; gatherings','Plan your visit','We usually celebrate Badarak, the Armenian Divine Liturgy, one Saturday a month at St. James Episcopal Church in Clintonville. Everyone is welcome, whether you grew up in the Armenian Church or are visiting for the first time.')+calendar(True)
visit+=f'''<section class="wrap split visit-place" id="worship"><div><p class="label"><span class="dash"></span>Where we worship</p><h2>St. James Episcopal Church</h2><address>3400 Calumet Street<br>Columbus, OH 43214</address>{actions(a(DATA["directions"],"Get directions","btn primary","pin"))}<h3>Stay for dinner</h3><p>Join us for a potluck dinner after every Badarak. Bring a favorite dish if you’d like, or just come and eat with us. There’s plenty for everyone.</p></div><figure><img src="/assets/worship-nave.webp" width="867" height="684" alt="The aisle and altar inside St. James Episcopal Church."><figcaption>Inside St. James in Clintonville.</figcaption></figure></section>'''
visit+='<section class="questions wrap"><h2>Before you come</h2>'+faq('What is Badarak?',f'<p>Badarak is our Divine Liturgy. The congregation gathers for Scripture, hymns, prayer, and Holy Communion. If the service is new to you, you can follow along at your own pace.</p>'+a(DATA['liturgy'],'A guide from the Eastern Diocese','text-link'))+faq('Can I bring my children?',f'<p>Yes. Children are welcome at worship. On church school days, Dr. Luiza Balabanyan teaches Armenian letters and Christian traditions downstairs at St. James.</p>')+faq('Whom can I ask about a baptism or another service?',f'<p>The Mission Parish Council can put you in touch with our visiting priest, Fr. Hratch Sargsyan.</p>'+a(mail('Pastoral or sacramental inquiry'),'Contact the parish','text-link'))+'</section>'
page('visit','Visit & events','Upcoming events, directions to St. James Episcopal Church, and answers for first-time visitors and families.','visit',visit)

life=intro('The Columbus mission parish','Parish life','When we gather for Badarak at St. James, longtime parishioners and first-time visitors worship side by side. After every parish gathering, we share a potluck dinner. Everyone is welcome at the table.')
life+=f'''<section class="wrap split content-split"><div><h2>Worship and fellowship</h2><p>Our visiting priest, Fr. Hratch Sargsyan of St. Gregory of Narek Armenian Church, celebrates Badarak with us. St. James Episcopal Church welcomes our mission parish in Clintonville.</p>{a('/visit/','Find a gathering','text-link')}</div><figure><img src="/assets/worship-nave.webp" alt="The parish gathered in the sanctuary at St. James."><figcaption>Badarak at St. James.</figcaption></figure></section>
<section class="tinted"><div class="wrap twin"><div><p class="label">For families</p><h2>Children’s church school</h2><p>Downstairs at St. James, Dr. Luiza Balabanyan introduces children to Armenian letters, the feasts of the Church, and the stories behind them.</p>{a(mail('Children’s church school'),'Ask about church school','text-link')}</div><div><p class="label">Around the table</p><h2>Picnics, music, and meals</h2><p>Families gather in August for the Blessing of the Grapes and a picnic. The parish journal brings together photographs and stories of Armenian music, worship, and family celebrations in Central Ohio.</p>{a('/journal/','Browse the parish journal','text-link')}</div></div></section>
<section class="wrap twin"><div><h2>Our community’s history</h2><p>Generations of Armenian families have gathered in Central Ohio. Read how the mission parish began and how we came to worship at St. James.</p>{actions(a('/history/','Read our parish history','text-link'),a('/photos/','Browse the photo album','text-link'))}</div><div><h2>Our wider church</h2><p>The Eastern Diocese of the Armenian Church of America recognizes us as the Columbus Mission Parish. We worship at St. James while we work toward a permanent Armenian church home.</p>{a('/contact/#council','Meet the Mission Parish Council','text-link')}{actions(a(DATA['diocese'],'Eastern Diocese','text-link'),a(DATA['parish_archive'],'St. Gregory’s Columbus archive','text-link'))}</div></section>'''
page('parish-life','Parish life','Meet the Columbus mission parish, its visiting priest, children’s church school, and its cultural and family gatherings.','parish-life',life)

journal=intro('Central Ohio','The parish journal','Stories and photo albums from feast days, family tables, and Armenian cultural life in and around Columbus.')+'<section aria-label="Journal stories" class="wrap journal-list">'+a('/photos/','Browse the parish photo album','text-link album-journal-link','photo')+'<div class="cards">'+''.join(card(s,'h2') for s in STORIES)+'</div></section>'
page('journal','Parish journal','Read illustrated stories about Armenian worship, family gatherings, music, and traditions in Central Ohio.','journal',journal)
page('photos', 'Parish photo album', 'Photographs of the Columbus Armenian community at worship, at the table, and in the garden at St. James.',
     'photos', photo_album(), share='church-school-pageant-2018.webp')
for story in STORIES:
    page('journal/'+story['slug'],story['title'],story['summary'],'journal',article(story),share=story['image'])

history=intro('Armenian Church of Columbus','Our parish history','Long before we had a parish in Columbus, Armenian families found one another at work, at school, and around the picnic table.')
history+=f'''<section class="wrap reading-sec"><h2>Finding one another in Ohio</h2><p>In 1891, the Rev. Sarkis Stephen Yenovkian, an Armenian pastor from Marash, graduated from Ohio Wesleyan University in Delaware. By the early 1900s, Armenian families were raising children in Columbus. Hacher Portukalian mended rugs on Oak Street, where he and his wife Janet raised their daughter Mary. In 1910, Keteon and Isabel Menendian settled here and started a rug business that passed from father to son.</p><p>For many years, a newcomer’s introduction to the Armenian community might come at a summer picnic. Onnig Tchobanyan remembered students and young professionals gathering for meals, giving talks on Armenian history, and sharing Armenian food at the city’s international festival. When the 1988 earthquake struck Armenia, Columbus families welcomed injured children who came here for treatment. In the years that followed, Armenians fleeing violence in Azerbaijan and families arriving from Armenia found a home in Central Ohio.</p><h2>A church takes shape</h2><p>Visiting clergy brought families together for Badarak, the Armenian Divine Liturgy. In 1993, Deacon Simeon Odabashian came to Columbus for a wedding and met with local Armenians who hoped to form a parish. The following summer, seminarians came to pray with them. By the mid-1990s, Columbus had a mission parish under the Eastern Diocese of the Armenian Church of America.</p><p>The congregation gathered at St. John’s Episcopal Church in Worthington, and Anna Karayan helped establish a church school in Columbus. In 1998, St. James Episcopal Church welcomed the parish to Clintonville. Families have brought their children there for baptism, celebrated marriages, and gathered to remember loved ones ever since.</p></section>
<section class="wrap split content-split"><figure class="memorial-portrait"><img src="/assets/khachkar-april-24-2025.webp" width="1152" height="1536" alt="Flowers at the foot of the carved Armenian cross-stone in the garden at St. James." loading="lazy"><figcaption>The khachkar at St. James on Armenian Genocide Remembrance Day, April 24, 2025. Photograph by Vahagn Zakaryan.</figcaption></figure><div><h2>A place to remember</h2><p>In the autumn of 2005, parishioners dedicated a six-foot <i>khachkar</i>, or cross-stone, in the garden behind St. James. Carved from Armenian stone and brought to Columbus in memory of the Hajinazarian and Koroukian families, it is where we gather each April to honor the Holy Martyrs of the Armenian Genocide.</p><p>At one such gathering, Dr. Hagop Mekhjian spoke about growing up in Aleppo as the son of two Armenians orphaned by the Genocide. Sarah Khatcherian Milo sang <i>Groong</i>, an Armenian song in which someone far from home asks a crane for news. Children stood beside their parents and grandparents to listen.</p></div></section>
<section class="tinted"><div class="wrap split content-split"><div><h2>Passing the faith to our children</h2><p>Onnig and Margaret Tchobanyan were among the families who kept parish life going year after year. In 2008 their son Aram sang at a benefit for a future community center. Arpi Roach, who still plays the organ at Badarak, wanted a place where the children could come for Sunday school.</p><p>Today Fr. Hratch Sargsyan travels from the Cleveland area to celebrate Badarak with us. Downstairs at St. James, Dr. Luiza Balabanyan helps children learn Armenian letters and the traditions of the Church. In August, families still gather for a picnic, and Fr. Hratch blesses the grapes. As we work toward a permanent Armenian church in Columbus, newcomers are welcome to join us at St. James and stay for the meal afterward.</p>{actions(a('/photos/','See the parish photo album','btn primary','photo'),a('/visit/','Plan your visit','text-link'),a(mail('A memory for the Columbus Armenian community history'),'Share a parish memory','text-link'))}</div><figure class="memorial-portrait"><img src="/assets/onnig-tchobanyan-bishop-mesrop-2024.webp" width="1152" height="1536" alt="Bishop Mesrop Parsamyan presents a certificate to Onnig Tchobanyan as Fr. Hratch Sargsyan looks on from the far right." loading="lazy"><figcaption>On April 13, 2024, Bishop Mesrop Parsamyan honored Onnig Tchobanyan for his years of service to the Columbus parish. Fr. Hratch Sargsyan stands at the far right.</figcaption></figure></div></section>'''
page('history','Our parish history','How Armenian families in Central Ohio came together to worship and built a mission parish in Columbus.','parish-life',history)

contact=intro('Mission Parish Council','Contact the parish','Have a question about the parish or an idea for a gathering? We’d love to hear from you.')
contact+=f'''<section class="wrap contact-grid"><div class="contact-main"><h2>Email the parish</h2><p>Email the Mission Parish Council about volunteering, church school, or arranging a baptism. For service dates and directions, see {a('/visit/','Visit &amp; events','text-link')}.</p>{a('mailto:'+DATA['email'],DATA['email'],'email-link')}<section id="council"><h2>Mission Parish Council</h2><p>Fr. Hratch Sargsyan presides over the Mission Parish Council. The council helps organize worship, parish gatherings, and the search for a permanent church home.</p><ul><li><strong>President</strong> · Harut Koulian</li><li><strong>Secretary</strong> · Vahagn Zakaryan</li><li>Tigran Safaryan</li><li>Marat Babahanyan</li><li>Samvel Nersisyan</li><li>Dr. Luiza Balabanyan</li><li>Adam Bdoyan</li><li>Arpi Roach</li></ul></section><h2 id="newsletter">Parish newsletter</h2><p>Our newsletter shares service dates and invitations. Follow our Facebook page for updates and photographs between gatherings.</p>{actions(a(DATA['subscribe'],'Subscribe by email','btn primary','mail'),a(DATA['facebook'],'Find us on Facebook','text-link'))}{a(DATA['archive'],'Read past newsletters','text-link past-issue')}</div><aside class="paper" id="directory"><p class="label">Community records</p><h2>Family directory</h2><p>If you’d like your household included in the parish directory, you can send us your details. The parish and diocese keep these records for their own use.</p>{a(DATA['registry'],'Add your household','btn outline')}<p>To correct an existing entry or ask about a printed copy, write to the council.</p>{a(mail('Family directory correction or inquiry'),'Contact the directory editor','text-link')}</aside></section>'''
page('contact','Contact','Reach the Mission Parish Council, subscribe to announcements, volunteer, or send a private directory update.','contact',contact)

give=intro('Support the parish','Give to the parish','Give online or bring your gift to a parish gathering.')
checkout=a(DATA['donately'],'Give through Donately','btn primary','heart') if DATA['donately'] else a(mail('Giving to the Armenian Church of Columbus'),'Request giving instructions','btn primary','mail')
detail='Through Donately, you can give once or monthly by credit card or bank account.' if DATA['donately'] else 'For an online or recurring gift, email the Mission Parish Council for current Donately instructions.'
give+=f'''<section class="wrap split giving"><div><h2>Make a gift</h2><p>Your gifts support worship, church school, and the search for a permanent home.</p><p>{detail} Cash and checks are welcome at parish gatherings.</p><p>Donations to the Armenian Church of Columbus are tax-deductible to the extent permitted by law.</p>{checkout}<p class="note">Trouble opening the form or managing a monthly gift? {a(mail('Parish giving question'),'Email the parish council','text-link')}.</p></div><div class="paper"><h2>A permanent church home</h2><p>Our community currently gathers at St. James in Clintonville. The parish continues to seek a permanent home for worship, education, and gatherings.</p><p>If you want your gift to support the building fund, mention that purpose when you write or give in person.</p>{a(mail('Building fund inquiry'),'Ask about the building fund','text-link')}</div></section>'''
page('give','Give','Support the Armenian Church of Columbus, ask about a recurring gift, or contribute to the search for a permanent church home.','give',give)

privacy = intro('About this website', 'Privacy, photo permissions &amp; terms of use',
                'How to ask permission to use parish materials, request a photo removal, or update information you have shared.')
privacy += f'''<section class="wrap reading-sec policy">
<h2 id="photo-permissions">Before you share a photograph</h2>
<p>You are welcome to view the photographs here and share a link to a parish page. Except where applicable law permits the use, including fair use, written permission from the copyright owner or an authorized representative is required before reproducing, distributing, adapting, or otherwise reusing a photograph. This includes reposting images or screenshots, sharing copies in group chats, printing copies, and using photographs in advertising or fundraising. Subject to the same legal exceptions, permission is also required for selling, licensing, or uploading photographs to an AI service.</p>
<p>The Mission Parish Council can help coordinate permission requests with the rights holder. Include the page link, identify the photograph or passage, and tell us where, how, and for how long you would like to use it. Please wait for written authorization from the rights holder or an authorized representative. Permission covers only the use described. A photo credit alone does not grant permission.</p>
{a(mail('Written permission request for website content'), 'Request written permission', 'text-link')}
<h2>Copyright and the people pictured</h2>
<p>The parish and its contributors retain their respective rights in original photographs, articles, artwork, and other materials. Please obtain written permission before reproducing, adapting, or distributing protected content, except where applicable law permits the use, including fair use. Historical facts and public-domain materials remain available for lawful use.</p>
<p>A photographer’s permission and a subject’s consent serve different purposes. Check with the council before using someone’s likeness in advertising or fundraising, and obtain any required consent from the person pictured or a child’s parent or legal guardian. Use of the parish name or logo to suggest sponsorship or endorsement requires separate written approval.</p>
<h2 id="photo-removal">Photo concerns, corrections, and removal</h2>
<p>If you appear in a photograph, are a parent or guardian of a child pictured, or believe your work was used without authorization, you may ask the council to review, correct, or remove it. Send the page link, a brief description that identifies the image, and a way to reply. For a child, a description of where they appear is enough for an initial request. Please omit sensitive personal details.</p>
{a(mail('Photo removal, rights concern or correction'), 'Contact the council about a photograph', 'text-link')}
<p>If you contribute a photograph, please identify the photographer and tell us what the parish has permission to publish. For new submissions featuring an identifiable child, please confirm permission from the child’s parent or guardian before sending the photograph for publication.</p>
<h2>Information you share with the parish</h2>
<p>When you email us, the council uses your contact information and message to respond to your request. Parish newsletter subscriptions are managed through Mailchimp, which processes subscriber information to send parish announcements and manage subscriptions. You can unsubscribe using the link in a newsletter. Subscriber details are not published on this website.</p>
<p>The household registry uses a separate Google Form for parish and diocesan records. Household addresses and telephone numbers from that directory are kept off this website. A parent or guardian may send updates for their household. To request a correction or removal of information you supplied, email {a(mail('Parish privacy request'), escape(DATA['email']))} and identify the record concerned.</p>
<h2>Donations and external services</h2>
<p>Online gifts open on Donately, and Donately and Stripe handle payment details. Please enter card information only on the donation form. The website host and outside services may process technical information such as an IP address when you visit. When you follow a link to a newsletter, form, social network, or external album, that provider’s own privacy policy and terms apply.</p>
<h2>Website information and limits of liability</h2>
<p>The parish provides this website for community information. Schedules, venues, and historical accounts may change as information becomes available. Please check the latest event announcement before traveling and let the council know of any error.</p>
<p>The parish provides the site as available, without a warranty of uninterrupted access or accuracy. To the extent permitted by law, the parish disclaims liability for indirect or consequential losses arising from use of the website or reliance on third-party content. These terms preserve rights and liabilities that applicable law does not allow anyone to waive.</p>
<h2>Photo credits</h2>
<p>Vahagn Zakaryan contributed photographs of parish life, the Thanksgiving gathering, and the Tigran the Great screening. A “courtesy of” credit identifies the person who supplied a photograph. Individual captions identify the photographer when known. Photographs obtained from parish newsletters and other sources remain the property of their respective copyright owners. Publication on this website does not transfer copyright to the parish.</p>
<p>Updated November 26, 2026.</p></section>'''
page('privacy', 'Privacy, photo permissions & terms of use', 'Parish privacy practices, written permission for photo and content reuse, removal requests, credits, and website terms.', '', privacy)


def ical_escape(v):
    return v.replace('\\','\\\\').replace('\n','\\n').replace(',','\\,').replace(';','\\;')

caldir=DIST/'calendar'
caldir.mkdir(exist_ok=True)
for event in EVENTS:
    day=date.fromisoformat(event['date'])
    if event.get('time'):
        start=datetime.fromisoformat(event['date']+'T'+event['time']).replace(tzinfo=LOCAL)
        dates=['DTSTART:'+start.astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')]
    else:
        dates=['DTSTART;VALUE=DATE:'+day.strftime('%Y%m%d'),'DTEND;VALUE=DATE:'+(day+timedelta(days=1)).strftime('%Y%m%d')]
    fields=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Armenian Church of Columbus//Gatherings//EN','CALSCALE:GREGORIAN','BEGIN:VEVENT','UID:'+event.get('calendar_uid',event['id'])+'@columbus.am','SEQUENCE:'+str(event.get('sequence',0)),'DTSTAMP:'+event['updated_utc'],*dates,'SUMMARY:'+ical_escape(event['title']+' — Armenian Church of Columbus'),'DESCRIPTION:'+ical_escape(event['description']),'URL:'+event['source'],'TRANSP:TRANSPARENT']
    if event.get('venue'):
        fields.append('LOCATION:'+ical_escape(event['venue']))
    fields+=['END:VEVENT','END:VCALENDAR']
    lines=[]
    for field in fields:
        line=''
        for char in field:
            if len((line+char).encode())>74: lines.append(line); line=' '
            line+=char
        lines.append(line)
    (caldir/(event['id']+'.ics')).write_bytes(('\r\n'.join(lines)+'\r\n').encode())
    if event.get('calendar_uid') and event['calendar_uid'] != event['id']:
        (caldir/(event['calendar_uid']+'.ics')).write_bytes((caldir/(event['id']+'.ics')).read_bytes())



page('404', 'Page not found', 'Find worship dates, parish stories, photographs, and contact information.', '',
     intro('Armenian Church of Columbus', 'This page could not be found', 'The link may have changed. You can return to the homepage or find the parish information below.')
     + '<section class="wrap reading-sec">' + actions(a('/', 'Go to the homepage', 'btn primary'), a('/visit/', 'Visit &amp; events', 'text-link'), a('/contact/', 'Contact the parish', 'text-link')) + '</section>',
     noindex=True)
(DIST/'404/index.html').replace(DIST/'404.html')
(DIST/'404').rmdir()

if INDEXABLE:
    sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for url in PAGE_URLS:
        ET.SubElement(ET.SubElement(sitemap,'url'),'loc').text = url
    ET.ElementTree(sitemap).write(DIST/'sitemap.xml', encoding='UTF-8', xml_declaration=True)
    (DIST/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n')
else:
    (DIST/'sitemap.xml').unlink(missing_ok=True)
    (DIST/'robots.txt').write_text('User-agent: *\nAllow: /\n')
