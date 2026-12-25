#!/usr/bin/env python3
"""Builds the Spare Autos static site into ../site from shared templates and the part list."""
import json, re, html, collections, datetime, os
from urllib.parse import quote, quote_plus
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drawings as DW

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)   # the website folder (this script lives in website/_build)
BASE = 'https://ronitchawla21.github.io/spare-autos-website/'   # change here when a custom domain is set up
VER = '12'
PHONE = '+91 98101 36444'
TEL = '+919810136444'
WA = '919810136444'
EMAIL = 'spareautos2025@gmail.com'
# Opening hours. If they are ever in doubt, set both to '' and the site says "Call before you visit". When set, e.g. HOURS = 'Mon–Sat, 10 am – 7 pm' and
# HOURS_SCHEMA = 'Mo-Sa 10:00-19:00', the hours appear in the header, footer, contact page and Google data.
HOURS = 'Mon–Sat, 10 am – 7 pm'      # confirmed by Ronit, 25 Dec 2026; same as the Google listing
HOURS_SCHEMA = 'Mo-Sa 10:00-19:00'
HOURS_TEXT = HOURS or 'Call before you visit'
# Web analytics: empty = nothing is loaded and nothing is counted.
#   GA4:         ANALYTICS = {'provider': 'ga4', 'id': 'G-XXXXXXX'}   (asks the visitor first; keep 'Enhanced measurement' OFF in Google Analytics)
#   GoatCounter: ANALYTICS = {'provider': 'goatcounter', 'id': 'yourcode'}   (no cookies)
ANALYTICS = {'provider': 'ga4', 'id': 'G-1KZM5PCX95'}   # property 'Spare Autos website' in the spareautos2025 Google account
GOOGLE_VERIFY = ''     # Search Console "HTML tag" code, only the content="..." part
BING_VERIFY = ''
DELHI_ADDR = ['KH. No. 1193, Front Portion, 1st Floor', 'Village Bhalswa', 'Delhi 110033']
MUMBAI_ADDR = ['Andheri East (MIDC)', 'Mumbai, Maharashtra']   # add the full street address when available
TODAY = datetime.date.today().isoformat()
e = html.escape

# ------------------------------------------------------------------ data
raw = json.load(open(os.path.join(HERE, 'parts.json')))
MAKE_MAP = {'mercedes': 'Mercedes-Benz', 'mercedes-benz': 'Mercedes-Benz', 'vw': 'Volkswagen', 'volkswagen': 'Volkswagen',
            'bmw': 'BMW', 'mini': 'Mini', 'audi': 'Audi', 'skoda': 'Skoda', 'seat': 'Seat', 'porsche': 'Porsche',
            'volvo': 'Volvo', 'land rover': 'Land Rover', 'jaguar': 'Jaguar', 'toyota': 'Toyota', 'ford': 'Ford'}
def makes_of(s):
    out = []
    for p in re.split(r'[/,]', s or ''):
        k = p.strip().lower()
        if k in MAKE_MAP and MAKE_MAP[k] not in out:
            out.append(MAKE_MAP[k])
    return out
def clean_desc(d, cat):
    d = (d or '').strip()
    if d.lower() in ('em', ''):
        d = {'Engine & mounts': 'Engine mount', 'Seals & gaskets': 'Seal', 'Filters': 'Filter', 'Brakes': 'Brake part', 'Suspension & steering': 'Suspension part'}[cat] if d.lower() != 'em' else 'Engine mount'
    d = re.sub(r'\bvag\b', 'VAG', d, flags=re.I)
    d = re.sub(r'\bcs seal\b', 'Crankshaft seal', d, flags=re.I)
    return d[0].upper() + d[1:]
BAD_FITS = {'application', 'ask for fitment', 'brake pad set', 'brake disc', ''}
CODE_RX = re.compile(r'^(?:(FR|RR|FRONT|REAR)[\s\-]+)?(BP|BD)(?:[\s\-]+(FR|RR))?[\s\-]*', re.I)
def clean_fits(fits, makes):
    pos = ''
    m = CODE_RX.match(fits)
    if m:
        side = (m.group(1) or m.group(3) or '').upper()
        pos = {'FR': 'Front', 'FRONT': 'Front', 'RR': 'Rear', 'REAR': 'Rear'}.get(side, '')
        fits = fits[m.end():]
    m2 = re.match(r'^(FRONT|REAR)\s+', fits, re.I)
    if m2: pos = m2.group(1).title(); fits = fits[m2.end():]
    fits = re.sub(r'\b(FR|RR) DISC\b\s*', '', fits).strip(' -,')
    if fits.lower() in {x.lower() for x in makes} | {'mb', 'merc', 'bmw', 'audi', 'volvo'}:
        fits = ''
    return fits, pos
parts = []
for r in raw:
    mk = makes_of(r['make'])
    cat, desc, fits = r['cat'], r['desc'], r['fits'].strip()
    if not desc.strip() and fits.lower().startswith('sensor, engine oil level'):
        desc, fits, cat = 'Engine oil level sensor', fits[len('sensor, engine oil level'):].strip(), 'Engine & mounts'
    if not desc.strip() and fits.lower() == 'brake pad set':
        desc = 'Brake pad set'
    desc = re.sub(r'\bshocker mtg\b', 'Shock absorber mount', desc, flags=re.I)
    desc = re.sub(r'\bmtg\b', 'mounting', desc, flags=re.I)
    if fits.lower() in BAD_FITS or fits.lower() == desc.lower():
        fits = ''
    if fits.lower() == 'vag':
        fits = 'VAG group (Audi, VW, Skoda, Seat)'
        if not mk: mk = ['Audi', 'Volkswagen', 'Skoda', 'Seat']
    fits, pos2 = clean_fits(fits, mk)
    pos = r['pos'] or pos2
    parts.append({'pn': r['pn'], 'brand': r['brand'], 'desc': clean_desc(desc, cat), 'pos': pos, 'cat': cat,
                  'makes': mk, 'fits': fits, 'oe': r['oe'], 'stock': r['avail'] == 'Stocked line'})
N = len(parts)
N_STOCK = sum(p['stock'] for p in parts)
ALL_MAKES = ['Mercedes-Benz', 'BMW', 'Mini', 'Audi', 'Volkswagen', 'Skoda', 'Seat', 'Porsche', 'Volvo', 'Land Rover', 'Jaguar', 'Toyota', 'Ford']
MAKES_USED = [m for m in ALL_MAKES if any(m in p['makes'] for p in parts)]
by_cat = collections.defaultdict(list)
for p in parts: by_cat[p['cat']].append(p)
by_brand = collections.defaultdict(list)
for p in parts: by_brand[p['brand']].append(p)

os.makedirs(OUT + '/data', exist_ok=True)
with open(OUT + '/data/parts.js', 'w') as f:
    rows = [[p['pn'], p['brand'], p['desc'] + (' (' + p['pos'].lower() + ')' if p['pos'] else ''), p['cat'], ' / '.join(p['makes']), p['fits'], p['oe'], 1 if p['stock'] else 0] for p in parts]
    f.write('/* Spare Autos part list, Sep 2026 edition. No prices. Row: [part no, brand, description, group, make, fits, OE refs, usually stocked] */\n')
    f.write('window.SA_PARTS=' + json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + ';\n')

# ------------------------------------------------------------------ site structure
GROUPS = [
    dict(slug='brakes', name='Brakes', cat='Brakes', img='brakes.webp', img2='rotor.webp', num='01',
         short='Pads, discs and wheel-speed sensors for front and rear axles.',
         intro='Brakes are our biggest range: OE-grade pad sets, discs and wheel-speed sensors from Textar, ATE and Hella, imported direct or bought through the brands\' official India channels.',
         types=[('Brake pad sets', r'pad'), ('Brake discs', r'disc'), ('Wheel-speed and wear sensors', r'sensor|wheel speed'), ('Other brake parts', r'.')],
         note='Zimmermann discs are available on request.'),
    dict(slug='filters', name='Filters', cat='Filters', img='filters.webp', img2='service.webp', num='02',
         short='Oil, air, cabin and fuel filters for every service interval.',
         intro='Service filters that workshops reorder every week: MANN-FILTER and Hella oil, air, cabin and fuel filters, catalogued by OE number so the right element goes in first time.',
         types=[('Oil filters', r'oil'), ('Air filters', r'^air|air filter'), ('Cabin filters', r'cabin'), ('Fuel filters', r'fuel'), ('Other filters', r'.')],
         note='Hengst filtration is also supplied.'),
    dict(slug='suspension-steering', name='Suspension & steering', cat='Suspension & steering', img='suspension.webp', img2='workshop-lift.webp', num='03',
         short='Control arms, stabiliser links and bushings.',
         intro='Chassis parts for European cars on Indian roads: Sidem control arms, stabiliser links and bushings, plus Hella air-suspension parts, sourced to order with fitment confirmed by VIN.',
         types=[('Control arms', r'arm'), ('Stabiliser links', r'stabili'), ('Bushings', r'bush'), ('Other suspension parts', r'.')],
         note='Hella air-suspension parts are available on request.'),
    dict(slug='engine-mounts', name='Engine & mounts', cat='Engine & mounts', img='engine.webp', img2='india-workshop.webp', num='04',
         short='Engine, gearbox and strut mounts, and oil level sensors.',
         intro='Corteco engine, gearbox and strut mounts from Freudenberg, an original-equipment supplier to many European car makers, plus Hella engine oil level sensors.',
         types=[('Engine mounts', r'engine mount|^em'), ('Gearbox and transmission mounts', r'gear|trans'), ('Engine oil level sensors', r'sensor'), ('Strut and other mounts', r'.')],
         note=''),
    dict(slug='seals-gaskets', name='Seals & gaskets', cat='Seals & gaskets', img='service.webp', img2='engine.webp', num='05',
         short='Oil seals, crankshaft seals and gaskets.',
         intro='Corteco oil seals, crankshaft seals and gaskets for VAG, Mercedes-Benz and BMW engines, the small parts that stop a big job from coming back.',
         types=[('Crankshaft and oil seals', r'seal'), ('Gaskets', r'gasket'), ('Other sealing parts', r'.')],
         note='Hella lubricants and wipers are supplied on request.'),
]
for g in GROUPS:
    g['parts'] = by_cat[g['cat']]
    g['n'] = len(g['parts'])
    g['brands'] = [b for b, _ in collections.Counter(p['brand'] for p in g['parts']).most_common()]
    g['makes'] = [m for m in ALL_MAKES if any(m in p['makes'] for p in g['parts'])]
    counts = collections.OrderedDict((t, 0) for t, _ in g['types'])
    for p in g['parts']:
        for t, rx in g['types']:
            if re.search(rx, p['desc'], re.I):
                counts[t] += 1; break
    g['counts'] = [(t, c) for t, c in counts.items() if c]

BRANDS = [
    dict(name='Hella', slug='hella', origin='Germany', tag='Authorised distributor', tc='t-auth', logo='hella.svg',
         about='FORVIA HELLA, the German lighting and electronics specialist with a large aftermarket range. We are an authorised Hella distributor for Delhi.',
         buy='Brake pads and discs, filters, sensors, air-suspension parts, lubricants and wipers.'),
    dict(name='Textar', slug='textar', origin='Germany', tag='Authorised distributor', tc='t-auth', logo='textar.webp',
         about='OE-grade brake pads and discs from TMD Friction, used as original equipment by many European car makers. We import Textar directly from TMD Friction; our second shipment arrives in early 2027 and adds discs and sensors.',
         buy='Brake pad sets, brake discs, ABS sensors and wear indicators.'),
    dict(name='ATE', slug='ate', origin='Germany', tag='Direct import', tc='t-direct', logo='ate.png',
         about='The brake brand of AUMOVIO (formerly Continental Aftermarket). We import ATE directly from Germany, with two direct shipments so far.',
         buy='Brake pads, brake discs and wheel-speed sensors.'),
    dict(name='MANN-FILTER', slug='mann-filter', origin='Germany', tag='Distributor', tc='t-dist', logo='mann-filter.svg',
         about='MANN+HUMMEL\'s filter brand, fitted at the factory by most German car makers. We order from MANN+HUMMEL India every month.',
         buy='Oil, air, cabin and fuel filters.'),
    dict(name='Corteco', slug='corteco', origin='Germany', tag='Distributor', tc='t-dist', logo='corteco.webp',
         about='Freudenberg\'s aftermarket brand for sealing and vibration control, bought through Freudenberg in India.',
         buy='Oil seals, crankshaft seals, gaskets, and engine and strut mounts.'),
    dict(name='Zimmermann', slug='zimmermann', origin='Germany', tag='Direct import', tc='t-direct', logo='zimmermann.png',
         about='Otto Zimmermann, the German brake-disc specialist. We hold a direct trade account with Zimmermann in Germany and order OE, Sport and Formula discs and pads for your enquiry.',
         buy='Brake discs and pads, including coated Sport discs, sourced to order.'),
    dict(name='Trucktec', slug='trucktec', origin='Germany', tag='Direct import', tc='t-direct', logo='',
         about='TRUCKTEC AUTOMOTIVE, a German parts brand for European cars. We import through TRUCKTEC International in Dubai; our first shipment was dispatched in November 2026.',
         buy='Engine, cooling, steering and chassis parts for VW group, BMW and Mercedes-Benz.'),
    dict(name='Sidem', slug='sidem', origin='Belgium', tag='Direct import', tc='t-direct', logo='',
         about='Belgian steering and suspension specialist. Sidem lines are imported to order.',
         buy='Control arms, stabiliser links and bushings.'),
    dict(name='Hengst', slug='hengst', origin='Germany', tag='Stocked', tc='t-stock', logo='',
         about='German filtration specialist and an original-equipment supplier.',
         buy='Filters and filtration products.'),
]
NB = len(BRANDS)
for b in BRANDS:
    ps = by_brand.get(b['name'], [])
    b['n'] = len(ps)
    b['groups'] = [g for g in GROUPS if any(p['cat'] == g['cat'] for p in ps)]
    b['makes'] = [m for m in ALL_MAKES if any(m in p['makes'] for p in ps)]
# One page per brand and per car make, so each can be found in Google for searches like "Textar brake pads" or "BMW parts".
MAKE_MIN = 14
MAKE_N = {m: sum(m in p['makes'] for p in parts) for m in ALL_MAKES}
MAKE_PAGES = sorted([m for m in ALL_MAKES if MAKE_N[m] >= MAKE_MIN], key=lambda m: -MAKE_N[m])
def slugify(t): return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')
def mk_slug(m): return slugify(m) + '-parts.html'
def brand_href(b): return (b['slug'] + '-parts.html') if b['n'] else 'brands.html#' + b['slug']

TAGS = [('t-auth', 'Authorised distributor', 'Appointed by the brand or its India company to distribute its parts.'),
        ('t-direct', 'Direct import', 'We import from the brand in Europe under our own importer registration.'),
        ('t-dist', 'Distributor', 'We buy through the brand\'s official channel in India and hold stock.'),
        ('t-stock', 'Stocked', 'We buy and hold popular lines; other parts can be ordered.'),
        ('t-req', 'On request', 'Sourced to order for your enquiry; we confirm the lead time when we quote.')]

