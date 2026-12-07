"""Center of the board: the valley with ridges, farmsteads, card decks and the bank. Static art + dynamic layers."""
from board import PW, PH, C, icon
from brand import crest

IX0, IY0, IX1, IY1 = C + 44, C + 44, PW - C - 44, PH - C - 44  # 252..1548, 252..1148
FARM_POS = [(272, 820), (1088, 490), (1088, 820), (272, 490)]  # seat 0 you (near-left), 1 far-right... set to match seats
FARM_POS = [(272, 822), (272, 490), (1088, 490), (1088, 822)]
FW, FH = 440, 306
RIDGE_X = [252 + 162 + k * 324 for k in range(4)]

def bg_svg():
    w, h = IX1 - IX0, IY1 - IY0
    hills = ''
    for k, cx in enumerate(RIDGE_X):
        x = cx - IX0
        hills += (f'<path d="M{x-190} 230 Q{x-90} {40+k*6} {x} {30+k*4} Q{x+90} {40+k*6} {x+190} 230 Z" fill="{["#6d7f4a","#7a7a48","#6a7350","#5f6f45"][k]}" stroke="#3b2a17" stroke-width="3"></path>'
                  f'<path d="M{x-70} {80+k*4} Q{x} {44+k*4} {x+70} {80+k*4}" fill="none" stroke="#e9dfc4" stroke-opacity=".5" stroke-width="5" stroke-linecap="round"></path>'
                  + ''.join(f'<path d="M{x+dx} {ty} l-9 22 h18 z" fill="#3f5a2c"></path>' for dx, ty in [(-110, 150), (-80, 130), (95, 140), (125, 162), (-30, 170)]))
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="position:absolute;left:{IX0}px;top:{IY0}px" aria-hidden="true">'
            f'<defs><linearGradient id="vgSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfe0d4"></stop><stop offset=".26" stop-color="#e8dcb5"></stop><stop offset=".27" stop-color="#8ea65a"></stop><stop offset="1" stop-color="#6f8d43"></stop></linearGradient>'
            f'<pattern id="vgGrass" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M4 20 l3 -7 l2 7 M16 10 l2 -6 l2 6" stroke="#5c7a35" stroke-width="2" fill="none"></path></pattern></defs>'
            f'<rect width="{w}" height="{h}" rx="18" fill="url(#vgSky)"></rect><rect y="235" width="{w}" height="{h-235}" fill="url(#vgGrass)" opacity=".6"></rect>'
            f'{hills}'
            f'<path d="M-10 250 C 200 300 300 230 520 290 S 900 230 1040 300 S 1250 270 {w+10} 250" fill="none" stroke="#6aa3c4" stroke-width="22" stroke-linecap="round"></path>'
            f'<path d="M-10 250 C 200 300 300 230 520 290 S 900 230 1040 300 S 1250 270 {w+10} 250" fill="none" stroke="#a9d3e6" stroke-width="7" stroke-linecap="round" stroke-dasharray="30 26"></path>'
            f'<path d="M{w/2} 300 L{w/2} {h}" stroke="#b99a63" stroke-width="40"></path><path d="M{w/2} 300 L{w/2} {h}" stroke="#d7bd86" stroke-width="3" stroke-dasharray="18 18"></path>'
            f'<path d="M0 560 L{w} 560" stroke="#b99a63" stroke-width="30"></path>'
            f'<rect x="{w/2-40}" y="545" width="80" height="30" fill="#b99a63"></rect>'
            f'</svg>')

def ridge_signs():
    out = []
    names = [('Juniper Ridge', '20 head · $10,000 lease'), ('Coyote Ridge', '30 head · $15,000 lease'), ('Thunderhead Ridge', '40 head · $20,000 lease'), ('Eagle Rock Ridge', '50 head · $25,000 lease')]
    for k, cx in enumerate(RIDGE_X):
        n, sub = names[k]
        out.append(f'<div style="position:absolute;left:{cx-120}px;top:{IY0+168}px;width:240px;padding:6px 8px;box-sizing:border-box;border-radius:8px;background:linear-gradient(#8a5a33,#5e3a1f);border:3px solid #2b1a0f;text-align:center;box-shadow:0 5px 0 rgba(0,0,0,.3)">'
                   f'<div style="font:400 22px Rye,serif;color:#fff1cf;white-space:nowrap">{n}</div><div style="font:700 15px Bitter,serif;color:#f0d9a8">{sub}</div></div>')
    return ''.join(out)

