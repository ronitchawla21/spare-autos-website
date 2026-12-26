"""Line drawings of the parts Spare Autos supplies, plus a delivery van.

House rules: NO words, dimension lines or callouts inside a drawing (Ronit, 26 Dec 2026).
What a part does is shown by how it moves. Names and counts belong in the page text.

Every drawing shares one coordinate system (viewBox -560 -560 1120 1120, origin at the
centre) and one vocabulary of classes, so the same CSS draws them in and fx.js animates them:
  .bp-main   outlines with pathLength="1"  -> traced in / out
  .bp-fine   machining marks, hatching      -> fade
  .bp-acc    amber accents (caliper, spring, clean oil, signal)
  [data-rotor]  turns continuously          (disc, seal shaft, sensor ring)
  [data-rotor-rev] turns the other way      (seal garter spring)
  [data-clamp] / [data-heat]                (brake: the caliper closes, the disc slows, the pads glow)
  [data-spring] / [data-lower]              (strut compresses and rebounds)
  [data-vib]                                (engine mount isolates a vibrating stud)
  .bp-dots                                  (oil filter: grey dots go in, amber dots come out)
  [data-signal]                             (wheel-speed sensor: one wave per tooth that passes)
  [data-wheel] / [data-bob] / .bp-road      (van)
Strokes are non-scaling, so lines stay 1-1.5 px sharp at any size.
"""
import math

NS = ' vector-effect="non-scaling-stroke"'
PL = ' pathLength="1"'
_uid = [0]


def _id(prefix):
    _uid[0] += 1
    return f'{prefix}{_uid[0]}'


def _pt(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)


def _p(r, deg):
    x, y = _pt(r, deg)
    return f'{x:.1f},{y:.1f}'


def _wrap(inner, cls, label):
    return (f'<svg class="bp {cls}" viewBox="-560 -560 1120 1120" aria-hidden="true" focusable="false" data-part="{label}">'
            f'<g class="bp-par" data-par>{inner}</g></svg>')


# ------------------------------------------------------------------ brake disc + caliper
def _sector(r1, r2, a1, a2):
    return (f'M{_p(r1,a1)} A{r1},{r1} 0 0,1 {_p(r1,a2)} L{_p(r2,a2)} A{r2},{r2} 0 0,0 {_p(r2,a1)} Z')


def disc(cls=''):
    rings = ''.join(f'<circle r="{r}"{NS}/>' for r in range(224, 326, 14))
    holes = []
    for k in range(30):
        base = k / 30 * 2 * math.pi
        for j, rad in enumerate((246, 272, 298)):
            a = base + j * 0.055
            holes.append(f'<circle cx="{rad*math.cos(a):.1f}" cy="{rad*math.sin(a):.1f}" r="5.5"{NS}/>')
    lugs = ''.join(f'<circle cx="{98*math.cos(k/5*2*math.pi - math.pi/2):.1f}" cy="{98*math.sin(k/5*2*math.pi - math.pi/2):.1f}" r="15"{NS}/>' for k in range(5))
    cal = (f'M{_p(268,-40)} A268,268 0 0,1 {_p(268,40)} L{_p(312,46)} Q{_p(372,48)} {_p(392,30)} L{_p(398,12)} '
           f'L{_p(398,-12)} L{_p(392,-30)} Q{_p(372,-48)} {_p(312,-46)} Z')
    pist = ''.join(f'<circle cx="{_pt(338,a)[0]:.1f}" cy="{_pt(338,a)[1]:.1f}" r="22"{NS}/>' for a in (-17, 17))
    inner = f'''<g class="bp-rotor" data-rotor>
  <g class="bp-main"><circle r="330"{NS}{PL}/><circle r="214"{NS}{PL}/><circle r="152"{NS}{PL}/><circle r="62"{NS}{PL}/></g>
  <g class="bp-fine">{rings}</g><g class="bp-holes">{"".join(holes)}</g><g class="bp-lugs">{lugs}</g>
  <path class="bp-mark" d="M0,-330 V-306"{NS}/>
</g>
<path class="bp-heat" data-heat d="M{_p(272,34)} A272,272 0 1,1 {_p(272,-34)}"/>
<g class="bp-caliper bp-acc" data-clamp><path class="bp-solid" d="{cal}"{NS}{PL}/><path class="bp-padglow" data-heat d="{_sector(276, 304, -30, 30)}"/>{pist}</g>'''
    return _wrap(inner, cls, 'brakes')