PAGES = [  # for the search palette
    dict(t='Home', s='Genuine European car parts, Mumbai & Delhi', k='home start', u='index.html'),
    dict(t='Parts catalogue', s=f'All {N} part lines, filter by brand, group and make', k='catalogue search parts list part numbers', u='catalogue.html'),
    dict(t='Brands', s='Hella, Textar, ATE, MANN-FILTER, Corteco, Zimmermann, Trucktec, Sidem, Hengst', k='brands hella textar ate aumovio mann corteco sidem hengst zimmermann trucktec', u='brands.html'),
] + [dict(t=g['name'], s=g['short'], k=g['name'] + ' ' + ' '.join(t for t, _ in g['types']), u=g['slug'] + '.html') for g in GROUPS] + [
] + [dict(t=b['name'] + ' parts', s=f"{b['n']} lines · {b['tag']}", k=b['name'] + ' brand', u=brand_href(b)) for b in BRANDS if b['n']] + [dict(t=m + ' parts', s=f'{MAKE_N[m]} lines listed', k=m + ' car make', u=mk_slug(m)) for m in MAKE_PAGES] + [
    dict(t='Hard-to-find parts', s='We source discontinued and rare parts', k='rare hard to find source sourcing discontinued unlisted', u='sourcing.html'),
    dict(t='Trade account', s='Trade pricing for workshops, retailers and dealers', k='trade account register b2b dealer workshop', u='trade-account.html'),
    dict(t='About Spare Autos', s='A family in German car parts since 1961', k='about company story history ajay motors 1961 trade fairs automechanika frankfurt shanghai', u='about.html'),
    dict(t='Contact & locations', s='Mumbai and Delhi, hours, map, enquiry form', k='contact location address map hours phone whatsapp email delhi mumbai', u='contact.html'),
    dict(t='FAQ', s='Ordering, fitment, delivery and invoices', k='faq questions help gst invoice delivery', u='faq.html'),
    dict(t='Downloads', s='PDF catalogue, Excel part list, brochure', k='download pdf catalogue brochure excel', u='catalogue.html#downloads'),
    dict(t='Privacy', s='What this website keeps, and what it does not', k='privacy data cookies', u='privacy.html'),
]

VEHICLES = {
    'Mercedes-Benz': ['A-Class (W177)', 'C-Class (W205)', 'C-Class (W206)', 'E-Class (W213)', 'S-Class (W222)', 'GLA (H247)', 'GLC (X253)', 'GLE (V167)', 'GLS (X167)'],
    'BMW': ['3 Series (G20)', '3 Series (F30)', '5 Series (G30)', '7 Series (G11)', 'X1 (F48/U11)', 'X3 (G01)', 'X5 (G05)', 'X7 (G07)'],
    'Audi': ['A4 (B9)', 'A6 (C8)', 'A8 (D5)', 'Q3 (F3)', 'Q5 (FY)', 'Q7 (4M)', 'Q8 (4M)'],
    'Volkswagen': ['Polo', 'Vento', 'Virtus', 'Taigun', 'Tiguan', 'Passat'],
    'Skoda': ['Octavia', 'Superb', 'Kodiaq', 'Kushaq', 'Slavia'],
    'Volvo': ['S60', 'S90', 'XC40', 'XC60', 'XC90'],
    'Land Rover': ['Discovery Sport', 'Range Rover Evoque', 'Range Rover Velar', 'Range Rover Sport', 'Defender'],
    'Jaguar': ['XE', 'XF', 'F-Pace'],
    'Porsche': ['Macan', 'Cayenne', 'Panamera', '911'],
    'Mini': ['Cooper', 'Countryman'],
}

PHOTOS = [  # Pexels License: free to use, attribution not required but given
    ('hero.webp', 6870300, 'Gustavo Fring', 'Mechanic fitting a brake disc'),
    ('brakes.webp', 34277926, '', 'Brake caliper and drilled disc in a workshop'),
    ('rotor.webp', 4022545, 'Jae Park', 'Brake disc on a car in for service'),
    ('filters.webp', 41253528, '', 'Oil filter being replaced'),
    ('suspension.webp', 33024451, 'FBO Media', 'Suspension control arm under a car'),
    ('engine.webp', 12330644, 'Jacob Moore', 'BMW engine bay'),
    ('service.webp', 10490621, 'Fatih Erden', 'Mechanic opening an engine oil cap'),
    ('warehouse.webp', 4483610, 'Tiger Lily', 'Warehouse racking with boxed stock'),
    ('shelves.webp', 12234109, '', 'Parts store shelving'),
    ('bins.webp', 40068599, 'Zhengyang TIAN', 'Storage shelves with plastic bins'),
    ('dispatch.webp', 4487513, 'Tiger Lily', 'Loading cartons into a delivery van'),
    ('packing.webp', 4391476, 'Norma Mortenson', 'Packing a carton for shipment'),
    ('workshop-lift.webp', 3807133, 'Andrea Piacquadio', 'Mechanic inspecting a car on a lift'),
    ('workshop-wide.webp', 8985667, 'Artem Podrez', 'Car on a lift in a service workshop'),
    ('india-workshop.webp', 8477256, 'Prabhakar Salave', 'Mechanic working on an engine in a garage in India'),
    ('phone-order.webp', 8986129, 'Artem Podrez', 'Mechanic using a phone in the workshop'),
    ('tablet.webp', 6870309, 'Gustavo Fring', 'Mechanic checking parts on a tablet'),
]

# ------------------------------------------------------------------ icons
I = {
 'phone': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2"/></svg>',
 'wa': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2zm0 18.2a8.2 8.2 0 01-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1112 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 01-3.3-2.9c-.3-.4.3-.4.7-1.3a.5.5 0 000-.4c0-.1-.6-1.4-.8-1.9s-.4-.4-.6-.4h-.5a1 1 0 00-.7.3 3 3 0 00-.9 2.2 5.2 5.2 0 001.1 2.7 11.8 11.8 0 004.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 001.8-1.2 2.2 2.2 0 00.1-1.2c0-.2-.2-.2-.5-.3z"/></svg>',
 'mail': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5l8.5 6 8.5-6"/></svg>',
 'pin': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0114 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
 'clock': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
 'search': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>',
 'menu': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
 'doc': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 3h9l4 4v14H6z"/><path d="M9 11h7M9 15h7"/></svg>',
 'chev': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
 'shield': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 3l7 3v6c0 4.5-3 7.7-7 9-4-1.3-7-4.5-7-9V6l7-3z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg>',
 'target': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5M8.5 11h5M11 8.5v5"/></svg>',
 'truck': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 7h11v9H3z"/><path d="M14 10h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/></svg>',
 'receipt': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/></svg>',
 'chat': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 5h16v11H8l-4 4z"/><path d="M8 9.5h8M8 12.5h5"/></svg>',
 'globe': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 3 2.5 15 0 18M12 3c-2.5 3-2.5 15 0 18"/></svg>',
 'box': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/></svg>',
 'camera': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 7h3l2-2h6l2 2h3v12H4z"/><circle cx="12" cy="13" r="3.5"/></svg>',
 'users': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0113 0"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14a5 5 0 016 5"/></svg>',
 'id': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2.2"/><path d="M5.5 16a3.6 3.6 0 017 0M14 10h4M14 13h4"/></svg>',
 'cal': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>',
 'download': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>',
 'filter': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 5h16l-6 7v6l-4 2v-8z"/></svg>',
}

def bmark(b, big=False):
    if b.get('logo'):
        return f'<span class="blogo{" big" if big else ""}"><img src="assets/logos/{b["logo"]}" alt="{e(b["name"])} logo" loading="lazy"></span>'
    return f'<span class="bmark">{e(b["name"])}</span>'

def wa_url(text): return f'https://wa.me/{WA}?text=' + quote(text)
def maps_embed(q, z=15): return 'https://maps.google.com/maps?q=' + quote_plus(q) + f'&z={z}&output=embed'
def maps_link(q): return 'https://www.google.com/maps/search/?api=1&query=' + quote_plus(q)

# ------------------------------------------------------------------ shared chrome
def ld_org():
    return {
        '@context': 'https://schema.org', '@graph': [
            {'@type': 'Organization', '@id': BASE + '#org', 'name': 'Spare Autos', 'url': BASE, 'logo': BASE + 'assets/logo.webp',
             'email': EMAIL, 'telephone': TEL, 'founder': {'@type': 'Person', 'name': 'Amit Chawla'}, 'foundingDate': '2025',
             'description': 'Importer and distributor of genuine European car parts for workshops, retailers and dealers in India.'},
            {'@type': 'WebSite', '@id': BASE + '#site', 'url': BASE, 'name': 'Spare Autos', 'inLanguage': 'en-IN', 'publisher': {'@id': BASE + '#org'}},
            {'@type': 'AutoPartsStore', 'name': 'Spare Autos — Mumbai (head office)', 'parentOrganization': {'@id': BASE + '#org'}, 'url': BASE + 'contact.html',
             'telephone': TEL, 'email': EMAIL, **({'openingHours': HOURS_SCHEMA} if HOURS_SCHEMA else {}), 'image': BASE + 'assets/img/warehouse.webp',
             'address': {'@type': 'PostalAddress', 'streetAddress': 'Andheri East (MIDC)', 'addressLocality': 'Mumbai', 'addressRegion': 'Maharashtra', 'addressCountry': 'IN'}},
            {'@type': 'AutoPartsStore', 'name': 'Spare Autos — Delhi (branch)', 'parentOrganization': {'@id': BASE + '#org'}, 'url': BASE + 'contact.html',
             'telephone': TEL, 'email': EMAIL, **({'openingHours': HOURS_SCHEMA} if HOURS_SCHEMA else {}), 'image': BASE + 'assets/img/shelves.webp',
             'address': {'@type': 'PostalAddress', 'streetAddress': 'KH. No. 1193, Front Portion, 1st Floor, Village Bhalswa', 'addressLocality': 'Delhi', 'postalCode': '110033', 'addressRegion': 'Delhi', 'addressCountry': 'IN'}},
        ]}

def csp():
    script, connect, image = ["'self'"], ["'self'"], ["'self'", 'data:']
    if ANALYTICS['provider'] == 'ga4':
        script += ['https://www.googletagmanager.com']; connect += ['https://*.google-analytics.com', 'https://*.analytics.google.com', 'https://www.googletagmanager.com']; image += ['https://*.google-analytics.com', 'https://www.googletagmanager.com']
    if ANALYTICS['provider'] == 'goatcounter':
        script += ['https://gc.zgo.at']; h = f"https://{ANALYTICS['id']}.goatcounter.com"; connect += [h]; image += [h]
    return '; '.join(["default-src 'self'", 'script-src ' + ' '.join(script), "style-src 'self' 'unsafe-inline'", 'img-src ' + ' '.join(image),
                      "font-src 'self'", 'connect-src ' + ' '.join(connect), 'frame-src https://maps.google.com https://www.google.com', "object-src 'none'", "base-uri 'self'", "form-action 'self'"])

def share_img(page):
    p = 'assets/share/' + page.replace('.html', '.jpg')
    return p if os.path.exists(os.path.join(OUT, p)) else 'assets/share/index.jpg'

def head(page, title, desc, img='hero.webp', extra_ld=None, noindex=False):
    url = BASE + ('' if page == 'index.html' else page)
    lds = [ld_org()] + (extra_ld or [])
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    return f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{csp()}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'}
{f'<meta name="google-site-verification" content="{e(GOOGLE_VERIFY)}">' if GOOGLE_VERIFY and page == 'index.html' else ''}
{f'<meta name="msvalidate.01" content="{e(BING_VERIFY)}">' if BING_VERIFY and page == 'index.html' else ''}
{'' if noindex else f'<link rel="canonical" href="{url}">'}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Spare Autos">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}{share_img(page)}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#13181D">
<meta name="view-transition" content="same-origin">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/logo.webp">
<link rel="preload" href="assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="styles.css?v={VER}">
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''

NAV = [('catalogue.html', 'Catalogue'), ('PARTS', 'Parts'), ('brands.html', 'Brands'), ('sourcing.html', 'Rare parts'), ('about.html', 'About'), ('contact.html', 'Contact')]

def header(active):
    group_pages = [g['slug'] + '.html' for g in GROUPS]
    items = []
    for href, label in NAV:
        if href == 'PARTS':
            cur = ' current' if active in group_pages else ''
            menu = ''.join(f'<a href="{g["slug"]}.html"{" aria-current=\"page\"" if active == g["slug"] + ".html" else ""}><span>{e(g["name"])}</span><small>{g["n"]} lines</small></a>' for g in GROUPS)
            items.append(f'<div class="dd{cur}"><button type="button" aria-expanded="false" aria-haspopup="true">Parts {I["chev"]}</button><div class="dd-menu">{menu}<hr><a href="catalogue.html"><span>Full catalogue</span><small>{N} lines</small></a></div></div>')
        else:
            ac = ' aria-current="page"' if active == href else ''
            items.append(f'<a href="{href}"{ac}>{label}</a>')
    mitems = []
    for href, label in NAV:
        if href == 'PARTS':
            for g in GROUPS:
                ac = ' aria-current="page"' if active == g['slug'] + '.html' else ''
                mitems.append(f'<a class="sub" href="{g["slug"]}.html"{ac}>{e(g["name"])}</a>')
        else:
            ac = ' aria-current="page"' if active == href else ''
            mitems.append(f'<a href="{href}"{ac}>{label}</a>')
            if href == 'catalogue.html':
                mitems.append('<a href="#" style="pointer-events:none;color:#7d858d;font-family:var(--f-mono);font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;padding-bottom:4px">Part groups</a>')
    mitems.append(f'<a href="trade-account.html"{" aria-current=\"page\"" if active == "trade-account.html" else ""}>Trade account</a>')
    mitems.append(f'<a href="faq.html"{" aria-current=\"page\"" if active == "faq.html" else ""}>FAQ</a>')
    return f'''<div class="topbar" role="region" aria-label="Contact details">
  <div class="wrap">
    <div class="tb-left">
      <span class="tb-item">{I["pin"]} Mumbai · Delhi</span>
      <span class="tb-item tb-hide-sm">{I["clock"]} {HOURS_TEXT}</span>
      <span class="tb-item tb-hide-sm">{I["truck"]} Pan-India dispatch</span>
    </div>
    <div class="tb-right">
      <a class="tb-item" href="tel:{TEL}">{I["phone"]} {PHONE}</a>
      <a class="tb-item tb-hide-sm" href="mailto:{EMAIL}">{I["mail"]} {EMAIL}</a>
    </div>
  </div>
</div>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="Spare Autos home">
      <img src="assets/logo.webp" alt="" width="44" height="44">
      <span class="brand-name">Spare Autos<small>OEM &amp; aftermarket parts</small></span>
    </a>
    <nav class="nav" aria-label="Main">{''.join(items)}</nav>
    <div class="head-actions">
      <button class="icon-btn" type="button" data-open-search aria-label="Ctrl K: search parts and pages">{I["search"]}<kbd aria-hidden="true">Ctrl K</kbd></button>
      <button class="btn small quote-btn" type="button" data-open-quote>{I["doc"]}<span class="qb-label">Quote list</span> <span class="q-count" data-qcount>0</span></button>
      <a class="btn small ghost hide-md" href="trade-account.html" style="color:#fff;border-color:rgba(255,255,255,.3)">Trade account</a>
      <button class="icon-btn menu-btn" type="button" data-open-menu aria-label="Open menu">{I["menu"]}</button>
    </div>
  </div>
</header>
<aside class="mnav" id="mnav" aria-label="Menu" aria-hidden="true" tabindex="-1">
  <div class="mnav-head"><span class="brand-name">Menu</span><button class="icon-btn" type="button" data-close-layer aria-label="Close menu">✕</button></div>
  <nav>{''.join(mitems)}</nav>
  <div class="mnav-foot">
    <a class="btn wa block" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]} WhatsApp us</a>
    <a class="btn ghost block" href="tel:{TEL}" style="color:#fff;border-color:rgba(255,255,255,.3)">{I["phone"]} Call {PHONE}</a>
  </div>
</aside>
<main id="main">
'''

