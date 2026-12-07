"""Illustrated farm scene (original art) used for the hero, cover and banner."""
import math, random

def scene(w, h, sid='sc', sun_x=0.72, horizon=0.52, barn_at=0.60, mill_at=0.86, big=1.0):
    random.seed(7)
    hy = h * horizon
    rays = ''.join(f'<path d="M{w*sun_x} {hy-h*0.04} L{w*sun_x+w*1.2*math.cos(a)} {hy-h*0.04-w*1.2*math.sin(a)} L{w*sun_x+w*1.2*math.cos(a+0.05)} {hy-h*0.04-w*1.2*math.sin(a+0.05)} Z" fill="#ffe2a0" fill-opacity=".18"></path>' for a in [0.08 + i * 0.16 for i in range(20)])
    birds = ''.join(f'<path d="M{x} {y} q{s} -{s*0.7} {s*2} 0 q{s} -{s*0.7} {s*2} 0" fill="none" stroke="#5a2a14" stroke-width="{max(1.5, s*0.25)}" stroke-linecap="round"></path>' for x, y, s in [(w*0.22, h*0.16, 9), (w*0.27, h*0.12, 7), (w*0.31, h*0.18, 6)])
    # crop rows on near fields
    rows = ''
    for k in range(18):
        x0 = -w * 0.2 + k * w * 0.05
        rows += f'<path d="M{w*0.18} {hy+h*0.08} L{x0} {h+20}" stroke="#7d6a1e" stroke-opacity=".35" stroke-width="{2+k*0.15}"></path>'
    wheat_rows = ''.join(f'<path d="M{w*0.55} {hy+h*0.1} L{w*0.3 + k*w*0.06} {h+20}" stroke="#b8862a" stroke-opacity=".45" stroke-width="{2.5+k*0.2}"></path>' for k in range(16))
    fence = ''.join(f'<rect x="{w*0.02 + k*w*0.045}" y="{h*0.80 - k*h*0.004}" width="{w*0.007}" height="{h*0.09}" fill="#4a2c16"></rect>' for k in range(11))
    barn_x, barn_y, bs = w * barn_at, hy - h * 0.01, h * 0.0021 * big
    barn = f'''<g transform="translate({barn_x} {barn_y}) scale({bs})">
<path d="M-60 0 L-60 -60 L-40 -84 L0 -100 L40 -84 L60 -60 L60 0 Z" fill="#9e2b1f" stroke="#2b1208" stroke-width="3"></path>
<path d="M-64 -58 L-40 -86 L0 -103 L40 -86 L64 -58" fill="none" stroke="#f3e6c4" stroke-width="5" stroke-linejoin="round"></path>
<rect x="-24" y="-46" width="48" height="46" fill="#7c1f16" stroke="#f3e6c4" stroke-width="4"></rect><path d="M-24 -46 L24 0 M24 -46 L-24 0" stroke="#f3e6c4" stroke-width="4"></path>
<rect x="-12" y="-78" width="24" height="18" fill="#2b1208" stroke="#f3e6c4" stroke-width="3"></rect>
<rect x="68" y="-118" width="34" height="118" rx="4" fill="#b9b2a4" stroke="#2b1208" stroke-width="3"></rect><path d="M68 -118 Q85 -140 102 -118" fill="#8f8a80" stroke="#2b1208" stroke-width="3"></path>
<path d="M68 -90 H102 M68 -60 H102 M68 -30 H102" stroke="#8f8a80" stroke-width="2"></path></g>'''
    mill_x, mill_y = w * mill_at, hy + h * 0.02
    blades = ''.join(f'<rect x="-3" y="-{h*0.11}" width="6" height="{h*0.11}" fill="#e9dcc0" stroke="#2b1208" stroke-width="1.5" transform="rotate({a})"></rect>' for a in range(0, 360, 30))
    mill = f'''<g transform="translate({mill_x} {mill_y})"><path d="M-{h*0.03} 0 L-3 -{h*0.2} L3 -{h*0.2} L{h*0.03} 0" fill="none" stroke="#3b2213" stroke-width="{h*0.006}"></path>
<g transform="translate(0 -{h*0.2})"><g style="animation:fgSpin 9s linear infinite;transform-origin:0 0">{blades}</g><circle r="{h*0.012}" fill="#3b2213"></circle></g></g>'''
    tr_x, tr_y, ts = w * 0.64, h * 0.90, h * 0.0016
    tractor = f'''<g transform="translate({tr_x} {tr_y}) scale({ts})">
<path d="M-70 -20 L-70 -60 L-10 -60 L0 -95 L40 -95 L46 -60 L70 -56 L74 -20 Z" fill="#c0392b" stroke="#1c0f07" stroke-width="4" stroke-linejoin="round"></path>
<rect x="2" y="-90" width="34" height="26" fill="#cfe3ea" stroke="#1c0f07" stroke-width="3"></rect><rect x="-58" y="-82" width="8" height="24" fill="#3b2213"></rect>
<circle cx="40" cy="-14" r="32" fill="#2b2522" stroke="#1c0f07" stroke-width="4"></circle><circle cx="40" cy="-14" r="13" fill="#e2b04a" stroke="#1c0f07" stroke-width="3"></circle>
<circle cx="-46" cy="-6" r="20" fill="#2b2522" stroke="#1c0f07" stroke-width="4"></circle><circle cx="-46" cy="-6" r="8" fill="#e2b04a" stroke="#1c0f07" stroke-width="3"></circle></g>'''
    cows = ''.join(f'''<g transform="translate({x} {y}) scale({s})"><ellipse cx="0" cy="0" rx="22" ry="12" fill="#f3e6c4" stroke="#1c0f07" stroke-width="2.5"></ellipse><path d="M-8 -6 q6 4 12 0 q2 8 -6 10 q-8 -2 -6 -10z" fill="#2b1208"></path><circle cx="24" cy="-6" r="8" fill="#f3e6c4" stroke="#1c0f07" stroke-width="2.5"></circle><path d="M-14 10 v10 M-6 10 v10 M8 10 v10 M14 10 v10" stroke="#1c0f07" stroke-width="3"></path></g>''' for x, y, s in [(w*0.76, hy+h*0.12, h*0.0016), (w*0.83, hy+h*0.15, h*0.0019), (w*0.70, hy+h*0.16, h*0.0014)])
    trees = ''.join(f'<g transform="translate({x} {y})"><rect x="-3" y="-4" width="6" height="{h*0.03}" fill="#3b2213"></rect><circle cx="0" cy="-{h*0.025}" r="{h*0.03}" fill="#4f6b2c" stroke="#2b3a17" stroke-width="2"></circle><circle cx="{h*0.01}" cy="-{h*0.03}" r="{h*0.006}" fill="#c0392b"></circle><circle cx="-{h*0.012}" cy="-{h*0.018}" r="{h*0.006}" fill="#c0392b"></circle></g>' for x, y in [(w*0.08, hy+h*0.03), (w*0.12, hy+h*0.045), (w*0.16, hy+h*0.035), (w*0.43, hy+h*0.02), (w*0.47, hy+h*0.03)])
    return f'''<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="display:block">
<defs><linearGradient id="{sid}sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3d2a4a"></stop><stop offset=".35" stop-color="#b8553a"></stop><stop offset=".75" stop-color="#f0a650"></stop><stop offset="1" stop-color="#fbd98e"></stop></linearGradient>
<linearGradient id="{sid}g1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7d8f3e"></stop><stop offset="1" stop-color="#4c6326"></stop></linearGradient>
<linearGradient id="{sid}g2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2b04a"></stop><stop offset="1" stop-color="#b07a22"></stop></linearGradient>
<radialGradient id="{sid}vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"></stop><stop offset="1" stop-color="#1c0f07" stop-opacity=".6"></stop></radialGradient></defs>
<rect width="{w}" height="{h}" fill="url(#{sid}sky)"></rect>{rays}
<circle cx="{w*sun_x}" cy="{hy-h*0.04}" r="{h*0.09}" fill="#fff0c2"></circle><circle cx="{w*sun_x}" cy="{hy-h*0.04}" r="{h*0.13}" fill="#fff0c2" fill-opacity=".25"></circle>
{birds}
<path d="M0 {hy} Q{w*0.15} {hy-h*0.14} {w*0.32} {hy-h*0.05} T{w*0.62} {hy-h*0.08} T{w} {hy-h*0.1} L{w} {hy+5} L0 {hy+5} Z" fill="#6d5a6e" fill-opacity=".75"></path>
<path d="M0 {hy+4} Q{w*0.25} {hy-h*0.06} {w*0.5} {hy} T{w} {hy-h*0.02} L{w} {h} L0 {h} Z" fill="url(#{sid}g1)"></path>
<path d="M{w*0.25} {h} L{w*0.55} {hy+h*0.1} L{w} {hy+h*0.06} L{w} {h} Z" fill="url(#{sid}g2)"></path>{wheat_rows}
<path d="M0 {h} L{w*0.18} {hy+h*0.08} L{w*0.4} {hy+h*0.1} L{w*0.3} {h} Z" fill="#5e7a2e"></path>{rows}
<path d="M{w*0.47} {h} Q{w*0.5} {hy+h*0.2} {w*0.58} {hy+h*0.02}" fill="none" stroke="#c9a46a" stroke-width="{h*0.05}" stroke-linecap="round"></path>
{trees}{barn}{mill}{cows}
<path d="M0 {h*0.84} L{w*0.5} {h*0.80}" stroke="#4a2c16" stroke-width="{h*0.008}"></path><path d="M0 {h*0.87} L{w*0.5} {h*0.83}" stroke="#4a2c16" stroke-width="{h*0.008}"></path>{fence}
{tractor}
<rect width="{w}" height="{h}" fill="url(#{sid}vig)"></rect></svg>'''
