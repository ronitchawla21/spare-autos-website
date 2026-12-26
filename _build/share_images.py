"""Makes the 1200x630 preview pictures that WhatsApp, LinkedIn and Google show when a page link is shared.
Run after build.py (needs playwright + chromium):  python3 share_images.py   then run build.py again."""
import asyncio, os, re, sys, html
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
sys.path.insert(0, HERE); import drawings as DW
PAGES = {'index': ('Genuine European car parts for Indian workshops', 'brakes'), 'catalogue': ('Parts catalogue: search by number, brand or car', 'sensors'),
 'brakes': ('Brake pads, discs and sensors', 'brakes'), 'filters': ('Oil, air, cabin and fuel filters', 'filters'), 'suspension-steering': ('Control arms, links and bushings', 'suspension-steering'),
 'engine-mounts': ('Engine and gearbox mounts', 'engine-mounts'), 'seals-gaskets': ('Oil seals and gaskets', 'seals-gaskets'), 'trade-account': ('Open a trade account', 'filters')}
for f in sorted(os.listdir(OUT)):
    if f.endswith('-parts.html'):
        t = open(os.path.join(OUT, f), encoding='utf-8').read(); name = html.unescape(re.search(r'<h1>(.*?) parts', t, re.S).group(1)).strip()
        n = re.search(r'<div class="ph-facts"><div><b>(\d+)', t).group(1); art = re.search(r'data-art="([^"]+)"', t)
        PAGES[f[:-5]] = (f'{name} parts: {n} lines listed', art.group(1) if art else 'brakes')
def page(title, art):
    return f'''<!doctype html><meta charset="utf-8"><base href="file://{OUT}/"><link rel="stylesheet" href="styles.css"><style>
body{{margin:0;width:1200px;height:630px;background:#13181D;color:#fff;overflow:hidden;position:relative}}
.a{{position:absolute;right:-90px;top:-20px;width:670px;height:670px;opacity:.95}}.a svg{{width:100%;height:100%;opacity:1!important}}
.t{{position:absolute;left:64px;top:170px;width:640px;font-family:Archivo;font-stretch:120%;font-weight:800;font-size:62px;line-height:1.04;letter-spacing:-.025em}}
.b{{position:absolute;left:64px;top:56px;display:flex;align-items:center;gap:18px;font-family:Archivo;font-stretch:125%;font-weight:800;font-size:32px}}.b img{{width:62px;height:62px;border-radius:50%}}
.f{{position:absolute;left:64px;bottom:54px;font-family:Archivo;font-size:27px;color:#cfd5da}}.f b{{color:#F2BC5E;font-weight:650}}</style>
<div class="on-dark"><div class="a">{DW.for_group(art, "bp-small is-on")}</div></div><div class="b"><img src="assets/logo.webp">Spare Autos</div><div class="t">{html.escape(title)}</div>
<div class="f"><b>+91 98101 36444</b> &nbsp; Mumbai and Delhi. Quotes on WhatsApp.</div>'''
async def main():
    os.makedirs(OUT + '/assets/share', exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 630})
        for k, (t, a) in PAGES.items():
            tmp = os.path.join(HERE, '_share_tmp.html'); open(tmp, 'w', encoding='utf-8').write(page(t, a))
            await pg.goto('file://' + tmp); await pg.wait_for_timeout(250)
            await pg.screenshot(path=f'{OUT}/assets/share/{k}.jpg', type='jpeg', quality=80)
        await b.close(); os.remove(tmp)
    print(len(PAGES), 'share images')
asyncio.run(main())