def footer():
    groups = ''.join(f'<li><a href="{g["slug"]}.html">{e(g["name"])}</a></li>' for g in GROUPS)
    return f'''</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="index.html"><img src="assets/logo.webp" alt="" width="44" height="44"><span class="brand-name">Spare Autos<small>OEM &amp; aftermarket parts</small></span></a>
        <p style="margin-top:16px;max-width:38ch">Importer and distributor of genuine European car parts for workshops, retailers and dealers across India.</p>
        <div class="chips" style="margin-top:14px"><span class="chip">In German car parts since 1961</span><span class="chip">GST registered</span><span class="chip">Registered importer (IEC)</span><span class="chip">Udyam MSME</span></div>
      </div>
      <div><p class="foot-h">Parts</p><ul>{groups}<li><a href="catalogue.html">Full catalogue</a></li><li><a href="sourcing.html">Hard-to-find parts</a></li></ul></div>
      <div><p class="foot-h">Car makes</p><ul>{"".join(f'<li><a href="{mk_slug(m)}">{e(m)} parts</a></li>' for m in MAKE_PAGES)}</ul></div>
      <div><p class="foot-h">Company</p><ul><li><a href="brands.html">Brands</a></li><li><a href="about.html">About us</a></li><li><a href="trade-account.html">Trade account</a></li><li><a href="faq.html">FAQ</a></li><li><a href="catalogue.html#downloads">Downloads</a></li><li><a href="contact.html">Contact</a></li></ul></div>
      <div><p class="foot-h">Contact</p><ul>
        <li><a href="tel:{TEL}">{PHONE}</a> (call &amp; WhatsApp)</li>
        <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li>{HOURS_TEXT}</li>
        <li><address><b style="color:#fff">Mumbai</b> · {", ".join(MUMBAI_ADDR)}</address></li>
        <li><address><b style="color:#fff">Delhi</b> · {", ".join(DELHI_ADDR)}</address></li>
      </ul></div>
    </div>
    <div class="foot-legal">
      <span>© <span id="yr">2026</span> Spare Autos. Brand names and part numbers belong to their owners and are used only to identify parts.</span>
      <span><a href="privacy.html">Privacy</a> · <a href="credits.html">Photo credits</a> · <a href="faq.html">Help</a></span>
    </div>
  </div>
</footer>
'''

def overlays(home=False):
    return f'''
<div class="scrim" id="scrim" hidden></div>
<aside class="drawer" id="drawer" aria-labelledby="drawer-title" aria-hidden="true" tabindex="-1">
  <header class="drawer-head"><h3 id="drawer-title">Quote list</h3><button class="icon-btn" type="button" data-close-layer aria-label="Close quote list">✕</button></header>
  <ul class="q-lines" id="q-lines"></ul>
  <div class="q-empty" id="q-empty"><p><b>Your list is empty.</b></p><p>Add parts from the catalogue or the part finder, or paste a list of numbers on the home page. We reply with price and availability.</p><p><a class="arrow-link" href="catalogue.html">Browse the catalogue</a></p></div>
  <footer class="drawer-foot">
    <button class="btn wa block" type="button" id="q-whatsapp">{I["wa"]} Send list on WhatsApp</button>
    <button class="btn ghost block" type="button" id="q-form">Continue to enquiry form</button>
    <button class="linklike" type="button" id="q-clear">Clear list</button>
  </footer>
</aside>
<div class="palette" id="palette" role="dialog" aria-modal="true" aria-label="Search parts and pages" hidden>
  <div class="palette-box">
    <label class="palette-input">{I["search"]}<input id="pal-q" placeholder="Search part numbers, brands, vehicles or pages" autocomplete="off" spellcheck="false" aria-label="Search"><kbd>Esc</kbd></label>
    <ul id="pal-results"></ul>
  </div>
</div>
<div class="modal" id="callback" role="dialog" aria-modal="true" aria-labelledby="cb-title" hidden>
  <div class="modal-box">
    <button class="icon-btn" type="button" data-close-modal aria-label="Close">✕</button>
    <h3 id="cb-title">Request a call back</h3>
    <p>Leave your number and we'll call you back{f" during business hours ({HOURS})" if HOURS else ""}.</p>
    <form data-form data-default="wa" data-subject="Call back request" data-intro="Hello Spare Autos, please call me back." novalidate>
      <div class="form-grid">
        <div class="field"><label for="cb-name">Your name <span class="req">*</span></label><input id="cb-name" autocomplete="name" required><span class="err">Please enter your name.</span></div>
        <div class="field"><label for="cb-phone">Phone <span class="req">*</span></label><input id="cb-phone" type="tel" autocomplete="tel" required><span class="err">Please enter a phone number.</span></div>
        <div class="field"><label for="cb-time">Best time to call</label><select id="cb-time"><option>Any time</option><option>Morning</option><option>Afternoon</option><option>Evening</option></select></div>
        <div class="field"><label for="cb-topic">About</label><input id="cb-topic" placeholder="e.g. brake pads for a C-Class"></div>
        <div class="form-actions"><button class="btn wa" type="submit">{I["wa"]} Send on WhatsApp</button><button class="btn ghost" type="button" data-send="mail">Email instead</button></div>
        <p class="form-note" role="status"></p>
      </div>
    </form>
  </div>
</div>
<div class="toast" id="toast" role="status" aria-live="polite" aria-atomic="true"></div>
<nav class="mbar" aria-label="Quick actions">
  <a href="tel:{TEL}">{I["phone"]}Call</a>
  <a class="wa-ic" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]}WhatsApp</a>
  <a href="catalogue.html">{I["search"]}Catalogue</a>
  <button type="button" data-open-quote>{I["doc"]}Quote <span class="q-count" data-qcount>0</span></button>
</nav>
<aside aria-label="WhatsApp"><a class="wa-float" href="https://wa.me/{WA}" target="_blank" rel="noopener" aria-label="Chat with Spare Autos on WhatsApp">{I["wa"]}</a></aside>
<script src="data/config.js?v={VER}" defer></script>
<script src="script.js?v={VER}" defer></script>
<script src="fx.js?v={VER}" defer></script>
<script src="track.js?v={VER}" defer></script>
</body>
</html>
'''

def page_hero(title_html, lede, crumbs, img, ctas='', facts=None, eyebrow='', art='brakes'):
    cr = '<li><a href="index.html">Home</a></li>' + ''.join((f'<li><a href="{u}">{e(t)}</a></li>' if u else f'<li aria-current="page">{e(t)}</li>') for t, u in crumbs)
    fx = ''
    if facts:
        fx = '<div class="ph-facts">' + ''.join(f'<div><b>{v}</b><span>{e(k)}</span></div>' for v, k in facts) + '</div>'
    return f'''<section class="page-hero on-dark">
  <div class="ph-media"><img src="assets/img/{img}" alt="" fetchpriority="high"></div>
  <div class="ph-art" data-art="{art}" aria-hidden="true">{DW.for_group(art, "bp-small")}</div>
  <div class="wrap">
    <nav aria-label="Breadcrumb"><ol class="crumbs">{cr}</ol></nav>
    {f'<span class="eyebrow">{eyebrow}</span>' if eyebrow else ''}
    <h1>{title_html}</h1>
    <p class="lede">{lede}</p>
    {f'<div class="hero-ctas">{ctas}</div>' if ctas else ''}
    {fx}
  </div>
</section>
'''