# ------------------------------------------------------------------ spin-on oil filter, half section
def oil_filter(cls=''):
    pleats = 'M48,-226 ' + ' '.join(f'L{48 + i*11},{250 if i % 2 else -226}' for i in range(1, 10))
    threads = ''.join(f'<path d="M-46,{y} H46"{NS}/>' for y in range(-356, -334, 6))
    flutes = ''.join(f'<path d="M{x},214 V288"{NS}/>' for x in range(-164, -12, 16))
    cross = ''.join(f'<path class="bp-dots out" d="M160,{y} H20"{NS}/>' for y in (-150, 0, 150))
    inner = f'''<g class="bp-main">
  <rect x="-180" y="-270" width="360" height="570" rx="44"{NS}{PL}/>
  <rect x="-202" y="-312" width="404" height="42" rx="6"{NS}{PL}/>
  <rect x="-152" y="-334" width="304" height="22" rx="10"{NS}{PL}/>
  <rect x="-50" y="-362" width="100" height="28" rx="4"{NS}{PL}/>
</g>
<g class="bp-fine">{threads}{flutes}<path d="M0,-262 V292"{NS}/></g>
<g class="bp-cut"><path d="M38,-240 V262"{NS}/><path d="{pleats}"{NS}/></g>
<g class="bp-acc bp-flowg">
  <path class="bp-dots in" d="M112,-450 V-292 C112,-262 168,-262 168,-226 V206"{NS}/>
  {cross}
  <path class="bp-dots out" d="M18,232 V-470"{NS}/>
</g>'''
    return _wrap(inner, cls, 'filters')


# ------------------------------------------------------------------ coil-over strut
def strut(cls=''):
    top, bot, R, turns = -320, 110, 132, 6.5
    front, back, seg, cur_front = [], [], [], None
    steps = int(turns * 48)
    for i in range(steps + 1):
        t = i / steps * turns
        x = R * math.sin(2 * math.pi * t)
        y = top + (bot - top) * (i / steps) + 14 * math.cos(2 * math.pi * t)
        is_front = math.cos(2 * math.pi * t) >= 0
        if cur_front is None: cur_front = is_front
        if is_front != cur_front:
            (front if cur_front else back).append(seg); seg = [seg[-1]] if seg else []; cur_front = is_front
        seg.append(f'{x:.1f},{y:.1f}')
    (front if cur_front else back).append(seg)
    fp = ''.join(f'<path d="M{" L".join(s)}"{NS}/>' for s in front if len(s) > 1)
    bp = ''.join(f'<path d="M{" L".join(s)}"{NS}/>' for s in back if len(s) > 1)
    inner = f'''<g class="bp-main">
  <rect x="-132" y="-404" width="264" height="42" rx="10"{NS}{PL}/>
  <rect x="-82" y="-362" width="164" height="26" rx="4"{NS}{PL}/>
  <rect x="-164" y="-336" width="328" height="16" rx="4"{NS}{PL}/>
  <rect x="-12" y="-320" width="24" height="300"{NS}{PL}/>
</g>
<g class="bp-fine"><circle cx="-96" cy="-383" r="7"{NS}/><circle cx="96" cy="-383" r="7"{NS}/></g>
<g data-lower>
  <g class="bp-main">
    <rect x="-46" y="-56" width="92" height="386" rx="12"{NS}{PL}/>
    <rect x="-168" y="{bot}" width="336" height="16" rx="4"{NS}{PL}/>
    <path d="M-72,330 V430 H-40 V372 H40 V430 H72 V330"{NS}{PL}/>
  </g>
  <g class="bp-fine"><path d="M-46,-20 H46 M-46,300 H46"{NS}/><circle cx="-56" cy="404" r="9"{NS}/><circle cx="56" cy="404" r="9"{NS}/></g>
</g>
<g class="bp-acc" data-spring data-top="{top}" data-len="{bot - top}"><g class="bp-spring-back">{bp}</g><g class="bp-spring">{fp}</g></g>'''
    return _wrap(inner, cls, 'suspension-steering')


