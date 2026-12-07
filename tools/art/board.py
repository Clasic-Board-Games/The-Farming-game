"""Static board markup for Homestead Harvest (plane is drawn at 2x and scaled down for crisp text)."""
import json, re, subprocess, math

PW, PH, C = 1800, 1400, 208
BAND = 34
SECCOL = {'winter': '#4d6f8c', 'spring': '#6f8a4a', 'hay1': '#4f8a3c', 'cherry': '#8e1b3a', 'hay2': '#4f8a3c', 'wheat': '#c9952a',
          'hay3': '#4f8a3c', 'stock': '#7a4a28', 'hay4': '#4f8a3c', 'apple': '#c4452c', 'corn': '#d9a520'}
SECNAME = {'winter': 'WINTER · BUYING SEASON', 'spring': 'SPRING WORK', 'hay1': '1ST HAY CUTTING', 'cherry': 'CHERRIES', 'hay2': '2ND HAY CUTTING',
           'wheat': 'WHEAT HARVEST', 'hay3': '3RD HAY', 'stock': 'CATTLE SALE', 'hay4': '4TH HAY', 'apple': 'APPLE PICKING', 'corn': 'CORN HARVEST'}

def load_spaces():
    """Squares and sections come from the rules package (build it first: npm run build -w @homestead/rules)."""
    import os
    data = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'packages', 'rules', 'dist', 'data.js')
    out = subprocess.run(['node', '--input-type=module', '-e', f"const m = await import({json.dumps('file://' + os.path.abspath(data))}); console.log(JSON.stringify({{SP: m.SP, SEC: m.SEC}}))"], capture_output=True, text=True, check=True).stdout
    return json.loads(out)

def sec_of(i, SEC):
    for s in SEC:
        if s['from'] <= i <= s['to']:
            sid = s['id']
            if sid == 'winter' and i > 14: return 'spring'
            return sid
    return 'winter'

def rect(i):
    wt = (PW - 2 * C) / 13; wb = (PW - 2 * C) / 10; hr = (PH - 2 * C) / 10; hl = (PH - 2 * C) / 12
    if i == 0: return (0, 0, C, C, 'corner')
    if 1 <= i <= 13: return (C + (i - 1) * wt, 0, wt, C, 'top')
    if i == 14: return (PW - C, 0, C, C, 'corner')
    if 15 <= i <= 24: return (PW - C, C + (i - 15) * hr, C, hr, 'right')
    if i == 25: return (PW - C, PH - C, C, C, 'corner')
    if 26 <= i <= 35: return (PW - C - (i - 25) * wb, PH - C, wb, C, 'bottom')
    if i == 36: return (0, PH - C, C, C, 'corner')
    return (0, PH - C - (i - 36) * hl, C, hl, 'left')

def center(i):
    x, y, w, h, side = rect(i)
    return (x + w / 2, y + h / 2)

