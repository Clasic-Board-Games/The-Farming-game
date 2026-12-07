"""Homestead Harvest brand marks as SVG strings (our own art)."""
BONE = '#efe3c6'; IRON = '#2b2522'; RED = '#9e2b1f'; GOLD = '#e2b04a'; WOOD1 = '#7a4a28'; WOOD2 = '#3b2213'; INK = '#1c0f07'

def _fork(rot, sid):
    return f'''<g transform="rotate({rot} 100 104)">
<rect x="96.5" y="30" width="7" height="160" rx="3" fill="url(#{sid}handle)" stroke="{INK}" stroke-width="3"></rect>
<path d="M82 52 Q100 42 118 52" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"></path><path d="M82 52 Q100 42 118 52" fill="none" stroke="#6b625a" stroke-width="4" stroke-linecap="round"></path>
<path d="M83 52 Q80 30 82 2 M100 46 L100 -4 M117 52 Q120 30 118 2" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"></path>
<path d="M83 52 Q80 30 82 2 M100 46 L100 -4 M117 52 Q120 30 118 2" fill="none" stroke="#8b8279" stroke-width="3" stroke-linecap="round"></path>
</g>'''

def _wheat(x, y, flip, sid):
    s = -1 if flip else 1
    grains = ''
    for i in range(6):
        gy = y - 10 - i * 9
        grains += f'<ellipse cx="{x + s*(-6) + s*i*1.6}" cy="{gy}" rx="4" ry="7" transform="rotate({s*-30} {x + s*(-6) + s*i*1.6} {gy})" fill="{GOLD}" stroke="{INK}" stroke-width="2"></ellipse>'
        grains += f'<ellipse cx="{x + s*6 + s*i*1.6}" cy="{gy}" rx="4" ry="7" transform="rotate({s*30} {x + s*6 + s*i*1.6} {gy})" fill="#f0c86a" stroke="{INK}" stroke-width="2"></ellipse>'
    return f'<g><path d="M{x} {y+30} Q{x + s*2} {y} {x + s*10} {y-62}" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"></path><path d="M{x} {y+30} Q{x + s*2} {y} {x + s*10} {y-62}" fill="none" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"></path>{grains}</g>'

def skull(sid='a', scale=1.0, dx=0, dy=0):
    return f'''<g transform="translate({dx} {dy}) scale({scale})">
<path d="M80 74 C62 66 40 70 20 56 C10 49 6 40 9 30 C16 44 30 52 48 54 C62 56 74 58 84 66 Z" fill="{BONE}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"></path>
<path d="M120 74 C138 66 160 70 180 56 C190 49 194 40 191 30 C184 44 170 52 152 54 C138 56 126 58 116 66 Z" fill="{BONE}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"></path>
<path d="M14 36 C20 46 32 52 46 54" fill="none" stroke="#b9a37a" stroke-width="2.5"></path><path d="M186 36 C180 46 168 52 154 54" fill="none" stroke="#b9a37a" stroke-width="2.5"></path>
<path d="M78 66 Q100 54 122 66 L127 94 Q125 118 114 134 L108 152 Q100 160 92 152 L86 134 Q75 118 73 94 Z" fill="{BONE}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"></path>
<path d="M100 60 L98 74 L102 82 L99 92" fill="none" stroke="#a8916a" stroke-width="2.5" stroke-linecap="round"></path>
<path d="M80 92 Q86 84 95 92 Q93 104 86 106 Q80 102 80 92 Z" fill="{INK}"></path>
<path d="M120 92 Q114 84 105 92 Q107 104 114 106 Q120 102 120 92 Z" fill="{INK}"></path>
<circle cx="88" cy="96" r="2.2" fill="{GOLD}"></circle><circle cx="112" cy="96" r="2.2" fill="{GOLD}"></circle>
<path d="M92 120 Q100 116 108 120" fill="none" stroke="#a8916a" stroke-width="2.5"></path>
<ellipse cx="95" cy="144" rx="3" ry="4.5" fill="{INK}"></ellipse><ellipse cx="105" cy="144" rx="3" ry="4.5" fill="{INK}"></ellipse>
</g>'''

