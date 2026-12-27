#!/usr/bin/env python3
"""Generate real, image-free SVG parts for the Maria guides.

This is intentionally a hand-traced vector construction: the source photos are
used only as visual reference, while the deliverables contain paths, circles,
ellipses and gradients only.  Every major group is marked as an animation
piece and is also exported as a standalone SVG.
"""

from pathlib import Path
from math import cos, sin, pi
import json

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "parts"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1030, 1287

DEFS = r'''
<defs>
  <radialGradient id="red" cx="30%" cy="22%" r="90%"><stop stop-color="#ff6062"/><stop offset=".35" stop-color="#ef1830"/><stop offset=".78" stop-color="#b8001b"/><stop offset="1" stop-color="#65000e"/></radialGradient>
  <radialGradient id="white" cx="28%" cy="20%" r="92%"><stop stop-color="#ffffff"/><stop offset=".55" stop-color="#f5f5f1"/><stop offset=".86" stop-color="#c8cbd0"/><stop offset="1" stop-color="#7f858c"/></radialGradient>
  <radialGradient id="purple" cx="28%" cy="20%" r="90%"><stop stop-color="#e595ff"/><stop offset=".35" stop-color="#9b26c7"/><stop offset=".78" stop-color="#541071"/><stop offset="1" stop-color="#210729"/></radialGradient>
  <radialGradient id="black" cx="28%" cy="18%" r="95%"><stop stop-color="#5e5e64"/><stop offset=".38" stop-color="#18181e"/><stop offset=".82" stop-color="#050509"/><stop offset="1" stop-color="#000000"/></radialGradient>
  <radialGradient id="silver" cx="30%" cy="18%" r="95%"><stop stop-color="#ffffff"/><stop offset=".3" stop-color="#d9dce2"/><stop offset=".62" stop-color="#6b707a"/><stop offset=".82" stop-color="#e6e7ea"/><stop offset="1" stop-color="#353942"/></radialGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff1a6"/><stop offset=".23" stop-color="#e4a927"/><stop offset=".55" stop-color="#fff0a0"/><stop offset=".8" stop-color="#9c5a09"/><stop offset="1" stop-color="#f3c944"/></linearGradient>
  <linearGradient id="metal-red" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ffffff"/><stop offset=".28" stop-color="#ef263d"/><stop offset=".52" stop-color="#fff5f2"/><stop offset=".77" stop-color="#b4041b"/><stop offset="1" stop-color="#ffffff"/></linearGradient>
  <filter id="softShadow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>
</defs>
'''

def esc(s: str) -> str:
    return s.replace('&', '&amp;').replace('"', '&quot;')

def bead(cx, cy, rx, ry, kind, i, faceted=False):
    gid = f"bead-{i:03d}"
    fill = {'red':'url(#red)','white':'url(#white)','purple':'url(#purple)','black':'url(#black)','silver':'url(#silver)','gold':'url(#gold)'}[kind]
    if faceted:
        pts = []
        for n in range(8):
            a = 2*pi*n/8 + pi/8
            pts.append(f"{cx+rx*cos(a):.1f},{cy+ry*sin(a):.1f}")
        shape = f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="#17131b" stroke-opacity=".42" stroke-width="2"/>'
    else:
        shape = f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="#17131b" stroke-opacity=".35" stroke-width="2"/>'
    return f'<g id="{gid}" class="piece bead" data-kind="bead" data-piece="{gid}">{shape}<ellipse cx="{cx-rx*.28:.1f}" cy="{cy-ry*.30:.1f}" rx="{max(1.5,rx*.20):.1f}" ry="{max(1.1,ry*.14):.1f}" fill="#fff" opacity=".55"/></g>'

def line_beads(points, kinds, start, step=1, rx=15, ry=19, faceted=True):
    out = []
    idx = start
    for a, b in zip(points, points[1:]):
        x1,y1 = a; x2,y2 = b
        dist = ((x2-x1)**2+(y2-y1)**2)**.5
        n = max(1, int(dist/step))
        for j in range(n):
            t = j/n
            x = x1+(x2-x1)*t; y = y1+(y2-y1)*t
            k = kinds[(idx-start) % len(kinds)]
            out.append(bead(x,y,rx,ry,k,idx,faceted))
            idx += 1
    x,y = points[-1]
    out.append(bead(x,y,rx,ry,kinds[(idx-start)%len(kinds)],idx,faceted))
    return ''.join(out), idx+1

