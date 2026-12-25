"""Technical line drawings for the five part groups.

Every drawing shares one coordinate system (viewBox -560 -560 1120 1120, origin at the
centre) and one vocabulary of classes, so the same CSS draws them in and fx.js animates
them:
  .bp-main   outlines with pathLength="1"  -> traced in / out
  .bp-fine   machining marks, hatching      -> fade
  .bp-acc    amber accents (caliper, spring, flow)
  [data-rotor]  turns continuously          (disc, seal shaft)
  [data-rotor-rev] turns the other way      (seal garter spring)
  [data-spring] / [data-lower]              (strut compresses and rebounds)
  [data-vib]                                (engine mount isolates a vibrating stud)
  .bp-flow                                  (oil filter: dashes march along the flow path)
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
            f'<g class="bp-par" data-par><g class="bp-axis"><path d="M-540,0 H540 M0,-540 V540"{NS}/></g>{inner}</g></svg>')


# ------------------------------------------------------------------ brake disc + caliper
def disc(cls='', dim=True):
    rings = ''.join(f'<circle r="{r}"{NS}/>' for r in range(222, 326, 9))
    holes = []
    for k in range(30):
        base = k / 30 * 2 * math.pi
        for j, rad in enumerate((246, 272, 298)):
            a = base + j * 0.055
            holes.append(f'<circle cx="{rad*math.cos(a):.1f}" cy="{rad*math.sin(a):.1f}" r="5.5"{NS}/>')
    lugs = ''.join(f'<circle cx="{98*math.cos(k/5*2*math.pi - math.pi/2):.1f}" cy="{98*math.sin(k/5*2*math.pi - math.pi/2):.1f}" r="15"{NS}/>' for k in range(5))
    bolts = ''.join(f'<circle cx="{170*math.cos(k/10*2*math.pi):.1f}" cy="{170*math.sin(k/10*2*math.pi):.1f}" r="3"{NS}/>' for k in range(10))
    cal = (f'M{_p(268,-40)} A268,268 0 0,1 {_p(268,40)} L{_p(312,46)} Q{_p(372,48)} {_p(392,30)} L{_p(398,12)} '
           f'L{_p(398,-12)} L{_p(392,-30)} Q{_p(372,-48)} {_p(312,-46)} Z')
    pist = ''.join(f'<circle cx="{_pt(352,a)[0]:.1f}" cy="{_pt(352,a)[1]:.1f}" r="20"{NS}/>' for a in (-17, 17))
    mounts = ''.join(f'<circle cx="{_pt(300,a)[0]:.1f}" cy="{_pt(300,a)[1]:.1f}" r="8"{NS}/>' for a in (-52, 52))
    pad = 'M430,-118 Q470,-70 474,0 Q470,70 430,118 L448,124 Q494,72 498,0 Q494,-72 448,-124 Z'
    dimg = ''
    if dim:
        dimg = (f'<g class="bp-dim"><path d="M{_p(352,200)} A352,352 0 0,1 {_p(352,250)}"{NS}/>'
                f'<path d="M{_p(330,200)} L{_p(362,200)} M{_p(330,250)} L{_p(362,250)}"{NS}/>'
                f'<text x="{_pt(378,226)[0]:.1f}" y="{_pt(378,226)[1]:.1f}">Ø 330</text></g>')
    inner = f'''<g class="bp-rotor" data-rotor>
  <g class="bp-main"><circle r="330"{NS}{PL}/><circle r="214"{NS}{PL}/><circle r="152"{NS}{PL}/><circle r="140"{NS}{PL}/><circle r="62"{NS}{PL}/><circle r="54"{NS}{PL}/></g>
  <g class="bp-fine">{rings}</g><g class="bp-holes">{"".join(holes)}</g><g class="bp-lugs">{lugs}{bolts}</g>
  <path class="bp-mark" d="M0,-330 V-300"{NS}/>
</g>
<g class="bp-caliper bp-acc"><path class="bp-solid" d="{cal}"{NS}{PL}/>{pist}{mounts}</g>
<g class="bp-pad"><path d="{pad}"{NS}/><path d="M400,0 H426"{NS}/></g>{dimg}'''
    return _wrap(inner, cls, 'brakes')


# ------------------------------------------------------------------ spin-on oil filter, half section
def oil_filter(cls=''):
    pleats = 'M44,-226 ' + ' '.join(f'L{44 + i*9},{250 if i % 2 else -226}' for i in range(1, 14))
    perf = ''.join(f'<circle cx="18" cy="{y}" r="5"{NS}/>' for y in range(-220, 240, 40))
    threads = ''.join(f'<path d="M-46,{y} H46"{NS}/>' for y in range(-356, -334, 6))
    flutes = ''.join(f'<path d="M{x},214 V288"{NS}/>' for x in range(-164, -12, 16))
    inner = f'''<g class="bp-main">
  <rect x="-180" y="-270" width="360" height="570" rx="44"{NS}{PL}/>
  <rect x="-202" y="-312" width="404" height="42" rx="6"{NS}{PL}/>
  <rect x="-152" y="-334" width="304" height="22" rx="10"{NS}{PL}/>
  <rect x="-50" y="-362" width="100" height="28" rx="4"{NS}{PL}/>
</g>
<g class="bp-fine">{threads}{flutes}
  <path d="M0,-270 V300" stroke-dasharray="3 7"{NS}/>
  <path d="M10,-262 H170 M10,292 H170"{NS}/>
</g>
<g class="bp-cut">
  <rect x="0" y="-262" width="36" height="526"{NS}/>{perf}
  <path d="{pleats}"{NS}/>
  <path d="M20,-238 Q90,-262 168,-238"{NS}/>
  <path d="M6,246 l10,-12 l10,12 l10,-12"{NS}/>
</g>
<g class="bp-acc bp-flowg">
  <path class="bp-flow" d="M118,-440 V-300 M118,-250 C118,-160 110,-60 112,120 C112,190 60,210 22,190 V-300 M22,-330 V-450"{NS}/>
  <path class="bp-arrow" d="M108,-326 L118,-306 L128,-326 M12,-426 L22,-446 L32,-426"{NS}/>
  <text x="134" y="-420">Oil in</text><text x="-108" y="-436">Clean oil out</text>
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
  <ellipse cx="0" cy="50" rx="104" ry="42" stroke-dasharray="6 6"{NS}/>
  <path d="M-60,50 H60"{NS}/>
</g>
<g data-vib>
  <g class="bp-main"><rect x="-126" y="-126" width="252" height="36" rx="4"{NS}{PL}/><rect x="-18" y="-272" width="36" height="146"{NS}{PL}/></g>
  <g class="bp-fine">{threads}<rect x="-34" y="-200" width="68" height="22" rx="3"{NS}/></g>
</g>
<g class="bp-acc bp-waves">{waves}</g>
<g class="bp-dim"><path d="M300,-126 H330 M300,172 H330 M316,-126 V172"{NS}/><text x="340" y="30">Damped travel</text></g>'''
    return _wrap(inner, cls, 'engine-mounts')


# ------------------------------------------------------------------ radial shaft seal, front view + section
def oil_seal(cls=''):
    ticks = ''.join(f'<path d="M{_p(96,a)} L{_p(128,a)}"{NS}/>' for a in range(0, 360, 30))
    sect = ('M392,-120 H520 V-96 H418 V96 H520 V120 H392 Z '
            'M418,-70 Q470,-64 486,-20 L506,-8 L486,4 Q470,60 418,70')
    inner = f'''<g class="bp-main">
  <circle r="304"{NS}{PL}/><circle r="282"{NS}{PL}/><circle r="166"{NS}{PL}/><circle r="152"{NS}{PL}/>
</g>
<g class="bp-fine"><circle r="250"{NS}/><circle r="214"{NS}/><circle r="140" stroke-dasharray="4 8"{NS}/></g>
<g class="bp-rotor" data-rotor>{''.join(f'<g class="bp-fine">{ticks}</g>')}</g>
<g class="bp-acc" data-rotor-rev><circle r="186" class="bp-garter"{NS}/></g>
<g class="bp-sect"><path class="bp-main-sect" d="{sect}"{NS}/><circle cx="488" cy="-36" r="13"{NS}/>
  <path d="M304,0 H392" stroke-dasharray="6 6"{NS}/><text x="392" y="-140">Section A–A</text></g>'''
    return _wrap(inner, cls, 'seals-gaskets')


DRAW = {'brakes': disc, 'filters': oil_filter, 'suspension-steering': strut, 'engine-mounts': engine_mount, 'seals-gaskets': oil_seal}


def for_group(slug, cls=''):
    f = DRAW.get(slug, disc)
    return f(cls, dim=False) if f is disc else f(cls)


# ------------------------------------------------------------------ exploded brake corner, side view
def exploded(labels):
    """Side elevation of a brake corner. Parts carry data-x / data-y: how far each moves
    (in viewBox units) when the assembly is fully exploded. fx.js interpolates by scroll."""
    vanes = ''.join(f'<path d="M392,{y} H408"{NS}/>' for y in range(56, 548, 14))
    pad_fr = lambda x0, w: f'<rect x="{x0}" y="78" width="{w}" height="150" rx="6"{NS}{PL}/>'
    L = labels
    def label(x, y, lx, ly, title, sub, anchor='start'):
        return (f'<g class="xl"><path d="M{x},{y} L{lx},{ly}"{NS}/><circle cx="{x}" cy="{y}" r="4"/>'
                f'<text x="{lx + (8 if anchor == "start" else -8)}" y="{ly - 6}" text-anchor="{anchor}" class="xl-t">{title}</text>'
                f'<text x="{lx + (8 if anchor == "start" else -8)}" y="{ly + 16}" text-anchor="{anchor}" class="xl-s">{sub}</text></g>')
    return f'''<svg class="xv" viewBox="90 -160 1000 800" role="img" aria-label="Exploded side view of a brake corner: hub, brake disc, two brake pads, wear sensor and caliper">
  <path class="xv-axis" d="M60,300 H1140"{NS}/>
  <g class="xv-all" data-xall>
    <g class="xp" data-x="0" data-y="0">
      <g class="bp-main"><rect x="232" y="238" width="68" height="124" rx="6"{NS}{PL}/><rect x="300" y="168" width="30" height="264" rx="4"{NS}{PL}/></g>
      <g class="bp-fine"><path d="M330,206 H362 M330,394 H362 M330,300 H350"{NS}/></g>
    </g>
    <g class="xp" data-x="300" data-y="0">
      <g class="bp-main"><path d="M332,196 H380 V40 H420 V560 H380 V404 H332 Z"{NS}{PL}/></g>
      <g class="bp-fine"><path d="M392,40 V560 M408,40 V560"{NS}/>{vanes}</g>
      {label(400, 560, 430, 610, "Brake discs", L["discs"])}
    </g>
    <g class="xp" data-x="160" data-y="0">
      <g class="bp-main">{pad_fr(352, 26)}</g><g class="bp-fine"><path d="M366,78 V228"{NS}/></g>
      <g class="bp-acc"><path d="M352,120 C320,120 318,30 270,20"{NS}/><rect x="262" y="12" width="16" height="16" rx="3"{NS}/></g>
      {label(270, 20, 130, 20, "Wear sensors", L["sensors"], "end")}
    </g>
    <g class="xp" data-x="470" data-y="0">
      <g class="bp-main">{pad_fr(422, 26)}</g><g class="bp-fine"><path d="M434,78 V228"{NS}/></g>
      {label(448, 228, 520, 300, "Brake pad sets", L["pads"])}
    </g>
    <g class="xp" data-x="300" data-y="-150">
      <g class="bp-acc"><path class="bp-solid" d="M338,250 V62 Q338,30 370,30 H432 Q474,30 474,62 V250 H452 V76 H360 V250 Z"{NS}{PL}/>
      <rect x="342" y="108" width="16" height="92" rx="4"{NS}/><circle cx="406" cy="52" r="7"{NS}/></g>
      {label(474, 80, 560, 40, "Caliper", L["caliper"])}
    </g>
  </g>
</svg>'''