ICON = {
 'coin': '<circle cx="12" cy="12" r="9"></circle><path d="M15 9.5c-.6-1-1.7-1.5-3-1.5-1.7 0-3 .9-3 2s1.3 1.7 3 2 3 .9 3 2-1.3 2-3 2c-1.3 0-2.4-.5-3-1.5M12 6v12"></path>',
 'bill': '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"></path><path d="M9 8h6M9 12h6M9 16h3"></path>',
 'sale': '<path d="M5 3h14v18H5z"></path><path d="M8 7h8M8 10h8M9 14h6M10 17h4"></path>',
 'almanac': '<path d="M4 4h7a3 3 0 0 1 3 3v14a2 2 0 0 0-2-2H4z"></path><path d="M20 4h-4v15h4z"></path><path d="M8 9a2 2 0 1 0 2 2"></path>',
 'cow': '<path d="M5 9c0-2 2-3 4-3h6c2 0 4 1 4 3v4c0 3-3 5-7 5s-7-2-7-5z"></path><path d="M5 9L2 7M19 9l3-2M9 14h.01M15 14h.01M10 17h4"></path>',
 'snow': '<path d="M12 2v20M3 7l18 10M21 7L3 17M9 3l3 3 3-3M9 21l3-3 3 3"></path>',
 'arrow': '<path d="M4 12h14M13 6l6 6-6 6"></path>',
 'back': '<path d="M20 12H6M11 6l-6 6 6 6"></path>',
 'bank': '<path d="M3 10l9-6 9 6M5 10v8M9 10v8M15 10v8M19 10v8M3 20h18"></path>',
 'fruit': '<path d="M12 7c-3-2-8-1-8 5 0 5 4 9 6 9 1 0 1.5-.5 2-.5s1 .5 2 .5c2 0 6-4 6-9 0-6-5-7-8-5z"></path><path d="M12 7c0-2 1-4 3-4"></path>',
 'wheat': '<path d="M12 22V8M12 8c-2-1-3-3-3-5 2 0 3 2 3 5zm0 0c2-1 3-3 3-5-2 0-3 2-3 5zM12 13c-2-1-4-2-4-5 2 0 4 2 4 5zm0 0c2-1 4-2 4-5-2 0-4 2-4 5zM12 18c-2-1-4-2-4-5 2 0 4 2 4 5zm0 0c2-1 4-2 4-5-2 0-4 2-4 5z"></path>',
 'tractor': '<circle cx="7" cy="17" r="4"></circle><circle cx="18" cy="18" r="3"></circle><path d="M4 13V7h7l2 6h6v3M11 7l1-3h-4"></path>',
 'hay': '<rect x="3" y="8" width="18" height="10" rx="2"></rect><path d="M7 8v10M17 8v10M3 13h18"></path>',
 'star': '<path d="M12 3l2.6 5.8 6.4.6-4.8 4.2 1.4 6.3L12 16.8 6.4 19.9l1.4-6.3L3 9.4l6.4-.6z"></path>',
 'moon': '<path d="M20 14A8 8 0 1 1 10 4a6 6 0 0 0 10 10z"></path>',
 'sprout': '<path d="M12 21v-8M12 13c0-4-3-6-7-6 0 4 3 6 7 6zm0-2c0-3 3-6 7-6 0 4-3 6-7 6z"></path>',
 'half': '<circle cx="12" cy="12" r="9"></circle><path d="M12 3v18"></path>',
 'x2': '<path d="M4 7l6 10M10 7L4 17M14 9a3 3 0 1 1 5 2l-5 6h6"></path>',
 'tree': '<path d="M12 3c-4 0-7 3-7 7 0 3 3 5 7 5s7-2 7-5c0-4-3-7-7-7zM12 15v6"></path>',
 'wrench': '<path d="M14 6a4 4 0 0 0 5 5l-9 9-3-3 9-9a4 4 0 0 0-2-2z"></path>',
}

def icon(name, size, color, sw=2):
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[name]}</svg>'

def space_kind(sp):
    a = sp['a']; t = sp['t']
    if 'cash' in a: return ('coin', ('+' if a['cash'] > 0 else '−') + '$' + f"{abs(a['cash']):,}", a['cash'] > 0)
    if 'interest' in a: return ('bank', '10% NOTES', False)
    if 'otb' in a: return ('sale', 'SALE BILL', None)
    if 'fate' in a: return ('almanac', 'ALMANAC', None)
    if 'ifCows' in a: return ('cow', '−$500 COWS', False)
    if 'ifFruit' in a: return ('fruit', '−$' + f"{abs(a['ifFruit']):,}" + ' FRUIT', False)
    if 'ifGrain' in a: return ('wheat', '−$2,000', False)
    if 'ifHarvester' in a: return ('tractor', '+$1,000 COMBINE', True)
    if 'hayYear' in a: return ('hay', 'HAY ×2 YEAR', True)
    if 'cornYear' in a: return ('sprout', 'CORN ×2', True)
    if 'goto' in a: return ('arrow', 'GO AHEAD', None)
    if 'back' in a: return ('back', 'GO BACK', False)
    if 'tractorGoto' in a: return ('tractor', 'TRACTOR RUN', None)
    if 'mod' in a: return ('half' if a['mod'] < 1 else 'x2', 'CHECK ½' if a['mod'] < 1 else 'CHECK ×2', a['mod'] > 1)
    if 'perAcre' in a: return ('wheat', ('+' if a['perAcre'] > 0 else '−') + '$50/AC', a['perAcre'] > 0)
    return ('star', '', None)

CORNER_ART = {
 0: ('Christmas at the Homestead', '+$1,000 bonus · pass for $5,000 wage', 'star', '#9e2b1f'),
 14: ('Planting Day', 'Corn harvest doubled', 'sprout', '#4f8a3c'),
 25: ('Fourth of July Picnic', 'Rest easy', 'star', '#2e5f9e'),
 36: ('Harvest Moon Social', '+$500', 'moon', '#b26b12'),
}