def crumbs_ld(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': BASE + u} for i, (n, u) in enumerate([('Home', '')] + items)]}

def add_btn(p, cls='add-btn'):
    return (f'<button class="{cls}" type="button" data-add data-pn="{e(p["pn"])}" data-brand="{e(p["brand"])}" data-desc="{e(p["desc"])}" '
            f'aria-label="Add {e(p["brand"])} {e(p["pn"])} to quote list">+ <span class="lab">Add</span></button>')

def avail(p):
    return '<span class="avail stock">Usually stocked</span>' if p['stock'] else '<span class="avail order">Sourced to order</span>'

def part_row(p):
    mk = ' / '.join(p['makes']) or '—'
    desc = e(p['desc']) + (f' <span style="color:var(--muted)">· {e(p["pos"])}</span>' if p['pos'] else '')
    oe = f'<span class="oe">OE {e(p["oe"])}</span>' if p['oe'] else ''
    fit = e(p['fits']) if p['fits'] else '<span style="color:var(--muted)">Ask us for fitment</span>'
    return (f'<tr data-pn="{e(p["pn"])}" data-oe="{e(p["oe"])}" data-brand="{e(p["brand"])}" data-group="{e(p["cat"])}" data-make="{e("|".join(p["makes"]))}" data-stock="{"stock" if p["stock"] else "order"}">'
            f'<td class="c-brand brand-cell">{e(p["brand"])}</td><td class="c-pn"><span class="pn">{e(p["pn"])}</span>{oe}</td>'
            f'<td class="c-desc">{desc}</td><td class="c-cat">{e(p["cat"])}</td><td class="c-make">{e(mk)}</td><td class="c-fit fit">{fit}</td>'
            f'<td class="c-avail">{avail(p)}</td><td class="act">{add_btn(p)}</td></tr>')

def line_card(p):
    fit = p['fits'] or (' / '.join(p['makes']) if p['makes'] else 'Ask us for fitment')
    return (f'<article class="line-card spot"><div class="lc-top"><span class="lc-brand">{e(p["brand"])}</span>{avail(p)}</div>'
            f'<div class="lc-pn">{e(p["pn"])}</div><div class="lc-desc">{e(p["desc"])}{(" · " + e(p["pos"])) if p["pos"] else ""}</div>'
            f'<div class="lc-fit">{e(", ".join(p["makes"]) or "")}{" · " if p["makes"] and p["fits"] else ""}{e(p["fits"][:70])}</div>'
            f'{add_btn(p, "btn small ghost")}</article>')

def table(rows_html, tid='parts-table', body_id='parts-body'):
    return (f'<div class="table-wrap" id="{tid}"><table class="parts"><thead><tr><th>Brand</th><th>Part no.</th><th>Description</th><th class="c-cat">Group</th><th>Make</th><th>Fits</th><th>Availability</th><th><span class="sr-only">Add</span></th></tr></thead>'
            f'<tbody id="{body_id}">{rows_html}</tbody></table></div>')

def trust_strip():
    items = [('shield', 'Genuine only', 'Original brand packaging'), ('target', 'Fitment checked', 'By OE number and VIN'),
             ('receipt', 'GST invoice', 'Input credit for businesses'), ('truck', 'Pan-India dispatch', 'From Mumbai and Delhi'), ('chat', 'WhatsApp quotes', 'Send a photo or a list')]
    return '<div class="trust"><div class="wrap trust-row">' + ''.join(f'<div>{I[i]}<div><b>{t}</b><span>{s}</span></div></div>' for i, t, s in items) + '</div></div>'

def cta_band(title_html, text, img, primary, secondary=''):
    return f'''<div class="cta-band reveal"><img src="assets/img/{img}" alt="" loading="lazy"><h2>{title_html}</h2><p>{text}</p><div class="hero-ctas">{primary}{secondary}</div></div>'''

def download_cards(compact=False):
    cards = [
        ('PDF', 'Parts catalogue 2026–27', f'All {N} part lines by part group and brand, with vehicle fitment. 31 pages, no prices.', 'downloads/SpareAutos-Parts-Catalogue-2026-27.pdf', 'PDF · 4.0 MB'),
        ('XLSX', 'Part list (Excel)', 'The same list as a filterable spreadsheet you can paste part numbers from.', 'downloads/SpareAutos-Part-List-Sep-2026.xlsx', 'Excel · 52 KB'),
        ('PDF', 'Trade brochure', 'Two-page overview of our brands, part groups and how ordering works.', 'downloads/SpareAutos-Trade-Brochure-2026-27.pdf', 'PDF · 3.9 MB'),
    ]
    out = []
    for kind, t, d, href, meta in cards:
        out.append(f'''<article class="dl-card reveal"><div class="doc">{kind}</div><div><h3>{t}</h3><p>{d}</p><div class="dl-actions"><a class="btn small" href="{href}" download>{I["download"]} Download</a><a class="arrow-link" href="{wa_url("Hello Spare Autos, please send me your " + t.lower() + " on WhatsApp.")}" target="_blank" rel="noopener">Get it on WhatsApp</a></div><p class="meta" style="margin:10px 0 0">{meta}</p></div></article>''')
    return '<div class="grid g-3">' + ''.join(out) + '</div>'

def enquiry_form(fid='enquiry-form'):
    makes = ''.join(f'<option>{m}</option>' for m in list(VEHICLES.keys()) + ['Other'])
    return f'''<form class="form-card" id="{fid}" data-form data-subject="Parts enquiry from the website" data-intro="Hello Spare Autos, please quote price and availability:" novalidate>
  <div class="form-grid">
    <div class="field"><label for="f-name">Your name <span class="req">*</span></label><input id="f-name" autocomplete="name" required><span class="err">Please enter your name.</span></div>
    <div class="field"><label for="f-business">Business name <span class="req">*</span></label><input id="f-business" autocomplete="organization" required><span class="err">Please enter your business name.</span></div>
    <div class="field"><label for="f-city">City</label><input id="f-city" autocomplete="address-level2"></div>
    <div class="field"><label for="f-phone">Phone / WhatsApp <span class="req">*</span></label><input id="f-phone" type="tel" autocomplete="tel" required><span class="err">Please enter a phone number.</span></div>
    <div class="field full"><label for="f-email">Email</label><input id="f-email" type="email" autocomplete="email"><span class="err">Please check the email address.</span></div>
    <div class="field" data-label="Vehicle make"><label for="f-make">Vehicle make</label><select id="f-make"><option value="">Select</option>{makes}</select></div>
    <div class="field" data-label="Model and year"><label for="f-model">Model &amp; year</label><input id="f-model" placeholder="e.g. C-Class W205, 2018"></div>
    <div class="field full" data-label="VIN"><label for="f-vin">VIN / chassis number <span class="opt">(optional, helps us confirm fitment)</span></label><input id="f-vin" class="mono" autocomplete="off" spellcheck="false" maxlength="17" placeholder="17 characters"></div>
    <div class="field full" data-label="Parts"><label for="f-parts">Part numbers &amp; quantities <span class="req">*</span></label><textarea id="f-parts" class="mono" placeholder="One per line, e.g.&#10;13.0460-2785.2 × 2&#10;HU 7008 z × 10" required></textarea><span class="err">Please list at least one part.</span></div>
    <div class="field full" data-label="Notes"><label for="f-msg">Anything else?</label><textarea id="f-msg" style="min-height:80px" placeholder="Delivery city, urgency, alternatives you'd accept"></textarea></div>
    <div class="form-actions"><button class="btn" type="submit">{I["mail"]} Email enquiry</button><button class="btn wa" type="button" data-send="wa">{I["wa"]} Send on WhatsApp</button></div>
    <p class="form-note" role="status"></p>
  </div>
</form>'''

_dim = {}
def img_dim(src):
    if src not in _dim:
        f = os.path.join(OUT, src)
        if src.endswith('.svg'):
            t = open(f, encoding='utf-8').read(3000)
            vb = re.search(r'viewBox="[\d.\-]+[ ,]+[\d.\-]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', t)
            _dim[src] = (round(float(vb.group(1))), round(float(vb.group(2)))) if vb else None
        else:
            from PIL import Image
            _dim[src] = Image.open(f).size
    return _dim[src]

def size_images(content):
    def fix(m):
        tag = m.group(0)
        src = re.search(r'src="([^"]+)"', tag).group(1)
        if ' width=' in tag or not os.path.exists(os.path.join(OUT, src)): return tag
        d = img_dim(src)
        if not d: return tag
        extra = f' width="{d[0]}" height="{d[1]}"'
        small = src.replace('.webp', '-640.webp')
        if src.startswith('assets/img/') and os.path.exists(os.path.join(OUT, small)):
            extra += f' srcset="{small} 640w, {src} {d[0]}w" sizes="(max-width: 700px) 100vw, 60vw"'
        return tag[:-1] + extra + '>'
    return re.sub(r'<img [^>]+>', fix, content)

def write(name, content):
    content = size_images(content)
    content = re.sub(r'\s*<span aria-hidden="true">→</span>', '', content)
    content = re.sub(r' →(?=</a>|</button>|</span>)', '', content)
    with open(os.path.join(OUT, name), 'w') as f:
        f.write(re.sub(r'\n\s*\n+', '\n', content))

# ------------------------------------------------------------------ HOME
def fast_movers():
    """Eight usually-stocked lines, spread across brands. This is not a best-seller list: there is no sales data behind it."""
    picks, seen = [], set()
    wanted = [('ATE', 'Brakes'), ('Textar', 'Brakes'), ('MANN-FILTER', 'Filters'), ('Hella', 'Brakes'), ('Corteco', 'Engine & mounts'), ('MANN-FILTER', 'Filters'), ('Hella', 'Filters'), ('Corteco', 'Seals & gaskets')]
    def ok(p): return p['makes'] and p['pn'] not in seen and p['desc'] not in ('Brake part', 'Filter', 'Seal')
    for b, c in wanted:
        pool = [p for p in parts if p['brand'] == b and p['cat'] == c and ok(p)]
        pool = [p for p in pool if p['stock'] and p['fits'] and not any(x['brand'] == b and x['desc'] == p['desc'] for x in picks)] or [p for p in pool if p['stock']]
        if pool: picks.append(pool[0]); seen.add(pool[0]['pn'])
    return picks[:8]

def blueprint(variant='hero'):
    """Technical line drawing of a cross-drilled brake disc with a twin-piston caliper and an
    exploded pad. Thin non-scaling strokes keep it crisp at any size. The rotor group turns (fx.js)."""
    import math
    ns = ' vector-effect="non-scaling-stroke"'
    pl = ' pathLength="1"'
    # machining rings on the friction face
    rings = ''.join(f'<circle r="{r}"{ns}/>' for r in range(222, 326, 9))
    # drilled holes: 3 staggered rows, 30 groups, offset to form the usual spiral pattern
    holes = []
    for k in range(30):
        base = k / 30 * 2 * math.pi
        for j, rad in enumerate((246, 272, 298)):
            a = base + j * 0.055
            holes.append(f'<circle cx="{rad*math.cos(a):.1f}" cy="{rad*math.sin(a):.1f}" r="5.5"{ns}/>')
    lugs = ''.join(f'<circle cx="{98*math.cos(k/5*2*math.pi - math.pi/2):.1f}" cy="{98*math.sin(k/5*2*math.pi - math.pi/2):.1f}" r="15"{ns}/>' for k in range(5))
    small_bolts = ''.join(f'<circle cx="{170*math.cos(k/10*2*math.pi):.1f}" cy="{170*math.sin(k/10*2*math.pi):.1f}" r="3"{ns}/>' for k in range(10))
    # caliper outline wrapping the disc edge on the right, drawn as one closed path
    def pt(r, deg):
        a = math.radians(deg); return f'{r*math.cos(a):.1f},{r*math.sin(a):.1f}'
    cal = (f'M{pt(268,-40)} A268,268 0 0,1 {pt(268,40)} L{pt(312,46)} '
           f'Q{pt(372,48)} {pt(392,30)} L{pt(398,12)} L{pt(398,-12)} L{pt(392,-30)} Q{pt(372,-48)} {pt(312,-46)} Z')
    pistons = f'<circle cx="{pt(352,-17).split(",")[0]}" cy="{pt(352,-17).split(",")[1]}" r="20"{ns}/><circle cx="{pt(352,17).split(",")[0]}" cy="{pt(352,17).split(",")[1]}" r="20"{ns}/>'
    mounts = f'<circle cx="{pt(300,-52).split(",")[0]}" cy="{pt(300,-52).split(",")[1]}" r="8"{ns}/><circle cx="{pt(300,52).split(",")[0]}" cy="{pt(300,52).split(",")[1]}" r="8"{ns}/>'
    # exploded brake pad, pulled out along the axis to the right
    pad = 'M430,-118 Q470,-70 474,0 Q470,70 430,118 L448,124 Q494,72 498,0 Q494,-72 448,-124 Z'
    dim = ''
    if variant == 'hero':
        dim = f'''<g class="bp-dim">
      <path d="M{pt(352,200)} A352,352 0 0,1 {pt(352,250)}" fill="none"{ns}/>
      <path d="M{pt(330,200)} L{pt(362,200)} M{pt(330,250)} L{pt(362,250)}"{ns}/>
      <text x="{pt(378,226).split(",")[0]}" y="{pt(378,226).split(",")[1]}">Ø 330</text>
      <path d="M512,0 L560,0 M536,-12 L536,12" {ns}/>
    </g>'''
    return f'''<svg class="bp bp-{variant}" viewBox="-560 -560 1120 1120" aria-hidden="true" focusable="false">
  <g class="bp-par" data-par>
    <g class="bp-axis"><path d="M-540,0 H540 M0,-540 V540"{ns}{pl}/></g>
    <g class="bp-rotor" data-rotor>
      <g class="bp-main"><circle r="330"{ns}{pl}/><circle r="214"{ns}{pl}/><circle r="152"{ns}{pl}/><circle r="140"{ns}{pl}/><circle r="54"{ns}{pl}/><circle r="62"{ns}{pl}/></g>
      <g class="bp-fine">{rings}</g>
      <g class="bp-holes">{"".join(holes)}</g>
      <g class="bp-lugs">{lugs}{small_bolts}</g>
      <path class="bp-mark" d="M0,-330 V-300"{ns}/>
    </g>
    <g class="bp-caliper"><path d="{cal}"{ns}{pl}/>{pistons}{mounts}</g>
    <g class="bp-pad"><path d="{pad}"{ns}/><path d="M400,0 H426" {ns}/></g>
    {dim}
  </g>
</svg>'''


def disc_svg():
    """Ventilated, cross-drilled brake disc with a stationary caliper. The rotor group spins with scroll (fx.js)."""
    import math
    grooves = ''.join(f'<circle r="{r:.1f}" />' for r in [112 + i * 2.6 for i in range(30)])
    holes = []
    for ring, rad in enumerate((128, 146, 164)):
        for k in range(18):
            a = (k / 18) * 2 * math.pi + ring * 0.12
            holes.append(f'<circle cx="{rad*math.cos(a):.1f}" cy="{rad*math.sin(a):.1f}" r="4.2" />')
    lugs = ''.join(f'<circle cx="{58*math.cos(k/5*2*math.pi - math.pi/2):.1f}" cy="{58*math.sin(k/5*2*math.pi - math.pi/2):.1f}" r="9" />' for k in range(5))
    return f'''<svg class="disc" viewBox="-210 -210 420 420" role="img" aria-label="A cross-drilled brake disc with a caliper">
  <defs>
    <radialGradient id="dg" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#C3CAD0"/><stop offset=".55" stop-color="#7D868F"/><stop offset="1" stop-color="#4A535C"/></radialGradient>
    <radialGradient id="hg" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#3A434C"/><stop offset="1" stop-color="#1B2127"/></radialGradient>
    <linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F2BC5E"/><stop offset="1" stop-color="#A86A12"/></linearGradient>
  </defs>
  <g class="rotor" data-spin>
    <circle r="192" fill="url(#dg)"/>
    <g fill="none" stroke="rgba(255,255,255,.10)" stroke-width=".7">{grooves}</g>
    <g fill="#1B2127">{''.join(holes)}</g>
    <circle r="104" fill="url(#hg)" stroke="#59626B" stroke-width="2"/>
    <circle r="82" fill="none" stroke="rgba(255,255,255,.08)" stroke-width="10"/>
    <g fill="#0F1317">{lugs}</g>
    <circle r="32" fill="#0F1317" stroke="#59626B" stroke-width="2"/>
  </g>
  <g class="caliper">
    <path d="M118,-118 C170,-92 205,-40 205,0 C205,40 170,92 118,118 L100,96 C140,72 165,38 165,0 C165,-38 140,-72 100,-96 Z" fill="url(#cg)"/>
    <rect x="160" y="-34" width="26" height="68" rx="8" fill="#7A4C0C" opacity=".55"/>
  </g>
</svg>'''


def ticker():
    picks, seen_b = [], collections.Counter()
    for p in parts:
        if p['stock'] and p['desc'] not in ('Brake part', 'Filter', 'Seal') and seen_b[p['brand']] < 4:
            picks.append(p); seen_b[p['brand']] += 1
        if len(picks) >= 24: break
    items = ''.join(f'<a href="catalogue.html?q={quote(p["pn"])}"><b>{e(p["brand"])}</b><span class="pn">{e(p["pn"])}</span><em>{e(p["desc"])}</em></a>' for p in picks)
    return f'''<div class="ticker" aria-label="A few part numbers from the catalogue"><div class="ticker-row">{items}<span aria-hidden="true" class="ticker-dup">{items.replace('<a ', '<a tabindex="-1" ')}</span></div></div>'''

def exploded_section():
    g = GROUPS[0]
    cnt = dict(g['counts'])
    def n(k):
        v = cnt.get(k, 0); return f'{v} lines listed' if v else 'Ask us'
    labels = {'discs': n('Brake discs') + ' · ATE, Textar', 'pads': n('Brake pad sets') + ' · Textar, ATE', 'sensors': n('Wheel-speed and wear sensors') + ' · Hella', 'caliper': 'Shown for fit; ask us for caliper parts'}
    return f'''<section class="xsec" data-explode aria-labelledby="xsec-title">
  <div class="xsec-sticky">
    <div class="wrap xsec-grid">
      <div class="xsec-copy">
        <h2 id="xsec-title">Everything for the brake job, checked to fit together.</h2>
        <p class="lede">Pads, discs and wear sensors for the same axle, matched by OE number, from one supplier and one invoice.</p>
        <div class="hero-ctas"><a class="btn" href="brakes.html">See all brake parts</a><a class="btn ghost" href="catalogue.html?group=Brakes">Search brake lines</a></div>
        <div class="xsec-meter" aria-hidden="true"><i><s data-x-meter></s></i><span>Scroll to take it apart</span></div>
      </div>
      <div class="xsec-art">{DW.exploded(labels)}</div>
    </div>
  </div>
</section>'''

ARRIVALS = [   # edit or empty this list as shipments land; no quantities, prices or shipment numbers
    ('Textar', 'Brake pads, brake discs and sensors', 'Second direct shipment from Germany'),
    ('ATE', 'Brake pads', 'Second direct shipment from Germany'),
]
def arrivals():
    if not ARRIVALS: return ''
    rows = ''.join(f'<li><b>{e(b)}</b><span>{e(w)}</span><small>{e(n)}</small><a class="btn small ghost" href="{wa_url(f"Hello Spare Autos, are these on the incoming {b} shipment? Part numbers and quantities:")}" target="_blank" rel="noopener">Ask about {e(b)}</a></li>' for b, w, n in ARRIVALS)
    return f'''<section class="arrivals" aria-labelledby="arr-title"><div class="wrap arr-grid"><div><h2 id="arr-title">Arriving early 2027.</h2><p class="lede">Two shipments are coming from Germany. Send your part numbers now and we will tell you what is on them.</p></div><ul class="arr-list">{rows}</ul></div></section>'''

def words(text):
    """Wrap each word for the hero line-rise (CSS staggers by --i)."""
    return ' '.join(f'<span class="w"><span style="--i:{i}">{e(w)}</span></span>' for i, w in enumerate(text.split()))

def home():
    track_cards = []
    for i, g in enumerate(GROUPS):
        track_cards.append(f'''<a class="tcard spot" href="{g["slug"]}.html">
  <div class="tc-media"><img src="assets/img/{g["img"]}" alt="" loading="lazy"></div>
  <div class="tc-art" aria-hidden="true">{DW.for_group(g["slug"], "bp-card")}</div>
  <div class="tc-body">
    <h3>{e(g["name"])}</h3>
    <p>{e(g["short"])}</p>
    <dl class="tc-meta"><div><dt>Lines listed</dt><dd>{g["n"]}</dd></div><div><dt>Brands</dt><dd>{e(", ".join(g["brands"][:3]))}</dd></div></dl>
    <span class="tc-go">See all {e(g["name"].lower())}</span>
  </div>
</a>''')
    track_cards.append(f'''<a class="tcard tcard-end" href="catalogue.html"><div class="tc-body"><h3>All {N} lines in one list</h3><p>Search by part number, brand or vehicle, and add straight to your quote list.</p><span class="tc-go">Open the catalogue</span></div></a>''')
    brand_tiles = ''.join(f'''<a class="brand-tile spot" data-tilt href="{brand_href(b)}"><span class="borigin">{b["origin"]}</span>{bmark(b)}<p>{e(b["buy"])}</p><span class="tag {b["tc"]}">{b["tag"]}</span></a>''' for b in BRANDS)
    movers = ''.join(line_card(p) for p in fast_movers())
    faqs = FAQ[0][1][:2] + FAQ[1][1][:1] + FAQ[2][1][:1]
    faq_html = ''.join(f'<details><summary>{e(q)}</summary><p>{a}</p></details>' for q, a in faqs)
    timeline = [
        ('1961', 'Ajay Motors opens', 'Amit Chawla\'s grandfather starts supplying parts for German cars. The business grows to around 90 dealers across India.'),
        ('2025', 'Spare Autos launches', 'A new company from the same family. Mumbai head office opens in Andheri East and the first ATE order lands from Germany.'),
        ('2026', 'Delhi, and direct imports', 'Delhi branch opens. Authorised Hella distributor; direct accounts with Textar, Zimmermann and Trucktec; MANN-FILTER and Corteco added.'),
        ('Sep–Dec 2026', 'Frankfurt and Shanghai', 'At Automechanika Frankfurt and Shanghai we met the makers behind our next ranges: radiators, oil coolers, sensors.'),
    ]
    tl = ''.join(f'<li data-draw-step><span class="when">{w}</span><h3>{t}</h3><p>{d}</p></li>' for w, t, d in timeline)
    steps = [
        ('Send the part number', 'OE or brand number, a photo of the old part, or make, model and VIN. WhatsApp, email or your quote list.'),
        ('We check fitment', 'Cross-referenced by OE number and VIN, with an alternative brand where one exists.'),
        ('You get a quote', 'Price, stock location and lead time, sent on WhatsApp or email.'),
        ('We dispatch', 'Packed in the original box and shipped from Mumbai or Delhi with a GST invoice and tracking.'),
    ]
    st = ''.join(f'<li data-draw-step><span class="n">{i+1}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for i, (t, d) in enumerate(steps))
    body = f'''
<section class="hero">
  <div class="hero-art" aria-hidden="true"><div class="bp-stage" data-cycle>{"".join(DW.for_group(g["slug"], "bp-hero" + (" is-on" if i == 0 else "")) if g["slug"] != "brakes" else DW.disc("bp-hero is-on", dim=True) for i, g in enumerate(GROUPS))}</div></div>
  <div class="wrap hero-inner">
    <div class="hero-grid">
      <div class="hero-copy">
        <h1 class="rise">{words("Genuine European car parts for Indian workshops.")}</h1>
        <p class="lede">Brakes, filters, suspension, engine mounts and seals from Hella, Textar, ATE, MANN-FILTER, Corteco and Zimmermann. Imported direct, stocked in Mumbai and Delhi, quoted on WhatsApp.</p>
        <div class="hero-ctas">
          <a class="btn magnet" href="catalogue.html"><span>Search <span data-count="{N}">{N}</span> part lines</span></a>
          <a class="btn wa" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]} WhatsApp a part list</a>
        </div>
        <div class="bp-caption" role="group" aria-label="Part group drawings">{"".join(f'<button type="button" data-show="{i}"{" aria-pressed=\"true\"" if i == 0 else " aria-pressed=\"false\""}><span>{e(g["name"])}</span><i></i></button>' for i, g in enumerate(GROUPS))}</div>
      </div>
      <div class="finder" id="finder" aria-labelledby="finder-title">
        <div class="finder-head"><span class="finder-title" id="finder-title">Find a part</span><span class="finder-live"><i></i>Replies on WhatsApp</span></div>
        <div class="tabs" role="tablist" aria-label="Search method">
          <button role="tab" id="tab-number" aria-controls="pane-number" aria-selected="true" type="button">Part number</button>
          <button role="tab" id="tab-vehicle" aria-controls="pane-vehicle" aria-selected="false" type="button" tabindex="-1">By vehicle</button>
          <button role="tab" id="tab-bulk" aria-controls="pane-bulk" aria-selected="false" type="button" tabindex="-1">Paste a list</button>
          <span class="tab-ink" aria-hidden="true"></span>
        </div>
        <div class="pane" role="tabpanel" id="pane-number" aria-labelledby="tab-number">
          <label class="sel"><span>OE or brand part number</span><input id="pn-input" placeholder="e.g. HU 7008 z or 13.0460-2785.2" autocomplete="off" spellcheck="false"></label>
          <ul class="pn-suggest" id="pn-suggest" aria-label="Matching parts"></ul>
          <button class="btn block" type="button" id="pn-add">Add to quote list</button>
          <p class="finder-note">Not in our list? Add it anyway and we'll cross-reference it.</p>
        </div>
        <div class="pane" role="tabpanel" id="pane-vehicle" aria-labelledby="tab-vehicle" hidden>
          <div class="f-grid">
            <label class="sel"><span>Make</span><select id="v-make"><option value="">Select make</option></select></label>
            <label class="sel"><span>Model</span><select id="v-model" disabled><option value="">Select model</option></select></label>
            <label class="sel"><span>Year</span><select id="v-year" disabled><option value="">Year</option></select></label>
            <label class="sel"><span>Part group</span><select id="v-group"><option value="">Any part</option><option>Brake pads</option><option>Brake discs</option><option>Oil filter</option><option>Air filter</option><option>Cabin filter</option><option>Fuel filter</option><option>Engine mount</option><option>Control arm / links</option><option>Air suspension</option><option>Oil seals &amp; gaskets</option><option>Sensors</option></select></label>
          </div>
          <button class="btn block" type="button" id="v-add">Add to quote list</button>
          <p class="finder-note">Add your VIN in the enquiry form and we'll confirm exact fitment.</p>
        </div>
        <div class="pane" role="tabpanel" id="pane-bulk" aria-labelledby="tab-bulk" hidden>
          <label class="sel"><span>One part per line, quantity optional</span><textarea id="bulk-input" rows="5" spellcheck="false" placeholder="HU 7008 z x 10&#10;13.0460-2785.2, 4&#10;92082205 2"></textarea></label>
          <button class="btn block" type="button" id="bulk-add" style="margin-top:14px">Add all to quote list</button>
          <p class="finder-note">Paste straight from your order sheet or Excel.</p>
        </div>
      </div>
    </div>
  </div>
</section>

<div class="logo-strip" aria-label="Brands we supply"><div class="wrap">
  <p class="ls-note">Bought from the maker or its official India channel</p>
  <div class="ls-row">{''.join(f'<a href="{brand_href(b)}" title="{e(b["name"])}">{bmark(b)}</a>' for b in BRANDS)}</div>
</div></div>

{ticker()}

<section class="track-sec dark" data-track id="parts" aria-labelledby="track-title">
  <div class="track-sticky">
    <div class="wrap track-head">
      <h2 id="track-title">Five part groups. One supplier.</h2>
      <p class="lede">Every line is catalogued by OE and brand number for Mercedes-Benz, BMW, Audi, VW, Skoda, Volvo, Land Rover, Jaguar, Porsche and Mini.</p>
      <div class="track-meter" aria-hidden="true"><span><b data-track-count>1</b> of {len(GROUPS) + 1}</span><i><s data-track-meter></s></i></div>
    </div>
    <div class="track-view"><div class="track" data-track-inner>{''.join(track_cards)}</div></div>
  </div>
</section>

{exploded_section()}

{arrivals()}

<section id="fast-movers">
  <div class="wrap">
    <div class="section-head split">
      <h2>A few lines we usually stock.</h2>
      <p class="lede">Add what you need to your quote list and we confirm price and live stock when we reply.</p>
    </div>
    <div class="lines">{movers}</div>
    <div class="hero-ctas" style="margin-top:28px"><a class="btn dark-btn magnet" href="catalogue.html">Open the full catalogue</a><a class="btn ghost" href="catalogue.html#downloads">{I["download"]} Download the PDF catalogue</a></div>
  </div>
</section>

<section class="heritage dark" data-draw aria-labelledby="heritage-title">
  <div class="wrap heritage-grid">
    <div class="odo-stage">
      <div class="odo" data-odo role="img" aria-label="Odometer showing the year, from 1961 to 2026">
        <div class="odo-digits">{"".join('<span class="drum"><span>' + "".join(f"<i>{d}</i>" for d in list(range(10)) + [0]) + '</span></span>' for _ in range(4))}</div>
        <div class="odo-foot"><span>Year</span><span data-odo-label>1961</span></div>
      </div>
      <p class="odo-cap">Same family, same trade. The year rolls forward as you read the timeline.</p>
    </div>
    <div>
      <h2 id="heritage-title">Three generations in German car parts.</h2>
      <p class="lede">Spare Autos is new. The family behind it has been in this trade for over sixty years.</p>
      <ol class="tl" data-draw-line>{tl}</ol>
      <p><a class="arrow-link" href="about.html">Read our story</a></p>
    </div>
  </div>
</section>

<section class="white" id="brands">
  <div class="wrap">
    <div class="section-head split">
      <h2>Names your customers already trust.</h2>
      <p class="lede">Genuine boxes, traceable batches and warranty support you can stand behind. Here is how we buy from each brand.</p>
    </div>
    <div class="brand-wall">{brand_tiles}</div>
    <p style="margin-top:22px"><a class="arrow-link" href="brands.html">What each relationship means</a></p>
  </div>
</section>

<section class="journey" data-draw aria-labelledby="journey-title">
  <div class="wrap journey-grid">
    <div class="journey-copy">
      <h2 id="journey-title">From part number to your counter.</h2>
      <p class="lede">Rare parts take longer to import, and we tell you the expected date before you commit.</p>
      <div class="hero-ctas"><a class="btn wa" href="{wa_url("Hello Spare Autos, please quote these parts:")}" target="_blank" rel="noopener">{I["wa"]} Start on WhatsApp</a><a class="btn ghost" href="sourcing.html">Hard-to-find parts</a></div>
    </div>
    <ol class="steps-line" data-draw-line>{st}</ol>
  </div>
</section>

<section class="paper-2">
  <div class="wrap">
    <div class="section-head split">
      <h2>Two cities, stock in both.</h2>
      <p class="lede">Collect from either hub or have parts shipped to your workshop. {f"Open {HOURS}." if HOURS else "Please call before you visit."}</p>
    </div>
    <div class="locs">
      <article class="loc"><div class="loc-img"><img src="assets/img/warehouse.webp" alt="Warehouse racking with boxed stock" loading="lazy" data-depth=".05"></div><div class="loc-body"><span class="role">Head office</span><div class="city">Mumbai</div><address>{"<br>".join(MUMBAI_ADDR)}</address><div class="btns"><a class="btn small ghost" href="{maps_link("MIDC Andheri East Mumbai")}" target="_blank" rel="noopener">{I["pin"]} Directions</a><a class="btn small ghost" href="contact.html">Contact details</a></div></div></article>
      <article class="loc"><div class="loc-img"><img src="assets/img/bins.webp" alt="Stockroom shelves with parts bins" loading="lazy" data-depth=".05"></div><div class="loc-body"><span class="role">Branch</span><div class="city">Delhi</div><address>{"<br>".join(DELHI_ADDR)}</address><div class="btns"><a class="btn small ghost" href="{maps_link(", ".join(DELHI_ADDR))}" target="_blank" rel="noopener">{I["pin"]} Directions</a><a class="btn small ghost" href="contact.html">Contact details</a></div></div></article>
    </div>
  </div>
</section>

<section>
  <div class="wrap cta-pair">
    {cta_band('Open a trade account.', 'For workshops, retailers and dealers: trade pricing, faster quotes with your details on file, and first word on new stock.', 'workshop-wide.webp', '<a class="btn magnet" href="trade-account.html">Apply in two minutes</a>')}
    {cta_band('Get the 2026–27 catalogue.', f'All {N} lines by part group and brand, with fitment. Keep it on your phone or print it for the counter.', 'tablet.webp', f'<a class="btn" href="downloads/SpareAutos-Parts-Catalogue-2026-27.pdf" download>{I["download"]} Download PDF</a>', '<a class="btn ghost" href="catalogue.html#downloads">All downloads</a>')}
  </div>
</section>

<section class="white">
  <div class="wrap faq-wrap">
    <div><h2>Before you order.</h2><p class="lede" style="margin-top:16px">Can't find your answer? Message us on WhatsApp or <button class="linklike" type="button" data-callback>request a call back</button>.</p><p><a class="arrow-link" href="faq.html">All questions</a></p></div>
    <div class="faq-list">{faq_html}</div>
  </div>
</section>
'''
    write('index.html', head('index.html', 'Spare Autos | Genuine European Car Parts Importer, Mumbai & Delhi',
                             f'Importer and distributor of genuine European car parts: Hella, Textar, ATE, MANN-FILTER, Corteco and more. {N} part lines, supplied from Mumbai and Delhi. WhatsApp your part numbers for a quote.')
          + header('index.html') + body + footer() + overlays(home=True))


# ------------------------------------------------------------------ CATALOGUE
def catalogue():
    opts = lambda vals: ''.join(f'<option value="{e(v)}">{e(v)}</option>' for v in vals)
    brands = [b['name'] for b in BRANDS if b['n']]
    # rows after the first page start hidden so phones paint sooner; script.js pages through them, and noscript shows them all
    rows = ''.join(part_row(p) if i < 25 else part_row(p).replace('<tr ', '<tr hidden ', 1) for i, p in enumerate(parts))
    body = page_hero('Parts <span class="gold">catalogue.</span>',
                     f'Search all {N} part lines by part number, brand, vehicle or description. Add what you need to your quote list and we reply with price and stock. No prices are shown online.',
                     [('Catalogue', None)], 'shelves.webp',
                     facts=[(N, 'Part lines'), (N_STOCK, 'Usually stocked'), (N - N_STOCK, 'Sourced to order'), (len(brands), 'Brands listed')])
    body += f'''
<section style="padding-top:40px" id="catalogue-app">
  <div class="wrap">
    <div class="cat-layout">
      <aside class="cat-filters" id="cat-filters" aria-label="Filters">
        <h2>Filter parts</h2>
        <div class="field cat-search"><label for="f-q">Part number or keyword</label><div style="position:relative">{I["search"]}<input id="f-q" type="search" placeholder="e.g. 13.0460 or W205 pads" autocomplete="off" spellcheck="false"></div></div>
        <div class="field"><label for="f-group">Part group</label><select id="f-group"><option value="">All groups</option>{opts([g["cat"] for g in GROUPS])}</select></div>
        <div class="field"><label for="f-brand">Brand</label><select id="f-brand"><option value="">All brands</option>{opts(brands)}</select></div>
        <div class="field"><label for="f-make-c">Car make</label><select id="f-make-c"><option value="">All makes</option>{opts(MAKES_USED)}</select></div>
        <div class="field"><label for="f-avail">Availability</label><select id="f-avail"><option value="">Any</option><option value="stock">Usually stocked</option><option value="order">Sourced to order</option></select></div>
        <button class="btn ghost small" type="button" id="f-reset">Reset filters</button>
        <p style="font-size:.84rem;color:var(--muted);margin:0">“Usually stocked” lines are ones we order for stock. We confirm live stock when we quote.</p>
      </aside>
      <div>
        <div class="cat-top">
          <div class="cat-count" id="cat-count" aria-live="polite"><b>{N}</b> part lines</div>
          <button class="btn small ghost filter-toggle" type="button" id="filter-toggle" aria-expanded="false" aria-controls="cat-filters">{I["filter"]} Filters</button>
        </div>
        <div class="active-chips" id="active-chips" style="margin-bottom:14px"></div>
        <noscript><style>#parts-body tr[hidden]{{display:table-row}}</style></noscript>
        {table(rows)}
        <div class="cat-empty" id="cat-empty" hidden><h3>No match for “<span id="cat-empty-q">this part</span>” in our list</h3><p style="color:var(--muted)">Our catalogue is only part of what we can supply. Add the number to your quote list and we'll check our brands and suppliers.</p><div class="hero-ctas" style="justify-content:center"><button class="btn" type="button" id="cat-empty-add">Add it to my quote list</button><a class="btn ghost" href="sourcing.html">How sourcing works</a></div></div>
        <nav class="pager" id="pager" aria-label="Pages"></nav>
      </div>
    </div>
  </div>
</section>
<section class="white" id="downloads" style="border-top:1px solid var(--line)">
  <div class="wrap">
    <div class="section-head split"><div><span class="eyebrow">Downloads</span><h2>Take the catalogue<br><span class="gold">with you.</span></h2></div><p class="lede">Keep the PDF on your phone, print it for the counter, or paste numbers straight from the Excel list. None of these files show prices.</p></div>
    {download_cards()}
  </div>
</section>
'''
    write('catalogue.html', head('catalogue.html', f'Parts Catalogue: {N} European Car Part Lines | Spare Autos',
                                 f'Search {N} genuine European car parts by part number, brand and make: Textar and ATE brakes, MANN-FILTER and Hella filters, Corteco mounts and seals, Sidem suspension. Quotes on WhatsApp.',
                                 img='shelves.webp', extra_ld=[crumbs_ld([('Catalogue', 'catalogue.html')])])
          + header('catalogue.html') + body + footer() + overlays())

# ------------------------------------------------------------------ GROUP PAGES
def group_page(g):
    sample = [p for p in g['parts'] if p['makes'] and p['fits']][:10]
    if len(sample) < 10: sample += [p for p in g['parts'] if p not in sample][:10 - len(sample)]
    types = ''.join(f'<li><div><b>{e(t)}</b><span>{c} line{"s" if c != 1 else ""} in our list</span></div></li>' for t, c in g['counts'])
    brand_chips = ''.join(f'<a class="chip" href="{next(brand_href(b) for b in BRANDS if b["name"] == n)}">{e(n)} · {sum(1 for p in g["parts"] if p["brand"] == n)}</a>' for n in g['brands'])
    make_chips = ''.join(f'<a class="chip" href="{mk_slug(m) if m in MAKE_PAGES else "catalogue.html?group=" + quote(g["cat"]) + "&amp;make=" + quote(m)}">{e(m)}</a>' for m in g['makes'])
    others = ''.join(f'<a class="group-card reveal" href="{o["slug"]}.html" style="min-height:220px"><img src="assets/img/{o["img"]}" alt="" loading="lazy"><div class="gc-body"><span class="num">Group {o["num"]}</span><h3 style="font-size:1.6rem">{e(o["name"])}</h3><div class="gc-meta"><span>{e(" · ".join(o["brands"]))}</span><span><b>{o["n"]}</b> →</span></div></div></a>' for o in GROUPS if o is not g)
    stocked = sum(p['stock'] for p in g['parts'])
    body = page_hero(e(g['name']).replace('&amp;', '<span class="gold">&amp;</span>') if '&' in g['name'] else e(g['name']) + '<span class="gold">.</span>',
                     e(g['intro']), [('Catalogue', 'catalogue.html'), (g['name'], None)], g['img'],
                     ctas=f'<a class="btn" href="catalogue.html?group={quote(g["cat"])}">See all {g["n"]} lines →</a><a class="btn wa" href="{wa_url("Hello Spare Autos, I need " + g["name"].lower() + " parts. Part numbers / vehicle:")}" target="_blank" rel="noopener">{I["wa"]} Ask on WhatsApp</a>',
                     facts=[(g['n'], 'Part lines'), (stocked, 'Usually stocked'), (len(g['brands']), 'Brand' + ('s' if len(g['brands']) != 1 else '')), (len(g['makes']), 'Car makes')], eyebrow=f'Part group {g["num"]}', art=g['slug'])
    body += f'''
<section>
  <div class="wrap split">
    <div>
      <span class="eyebrow">What we supply</span>
      <h2 class="reveal">{e(g["name"])}<br><span class="gold">in our list.</span></h2>
      <ul class="ticks">{types}</ul>
      {f'<p style="color:var(--muted)">{e(g["note"])}</p>' if g['note'] else ''}
      <h3 style="margin:26px 0 12px;font-size:1rem">Brands</h3><div class="chips">{brand_chips}</div>
      <h3 style="margin:22px 0 12px;font-size:1rem">Car makes</h3><div class="chips">{make_chips}</div>
    </div>
    <div class="split-media reveal" style="aspect-ratio:4/4.4"><img src="assets/img/{g["img2"]}" alt="" loading="lazy"><div class="cap"><b>Fitment checked.</b> Send the VIN with your enquiry and we confirm the exact part before dispatch.</div></div>
  </div>
</section>
<section class="white" style="border-top:1px solid var(--line);border-bottom:1px solid var(--line)">
  <div class="wrap">
    <div class="section-head split"><div><span class="eyebrow">From the catalogue</span><h2>Sample <span class="gold">lines.</span></h2></div><p class="lede">{len(sample)} of {g["n"]} {e(g["name"].lower())} lines. Open the catalogue to filter by make, brand or part number.</p></div>
    {table("".join(part_row(p) for p in sample), tid="g-table", body_id="g-body")}
    <div class="hero-ctas" style="margin-top:24px"><a class="btn dark-btn" href="catalogue.html?group={quote(g["cat"])}">All {g["n"]} {e(g["name"].lower())} lines →</a><button class="btn ghost" type="button" data-open-quote>View my quote list</button></div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><span class="eyebrow">Other part groups</span><h2>One supplier for<br><span class="gold">the whole job.</span></h2></div>
    <div class="grid g-4">{others}</div>
  </div>
</section>
<section class="dark" style="padding:0"><div class="wrap" style="padding-top:56px;padding-bottom:56px">{cta_band("Need a part that isn't <span class='gold'>listed?</span>", "Send the number or a photo of the old part. We check our brands, cross-reference OE numbers and ask our suppliers in Europe.", "workshop-lift.webp", f'<a class="btn" href="sourcing.html">Hard-to-find parts →</a>', f'<a class="btn ghost" href="contact.html#enquiry">Send an enquiry</a>')}</div></section>
'''
    desc = f'{g["name"]} for European cars: {g["n"]} lines from {", ".join(g["brands"])} for {", ".join(g["makes"][:6])} and more. Genuine parts, stock in Mumbai and Delhi, quotes on WhatsApp.'
    write(g['slug'] + '.html', head(g['slug'] + '.html', f'{g["name"]} for European Cars: {", ".join(g["brands"][:3])} | Spare Autos', desc, img=g['img'],
                                     extra_ld=[crumbs_ld([('Catalogue', 'catalogue.html'), (g['name'], g['slug'] + '.html')])])
          + header(g['slug'] + '.html') + body + footer() + overlays())

# ------------------------------------------------------------------ BRANDS
def brands():
    rows = []
    for b in BRANDS:
        groups = ''.join(f'<a class="chip" href="{g["slug"]}.html">{e(g["name"])}</a>' for g in b['groups']) or '<span class="chip">On request</span>'
        facts = f'<div><b>{b["n"]}</b><span>lines in our list</span></div>' if b['n'] else '<div><b>—</b><span>sourced per enquiry</span></div>'
        if b['makes']: facts += f'<div><b>{len(b["makes"])}</b><span>car makes</span></div>'
        link = f'<a class="btn small dark-btn" href="{brand_href(b)}">{e(b["name"])} parts page</a> <a class="btn small ghost" href="catalogue.html?brand={quote(b["name"])}">Search {b["n"]} lines</a>' if b['n'] else f'<a class="btn small dark-btn" href="{wa_url("Hello Spare Autos, I need " + b["name"] + " parts. Part numbers:")}" target="_blank" rel="noopener">Ask for {e(b["name"])} parts →</a>'
        rows.append(f'''<article class="brand-row" id="{b["slug"]}"><div>{bmark(b, True)}<h2 class="sr-only">{e(b["name"])}</h2><div class="borigin">{b["name"]} · {b["origin"]}</div><span class="tag {b["tc"]}">{b["tag"]}</span></div>
<div><p style="font-size:1.05rem;color:var(--text)">{e(b["about"])}</p><p><b>What we buy:</b> {e(b["buy"])}</p><div class="facts">{facts}</div><div class="chips" style="margin-bottom:18px">{groups}</div>{link}</div></article>''')
    legend = ''.join(f'<div><span class="tag {c}">{t}</span><span>{e(d)}</span></div>' for c, t, d in TAGS if any(b['tc'] == c for b in BRANDS))
    body = page_hero('Brands we <span class="gold">carry.</span>', f'{NB} European brands, bought from the manufacturer or its official channel. Here is exactly how we work with each one.',
                     [('Brands', None)], 'warehouse.webp', facts=[(NB, 'Brands'), (sum(b['tag'] == 'Direct import' for b in BRANDS) + 1, 'Imported direct'), (sum(b['tag'] == 'Authorised distributor' for b in BRANDS), 'Authorised distributorships'), (N, 'Lines listed')])
    body += f'''
<section style="padding-top:48px">
  <div class="wrap">
    <div class="card" style="margin-bottom:40px"><h2 class="h3">What the labels mean</h2><div class="legend">{legend}</div></div>
    {''.join(rows)}
    <div class="card" style="margin-top:40px;display:flex;flex-wrap:wrap;gap:18px;align-items:center;justify-content:space-between"><div><h3>Need another brand?</h3><p>Send the part number. We can often source other European brands through our suppliers.</p></div><a class="btn" href="sourcing.html">Hard-to-find parts →</a></div>
  </div>
</section>
'''
    write('brands.html', head('brands.html', 'Brands: Hella, Textar, ATE, MANN-FILTER, Corteco, Sidem | Spare Autos',
                              'Authorised Hella and Textar distributor and direct importer of ATE and Sidem. Also MANN-FILTER, Corteco, Hengst and Zimmermann. Genuine European car parts in Mumbai and Delhi.',
                              img='warehouse.webp', extra_ld=[crumbs_ld([('Brands', 'brands.html')])])
          + header('brands.html') + body + footer() + overlays())

# ------------------------------------------------------------------ SOURCING
def sourcing():
    body = page_hero('Hard-to-find <span class="gold">parts.</span>',
                     'Discontinued numbers, older models and low-volume parts. Send us what you have, even just a photo, and we will track it down through our brands and suppliers in Europe.',
                     [('Hard-to-find parts', None)], 'workshop-lift.webp',
                     ctas=f'<a class="btn wa" href="{wa_url("Hello Spare Autos, I am looking for a hard-to-find part. Photo / part number / VIN:")}" target="_blank" rel="noopener">{I["wa"]} Send a photo on WhatsApp</a><a class="btn ghost" href="#source-form">Fill in the form</a>')
    body += f'''
<section>
  <div class="wrap">
    <div class="section-head center"><span class="eyebrow">How sourcing works</span><h2>From a photo to<br>a part <span class="gold">in your hand.</span></h2></div>
    <div class="steps four">
      <div class="step reveal"><span class="n">1</span><h3>Send what you have</h3><p>A part number, a photo of the old part or its label, or the vehicle's VIN.</p></div>
      <div class="step reveal"><span class="n">2</span><h3>We identify it</h3><p>We cross-reference OE and brand numbers using TecDoc catalogue data, and find alternatives.</p></div>
      <div class="step reveal"><span class="n">3</span><h3>Quote with lead time</h3><p>You get the price, the brand and the expected date before you commit.</p></div>
      <div class="step reveal"><span class="n">4</span><h3>Import and dispatch</h3><p>We bring it in under our own importer registration and ship it with a GST invoice.</p></div>
    </div>
  </div>
</section>
<section class="dark">
  <div class="wrap split">
    <div>
      <span class="eyebrow">What we can find</span>
      <h2 class="reveal">The parts other<br>suppliers <span class="gold">give up on.</span></h2>
      <ul class="ticks">
        <li><div><b>Discontinued and superseded numbers</b><span>We trace the current replacement from the old OE number.</span></div></li>
        <li><div><b>Older and lower-volume models</b><span>Parts for European cars that are rare on Indian roads.</span></div></li>
        <li><div><b>OE-equivalent alternatives</b><span>When the original is slow or costly, we offer a quality brand that fits.</span></div></li>
        <li><div><b>Bulk and repeat orders</b><span>Regular lists for workshops and dealers, consolidated into one shipment.</span></div></li>
      </ul>
    </div>
    <div class="split-media reveal"><img src="assets/img/phone-order.webp" alt="Mechanic sending a part photo from his phone" loading="lazy" style="object-position:50% 30%"><div class="cap"><b>Tip:</b> a clear photo of the part's label or stamped number is often enough.</div></div>
  </div>
</section>
<section id="source-form">
  <div class="wrap two-col">
    <div>
      <span class="eyebrow">Request a part</span>
      <h2>Tell us what<br>you're <span class="gold">looking for.</span></h2>
      <p class="lede" style="margin:16px 0 26px">The more you send, the faster we can confirm it. For photos, WhatsApp is quickest.</p>
      <form class="form-card" data-form data-subject="Hard-to-find part request" data-intro="Hello Spare Autos, please help me source this part:" novalidate>
        <div class="form-grid">
          <div class="field"><label for="s-name">Your name <span class="req">*</span></label><input id="s-name" autocomplete="name" required><span class="err">Please enter your name.</span></div>
          <div class="field"><label for="s-phone">Phone / WhatsApp <span class="req">*</span></label><input id="s-phone" type="tel" autocomplete="tel" required><span class="err">Please enter a phone number.</span></div>
          <div class="field"><label for="s-business">Business</label><input id="s-business" autocomplete="organization"></div>
          <div class="field"><label for="s-city">City</label><input id="s-city" autocomplete="address-level2"></div>
          <div class="field full"><label for="s-vehicle">Vehicle <span class="opt">(make, model, year)</span></label><input id="s-vehicle" placeholder="e.g. BMW 5 Series E60, 2009"></div>
          <div class="field full"><label for="s-vin">VIN / chassis number</label><input id="s-vin" class="mono" maxlength="17" autocomplete="off" spellcheck="false"></div>
          <div class="field full"><label for="s-part">Part description or numbers <span class="req">*</span></label><textarea id="s-part" required placeholder="What the part is, any numbers on it, quantity"></textarea><span class="err">Please describe the part.</span></div>
          <div class="field full"><label for="s-when">How soon do you need it?</label><select id="s-when"><option>Flexible, best price</option><option>Within a week</option><option>Urgent</option></select></div>
          <div class="form-actions"><button class="btn wa" type="button" data-send="wa">{I["wa"]} Send on WhatsApp</button><button class="btn ghost" type="submit">{I["mail"]} Email instead</button></div>
          <p class="form-note" role="status"></p>
        </div>
      </form>
    </div>
    <div class="contact-aside">
      <div class="card"><div class="ic">{I["camera"]}</div><h3>Send photos on WhatsApp</h3><p>Photograph the part, any label or stamped number, and the car's VIN plate.</p><p style="margin-top:14px"><a class="btn wa small" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]} {PHONE}</a></p></div>
      <div class="card"><div class="ic">{I["globe"]}</div><h3>Direct from Europe</h3><p>We are a registered importer with direct lines to ATE, Textar and Sidem, and we visit international trade fairs to meet manufacturers.</p></div>
      <div class="card"><div class="ic">{I["receipt"]}</div><h3>No surprises</h3><p>Price, brand and expected date are confirmed before you pay. Every order ships with a GST invoice.</p></div>
    </div>
  </div>
</section>
'''
    write('sourcing.html', head('sourcing.html', 'Hard-to-Find European Car Parts Sourced to Order | Spare Autos',
                                'Discontinued, rare or unlisted European car parts? Send a part number, photo or VIN and Spare Autos will source it from our brands and suppliers in Europe, with a quoted lead time.',
                                img='workshop-lift.webp', extra_ld=[crumbs_ld([('Hard-to-find parts', 'sourcing.html')])])
          + header('sourcing.html') + body + footer() + overlays())

# ------------------------------------------------------------------ ABOUT
def about():
    creds = [('id', 'Registered importer', 'Importer-Exporter Code (IEC) from DGFT, so we import directly from Europe.'),
             ('receipt', 'GST registered', 'Registered in Maharashtra and Delhi. Every order ships with a GST invoice.'),
             ('shield', 'Authorised &amp; direct', 'Authorised Hella distributor for Delhi, with direct import accounts at TMD Friction (Textar), AUMOVIO (ATE), Zimmermann and Trucktec.'),
             ('box', 'Udyam MSME', 'Registered micro and small enterprise, with EPR registration for packaging.')]
    cred_html = ''.join(f'<div class="card reveal"><div class="ic">{I[i]}</div><b>{t}</b><p>{d}</p></div>' for i, t, d in creds)
    body = page_hero('About Spare <span class="gold">Autos.</span>',
                     'A specialist importer and distributor of genuine European car parts, built to give Indian workshops the right part, in a genuine box, without the guesswork.',
                     [('About', None)], 'india-workshop.webp', facts=[('1961', 'Family in the trade since'), ('2025', 'Spare Autos launched'), (NB, 'European brands'), ('2', 'Stocking hubs')])
    body += f'''
<section>
  <div class="wrap split">
    <div>
      <span class="eyebrow">Our story</span>
      <h2 class="reveal">Three generations<br>in <span class="gold">German car parts.</span></h2>
      <p class="lede" style="margin-top:18px">Our family has supplied parts for German cars since 1961, when Amit Chawla's grandfather founded Ajay Motors. Over the decades it grew into a family business with a network of around 90 dealers across India.</p>
      <p>Amit launched Spare Autos in late 2025 to carry that experience forward with a sharper focus: genuine European brands, imported directly, for the workshops and dealers who service European cars today.</p>
      <p>We import directly from Europe under our own importer registration and work as an authorised distributor for leading brands in India. Stock is held in two hubs, Mumbai and Delhi, so parts reach workshops across the country quickly.</p>
      <p>We sell to the trade: garages, workshops, retailers and dealers. Every enquiry is matched by OE and brand part number, and checked against the vehicle before anything ships.</p>
    </div>
    <div class="split-media reveal" style="aspect-ratio:4/4.6"><img src="assets/img/workshop-wide.webp" alt="Car on a lift in a service workshop" loading="lazy"></div>
  </div>
</section>
<section class="white" style="border-top:1px solid var(--line);border-bottom:1px solid var(--line)">
  <div class="wrap">
    <div class="section-head split"><div><span class="eyebrow">Credentials</span><h2>Registered,<br><span class="gold">authorised, traceable.</span></h2></div><p class="lede">Registration numbers are printed on every invoice and shared on request when you open a trade account.</p></div>
    <div class="cred">{cred_html}</div>
  </div>
</section>
<section>
  <div class="wrap two-col">
    <div>
      <span class="eyebrow">Milestones</span>
      <h2 style="margin-bottom:32px">How we've <span class="gold">grown.</span></h2>
      <ol class="timeline">
        <li><span class="when">1961</span><h3>A family business begins</h3><p>Ajay Motors is founded to supply parts for German cars, and grows to around 90 dealers across India.</p></li>
        <li><span class="when">2025</span><h3>Spare Autos launched</h3><p>Mumbai head office opens in Andheri East (MIDC) and our first ATE order is imported from Germany.</p></li>
        <li><span class="when">Early 2026</span><h3>Delhi branch and new brands</h3><p>Delhi branch opens in North Delhi. We become an authorised Hella distributor and add Corteco and Sidem.</p></li>
        <li><span class="when">Mid 2026</span><h3>Textar and MANN-FILTER</h3><p>First Textar order imported directly, and MANN-FILTER added to our filter range.</p></li>
        <li><span class="when">Sep 2026</span><h3>Automechanika Frankfurt &amp; our first catalogue</h3><p>Meetings with European and Asian manufacturers at the world's leading aftermarket fair, and our 2026–27 catalogue with {N} lines.</p></li>
        <li><span class="when">Oct–Nov 2026</span><h3>Zimmermann and Trucktec</h3><p>Direct accounts opened with Otto Zimmermann and Trucktec, and second direct shipments placed with ATE and Textar.</p></li>
        <li><span class="when">Dec 2026</span><h3>Automechanika Shanghai</h3><p>Asia's largest auto-parts fair: we met manufacturers of radiators, oil coolers, sensors and rubber-metal parts to widen our range.</p></li>
      </ol>
    </div>
    <div class="contact-aside">
      <div class="card"><div class="ic">{I["globe"]}</div><h3>Trade fairs in 2026</h3><p><b>Automechanika Frankfurt</b>, September, and <b>Automechanika Shanghai</b>, 2–5 December. We go to meet manufacturers, compare quality and bring better prices home.</p></div>
      <div class="card"><div class="ic">{I["shield"]}</div><h3>Insured imports</h3><p>We take marine insurance on our import shipments, and a customs agent clears them for us at the port.</p></div>
      <div class="card"><div class="ic">{I["users"]}</div><h3>Who we supply</h3><p>Independent workshops, multi-brand service centres, parts retailers and dealers servicing European cars.</p></div>
      <div class="card"><div class="ic">{I["target"]}</div><h3>How we work</h3><p>Genuine parts only, fitment checked before dispatch, honest lead times, and a GST invoice on every order. We also train with our brands, such as Zimmermann's seminar on avoiding repair comebacks.</p></div>
    </div>
  </div>
</section>
<section class="dark">
  <div class="wrap"><blockquote style="margin:0"><p class="quote-block">The right part, in a genuine box, <span class="gold">on the next truck out.</span></p><cite>Spare Autos · Mumbai &amp; Delhi</cite></blockquote>
  <div class="hero-ctas" style="margin-top:32px"><a class="btn" href="trade-account.html">Open a trade account →</a><a class="btn ghost" href="contact.html">Contact us</a></div></div>
</section>
'''
    write('about.html', head('about.html', 'About Spare Autos: European Car Parts Importer in Mumbai & Delhi',
                             'Spare Autos, launched in 2025 by Amit Chawla from a family in German car parts since 1961, imports genuine European car parts. Authorised Hella distributor; direct importer of Textar and ATE.',
                             img='india-workshop.webp', extra_ld=[crumbs_ld([('About', 'about.html')])])
          + header('about.html') + body + footer() + overlays())

# ------------------------------------------------------------------ CONTACT
def contact():
    def loc(role, city, addr, q, z, img):
        return f'''<article class="loc reveal"><div class="loc-map" data-map="{e(maps_embed(q, z))}" data-title="Map of Spare Autos {city}"><button class="btn small dark-btn" type="button" data-load-map>{I["pin"]} Show map of {city}</button><span>Loads from Google Maps</span></div>
<div class="loc-body"><span class="role">{role}</span><div class="city">{city}</div><address>{"<br>".join(addr)}</address>
<dl class="kv"><dt>{"Hours" if HOURS else "Visits"}</dt><dd>{HOURS_TEXT}</dd><dt>Phone</dt><dd><a href="tel:{TEL}">{PHONE}</a></dd><dt>WhatsApp</dt><dd><a href="https://wa.me/{WA}" target="_blank" rel="noopener">{PHONE}</a></dd><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></dl>
<div class="btns"><a class="btn small" href="{maps_link(q)}" target="_blank" rel="noopener">{I["pin"]} Get directions</a><a class="btn small ghost" href="tel:{TEL}">{I["phone"]} Call</a></div></div></article>'''
    body = page_hero('Contact &amp; <span class="gold">locations.</span>', f'Call, WhatsApp or email us, or visit either hub. {f"We are open {HOURS}." if HOURS else "Please call before you visit."}',
                     [('Contact', None)], 'dispatch.webp',
                     ctas=f'<a class="btn wa" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]} WhatsApp {PHONE}</a><a class="btn ghost" href="tel:{TEL}">{I["phone"]} Call us</a><button class="btn ghost" type="button" data-callback>Request a call back</button>')
    body += f'''
<section style="padding-top:48px">
  <div class="wrap">
    <div class="grid g-4" style="margin-bottom:40px">
      <a class="card reveal" href="tel:{TEL}" style="text-decoration:none"><div class="ic">{I["phone"]}</div><h2 class="h3">Call</h2><p>{PHONE}</p></a>
      <a class="card reveal" href="https://wa.me/{WA}" target="_blank" rel="noopener" style="text-decoration:none"><div class="ic" style="color:var(--wa)">{I["wa"]}</div><h2 class="h3">WhatsApp</h2><p>Fastest for quotes and photos</p></a>
      <a class="card reveal" href="mailto:{EMAIL}" style="text-decoration:none"><div class="ic">{I["mail"]}</div><h2 class="h3">Email</h2><p style="word-break:break-all">{EMAIL}</p></a>
      <div class="card reveal"><div class="ic">{I["clock"]}</div><h2 class="h3">{"Hours" if HOURS else "Visiting us"}</h2><p>{HOURS + "<br>Closed Sunday" if HOURS else "Call or WhatsApp first, so your parts are ready."}</p></div>
    </div>
    <div class="locs">
      {loc("West · Head office", "Mumbai", MUMBAI_ADDR, "MIDC Andheri East Mumbai Maharashtra", 14, "warehouse.webp")}
      {loc("North · Branch", "Delhi", DELHI_ADDR, "Bhalswa Village Delhi 110033", 15, "bins.webp")}
    </div>
  </div>
</section>
<section class="white" id="enquiry" style="border-top:1px solid var(--line)">
  <div class="wrap two-col">
    <div>
      <span class="eyebrow">Request a quote</span>
      <h2>Send us your<br><span class="gold">part list.</span></h2>
      <p class="lede" style="margin:16px 0 26px">Items in your quote list are filled in for you. We reply with price, brand options and availability.</p>
      {enquiry_form()}
    </div>
    <div class="contact-aside">
      <div class="card"><div class="ic">{I["chat"]}</div><h3>What to include</h3><p>OE or brand part numbers and quantities. If you don't have numbers, the make, model, year and VIN let us find them.</p></div>
      <div class="card"><div class="ic">{I["truck"]}</div><h3>Delivery</h3><p>Collect from Mumbai or Delhi, or we ship across India by surface express and share tracking.</p></div>
      <div class="card"><div class="ic">{I["users"]}</div><h3>Trade customers</h3><p>Workshops, retailers and dealers can <a href="trade-account.html">open a trade account</a> for trade pricing and faster quotes.</p></div>
    </div>
  </div>
</section>
'''
    write('contact.html', head('contact.html', 'Contact Spare Autos: Phone, WhatsApp, Mumbai & Delhi Addresses',
                               f'Call or WhatsApp Spare Autos on {PHONE}, email {EMAIL}, or visit our Mumbai (Andheri East MIDC) and Delhi (Bhalswa) hubs.{f" Open {HOURS}." if HOURS else ""}',
                               img='dispatch.webp', extra_ld=[crumbs_ld([('Contact', 'contact.html')])])
          + header('contact.html') + body + footer() + overlays())

# ------------------------------------------------------------------ TRADE ACCOUNT
def trade():
    makes = ''.join(f'<label><input type="checkbox" value="{m}"> {m}</label>' for m in VEHICLES.keys())
    brands = ''.join(f'<label><input type="checkbox" value="{b["name"]}"> {b["name"]}</label>' for b in BRANDS)
    groups = ''.join(f'<label><input type="checkbox" value="{g["name"]}"> {e(g["name"])}</label>' for g in GROUPS)
    body = page_hero('Open a trade <span class="gold">account.</span>', 'For workshops, multi-brand service centres, parts retailers and dealers. Tell us about your business and we will set you up for trade pricing.',
                     [('Trade account', None)], 'workshop-wide.webp')
    body += f'''
<section style="padding-top:48px">
  <div class="wrap">
    <div class="grid g-4" style="margin-bottom:48px">
      <div class="card reveal"><div class="ic">{I["receipt"]}</div><h2 class="h3">Trade pricing</h2><p>Pricing for registered businesses, with GST invoices for input credit.</p></div>
      <div class="card reveal"><div class="ic">{I["chat"]}</div><h2 class="h3">Faster quotes</h2><p>Your details and vehicles on file, so a WhatsApp list is all we need.</p></div>
      <div class="card reveal"><div class="ic">{I["box"]}</div><h2 class="h3">Repeat orders</h2><p>Regular lists for your fast movers, consolidated and dispatched together.</p></div>
      <div class="card reveal"><div class="ic">{I["globe"]}</div><h2 class="h3">First word on stock</h2><p>New brands, container arrivals and special prices, sent to you first.</p></div>
    </div>
    <div class="two-col">
      <form class="form-card" data-form data-subject="Trade account application" data-intro="Hello Spare Autos, I would like to open a trade account." novalidate>
        <div class="form-grid">
          <div class="field"><label for="t-business">Business name <span class="req">*</span></label><input id="t-business" autocomplete="organization" required><span class="err">Please enter your business name.</span></div>
          <div class="field"><label for="t-type">Business type <span class="req">*</span></label><select id="t-type" required><option value="">Select</option><option>Independent workshop</option><option>Multi-brand service centre</option><option>Parts retailer</option><option>Dealer / distributor</option><option>Fleet operator</option><option>Other</option></select><span class="err">Please choose a type.</span></div>
          <div class="field"><label for="t-name">Contact person <span class="req">*</span></label><input id="t-name" autocomplete="name" required><span class="err">Please enter a name.</span></div>
          <div class="field"><label for="t-phone">Phone / WhatsApp <span class="req">*</span></label><input id="t-phone" type="tel" autocomplete="tel" required><span class="err">Please enter a phone number.</span></div>
          <div class="field"><label for="t-email">Email</label><input id="t-email" type="email" autocomplete="email"><span class="err">Please check the email address.</span></div>
          <div class="field"><label for="t-city">City <span class="req">*</span></label><input id="t-city" autocomplete="address-level2" required><span class="err">Please enter your city.</span></div>
          <div class="field"><label for="t-gst">GSTIN <span class="opt">(optional)</span></label><input id="t-gst" class="mono" maxlength="15" autocomplete="off" spellcheck="false"></div>
          <div class="field"><label for="t-spend">Monthly parts purchases</label><select id="t-spend"><option value="">Prefer not to say</option><option>Under ₹50,000</option><option>₹50,000 – ₹2 lakh</option><option>₹2 – 5 lakh</option><option>Over ₹5 lakh</option></select></div>
          <div class="field full" data-label="Makes serviced"><label>Makes you service</label><div class="chk">{makes}</div></div>
          <div class="field full" data-label="Part groups"><label>Part groups you buy</label><div class="chk">{groups}</div></div>
          <div class="field full" data-label="Brands of interest"><label>Brands of interest</label><div class="chk">{brands}</div></div>
          <div class="field full"><label for="t-notes">Anything else?</label><textarea id="t-notes" style="min-height:90px"></textarea></div>
          <div class="form-actions"><button class="btn" type="submit">{I["mail"]} Email application</button><button class="btn wa" type="button" data-send="wa">{I["wa"]} Send on WhatsApp</button></div>
          <p class="form-note" role="status"></p>
        </div>
      </form>
      <div class="contact-aside">
        <div class="card"><h3>What happens next</h3><ol style="margin:10px 0 0;padding-left:20px;color:var(--muted)"><li>We call to understand your business.</li><li>We confirm your trade pricing and payment options.</li><li>Send your first parts list on WhatsApp and we quote.</li></ol></div>
        <div class="split-media" style="aspect-ratio:4/3"><img src="assets/img/tablet.webp" alt="Mechanic checking parts on a tablet" loading="lazy"></div>
        <div class="card"><h3>Questions first?</h3><p>Call or WhatsApp <a href="tel:{TEL}">{PHONE}</a>, or <button class="linklike" type="button" data-callback>request a call back</button>.</p></div>
      </div>
    </div>
  </div>
</section>
'''
    write('trade-account.html', head('trade-account.html', 'Open a Trade Account: Workshops, Retailers & Dealers | Spare Autos',
                                     'Trade accounts for workshops, service centres, parts retailers and dealers: trade pricing on genuine European car parts, GST invoices, faster WhatsApp quotes.',
                                     img='workshop-wide.webp', extra_ld=[crumbs_ld([('Trade account', 'trade-account.html')])])
          + header('trade-account.html') + body + footer() + overlays())

# ------------------------------------------------------------------ FAQ
FAQ = [
    ('Parts & fitment', [
        ('Are your parts genuine?', 'Yes. We buy from the manufacturer or its official channel in India, and every part ships in the brand\'s original packaging. We don\'t sell copies or unbranded parts.'),
        ('How do you make sure a part fits my car?', 'We match every enquiry by OE or brand part number. If you don\'t have one, send the make, model, year and VIN (chassis number) and we check fitment against catalogue data before quoting.'),
        ('Can you source a part that isn\'t in your catalogue?', f'Usually, yes. Our {N}-line catalogue is only part of what we can supply. Send the part number or a photo and we\'ll check our brands and our suppliers in Europe. <a href="sourcing.html">How sourcing works</a>.'),
        ('What does "usually stocked" mean?', 'It marks lines we order for stock in Mumbai or Delhi. Stock changes daily, so we confirm availability when we quote. "Sourced to order" lines are imported or ordered for your enquiry.'),
        ('Do you offer alternative brands?', 'Where a part is available from more than one of our brands, we quote the options so you can choose on price and availability.'),
    ]),
    ('Ordering & prices', [
        ('Why don\'t you show prices online?', 'Prices depend on the brand, quantity and current import costs, so we quote per enquiry. Send your list on WhatsApp and we reply with price and availability.'),
        ('How do I place an order?', 'Add parts to your quote list and send it on WhatsApp or email, or send the numbers directly. We confirm fitment, price and stock, and dispatch once you confirm.'),
        ('Do you sell to individual car owners?', 'We mainly supply workshops, retailers and dealers. Car owners are welcome to enquire; we may point you to a partner workshop for fitting.'),
        ('How can I pay?', 'By bank transfer (NEFT, RTGS or IMPS), UPI or card. Payment details are on your quote and GST invoice.'),
        ('How do I open a trade account?', 'Fill in the <a href="trade-account.html">trade account form</a> or message us on WhatsApp. We\'ll call to set you up.'),
    ]),
    ('Delivery & invoices', [
        ('Do you ship outside Mumbai and Delhi?', 'Yes. We ship across India by surface express and share tracking once your order is dispatched. You can also collect from either hub.'),
        ('How fast can you dispatch?', 'Parts in stock at Mumbai or Delhi usually go out once your order is confirmed. Items we import to order take longer, and we tell you the expected date when we quote.'),
        ('Do I get a GST invoice?', 'Yes. Every order comes with a GST tax invoice, so registered businesses can claim input credit.'),
        ('What if a part is wrong or faulty?', 'Contact us straight away with the invoice number and photos. Brand warranty applies to manufacturing defects, and we handle the claim with the brand for you.'),
    ]),
]
def faq():
    groups = ''.join(f'<div class="faq-group"><h2>{e(t)}</h2><div class="faq-list">' + ''.join(f'<details><summary>{e(q)}</summary><p>{a}</p></details>' for q, a in qs) + '</div></div>' for t, qs in FAQ)
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a)}} for _, qs in FAQ for q, a in qs]}
    body = page_hero('Frequently asked <span class="gold">questions.</span>', 'Ordering, fitment, delivery and invoices. Still stuck? Message us on WhatsApp.', [('FAQ', None)], 'workshop-lift.webp')
    body += f'''<section style="padding-top:56px"><div class="wrap two-col"><div>{groups}</div><div class="contact-aside" style="position:sticky;top:calc(var(--header-h) + 20px)">
<div class="card"><div class="ic" style="color:var(--wa)">{I["wa"]}</div><h3>Ask us directly</h3><p>Quickest for part questions and quotes.</p><p style="margin-top:14px"><a class="btn wa small" href="https://wa.me/{WA}" target="_blank" rel="noopener">{I["wa"]} WhatsApp us</a></p></div>
<div class="card"><div class="ic">{I["phone"]}</div><h3>Prefer a call?</h3><p>{HOURS or "Leave your number and we will ring you."}</p><p style="margin-top:14px"><button class="btn small ghost" type="button" data-callback>Request a call back</button></p></div></div></div></section>'''
    write('faq.html', head('faq.html', 'FAQ: Ordering, Fitment, Delivery & GST Invoices | Spare Autos',
                           'Answers about genuine parts, fitment checks, prices, delivery across India, GST invoices and trade accounts at Spare Autos.',
                           img='workshop-lift.webp', extra_ld=[ld, crumbs_ld([('FAQ', 'faq.html')])])
          + header('faq.html') + body + footer() + overlays())