def rose(cx, cy, r, color, name):
    fill = 'url(#red)' if color == 'red' else 'url(#purple)' if color == 'purple' else 'url(#black)'
    dark = '#7a0014' if color == 'red' else '#30073d' if color == 'purple' else '#020205'
    petals = []
    for k in range(8):
        a = 2*pi*k/8
        px = cx + cos(a)*r*.42; py = cy + sin(a)*r*.42
        petals.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{r*.48:.1f}" ry="{r*.31:.1f}" transform="rotate({k*45} {px:.1f} {py:.1f})" fill="{fill}" stroke="{dark}" stroke-width="2"/>')
    return f'<g id="{name}" class="piece pendant" data-kind="rose" data-piece="{name}">\n'+''.join(petals)+f'<circle cx="{cx}" cy="{cy}" r="{r*.42:.1f}" fill="{fill}" stroke="{dark}" stroke-width="2"/><path d="M{cx-r*.22:.1f},{cy:.1f} q{r*.22:.1f},{-r*.28:.1f} {r*.46:.1f},0 q{-r*.22:.1f},{r*.30:.1f} {-r*.46:.1f},0" fill="none" stroke="#ffb0b1" stroke-opacity=".65" stroke-width="3"/></g>'

def cross(cx, cy, s, name):
    return f'''<g id="{name}" class="piece pendant" data-kind="cross" data-piece="{name}">
      <path d="M{cx-s*.16},{cy-s*1.12}h{(s*.32):.1f}v{s*.70:.1f}h{s*.50:.1f}v{s*.30:.1f}h{-s*.50:.1f}v{s*1.03:.1f}h{-s*.32:.1f}v{-s*1.03:.1f}h{-s*.50:.1f}v{-s*.30:.1f}h{s*.50:.1f}z" fill="url(#black)" stroke="url(#silver)" stroke-width="3"/>
      <path d="M{cx-s*.06:.1f},{cy-s*.94:.1f}v{s*1.75:.1f}" stroke="#d9dbe2" stroke-opacity=".6" stroke-width="2"/>
    </g>'''

def hat(cx, cy, s, name):
    return f'''<g id="{name}" class="piece pendant" data-kind="hat" data-piece="{name}">
      <path d="M{cx-s*.52:.1f},{cy-s*.27:.1f} q{s*.52:.1f},{-s*.22:.1f} {s*1.04:.1f},0 l{-s*.08:.1f},{s*.18:.1f} q{-s*.44:.1f},{s*.18:.1f} {-s*.88:.1f},0z" fill="url(#white)" stroke="#b40017" stroke-width="3"/>
      <path d="M{cx-s*.28:.1f},{cy-s*.10:.1f} h{s*.56:.1f} v{s*.56:.1f} q{-s*.12:.1f},{s*.19:.1f} {-s*.28:.1f},0z" fill="url(#red)" stroke="#8a0011" stroke-width="3"/>
      <path d="M{cx-s*.26:.1f},{cy+s*.16:.1f}h{s*.52:.1f}" stroke="#fff" stroke-width="4"/>
    </g>'''

def cards(cx, cy, s, name):
    return f'''<g id="{name}" class="piece pendant" data-kind="cards" data-piece="{name}">
      <path d="M{cx-s*.48:.1f},{cy-s*.56:.1f}h{s*.62:.1f}v{s*1.00:.1f}h{-s*.62:.1f}z" fill="#fffdf7" stroke="#db1029" stroke-width="3" transform="rotate(-13 {cx} {cy})"/>
      <path d="M{cx-s*.05:.1f},{cy-s*.56:.1f}h{s*.62:.1f}v{s*1.00:.1f}h{-s*.62:.1f}z" fill="#fffdf7" stroke="#d5a42d" stroke-width="3" transform="rotate(13 {cx} {cy})"/>
      <path d="M{cx-s*.20:.1f},{cy-s*.10:.1f}l{s*.12:.1f},{s*.14:.1f}l{-s*.12:.1f},{s*.14:.1f}l{-s*.12:.1f},{-s*.14:.1f}z" fill="#d20a26"/>
    </g>'''

def blade(cx, cy, s, name):
    return f'''<g id="{name}" class="piece pendant" data-kind="metal-charm" data-piece="{name}">
      <path d="M{cx-s*.12:.1f},{cy-s*.72:.1f} q{s*.32:.1f},{s*.12:.1f} {s*.24:.1f},{s*.52:.1f} l{-s*.23:.1f},{s*.65:.1f} l{-s*.18:.1f},{-s*.06:.1f} l{s*.12:.1f},{-s*.58:.1f} q{-s*.08:.1f},{-s*.32:.1f} {-s*.12:.1f},{-s*.53:.1f}z" fill="url(#gold)" stroke="#754407" stroke-width="3"/>
    </g>'''