def defs(sid):
    return f'''<defs>
<linearGradient id="{sid}wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a5630"></stop><stop offset=".55" stop-color="{WOOD1}"></stop><stop offset="1" stop-color="{WOOD2}"></stop></linearGradient>
<linearGradient id="{sid}handle" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#c08a52"></stop><stop offset="1" stop-color="#6e4422"></stop></linearGradient>
<linearGradient id="{sid}rib" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b8372a"></stop><stop offset="1" stop-color="#7c1f16"></stop></linearGradient>
<radialGradient id="{sid}burn" cx=".5" cy=".45" r=".6"><stop offset=".55" stop-color="#000" stop-opacity="0"></stop><stop offset="1" stop-color="#120700" stop-opacity=".75"></stop></radialGradient>
<clipPath id="{sid}clip"><path d="M30 30 L100 16 L170 30 L170 112 Q170 160 100 190 Q30 160 30 112 Z"></path></clipPath>
</defs>'''

SHIELD = 'M30 30 L100 16 L170 30 L170 112 Q170 160 100 190 Q30 160 30 112 Z'

def crest(sid='a', size=200, ribbon=True, title=None):
    grain = ''.join(f'<path d="M20 {y} Q70 {y-6} 110 {y+3} T190 {y-2}" fill="none" stroke="#2a170b" stroke-opacity=".35" stroke-width="1.6"></path>' for y in range(34, 196, 13))
    knots = '<ellipse cx="60" cy="68" rx="7" ry="3" fill="none" stroke="#2a170b" stroke-opacity=".4" stroke-width="1.5"></ellipse><ellipse cx="146" cy="140" rx="8" ry="3" fill="none" stroke="#2a170b" stroke-opacity=".4" stroke-width="1.5"></ellipse>'
    rib = ''
    if ribbon:
        rib = f'''<path d="M1 150 L18 144 L12 160 L18 176 L1 170 Z" fill="#6a1a12" stroke="{INK}" stroke-width="3" stroke-linejoin="round"></path>
<path d="M199 150 L182 144 L188 160 L182 176 L199 170 Z" fill="#6a1a12" stroke="{INK}" stroke-width="3" stroke-linejoin="round"></path>
<path d="M10 140 Q100 126 190 140 L190 168 Q100 154 10 168 Z" fill="url(#{sid}rib)" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"></path>
<path id="{sid}rp" d="M16 160 Q100 146 184 160" fill="none"></path>
<text font-family="Rye, serif" font-size="14" fill="{BONE}" letter-spacing=".3" text-anchor="middle"><textPath href="#{sid}rp" startOffset="50%">HOMESTEAD HARVEST</textPath></text>'''
    lab = f' role="img" aria-label="{title}"' if title else ' aria-hidden="true"'
    return f'''<svg viewBox="0 0 200 200" width="{size}" height="{size}"{lab}>{defs(sid)}
<path d="{SHIELD}" fill="url(#{sid}wood)" stroke="{INK}" stroke-width="7" stroke-linejoin="round"></path>
<g clip-path="url(#{sid}clip)">{grain}{knots}<rect x="0" y="0" width="200" height="200" fill="url(#{sid}burn)"></rect></g>
<path d="M40 38 L100 26 L160 38 L160 111 Q160 152 100 178 Q40 152 40 111 Z" fill="none" stroke="{GOLD}" stroke-opacity=".75" stroke-width="2" stroke-dasharray="5 4"></path>
<circle cx="52" cy="44" r="3.4" fill="#b8b2a8" stroke="{INK}" stroke-width="1.5"></circle><circle cx="148" cy="44" r="3.4" fill="#b8b2a8" stroke="{INK}" stroke-width="1.5"></circle>
{_fork(-38, sid)}{_fork(38, sid)}
{_wheat(56, 150, False, sid)}{_wheat(144, 150, True, sid)}
{skull(sid, 0.78, 22, 14)}
{rib}
</svg>'''