# ------------------------------------------------------------------ CREDITS / 404
def credits():
    rows = ''.join(f'<tr><td><img src="assets/img/{f}" alt="" loading="lazy"></td><td>{e(d)}</td><td>{e(n) if n else "Pexels contributor"}</td><td><a href="https://www.pexels.com/photo/{pid}/" target="_blank" rel="noopener">pexels.com/photo/{pid}</a></td></tr>' for f, pid, n, d in PHOTOS)
    body = page_hero('Photo <span class="gold">credits.</span>', 'Photos on this site are from Pexels and used under the Pexels License, which allows free commercial use. They illustrate the kind of work our parts go into; they are not photos of our premises.', [('Photo credits', None)], 'bins.webp')
    body += f'<section style="padding-top:48px"><div class="wrap"><div style="overflow-x:auto"><table class="credits-table"><thead><tr><th>Photo</th><th>Subject</th><th>Photographer</th><th>Source</th></tr></thead><tbody>{rows}</tbody></table></div><p style="margin-top:20px;color:var(--muted)">Brand names, logos and part numbers belong to their respective owners and are used only to identify the parts we supply. The Hella, Textar, ATE, Corteco and Zimmermann logos are taken from the brands&#39; own websites; the MANN-FILTER logo from a public vector-logo library.</p></div></section>'
    write('credits.html', head('credits.html', 'Photo Credits | Spare Autos', 'Credits for the photos used on the Spare Autos website.', img='bins.webp', noindex=False) + header('credits.html') + body + footer() + overlays())