# ------------------------------------------------------------------ hydraulic engine mount, section
def engine_mount(cls=''):
    cid = _id('bpclip')
    bell = 'M-204,172 C-204,70 -128,-6 -112,-90 L112,-90 C128,-6 204,70 204,172 Z'
    hatch = ''.join(f'<path d="M{x},180 L{x+300},-120"{NS}/>' for x in range(-520, 240, 20))
    studs = ''.join(f'<path d="M{x},206 V286"{NS}/><rect x="{x-14}" y="232" width="28" height="16" rx="2"{NS}/>' for x in (-212, 212))
    threads = ''.join(f'<path d="M-18,{y} H18"{NS}/>' for y in range(-262, -206, 8))
    def arc(r):
        (x1, y1), (x2, y2) = _pt(r, -150), _pt(r, -30)
        return f'M{x1:.1f},{y1-280:.1f} A{r},{r} 0 0,1 {x2:.1f},{y2-280:.1f}'
    waves = ''.join(f'<path class="bp-wave" style="--d:{i*0.6}s" d="{arc(46)}"{NS}/>' for i in range(3))
    inner = f'''<defs><clipPath id="{cid}"><path d="{bell}"/></clipPath></defs>
<g class="bp-main">
  <rect x="-262" y="172" width="524" height="34" rx="4"{NS}{PL}/>
  <path d="{bell}"{NS}{PL}/>
</g>
<g class="bp-fine"><g clip-path="url(#{cid})" class="bp-hatch">{hatch}</g>{studs}
</g>
<g data-vib>
  <g class="bp-main"><rect x="-126" y="-126" width="252" height="36" rx="4"{NS}{PL}/><rect x="-18" y="-272" width="36" height="146"{NS}{PL}/></g>
  <g class="bp-fine">{threads}<rect x="-34" y="-200" width="68" height="22" rx="3"{NS}/></g>
</g>
<g class="bp-acc bp-waves">{waves}</g>'''
    return _wrap(inner, cls, 'engine-mounts')


# ------------------------------------------------------------------ radial shaft seal around a turning shaft
def oil_seal(cls=''):
    bolts = ''.join(f'<circle cx="{_pt(84,a)[0]:.1f}" cy="{_pt(84,a)[1]:.1f}" r="13"{NS}/>' for a in range(30, 390, 60))
    drops = ''.join(f'<circle cx="{_pt(238 + (k % 3) * 9, k * 24)[0]:.1f}" cy="{_pt(238 + (k % 3) * 9, k * 24)[1]:.1f}" r="4"/>' for k in range(15))
    inner = f'''<g class="bp-main">
  <circle r="330"{NS}{PL}/><circle r="304"{NS}{PL}/><circle r="206"{NS}{PL}/><circle r="164"{NS}{PL}/>
</g>
<g class="bp-orbit" data-rotor-slow>{drops}</g>
<g class="bp-rotor" data-rotor>
  <g class="bp-main"><circle r="146"{NS}{PL}/></g>
  <g class="bp-fine"><circle r="116"{NS}/><circle r="34"{NS}/>{bolts}</g>
  <path class="bp-mark" d="M0,-146 V-124"{NS}/>
</g>
<g class="bp-acc" data-rotor-rev><circle r="185" class="bp-garter"{NS}/></g>'''
    return _wrap(inner, cls, 'seals-gaskets')