def barn(sid='b', size=200, title=None):
    rays = ''.join(f'<path d="M100 120 L{100+140*__import__("math").cos(a)} {120-140*__import__("math").sin(a)} L{100+140*__import__("math").cos(a+0.12)} {120-140*__import__("math").sin(a+0.12)} Z" fill="#f3c766" fill-opacity=".55"></path>' for a in [i*0.26+0.1 for i in range(12)])
    lab = f' role="img" aria-label="{title}"' if title else ' aria-hidden="true"'
    return f'''<svg viewBox="0 0 200 200" width="{size}" height="{size}"{lab}><defs><clipPath id="{sid}c"><circle cx="100" cy="100" r="92"></circle></clipPath>
<linearGradient id="{sid}sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e98a3c"></stop><stop offset="1" stop-color="#f6d48a"></stop></linearGradient></defs>
<circle cx="100" cy="100" r="96" fill="{INK}"></circle>
<g clip-path="url(#{sid}c)"><rect width="200" height="200" fill="url(#{sid}sky)"></rect>{rays}<circle cx="100" cy="120" r="30" fill="#fbe3a2"></circle>
<path d="M0 150 Q50 128 100 142 T200 136 L200 200 L0 200 Z" fill="#5f7a3a"></path>
<path d="M54 160 L54 100 L72 78 L100 66 L128 78 L146 100 L146 160 Z" fill="{RED}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"></path>
<path d="M50 102 L72 76 L100 62 L128 76 L150 102" fill="none" stroke="{BONE}" stroke-width="5" stroke-linejoin="round"></path>
<rect x="80" y="112" width="40" height="48" fill="#7c1f16" stroke="{BONE}" stroke-width="4"></rect><path d="M80 112 L120 160 M120 112 L80 160" stroke="{BONE}" stroke-width="4"></path>
<rect x="90" y="84" width="20" height="16" fill="#2b1a0f" stroke="{BONE}" stroke-width="3"></rect>
<path d="M0 172 L200 172" stroke="#3b2213" stroke-width="4"></path><path d="M12 162 L12 182 M44 162 L44 182 M156 162 L156 182 M188 162 L188 182" stroke="#3b2213" stroke-width="5"></path>
</g><circle cx="100" cy="100" r="92" fill="none" stroke="{GOLD}" stroke-width="4"></circle></svg>'''

def seal(sid='c', size=200, title=None):
    lab = f' role="img" aria-label="{title}"' if title else ' aria-hidden="true"'
    return f'''<svg viewBox="0 0 200 200" width="{size}" height="{size}"{lab}><defs><path id="{sid}t" d="M100 100 m-70 0 a70 70 0 1 1 140 0 a70 70 0 1 1 -140 0"></path></defs>
<circle cx="100" cy="100" r="96" fill="#e8d6ae" stroke="{INK}" stroke-width="5"></circle>
<circle cx="100" cy="100" r="86" fill="none" stroke="{RED}" stroke-width="3"></circle><circle cx="100" cy="100" r="56" fill="{RED}" stroke="{INK}" stroke-width="4"></circle>
<text font-family="Rye, serif" font-size="13" fill="{INK}" letter-spacing="1"><textPath href="#{sid}t" startOffset="0">HOMESTEAD HARVEST ★ COTTONWOOD VALLEY ★</textPath></text>
<g transform="translate(58 66) scale(.84)" fill="{BONE}" stroke="{INK}" stroke-width="3" stroke-linejoin="round">
<path d="M20 52 L20 30 L44 30 L52 14 L70 14 L74 30 L86 32 L90 52 Z"></path><rect x="52" y="18" width="14" height="12" fill="{RED}"></rect><path d="M30 30 L30 10 L36 10 L36 30" ></path>
<circle cx="70" cy="58" r="22" fill="{IRON}" stroke="{BONE}"></circle><circle cx="70" cy="58" r="7"></circle><circle cx="28" cy="66" r="13" fill="{IRON}" stroke="{BONE}"></circle><circle cx="28" cy="66" r="4"></circle></g>
</svg>'''

def wordmark_html(size=84, color=BONE, stack=True):
    sh = 'text-shadow:0 3px 0 #1c0f07,0 6px 14px rgba(0,0,0,.45)'
    if stack:
        return (f'<span style="display:inline-flex;flex-direction:column;align-items:center;font-family:Rye,serif;line-height:.92;letter-spacing:2px;{sh}">'
                f'<span style="font-size:{size}px;color:{color}">Homestead</span><span style="font-size:{size*0.62:.0f}px;color:{GOLD};letter-spacing:{size*0.12:.0f}px;margin-top:{size*0.04:.0f}px">&#8212; Harvest &#8212;</span></span>')
    return (f'<span style="font-family:Rye,serif;font-size:{size}px;line-height:.95;color:{color};letter-spacing:2px;{sh}">Homestead <span style="color:{GOLD}">Harvest</span></span>')