def rose_drop(cx, cy, r, color, name):
    return rose(cx, cy, r, color, name) + bead(cx, cy+r*1.25, r*.38, r*.48, 'white' if color=='red' else 'purple', 9000+int(cx), True)

def outer_paths(color, mirror=False):
    # Geometry is the visible necklace trajectory, without the mannequin.
    if color == 'red':
        p1 = 'M300 165 C175 250 184 402 272 535 C335 630 250 790 300 975 C332 1087 405 1151 492 1180'
        p2 = 'M730 165 C855 250 846 402 758 535 C695 630 780 790 730 975 C698 1087 625 1151 538 1180'
        q1 = 'M365 160 C383 305 395 430 488 600'
        q2 = 'M665 160 C647 305 635 430 542 600'
        return (p1,p2,q1,q2)
    p1 = 'M288 160 C170 250 195 430 280 560 C344 660 268 828 315 1005 C340 1085 405 1150 492 1183'
    p2 = 'M742 160 C860 250 835 430 750 560 C686 660 762 828 715 1005 C690 1085 625 1150 538 1183'
    q1 = 'M360 150 C392 310 405 450 493 615'
    q2 = 'M670 150 C638 310 625 450 537 615'
    return (p1,p2,q1,q2)

def path_el(d, cls='structure', id_=None, stroke='#7e1025', width=4):
    ident = f' id="{id_}"' if id_ else ''
    return f'<path{ident} class="{cls}" d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'

def navalha():
    p1,p2,q1,q2 = outer_paths('red')
    pieces = [path_el(p1, 'structure', 'navalha-outer-left', '#5c1720', 5), path_el(p2,'structure','navalha-outer-right','#5c1720',5), path_el(q1,'structure','navalha-inner-left','#5c1720',5), path_el(q2,'structure','navalha-inner-right','#5c1720',5)]
    idx = 0
    for pts in [[(300,165),(210,300),(255,470),(300,610),(275,790),(300,975),(400,1130),(492,1180)],[(730,165),(820,300),(775,470),(730,610),(755,790),(730,975),(630,1130),(538,1180)],[(365,160),(383,305),(395,430),(488,600)],[(665,160),(647,305),(635,430),(542,600)]]:
        s,idx = line_beads(pts,['white','red','red','gold'],idx,step=34,rx=13,ry=17,faceted=True)
        pieces.append(s)
    # top ornamental dice, flowers and central charms
    pieces.extend([rose_drop(248,258,30,'red','navalha-rose-left'), rose_drop(782,258,30,'red','navalha-rose-right'), rose(515,820,63,'red','navalha-central-rose'), hat(515,700,88,'navalha-hat'), cards(366,420,62,'navalha-cards'), blade(680,408,55,'navalha-blade-left'), blade(715,440,48,'navalha-blade-right')])
    # small white/red dice above the shoulders
    for i,(x,y) in enumerate([(260,210),(330,185),(770,210),(700,185)]):
        pieces.append(f'<g id="navalha-die-{i}" class="piece pendant" data-kind="die"><rect x="{x-29}" y="{y-29}" width="58" height="58" rx="14" fill="url(#white)" stroke="#a2a3aa" stroke-width="3" transform="rotate({(-12 if i%2==0 else 12)} {x} {y})"/><circle cx="{x-12}" cy="{y-10}" r="4" fill="#d30b29"/><circle cx="{x+12}" cy="{y+10}" r="4" fill="#d30b29"/><circle cx="{x+11}" cy="{y-11}" r="4" fill="#d30b29"/></g>')
    return svg_doc('Maria Navalha — peças vetoriais', 'navalha', ''.join(pieces))