# ------------------------------------------------------------------ wheel-speed sensor over a toothed ring
def sensor(cls=''):
    n, ro, ri, cy = 36, 300, 268, 110
    pts = []
    for k in range(n):
        for a, r in ((0, ri), (2.2, ro), (5.0, ro), (7.2, ri)):
            pts.append(_p(r, k * 360 / n + a))
    spokes = ''.join(f'<circle cx="{_pt(150,a)[0]:.1f}" cy="{_pt(150,a)[1]:.1f}" r="30"{NS}/>' for a in range(-90, 270, 72))
    # resting wave, redrawn by fx.js in step with the teeth
    wave = 'M36,-452 C60,-452 72,-452 96,-452 ' + ' '.join(f'L{x},{-452 - 26 * math.sin((x - 96) / 52 * 2 * math.pi) * min(1, (x - 96) / 90):.1f}' for x in range(98, 401, 4))
    gid = _id('bpfade')
    inner = f'''<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="36" y1="0" x2="400" y2="0"><stop offset=".55" stop-color="#E3A53F"/><stop offset="1" stop-color="#E3A53F" stop-opacity="0"/></linearGradient></defs>
<g transform="translate(-24,26) scale(.94)"><g transform="translate(0,{cy})">
  <g class="bp-rotor" data-rotor data-teeth="{n}">
    <g class="bp-main"><path d="M{" L".join(pts)} Z"{NS}{PL}/><circle r="226"{NS}{PL}/><circle r="70"{NS}{PL}/></g>
    <g class="bp-fine"><circle r="246"{NS}/>{spokes}</g>
  </g>
</g>
<g class="bp-main">
  <rect x="-34" y="-338" width="68" height="132" rx="8"{NS}{PL}/>
  <rect x="-60" y="-372" width="120" height="34" rx="8"{NS}{PL}/>
  <path d="M0,-372 V-410 Q0,-452 36,-452"{NS}{PL}/>
</g>
<g class="bp-fine"><path d="M-34,-316 H34 M-34,-300 H34"{NS}/><circle cx="-40" cy="-355" r="7"{NS}/><circle cx="40" cy="-355" r="7"{NS}/></g>
<g class="bp-acc"><path class="bp-tip" d="M-34,-206 H34"{NS}/><path data-signal d="{wave}" style="stroke:url(#{gid})"{NS}/></g></g>'''
    return _wrap(inner, cls, 'sensors')


# ------------------------------------------------------------------ delivery van, side view
def _wheel(x, y, r):
    sp = ''.join(f'<path d="M{_p(r*.2,a)} L{_p(r*.56,a)}"{NS}/>' for a in range(0, 360, 72))
    return (f'<g transform="translate({x},{y})"><circle class="v-tyre" r="{r}"{NS}/><g data-wheel><circle r="{r*.62:.0f}"{NS}/><circle r="{r*.14:.0f}"{NS}/>{sp}</g></g>')


def _van_body():
    return (f'<path class="bp-solid" d="M-330,150 H-392 Q-412,150 -412,128 V-128 Q-412,-160 -380,-160 H98 Q132,-160 154,-134 L246,-24 '
            f'Q252,-16 264,-12 L372,18 Q412,30 412,72 V128 Q412,150 390,150 H352 A86,86 0 0,0 180,150 H-158 A86,86 0 0,0 -330,150 Z"{NS}{PL}/>'
            f'<path d="M66,-120 H98 Q112,-120 122,-108 L192,-22 H66 Z"{NS}{PL}/>')


def _van_boxes():
    b = ((-388, -34, 92, 84), (-370, -94, 58, 60), (-284, -6, 70, 56), (-200, -58, 104, 108), (-84, -14, 82, 64))   # all stand on the shelf at y = 50
    return ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4"{NS}/><path d="M{x+w*.38:.0f},{y} v{h*.24:.0f} h{w*.24:.0f} v{-h*.24:.0f}"{NS}/>' for x, y, w, h in b)