def center_column():
    x0 = 730; w = 340
    deck = lambda x, title, sub, bg, fg, ic: (f'<div style="position:absolute;left:{x}px;top:690px;width:100px;height:140px">'
        + ''.join(f'<div style="position:absolute;left:{k*2}px;top:{-k*4}px;width:100px;height:140px;border-radius:10px;background:{bg};border:3px solid #2b1a0f;box-shadow:0 2px 0 rgba(0,0,0,.25)"></div>' for k in range(5))
        + f'<div style="position:absolute;left:10px;top:-16px;width:100px;height:140px;border-radius:10px;background:{bg};border:3px solid #2b1a0f;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;text-align:center">{icon(ic, 40, fg, 2.2)}<span style="font:400 17px/1 Rye,serif;color:{fg}">{title}</span><span style="font:700 12px Bitter,serif;color:{fg};opacity:.85">{sub}</span></div></div>')
    return (f'<div style="position:absolute;left:{x0+40}px;top:470px;width:260px;height:190px;display:flex;align-items:center;justify-content:center">{crest("vc", 190, True)}</div>'
            + deck(x0 + 4, 'Sale Bills', '40 cards', 'linear-gradient(#f3e3bd,#dcc391)', '#5a2a14', 'sale')
            + deck(x0 + 118, 'Almanac', '23 cards', 'linear-gradient(#26375a,#141f36)', '#f3d98a', 'almanac')
            + deck(x0 + 232, 'Bills Due', '24 cards', 'linear-gradient(#f6f0e2,#e2d6bb)', '#8e1b14', 'bill')
            + f'<div style="position:absolute;left:{x0+20}px;top:890px;width:300px;height:230px">'
              f'<div style="position:absolute;left:20px;top:40px;width:260px;height:180px;background:linear-gradient(#c9b48a,#a99267);border:4px solid #2b1a0f;border-radius:4px"></div>'
              f'<div style="position:absolute;left:0;top:0;width:300px;height:56px;background:#7a3b22;border:4px solid #2b1a0f;border-radius:6px;display:flex;align-items:center;justify-content:center;font:400 22px Rye,serif;color:#fff1cf">Valley Farmers Bank</div>'
              + ''.join(f'<div style="position:absolute;left:{46+k*58}px;top:76px;width:22px;height:140px;background:#efe3c6;border:3px solid #2b1a0f"></div>' for k in range(4))
              + f'<div style="position:absolute;left:122px;top:150px;width:56px;height:70px;background:#3b2213;border:3px solid #2b1a0f;border-radius:28px 28px 0 0"></div></div>')

def farms_layer():
    """sc-for over farms: each plot fixed position; tiles dynamic."""
    return ('<sc-for list="{{farms}}" as="fm" hint-placeholder-count="4">'
            '<div style="{{fm.box}}">'
            '<div style="position:absolute;inset:0;border-radius:14px;background:repeating-linear-gradient(90deg,#7c9a49 0 22px,#86a452 22px 44px);border:4px solid #4a3020"></div>'
            '<div style="position:absolute;left:-8px;top:-8px;right:-8px;bottom:-8px;border:6px dashed #8a6a44;border-radius:18px;opacity:.85"></div>'
            '<div style="position:absolute;right:14px;top:14px;width:104px;height:96px">'
            '<div style="position:absolute;left:6px;top:30px;width:92px;height:64px;background:#9e2b1f;border:3px solid #2b1a0f"></div>'
            '<div style="{{fm.roof}}"></div>'
            '<div style="position:absolute;left:36px;top:58px;width:32px;height:36px;background:#7c1f16;border:3px solid #efe3c6"></div></div>'
            '<div style="{{fm.tag}}">{{fm.name}}</div>'
            '<div style="position:absolute;left:14px;top:62px;width:296px;display:flex;flex-wrap:wrap;gap:6px">'
            '<sc-for list="{{fm.tiles}}" as="t" hint-placeholder-count="2"><div style="{{t.st}}" title="{{t.label}}">'
            '<sc-if value="{{t.hay}}" hint-placeholder-val="{{true}}">' + icon('hay', 30, '#2d4a17', 2.4) + '</sc-if>'
            '<sc-if value="{{t.grain}}" hint-placeholder-val="{{false}}">' + icon('wheat', 30, '#6b4a10', 2.4) + '</sc-if>'
            '<sc-if value="{{t.fruit}}" hint-placeholder-val="{{false}}">' + icon('tree', 30, '#1f3d12', 2.4) + '</sc-if>'
            '<sc-if value="{{t.cow}}" hint-placeholder-val="{{false}}">' + icon('cow', 30, '#2b1a0f', 2.4) + '</sc-if>'
            '<sc-if value="{{t.mach}}" hint-placeholder-val="{{false}}">' + icon('tractor', 30, '#2b1a0f', 2.4) + '</sc-if>'
            '</div></sc-for></div>'
            '<div style="position:absolute;left:14px;bottom:10px;font:800 17px Bitter,serif;color:#fff8e6;text-shadow:0 2px 0 #2b1a0f">{{fm.summary}}</div>'
            '</div></sc-for>')

def ridge_flags():
    return ('<sc-for list="{{ridges}}" as="rg" hint-placeholder-count="4"><div style="{{rg.pos}}">'
            '<div style="position:absolute;left:0;top:0;width:6px;height:90px;background:#2b1a0f"></div>'
            '<div style="{{rg.flag}}">{{rg.label}}</div></div></sc-for>')