def notfound():
    body = f'''<section class="nf"><div class="wrap"><div class="code">404</div><h1 style="font-size:2.4rem;margin:12px 0">Page not found</h1><p class="lede" style="margin:0 auto 26px">That page has moved or never existed. Try the catalogue or search for a part number.</p><div class="hero-ctas" style="justify-content:center"><a class="btn" href="index.html">Go home</a><a class="btn ghost" href="catalogue.html">Open the catalogue</a><button class="btn ghost" type="button" data-open-search>{I["search"]} Search</button></div></div></section>'''
    # absolute base so the page works at any depth on GitHub Pages
    h = head('404.html', 'Page not found | Spare Autos', 'This page could not be found.', noindex=True).replace('<head>', f'<head>\n<base href="{BASE}">')
    write('404.html', h + header('') + body + footer() + overlays())

# ------------------------------------------------------------------ BRAND AND CAR-MAKE PAGES
def item_ld(name, page, desc, ps):
    return {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': name, 'url': BASE + page, 'description': desc, 'isPartOf': {'@id': BASE + '#site'},
            'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(ps), 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1, 'name': f"{p['brand']} {p['pn']} {p['desc']}"} for i, p in enumerate(ps[:30])]}}

def matrix(rows, cols, cell, corner):
    """Small count table: rows and cols are labels, cell(r, c) gives (number, link)."""
    head_ = ''.join(f'<th scope="col">{e(c)}</th>' for c in cols)
    out = []
    for r in rows:
        tds = ''
        for c in cols:
            n, u = cell(r, c)
            tds += f'<td><a href="{u}" aria-label="{n} {e(r)} {e(c)} lines">{n}</a></td>' if n else '<td><span aria-hidden="true">–</span><span class="sr-only">none</span></td>'
        out.append(f'<tr><th scope="row">{e(r)}</th>{tds}</tr>')
    return f'<div class="mx-wrap" tabindex="0" role="region" aria-label="{e(corner)}"><table class="mx"><thead><tr><th scope="col">{e(corner)}</th>{head_}</tr></thead><tbody>{"".join(out)}</tbody></table></div>'

def cat_url(**k): return 'catalogue.html?' + '&amp;'.join(f'{a}={quote(v)}' for a, v in k.items())

def group_blocks(ps, label, extra, cap=18):
    out = []
    for g in GROUPS:
        gp = sorted([p for p in ps if p['cat'] == g['cat']], key=lambda p: (not p['stock'], not p['fits'], p['brand'], p['pn']))
        if not gp: continue
        more = f'<p style="margin-top:16px"><a class="btn small dark-btn" href="{cat_url(group=g["cat"], **extra)}">See all {len(gp)} lines</a></p>' if len(gp) > cap else ''
        out.append(f'<div class="pblock"><h2 class="h-sm">{e(label)} {e(g["name"].lower())} <span class="cnt">{len(gp)} line{"s" if len(gp) != 1 else ""}</span></h2>{table("".join(part_row(p) for p in gp[:cap]), tid="t-" + g["slug"], body_id="b-" + g["slug"])}{more}</div>')
    return ''.join(out)

def brand_page(b):
    ps = by_brand[b['name']]; page = brand_href(b)
    top = max(b['groups'], key=lambda g: sum(p['cat'] == g['cat'] for p in ps))
    kinds = ', '.join(g['name'].lower() for g in b['groups'])
    title = f"{b['name']} Parts in India: {b['n']} Lines, {b['tag']} | Spare Autos"
    desc = f"{b['name']} {kinds} for {', '.join(b['makes'][:5])}. {b['n']} part numbers listed, supplied from Mumbai and Delhi with a GST invoice. Quotes on WhatsApp."
    mx = matrix(b['makes'], [g['name'] for g in b['groups']], lambda m, gn: (sum(m in p['makes'] and p['cat'] == next(g['cat'] for g in GROUPS if g['name'] == gn) for p in ps), cat_url(brand=b['name'], make=m, group=next(g['cat'] for g in GROUPS if g['name'] == gn))), 'Lines by car make')
    others = ''.join(f'<a class="chip" href="{brand_href(o)}">{e(o["name"])}</a>' for o in BRANDS if o is not b)
    body = page_hero(f'{e(b["name"])} <span class="gold">parts.</span>', e(b['about']), [('Brands', 'brands.html'), (b['name'], None)], top['img'],
                     ctas=f'<a class="btn" href="{cat_url(brand=b["name"])}">Search {b["n"]} {e(b["name"])} lines</a><a class="btn wa" href="{wa_url("Hello Spare Autos, please quote these " + b["name"] + " parts:")}" target="_blank" rel="noopener">{I["wa"]} Ask for a quote</a>',
                     facts=[(b['n'], 'Part lines'), (sum(p['stock'] for p in ps), 'Usually stocked'), (len(b['makes']), 'Car makes'), (b['origin'], 'Brand origin')], art=top['slug'])
    body += f'''<section><div class="wrap{" two-col" if len(b["groups"]) < 3 else ""}"><div style="max-width:760px"><h2>How we supply {e(b["name"])}</h2><p class="lede" style="margin-top:14px"><b>{b["tag"]}.</b> {e(next(d for c, t, d in TAGS if c == b["tc"]))}</p><p><b>What we buy:</b> {e(b["buy"])}</p><p>Every line below is listed by brand number, with the OE number where we have it. Send the VIN if you are not sure, and we check fitment before we quote.</p></div><div{"" if len(b["groups"]) < 3 else ' class="mx-wide"'}>{mx}</div></div></section>
<section class="white" style="border-top:1px solid var(--line);border-bottom:1px solid var(--line)"><div class="wrap">{group_blocks(ps, b["name"], dict(brand=b["name"]))}</div></section>
<section><div class="wrap"><h2 class="h-sm">Other brands we carry</h2><div class="chips" style="margin-top:14px">{others}</div></div></section>'''
    write(page, head(page, title, desc, img=top['img'], extra_ld=[crumbs_ld([('Brands', 'brands.html'), (b['name'], page)]), item_ld(f"{b['name']} parts", page, desc, ps)]) + header('brands.html') + body + footer() + overlays())

def make_page(m):
    ps = [p for p in parts if m in p['makes']]; page = mk_slug(m); n = len(ps)
    gs = [g for g in GROUPS if any(p['cat'] == g['cat'] for p in ps)]
    bs = [b for b, _ in collections.Counter(p['brand'] for p in ps).most_common()]
    top = max(gs, key=lambda g: sum(p['cat'] == g['cat'] for p in ps))
    title = f"{m} Parts in India: {n} Lines from {', '.join(bs[:3])} | Spare Autos"
    if len(title) > 70: title = f"{m} Parts in India: {n} Lines | Spare Autos"
    desc = f"{m} {', '.join(g['name'].lower() for g in gs[:3])} and more from {', '.join(bs[:4])}. {n} part numbers, supplied from Mumbai and Delhi. Send a VIN for a quote."
    mx = matrix(bs, [g['name'] for g in gs], lambda b, gn: (sum(p['brand'] == b and p['cat'] == next(g['cat'] for g in GROUPS if g['name'] == gn) for p in ps), cat_url(make=m, brand=b, group=next(g['cat'] for g in GROUPS if g['name'] == gn))), 'Lines by brand')
    models = ''.join(f'<li>{e(x)}</li>' for x in VEHICLES.get(m, []))
    mod = f'<p style="margin-top:22px"><b>Models in our part finder</b></p><ul class="inline-list">{models}</ul>' if models else ''
    others = ''.join(f'<a class="chip" href="{mk_slug(o)}">{e(o)}</a>' for o in MAKE_PAGES if o != m)
    body = page_hero(f'{e(m)} <span class="gold">parts.</span>', f'{n} part lines for {e(m)} cars from {e(", ".join(bs[:-1]) + (" and " if len(bs) > 1 else "") + bs[-1])}, listed by part number with fitment. Not sure which one fits? Send the VIN.', [('Catalogue', 'catalogue.html'), (m, None)], top['img'],
                     ctas=f'<a class="btn" href="{cat_url(make=m)}">Search {n} {e(m)} lines</a><a class="btn wa" href="{wa_url("Hello Spare Autos, I need parts for a " + m + ". Model / year / VIN:")}" target="_blank" rel="noopener">{I["wa"]} Send a VIN</a>',
                     facts=[(n, 'Part lines'), (sum(p['stock'] for p in ps), 'Usually stocked'), (len(bs), 'Brand' + ('s' if len(bs) != 1 else '')), (len(gs), 'Part groups')], art=top['slug'])
    body += f'''<section><div class="wrap"><div style="max-width:760px"><h2>What we list for {e(m)}</h2><p class="lede" style="margin-top:14px">Pick a number in the table to open those lines in the catalogue. If your part is not listed, we can usually source it: <a href="sourcing.html">see how</a>.</p>{mod}</div><div class="mx-wide">{mx}</div></div></section>
<section class="white" style="border-top:1px solid var(--line);border-bottom:1px solid var(--line)"><div class="wrap">{group_blocks(ps, m, dict(make=m))}</div></section>
<section><div class="wrap"><h2 class="h-sm">Parts for other makes</h2><div class="chips" style="margin-top:14px">{others}</div></div></section>'''
    write(page, head(page, title, desc, img=top['img'], extra_ld=[crumbs_ld([('Catalogue', 'catalogue.html'), (f'{m} parts', page)]), item_ld(f'{m} parts', page, desc, ps)]) + header('catalogue.html') + body + footer() + overlays())

# ------------------------------------------------------------------ PRIVACY
def privacy():
    if ANALYTICS['provider'] == 'ga4':
        an = 'We use Google Analytics to count visits and clicks, but only after you press “Allow” on the notice. It sets cookies. It records which pages are opened and which buttons are pressed, never what you type or search for. Press “No thanks” and it never loads. To change your mind, use the button below.'
    elif ANALYTICS['provider'] == 'goatcounter':
        an = 'We use GoatCounter to count page views and clicks. It sets no cookies and does not identify you.'
    else:
        an = 'This website does not use analytics or advertising cookies.'
    qs = [('What you send us', 'The forms do not send anything to this website. They open WhatsApp or your email app with the message filled in, and nothing reaches us until you press send there. We then use your name, phone number, vehicle and part details to quote, supply and invoice your order.'),
          ('What stays on your device', 'Your quote list and the vehicle you picked are saved in your own browser so they are still there when you come back. Clear the list, or clear your browser data, to remove them.'),
          ('Visit counting', an + ('</p><p><button class="btn small ghost" type="button" data-consent-reset>Change my choice</button>' if ANALYTICS['provider'] == 'ga4' else '')),
          ('Other companies involved', 'The site is hosted on GitHub Pages, which keeps technical logs such as IP addresses. Google Maps loads only if you press “Show map”. WhatsApp and your email provider handle the messages you send through them.'),
          ('Your choices', f'To see, correct or delete the details you have sent us, email <a href="mailto:{EMAIL}?subject=Privacy%20request">{EMAIL}</a> or call <a href="tel:{TEL}">{PHONE}</a>. We may need to keep invoices and tax records for as long as the law requires.')]
    body = page_hero('Privacy', 'What this website keeps, what it does not, and how to ask us about your details.', [('Privacy', None)], 'shelves.webp', art='filters')
    body += '<section><div class="wrap" style="max-width:820px">' + ''.join(f'<div class="pblock"><h2 class="h-sm">{e(q)}</h2><p>{a}</p></div>' for q, a in qs) + f'<p style="color:var(--muted)">Last updated {datetime.date.today().strftime("%d %B %Y").lstrip("0")}. Spare Autos, proprietor Amit Chawla.</p></div></section>'
    write('privacy.html', head('privacy.html', 'Privacy | Spare Autos', 'What the Spare Autos website keeps on your device, what happens when you send an enquiry, and how to ask about your details.', extra_ld=[crumbs_ld([('Privacy', 'privacy.html')])]) + header('') + body + footer() + overlays())

def config_js():
    cfg = {'root': '', 'whatsapp': WA, 'email': EMAIL, 'v': VER, 'pages': PAGES, 'vehicles': VEHICLES, 'analytics': ANALYTICS}
    open(OUT + '/data/config.js', 'w').write('window.SA_CONFIG=' + json.dumps(cfg, ensure_ascii=False, separators=(',', ':')) + ';\n')

def seo_files():
    urls = ['', 'catalogue.html', 'brands.html'] + [g['slug'] + '.html' for g in GROUPS] + [brand_href(b) for b in BRANDS if b['n']] + [mk_slug(m) for m in MAKE_PAGES] + ['sourcing.html', 'about.html', 'contact.html', 'trade-account.html', 'faq.html', 'privacy.html', 'credits.html']
    pri = {'': '1.0', 'catalogue.html': '0.9'}
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'  <url><loc>{BASE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{pri.get(u, "0.7")}</priority></url>\n' for u in urls) + '</urlset>\n'
    open(OUT + '/sitemap.xml', 'w').write(sm)
    open(OUT + '/robots.txt', 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n')

home(); catalogue(); [group_page(g) for g in GROUPS]; brands(); sourcing(); about(); contact(); trade(); faq(); credits(); privacy(); notfound()
[brand_page(b) for b in BRANDS if b['n']]; [make_page(m) for m in MAKE_PAGES]; config_js(); seo_files()
print('built', N, 'parts;', 'stocked', N_STOCK, '; makes', MAKES_USED)
for g in GROUPS: print(g['name'], g['n'], g['brands'], g['counts'])