def van(cls=''):
    inner = f'''<g data-bob><g class="bp-main">{_van_body()}</g>
  <g class="bp-fine"><path d="M34,-160 V150 M-412,50 H34 M52,24 H84"{NS}/><rect x="380" y="52" width="24" height="30" rx="6"{NS}/></g>
  <g class="bp-acc bp-boxes">{_van_boxes()}</g></g>
<g class="bp-main bp-wheels">{_wheel(-244, 150, 70)}{_wheel(266, 150, 70)}</g>
<path class="bp-road" d="M-540,222 H540"{NS}/>'''
    return _wrap(inner, cls, 'van')


def van_small():
    """The same van for the Mumbai to Delhi line: only the outline and the wheels."""
    return (f'<svg class="rv" viewBox="-424 -172 848 396" aria-hidden="true" focusable="false"><g data-bob>{_van_body().replace(PL, "")}'
            f'<path d="M34,-160 V150"{NS}/></g>{_wheel(-244, 150, 70)}{_wheel(266, 150, 70)}</svg>')


DRAW = {'brakes': disc, 'filters': oil_filter, 'suspension-steering': strut, 'engine-mounts': engine_mount, 'seals-gaskets': oil_seal,
        'sensors': sensor, 'van': van}


def for_group(slug, cls=''):
    return DRAW.get(slug, disc)(cls)


# ------------------------------------------------------------------ exploded brake corner, side view
def exploded():
    """Side elevation of a brake corner. Parts carry data-x / data-y: how far each moves
    (in viewBox units) when the assembly is fully exploded. fx.js interpolates by scroll."""
    vanes = ''.join(f'<path d="M392,{y} H408"{NS}/>' for y in range(56, 548, 14))
    pad_fr = lambda x0, w: f'<rect x="{x0}" y="78" width="{w}" height="150" rx="6"{NS}{PL}/>'
    return f'''<svg class="xv" viewBox="190 -150 800 760" role="img" aria-label="Exploded side view of a brake corner: hub, brake disc, two brake pads, wear sensor and caliper">
  <path class="xv-axis" d="M205,300 H985"{NS}/>
  <g class="xv-all" data-xall>
    <g class="xp" data-part="hub" data-x="0" data-y="0">
      <g class="bp-main"><rect x="232" y="238" width="68" height="124" rx="6"{NS}{PL}/><rect x="300" y="168" width="30" height="264" rx="4"{NS}{PL}/></g>
      <g class="bp-fine"><path d="M330,206 H362 M330,394 H362 M330,300 H350"{NS}/></g>
    </g>
    <g class="xp" data-part="discs" data-x="300" data-y="0">
      <g class="bp-main"><path d="M332,196 H380 V40 H420 V560 H380 V404 H332 Z"{NS}{PL}/></g>
      <g class="bp-fine"><path d="M392,40 V560 M408,40 V560"{NS}/>{vanes}</g>
    </g>
    <g class="xp" data-part="sensors" data-x="160" data-y="0">
      <g class="bp-main">{pad_fr(352, 26)}</g><g class="bp-fine"><path d="M366,78 V228"{NS}/></g>
      <g class="bp-acc"><path d="M352,120 C320,120 318,30 270,20"{NS}/><rect x="262" y="12" width="16" height="16" rx="3"{NS}/></g>
    </g>
    <g class="xp" data-part="pads" data-x="470" data-y="0">
      <g class="bp-main">{pad_fr(422, 26)}</g><g class="bp-fine"><path d="M434,78 V228"{NS}/></g>
    </g>
    <g class="xp" data-part="caliper" data-x="300" data-y="-150">
      <g class="bp-acc"><path class="bp-solid" d="M338,250 V62 Q338,30 370,30 H432 Q474,30 474,62 V250 H452 V76 H360 V250 Z"{NS}{PL}/>
      <rect x="342" y="108" width="16" height="92" rx="4"{NS}/><circle cx="406" cy="52" r="7"{NS}/></g>
    </g>
  </g>
</svg>'''