def mulambo():
    p1,p2,q1,q2 = outer_paths('purple')
    pieces = [path_el(p1,'structure','mulambo-outer-left','#29122d',5),path_el(p2,'structure','mulambo-outer-right','#29122d',5),path_el(q1,'structure','mulambo-inner-left','#29122d',5),path_el(q2,'structure','mulambo-inner-right','#29122d',5)]
    idx=1000
    for pts in [[(288,160),(195,300),(255,500),(300,650),(280,835),(315,1005),(405,1145),(492,1183)],[(742,160),(835,300),(775,500),(730,650),(750,835),(715,1005),(625,1145),(538,1183)],[(360,150),(392,310),(405,450),(493,615)],[(670,150),(638,310),(625,450),(537,615)]]:
        s,idx=line_beads(pts,['purple','black','purple','silver'],idx,step=35,rx=14,ry=18,faceted=True)
        pieces.append(s)
    # purple roses on shoulders, central black rose, silver/black side charms and cross
    pieces.extend([rose(248,258,31,'purple','mulambo-rose-left'),rose(782,258,31,'purple','mulambo-rose-right'),rose(515,890,64,'black','mulambo-central-rose'),cross(515,1050,56,'mulambo-cross'),blade(395,790,62,'mulambo-charm-left'),blade(635,790,62,'mulambo-charm-right')])
    # oval purple medallions on the short inner strands
    for i,(x,y) in enumerate([(386,260),(405,325),(424,390),(644,260),(625,325),(606,390)]):
        pieces.append(f'<g id="mulambo-medallion-{i}" class="piece pendant" data-kind="medallion"><circle cx="{x}" cy="{y}" r="22" fill="url(#silver)"/><circle cx="{x}" cy="{y}" r="14" fill="url(#purple)"/><path d="M{x-6},{y-6}l12,12M{x+6},{y-6}l-12,12" stroke="#f1b9ff" stroke-width="2" opacity=".65"/></g>')
    return svg_doc('Maria Mulambo — peças vetoriais', 'mulambo', ''.join(pieces))

def svg_doc(title, slug, body):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <title>{esc(title)}</title>
  <desc>Reconstrução vetorial sem imagem embutida; grupos class="piece" separados para animação.</desc>
  {DEFS}
  <g id="{slug}" data-kind="guide" data-source="photo-reference" aria-label="{esc(title)}">
    {body}
  </g>
</svg>
'''

def extract_piece_files(svg, slug):
    # Keep the complete vector guide and also expose simple standalone groups.
    (OUT / f'maria-{slug}-vetorial.svg').write_text(svg, encoding='utf-8')
    body = svg.split(f'<g id="{slug}"', 1)[1].split('</g>\n</svg>', 1)[0]
    pieces = []
    # A lightweight XML-free split is safe here because generated piece groups
    # do not nest other <g> elements except inside the group itself.  The guide
    # SVG remains the authoritative editable file.
    for marker in [f'id="{slug}-outer-left"', f'id="{slug}-outer-right"', f'id="{slug}-inner-left"', f'id="{slug}-inner-right"']:
        pos = svg.find(marker)
        if pos >= 0:
            start = svg.rfind('<path', 0, pos)
            end = svg.find('/>', pos) + 2
            pieces.append(svg[start:end])
    if slug == 'navalha':
        pieces.append(rose(515,820,63,'red','navalha-central-rose'))
        pieces.append(hat(515,700,88,'navalha-hat'))
        pieces.append(cards(366,420,62,'navalha-cards'))
        pieces.append(blade(680,408,55,'navalha-blade'))
    else:
        pieces.append(rose(515,890,64,'black','mulambo-central-rose'))
        pieces.append(cross(515,1050,56,'mulambo-cross'))
        pieces.append(rose(248,258,31,'purple','mulambo-rose-left'))
        pieces.append(rose(782,258,31,'purple','mulambo-rose-right'))
    comp_dir = OUT / slug
    comp_dir.mkdir(exist_ok=True)
    for i, part in enumerate(pieces, 1):
        comp_dir.joinpath(f'{slug}-piece-{i:02d}.svg').write_text(svg_doc(f'{slug} piece {i}', f'{slug}-piece-{i:02d}', part), encoding='utf-8')
    return len(pieces)

def main():
    naval = navalha(); mul = mulambo()
    n = extract_piece_files(naval, 'navalha')
    m = extract_piece_files(mul, 'mulambo')
    manifest = {
        'kind':'pure-vector-components',
        'source_photos':'local mannequin photos used as visual reference only',
        'guides': {
            'navalha': {'svg':'maria-navalha-vetorial.svg','standalone_pieces':n},
            'mulambo': {'svg':'maria-mulambo-vetorial.svg','standalone_pieces':m},
        },
        'note':'No <image> elements and no base64 data are used in these SVGs.'
    }
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(manifest, ensure_ascii=False))

if __name__ == '__main__':
    main()