def space_markup(i, sp, SEC):
    x, y, w, h, side = rect(i)
    sid = sec_of(i, SEC); col = SECCOL[sid]
    if side == 'corner':
        title, sub, ic, cc = CORNER_ART[i]
        return (f'<button onClick="{{{{sp{i}}}}}" aria-label="{sp["m"]}: {title}" style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;box-sizing:border-box;'
                f'border:3px solid #3b2213;background:radial-gradient(circle at 50% 40%,#fff4d8,#e8d3a6);padding:10px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;cursor:pointer;text-align:center;font-family:Bitter,serif">'
                f'<span style="width:64px;height:64px;border-radius:50%;background:{cc};display:flex;align-items:center;justify-content:center;box-shadow:inset 0 -5px 0 rgba(0,0,0,.25),0 3px 0 #3b2213">{icon(ic, 38, "#fff4d8", 2.4)}</span>'
                f'<span style="font:400 26px/1.02 Rye,serif;color:#2b1a0f">{title}</span><span style="font:800 17px/1.1 Bitter,serif;color:#5a3d24">{sub}</span></button>')
    ic, lab, good = space_kind(sp)
    labcol = '#2f6b25' if good is True else ('#a12a1c' if good is False else '#3b2213')
    # band on the inner edge
    if side == 'top': band = f'left:0;right:0;bottom:0;height:{BAND}px'
    elif side == 'bottom': band = f'left:0;right:0;top:0;height:{BAND}px'
    elif side == 'left': band = f'top:0;bottom:0;right:0;width:{BAND}px'
    else: band = f'top:0;bottom:0;left:0;width:{BAND}px'
    if side in ('top', 'bottom'):
        pad = 'padding:8px 3px 42px' if side == 'top' else 'padding:42px 3px 8px'
        inner = (f'<span style="font:800 21px Bitter,serif;color:#5a3d24">{sp["m"].upper()}</span>'
                 f'{icon(ic, 36, "#3b2213", 2.4)}<span style="font:800 21px/1.02 Bitter,serif;color:#2b1a0f">{sp["t"]}</span>'
                 f'<span style="font:800 17px/1 Bitter,serif;color:{labcol}">{lab}</span>')
        flex = f'flex-direction:column;align-items:center;justify-content:space-between;text-align:center;{pad}'
    else:
        pad = 'padding:2px 40px 2px 8px' if side == 'left' else 'padding:2px 8px 2px 40px'
        inner = (f'{icon(ic, 32, "#3b2213", 2.2)}<span style="display:flex;flex-direction:column;gap:1px;min-width:0;text-align:left">'
                 f'<span style="font:800 17px Bitter,serif;color:#5a3d24;white-space:nowrap">{sp["m"].upper()}<span style="color:{labcol};margin-left:6px">{lab}</span></span>'
                 f'<span style="font:800 22px/1.02 Bitter,serif;color:#2b1a0f">{sp["t"]}</span></span>')
        flex = f'flex-direction:row;align-items:center;gap:8px;{pad}'
    return (f'<button onClick="{{{{sp{i}}}}}" aria-label="{sp["m"]}: {sp["t"]}" style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;box-sizing:border-box;'
            f'border:2px solid #3b2213;background:linear-gradient(160deg,#f6ead0,#e9d5aa);display:flex;{flex};cursor:pointer;font-family:Bitter,serif;overflow:hidden">'
            f'<span style="position:absolute;{band};background:{col};opacity:.95"></span>{inner}</button>')

def section_labels(SEC):
    """Section name banners just inside the ring."""
    out = []
    groups = []  # (sid, side, list of i)
    for i in range(49):
        x, y, w, h, side = rect(i)
        if side == 'corner': continue
        sid = sec_of(i, SEC)
        if groups and groups[-1][0] == sid and groups[-1][1] == side: groups[-1][2].append(i)
        else: groups.append([sid, side, [i]])
    for sid, side, ids in groups:
        rs = [rect(i) for i in ids]
        x0 = min(r[0] for r in rs); y0 = min(r[1] for r in rs); x1 = max(r[0] + r[2] for r in rs); y1 = max(r[1] + r[3] for r in rs)
        col = SECCOL[sid]; name = SECNAME[sid]
        if side == 'top': st = f'left:{x0+4:.0f}px;top:{C+6}px;width:{x1-x0-8:.0f}px;height:32px'
        elif side == 'bottom': st = f'left:{x0+4:.0f}px;top:{PH-C-38}px;width:{x1-x0-8:.0f}px;height:32px'
        elif side == 'left': st = f'left:{C+6}px;top:{y0+4:.0f}px;width:32px;height:{y1-y0-8:.0f}px'
        else: st = f'left:{PW-C-38}px;top:{y0+4:.0f}px;width:32px;height:{y1-y0-8:.0f}px'
        vert = side in ('left', 'right')
        length = (y1 - y0) if vert else (x1 - x0)
        if length < 120: name = name.split(' ')[0] if length > 60 else ''
        txt = f'<span style="font:400 17px Rye,serif;color:#fff4d8;letter-spacing:1.5px;white-space:nowrap;{"transform:rotate(-90deg)" if side=="left" else ("transform:rotate(90deg)" if side=="right" else "")}">{name}</span>'
        out.append(f'<div style="position:absolute;{st};border-radius:8px;background:{col};border:2px solid #2b1a0f;display:flex;align-items:center;justify-content:center;overflow:hidden;box-shadow:0 3px 0 rgba(0,0,0,.25)">{txt}</div>')
    return ''.join(out)
