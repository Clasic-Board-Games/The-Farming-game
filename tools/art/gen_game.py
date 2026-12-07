import json, re, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from board import *
from valley import *
from brand import crest, skull

D = load_spaces(); SP = D['SP']; SEC = D['SEC']
CXY = [[round(center(i)[0], 1), round(center(i)[1], 1)] for i in range(49)]

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Rye&amp;family=Bitter:wght@500;700;800&amp;display=swap" rel="stylesheet">'
KEYF = '''@keyframes fgPulse{0%,100%{opacity:.55;transform:scale(.92)}50%{opacity:1;transform:scale(1.06)}}
@keyframes fgHop{0%,100%{margin-top:0}50%{margin-top:-26px}}
@keyframes fgTumble{0%{transform:rotateX(0) rotateY(0) rotateZ(0)}100%{transform:rotateX(360deg) rotateY(720deg) rotateZ(180deg)}}
@keyframes fgFloat{0%{opacity:0;margin-top:20px}15%{opacity:1}75%{opacity:1}100%{opacity:0;margin-top:-60px}}
@keyframes fgDeal{0%{opacity:0;transform:perspective(1400px) translateY(160px) rotateY(180deg) rotateZ(-12deg) scale(.4)}60%{opacity:1;transform:perspective(1400px) translateY(-10px) rotateY(-8deg) scale(1.03)}100%{opacity:1;transform:perspective(1400px) none}}
@keyframes fgRise{0%{opacity:0;transform:translateY(18px)}100%{opacity:1;transform:none}}
@keyframes fgStamp{0%{opacity:0;transform:scale(2.2) rotate(-18deg)}70%{opacity:1;transform:scale(.92) rotate(-8deg)}100%{transform:scale(1) rotate(-8deg)}}
@keyframes fgBob{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-2px) rotate(-1deg)}}
@keyframes fgTalk{0%,100%{transform:scaleY(.4)}50%{transform:scaleY(1)}}
@keyframes fgSway{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}
@keyframes fgSpin{to{transform:rotate(360deg)}}'''

def faces(i):
    """Drawn stand-in webcam faces (one per seat)."""
    skin = ['#e8b48f', '#f1c9a5', '#c98b62', '#e3a77f'][i]
    hair = ['#5a3a22', '#d9d2c4', '#3a2a1c', '#b5542b'][i]
    shirt = ['#2e6fb5', '#7d4fa3', '#3f8a3a', '#d99a1e'][i]
    hat = ['<path d="M18 30 Q50 6 82 30 L90 34 Q50 40 10 34 Z" fill="#c9a25a" stroke="#2b1a0f" stroke-width="2"></path><path d="M30 30 Q50 14 70 30" fill="none" stroke="#7c1f16" stroke-width="4"></path>',
           '<path d="M26 34 Q30 14 50 14 Q70 14 74 34 Q62 26 50 26 Q38 26 26 34 Z" fill="{h}" stroke="#2b1a0f" stroke-width="2"></path><circle cx="50" cy="12" r="8" fill="{h}" stroke="#2b1a0f" stroke-width="2"></circle>',
           '<path d="M22 32 Q50 0 78 32 Z" fill="#2b2b2b" stroke="#111" stroke-width="2"></path><path d="M14 33 L86 33" stroke="#111" stroke-width="5" stroke-linecap="round"></path>',
           '<path d="M24 40 Q22 14 50 14 Q78 14 76 40 Q80 60 70 70 L66 44 Q50 34 34 44 L30 70 Q20 60 24 40 Z" fill="{h}" stroke="#2b1a0f" stroke-width="2"></path>'][i].replace('{h}', hair)
    bg = ['#6b5a44', '#5a6b54', '#4f4a5e', '#6e5446'][i]
    return (f'<svg viewBox="0 0 100 80" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="display:block">'
            f'<rect width="100" height="80" fill="{bg}"></rect><rect x="0" y="0" width="100" height="80" fill="url(#none)"></rect>'
            f'<path d="M8 20 h20 v26 h-20z M74 12 h18 v30 h-18z" fill="#000" opacity=".12"></path>'
            f'<g style="animation:fgBob 3.{i+2}s ease-in-out infinite;transform-origin:50px 80px">'
            f'<path d="M14 80 Q16 58 50 56 Q84 58 86 80 Z" fill="{shirt}" stroke="#2b1a0f" stroke-width="2"></path>'
            f'<ellipse cx="50" cy="40" rx="17" ry="20" fill="{skin}" stroke="#2b1a0f" stroke-width="2"></ellipse>'
            f'<circle cx="44" cy="40" r="2" fill="#2b1a0f"></circle><circle cx="56" cy="40" r="2" fill="#2b1a0f"></circle>'
            f'<path d="M45 49 Q50 53 55 49" fill="none" stroke="#2b1a0f" stroke-width="2" stroke-linecap="round"></path>{hat}</g>'
            f'<rect width="100" height="80" fill="#3b2213" opacity=".12"></rect></svg>')

MIC_I = '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zM5 11a7 7 0 0 0 14 0M12 18v3"></path></svg>'
MIC_X = '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 9v3a3 3 0 0 0 5.1 2.1M15 9.3V6a3 3 0 0 0-5.7-1.3M5 11a7 7 0 0 0 11.3 5.5M19 11a7 7 0 0 1-.6 2.8M12 18v3M3 3l18 18"></path></svg>'
CAM_I = '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7h12v10H3zM15 10l6-3v10l-6-3"></path></svg>'
CAM_X = '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7h3M10 7h5v5M15 15v2H3V7M15 10l6-3v10l-6-3M3 3l18 18"></path></svg>'
GEAR = '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"></path></svg>'
def ic(t, s): return t.replace('{s}', str(s))

def static_plane():
    ring = ''.join(space_markup(i, SP[i], SEC) for i in range(49))
    return (f'<div style="position:absolute;left:-40px;top:-40px;width:{PW+80}px;height:{PH+80}px;border-radius:30px;background:linear-gradient(135deg,#5e3a1f,#3b2213);box-shadow:0 60px 80px rgba(0,0,0,.55);border:6px solid #2b1a0f"></div>'
            f'<div style="position:absolute;left:-12px;top:-12px;width:{PW+24}px;height:{PH+24}px;border-radius:14px;background:#2b1a0f"></div>'
            + bg_svg() + ridge_signs() + center_column() + section_labels(SEC) + ring)

def pawn_svg():
    return ('<svg viewBox="0 0 68 120" width="68" height="120" aria-hidden="true" style="display:block;overflow:visible">'
            '<path d="M14 116 Q12 70 34 62 Q56 70 54 116 Z" fill="{{pw.body}}" stroke="#1c0f07" stroke-width="4" stroke-linejoin="round"></path>'
            '<circle cx="34" cy="46" r="16" fill="{{pw.body}}" stroke="#1c0f07" stroke-width="4"></circle>'
            '<path d="M8 36 Q34 26 60 36 L52 30 Q50 12 34 12 Q18 12 16 30 Z" fill="#e2c27a" stroke="#1c0f07" stroke-width="4" stroke-linejoin="round"></path>'
            '<path d="M18 30 Q34 24 50 30" fill="none" stroke="#7c1f16" stroke-width="4"></path>'
            '<path d="M22 78 Q34 86 46 78" fill="none" stroke="#fff4d8" stroke-opacity=".6" stroke-width="4" stroke-linecap="round"></path></svg>')

def dyn_plane():
    return (farms_layer() + ridge_flags()
            + '<div style="{{hlStyle}}"></div>'
            + '<sc-for list="{{pawns}}" as="pw" hint-placeholder-count="4"><div style="{{pw.st}}"><div style="{{pw.sh}}"></div><div style="{{pw.up}}">' + pawn_svg() + '</div></div></sc-for>')

def cam_card(key, seat, x, y, w, h, small=False):
    vid_h = h - (34 if not small else 24)
    fs = 13 if not small else 10
    you = seat == 0
    face = faces(seat)
    if you:
        video = (f'<sc-if value="{{{{camOn}}}}" hint-placeholder-val="{{{{true}}}}">{face}</sc-if>'
                 f'<sc-if value="{{{{camOff}}}}" hint-placeholder-val="{{{{false}}}}"><div style="width:100%;height:100%;background:#2b1a0f;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;color:#e9d5aa;font:700 {fs}px Bitter,serif">{ic(CAM_X, 22 if not small else 16)}Camera off</div></sc-if>')
        mic = (f'<sc-if value="{{{{micOff}}}}" hint-placeholder-val="{{{{false}}}}"><span style="position:absolute;right:6px;top:6px;width:24px;height:24px;border-radius:50%;background:#7c1f16;color:#fff;display:flex;align-items:center;justify-content:center;border:2px solid #fff4d8">{ic(MIC_X, 14)}</span></sc-if>')
    else:
        video = face
        mic = (f'<sc-if value="{{{{{key}.talk}}}}" hint-placeholder-val="{{{{false}}}}"><span style="position:absolute;right:6px;top:6px;height:22px;padding:0 6px;border-radius:11px;background:#2f6b25;display:flex;align-items:center;gap:2px;border:2px solid #fff4d8">'
               + ''.join(f'<i style="display:block;width:3px;height:12px;background:#eaffdf;border-radius:2px;animation:fgTalk .{4+k}s ease-in-out infinite"></i>' for k in range(3)) + '</span></sc-if>')
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:30;animation:fgRise .5s ease-out">'
            f'<div style="{{{{{key}.frame}}}}">'
            f'<div style="position:relative;width:100%;height:{vid_h}px;border-radius:50% / 46%;overflow:hidden;border:3px solid #e2b04a;box-sizing:border-box;background:#2b1a0f">{video}'
            f'<div style="position:absolute;inset:0;border-radius:50% / 46%;box-shadow:inset 0 0 22px rgba(40,20,5,.7);pointer-events:none"></div>{mic}</div>'
            f'<div style="display:flex;align-items:center;gap:6px;margin-top:4px;font:800 {fs}px Bitter,serif;color:#fff1cf;white-space:nowrap"><span style="{{{{{key}.dot}}}}"></span>{{{{{key}.name}}}}{" (you)" if you else ""}{"" if small else f'<span style="margin-left:auto;color:#f0cc6a">{{{{{key}.nw}}}}</span>'}</div>'
            f'<div style="height:5px;margin-top:3px;border-radius:4px;background:#2b1a0f;overflow:hidden"><div style="{{{{{key}.bar}}}}"></div></div>'
            f'</div></div>')

def dice(x, y, size):
    half = size / 2
    pip = lambda pts: ''.join(f'<span style="position:absolute;left:{px*size/100-size*0.09:.1f}px;top:{py*size/100-size*0.09:.1f}px;width:{size*0.18:.1f}px;height:{size*0.18:.1f}px;border-radius:50%;background:#2b1a0f;box-shadow:inset 0 2px 2px rgba(0,0,0,.5)"></span>' for px, py in pts)
    P = {1: [(50, 50)], 2: [(28, 28), (72, 72)], 3: [(26, 26), (50, 50), (74, 74)], 4: [(28, 28), (72, 28), (28, 72), (72, 72)], 5: [(26, 26), (74, 26), (50, 50), (26, 74), (74, 74)], 6: [(28, 24), (72, 24), (28, 50), (72, 50), (28, 76), (72, 76)]}
    T = {1: f'translateZ({half}px)', 2: f'rotateY(90deg) translateZ({half}px)', 3: f'rotateX(90deg) translateZ({half}px)', 4: f'rotateX(-90deg) translateZ({half}px)', 5: f'rotateY(-90deg) translateZ({half}px)', 6: f'rotateY(180deg) translateZ({half}px)'}
    fcs = ''.join(f'<div style="position:absolute;inset:0;border-radius:{size*0.16:.0f}px;background:radial-gradient(circle at 35% 30%,#fffaf0,#e9dcc0);border:2px solid #b89a6a;transform:{T[n]}">{pip(P[n])}</div>' for n in range(1, 7))
    return (f'<sc-if value="{{{{diceShow}}}}" hint-placeholder-val="{{{{false}}}}"><div style="position:absolute;left:{x}px;top:{y}px;width:{size}px;z-index:60;display:flex;flex-direction:column;align-items:center;gap:10px;pointer-events:none">'
            f'<div style="width:{size}px;height:{size}px;perspective:600px"><div style="{{{{diceCube}}}}">{fcs}</div></div>'
            f'<div style="padding:3px 10px;border-radius:999px;background:#2b1a0f;color:#fff1cf;font:700 12px Bitter,serif;white-space:nowrap">{{{{diceLabel}}}}</div></div></sc-if>')

def btn(label, handler, kind='primary', extra=''):
    styles = {'primary': 'background:linear-gradient(#c0392b,#8e1b14);color:#fff4d8;border:3px solid #2b1a0f;box-shadow:0 4px 0 #2b1a0f',
              'gold': 'background:linear-gradient(#f0cc6a,#c9952a);color:#2b1a0f;border:3px solid #2b1a0f;box-shadow:0 4px 0 #2b1a0f',
              'plain': 'background:#fff4d8;color:#2b1a0f;border:2px solid #2b1a0f'}
    return f'<button onClick="{{{{{handler}}}}}" style="min-height:44px;padding:0 16px;border-radius:10px;cursor:pointer;font:800 15px Bitter,serif;{styles[kind]};{extra}">{label}</button>'

def modals(scale=1.0):
    """Cards that deal onto the table. Centered in the stage."""
    W = int(420 * scale)
    paper = 'background:linear-gradient(#fbf3dd,#efdfb8);border:4px solid #2b1a0f;border-radius:16px;box-shadow:0 30px 60px rgba(0,0,0,.6);color:#2b1a0f'
    ok = f'<sc-if value="{{{{okShow}}}}" hint-placeholder-val="{{{{false}}}}">{btn("Continue", "doOk", "gold", "width:100%;margin-top:10px")}</sc-if>'
    hs = 1 if scale >= 1 else scale
    f = lambda px: f'{max(9, round(px * hs))}px'
    space = (f'<sc-if value="{{{{mSpace}}}}" hint-placeholder-val="{{{{false}}}}"><div style="width:{W}px;{paper};padding:{f(18)};box-sizing:border-box;animation:fgDeal .55s ease-out;text-align:center">'
             f'<div style="font:800 {f(13)} Bitter,serif;letter-spacing:2px;color:#7a4a28">{{{{spSec}}}}</div>'
             f'<div style="font:400 {f(40)}/1 Rye,serif;color:#9e2b1f;margin:4px 0">{{{{spMonth}}}}</div>'
             f'<div style="font:800 {f(22)} Bitter,serif">{{{{spTitle}}}}</div><div style="font:500 {f(16)}/1.35 Bitter,serif;margin-top:6px">{{{{spText}}}}</div>'
             f'<div style="margin-top:8px;font:700 {f(13)} Bitter,serif"><span style="{{{{whoColor}}}}">{{{{who}}}}</span> lands here</div></div></sc-if>')
    harvest = (f'<sc-if value="{{{{mHarvest}}}}" hint-placeholder-val="{{{{false}}}}"><div style="width:{int(W*1.22)}px;{paper};padding:{f(18)};box-sizing:border-box;animation:fgDeal .55s ease-out">'
               f'<div style="display:flex;align-items:baseline;justify-content:space-between;gap:10px"><div style="font:400 {f(32)}/1 Rye,serif;color:#2f6b25">{{{{hvCrop}}}} harvest</div><div style="font:700 {f(14)} Bitter,serif"><span style="{{{{whoColor}}}}">{{{{who}}}}</span> · {{{{hvSize}}}}</div></div>'
               f'<div style="font:700 {f(12)} Bitter,serif;letter-spacing:1.5px;color:#7a4a28;margin:10px 0 6px">HARVEST RATE CHART · ROLL ONE DIE</div>'
               f'<div style="display:flex;gap:5px"><sc-for list="{{{{hvRow}}}}" as="hr" hint-placeholder-count="6"><div style="{{{{hr.st}}}}"><div style="font:400 {f(20)} Rye,serif">{{{{hr.n}}}}</div><div style="font:800 {f(12)} Bitter,serif">{{{{hr.v}}}}</div></div></sc-for></div>'
               f'<sc-if value="{{{{hvWaiting}}}}" hint-placeholder-val="{{{{true}}}}">{btn("Roll for harvest", "rollHarvest", "primary", "width:100%;margin-top:12px")}</sc-if>'
               f'<sc-if value="{{{{hvBotWait}}}}" hint-placeholder-val="{{{{false}}}}"><div style="margin-top:12px;text-align:center;font:700 {f(14)} Bitter,serif;color:#7a4a28">Rolling…</div></sc-if>'
               f'<sc-if value="{{{{hvRolled}}}}" hint-placeholder-val="{{{{false}}}}"><div style="margin-top:14px;position:relative;padding:{f(14)};border-radius:10px;background:repeating-linear-gradient(0deg,#e9f2df 0 22px,#dfead2 22px 23px);border:2px dashed #2f6b25;animation:fgRise .4s ease-out">'
               f'<div style="display:flex;justify-content:space-between;font:700 {f(11)} Bitter,serif;letter-spacing:1px;color:#2f6b25"><span>COTTONWOOD GRAIN &amp; LIVESTOCK EXCHANGE</span><span>No. {{{{hvRoll}}}}</span></div>'
               f'<div style="display:flex;align-items:baseline;gap:10px;margin-top:8px"><span style="font:600 {f(13)} Bitter,serif">Pay to the order of <b style="{{{{whoColor}}}}">{{{{who}}}}</b></span><span style="margin-left:auto;font:400 {f(34)} Rye,serif;color:#1d4a17">{{{{hvValue}}}}</span></div>'
               f'<div style="font:600 {f(12)} Bitter,serif;color:#4b5b3f;margin-top:2px">{{{{hvNotes}}}}</div>'
               f'<div style="position:absolute;right:{f(12)};top:-14px;padding:2px 10px;border:3px solid #9e2b1f;color:#9e2b1f;font:400 {f(16)} Rye,serif;border-radius:6px;background:#fbf3dd;animation:fgStamp .5s ease-out .2s both">PAID</div>'
               f'</div><div style="margin-top:6px;font:600 {f(12)} Bitter,serif;color:#7a4a28">Next: draw a Bills Due card.</div></sc-if>{ok}</div></sc-if>')
    bill = (f'<sc-if value="{{{{mBill}}}}" hint-placeholder-val="{{{{false}}}}"><div style="width:{W}px;background:#fffdf6;border:4px solid #2b1a0f;border-radius:6px;box-shadow:0 30px 60px rgba(0,0,0,.6);padding:{f(18)};box-sizing:border-box;animation:fgDeal .55s ease-out;color:#2b1a0f;background-image:repeating-linear-gradient(0deg,transparent 0 27px,#e6ddc8 27px 28px)">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:3px double #8e1b14;padding-bottom:6px"><span style="font:400 {f(26)} Rye,serif;color:#8e1b14">Bills Due</span><span style="font:700 {f(11)} Bitter,serif;text-align:right;line-height:1.2">COTTONWOOD<br>FEED &amp; SUPPLY</span></div>'
            f'<div style="font:800 {f(22)} Bitter,serif;margin-top:10px">{{{{blTitle}}}}</div><div style="font:500 {f(16)}/1.35 Bitter,serif;margin-top:4px">{{{{blText}}}}</div>'
            f'<div style="display:flex;justify-content:flex-end;margin-top:10px"><span style="font:400 {f(30)} Rye,serif;color:#8e1b14;animation:fgStamp .5s ease-out .2s both;display:inline-block">{{{{blAmt}}}}</span></div>'
            f'<div style="font:600 {f(12)} Bitter,serif;color:#7a4a28">{{{{blNotes}}}}</div>{ok}</div></sc-if>')
    otb = (f'<sc-if value="{{{{mOtb}}}}" hint-placeholder-val="{{{{false}}}}"><div style="width:{W}px;background:linear-gradient(#f6e7c1,#e6cf9a);border:4px solid #2b1a0f;border-radius:4px;box-shadow:0 30px 60px rgba(0,0,0,.6);padding:{f(16)};box-sizing:border-box;animation:fgDeal .55s ease-out;color:#3b1d0e;text-align:center">'
           f'<div style="border:2px solid #3b1d0e;padding:{f(10)}"><div style="font:800 {f(12)} Bitter,serif;letter-spacing:4px">PUBLIC NOTICE</div>'
           f'<div style="font:400 {f(46)}/1 Rye,serif;color:#9e2b1f;letter-spacing:2px">SALE BILL</div>'
           f'<div style="font:800 {f(20)} Bitter,serif;margin-top:6px;text-transform:uppercase;letter-spacing:1px">{{{{otTitle}}}}</div>'
           f'<div style="font:600 {f(17)}/1.3 Bitter,serif;margin-top:4px">{{{{otWhat}}}}</div>'
           f'<div style="font:400 {f(30)} Rye,serif;margin-top:6px">{{{{otPrice}}}}</div><div style="font:600 {f(12)} Bitter,serif;margin-top:2px">{{{{otNote}}}}</div>'
           f'<div style="font:700 {f(11)} Bitter,serif;margin-top:8px;letter-spacing:1px">KEEP THIS BILL · USE IT IN WINTER</div></div>{ok}</div></sc-if>')
    fate = (f'<sc-if value="{{{{mFate}}}}" hint-placeholder-val="{{{{false}}}}"><div style="width:{W}px;background:radial-gradient(circle at 50% 0,#33487a,#141f36 70%);border:4px solid #e2b04a;outline:3px solid #2b1a0f;border-radius:14px;box-shadow:0 30px 60px rgba(0,0,0,.6);padding:{f(18)};box-sizing:border-box;animation:fgDeal .55s ease-out;color:#f6ead0;text-align:center">'
            f'<div style="display:flex;align-items:center;justify-content:center;gap:8px;font:800 {f(12)} Bitter,serif;letter-spacing:3px;color:#f0cc6a">{icon("moon", 18, "#f0cc6a", 2.2)}THE OLD ALMANAC{icon("star", 16, "#f0cc6a", 2.2)}</div>'
            f'<div style="font:400 {f(32)}/1.05 Rye,serif;color:#fff1cf;margin:8px 0 6px">{{{{ftTitle}}}}</div><div style="font:500 {f(16)}/1.4 Bitter,serif">{{{{ftText}}}}</div>'
            f'<sc-if value="{{{{ftChoice}}}}" hint-placeholder-val="{{{{false}}}}"><div style="display:flex;gap:8px;margin-top:12px">{btn("Pay $10,000", "ftYes", "gold", "flex:1")}{btn("Pass", "ftNo", "plain", "flex:1")}</div></sc-if>'
            f'<sc-if value="{{{{ftApplied}}}}" hint-placeholder-val="{{{{false}}}}"><div style="font:400 {f(30)} Rye,serif;color:#f0cc6a;margin-top:8px;animation:fgStamp .5s ease-out .2s both">{{{{ftAmt}}}}</div><div style="font:600 {f(12)} Bitter,serif;color:#cfd8ee">{{{{ftNotes}}}}</div></sc-if>{ok}</div></sc-if>')
    auction = (f'<sc-if value="{{{{mAuction}}}}" hint-placeholder-val="{{{{false}}}}"><div style="width:{W}px;{paper};padding:{f(18)};box-sizing:border-box;animation:fgDeal .55s ease-out">'
               f'<div style="font:400 {f(30)} Rye,serif;color:#9e2b1f">Forced Sale</div><div style="font:600 {f(14)} Bitter,serif;margin:4px 0 8px"><span style="{{{{whoColor}}}}">{{{{who}}}}</span> is out of cash and credit. Lots go to the highest bidder, starting at half value.</div>'
               f'<sc-for list="{{{{auSold}}}}" as="au" hint-placeholder-count="2"><div style="font:700 {f(14)} Bitter,serif;padding:4px 0;border-top:1px dashed #b89a6a">{{{{au.t}}}}</div></sc-for>{ok}</div></sc-if>')
    return space + harvest + bill + otb + fate + auction

def info_popup(W=380, fs=1.0):
    f = lambda px: f'{round(px*fs)}px'
    return (f'<sc-if value="{{{{infoShow}}}}" hint-placeholder-val="{{{{false}}}}"><div style="position:absolute;inset:0;z-index:80;display:flex;align-items:center;justify-content:center;background:rgba(20,10,4,.35)">'
            f'<div style="width:{W}px;background:linear-gradient(#fbf3dd,#efdfb8);border:4px solid #2b1a0f;border-radius:16px;padding:{f(16)};box-sizing:border-box;text-align:center;animation:fgRise .25s ease-out;color:#2b1a0f">'
            f'<div style="font:800 {f(12)} Bitter,serif;letter-spacing:2px;color:#7a4a28">{{{{inSec}}}}</div><div style="font:400 {f(34)} Rye,serif;color:#9e2b1f">{{{{inMonth}}}}</div>'
            f'<div style="font:800 {f(20)} Bitter,serif">{{{{inTitle}}}}</div><div style="font:500 {f(15)}/1.35 Bitter,serif;margin:6px 0 10px">{{{{inText}}}}</div>{btn("Close", "closeInfo", "plain", "width:100%")}</div></div></sc-if>')

def av_popup(fs=1.0):
    row = lambda label, val: f'<label style="display:flex;flex-direction:column;gap:4px;font:700 13px Bitter,serif">{label}<select style="height:38px;border-radius:8px;border:2px solid #2b1a0f;background:#fff8e6;font:600 14px Bitter,serif;padding:0 8px"><option>{val}</option></select></label>'
    return (f'<sc-if value="{{{{avShow}}}}" hint-placeholder-val="{{{{false}}}}"><div style="position:absolute;inset:0;z-index:90;display:flex;align-items:center;justify-content:center;background:rgba(20,10,4,.45)">'
            f'<div style="width:400px;background:#fbf3dd;border:4px solid #2b1a0f;border-radius:16px;padding:18px;box-sizing:border-box;display:flex;flex-direction:column;gap:10px;color:#2b1a0f;animation:fgRise .25s ease-out">'
            f'<div style="display:flex;align-items:center;justify-content:space-between"><span style="font:400 24px Rye,serif">Audio &amp; video</span><span style="font:700 11px Bitter,serif;color:#7a4a28">LAUNCHER SETTINGS · ALL GAMES</span></div>'
            + row('Microphone', 'Built-in microphone') + row('Camera', 'FaceTime HD camera') + row('Speakers', 'System default')
            + f'<label style="display:flex;align-items:center;gap:8px;font:700 13px Bitter,serif"><input type="checkbox" checked="checked" style="width:20px;height:20px"></input>Turn my camera on when I sit down</label>'
            + f'<label style="display:flex;align-items:center;gap:8px;font:700 13px Bitter,serif"><input type="checkbox" checked="checked" style="width:20px;height:20px"></input>Noise suppression</label>'
            + btn('Done', 'openAV', 'gold', 'width:100%') + '</div></div></sc-if>')

def help_popup():
    rules = [('Goal', 'First farmer to $250,000 net worth quits the town job and wins. Net worth = cash + land, cattle, leases and machines at cost, minus bank notes.'),
             ('A year', 'The 49 squares are the weeks of the year. Roll one die and move. Passing Christmas pays your $5,000 town wage.'),
             ('Harvests', 'Land anywhere in a harvest season for a crop you own and you harvest it once that season: roll on the chart, collect the check, then draw a Bills Due card.'),
             ('Buying', 'Sale Bills can only be used in winter (Christmas through Planting Day): 20% down, the rest on a bank note.'),
             ('The bank', 'Borrow up to $50,000 in notes. Interest is 10% on January week 1, plus some cards. Can’t pay with no credit left? Forced sale at half value.'),
             ('Cattle', 'Your home place holds 20 cows. Lease a ridge to run 20 to 50 more. Each ridge has one leaseholder.')]
    return (f'<sc-if value="{{{{helpShow}}}}" hint-placeholder-val="{{{{false}}}}"><div style="position:absolute;inset:0;z-index:85;display:flex;align-items:center;justify-content:center;background:rgba(20,10,4,.45)">'
            f'<div style="width:620px;max-height:92%;overflow:auto;background:#fbf3dd;border:4px solid #2b1a0f;border-radius:16px;padding:20px;box-sizing:border-box;color:#2b1a0f;animation:fgRise .25s ease-out">'
            f'<div style="font:400 30px Rye,serif;color:#9e2b1f;margin-bottom:8px">How a year on the farm works</div>'
            + ''.join(f'<div style="display:flex;gap:12px;padding:7px 0;border-top:1px dashed #b89a6a"><b style="width:90px;flex:none;font:800 14px Bitter,serif">{a}</b><span style="font:500 14px/1.4 Bitter,serif">{b}</span></div>' for a, b in rules)
            + btn('Got it', 'toggleHelp', 'gold', 'width:100%;margin-top:10px') + '</div></div></sc-if>')

def chart_popup():
    import subprocess
    rows = [('Hay', 'per 10 acres', [400, 600, 1000, 1500, 2200, 3000]), ('Grain (wheat and corn)', 'first 10 acres', [800, 1500, 2500, 3800, 5300, 7000]),
            ('Fruit (cherries and apples)', 'per 5 acres', [2000, 3500, 6000, 9000, 13000, 17500]), ('Cattle', 'per 10 head', [1400, 2000, 2800, 3800, 5000, 7500])]
    head = ''.join(f'<th style="padding:6px;font:400 18px Rye,serif">{n}</th>' for n in range(1, 7))
    body = ''.join(f'<tr><th style="text-align:left;padding:6px;font:800 13px Bitter,serif">{a}<div style="font:600 11px Bitter,serif;color:#7a4a28">{b}</div></th>' + ''.join(f'<td style="padding:6px;text-align:center;font:700 13px Bitter,serif;border-left:1px dashed #b89a6a">${v:,}</td>' for v in vals) + '</tr>' for a, b, vals in rows)
    return (f'<sc-if value="{{{{chartShow}}}}" hint-placeholder-val="{{{{false}}}}"><div style="position:absolute;inset:0;z-index:85;display:flex;align-items:center;justify-content:center;background:rgba(20,10,4,.45)">'
            f'<div style="width:680px;background:#fbf3dd;border:4px solid #2b1a0f;border-radius:16px;padding:20px;box-sizing:border-box;color:#2b1a0f;animation:fgRise .25s ease-out">'
            f'<div style="font:400 30px Rye,serif;color:#2f6b25">Harvest rate chart</div><div style="font:600 13px Bitter,serif;margin-bottom:8px">Roll one die. Checks grow with your acreage; grain adds about the same again for each extra 10 acres.</div>'
            f'<table style="width:100%;border-collapse:collapse;border-top:2px solid #2b1a0f;border-bottom:2px solid #2b1a0f"><tr><th></th>{head}</tr>{body}</table>'
            + btn('Close', 'toggleChart', 'gold', 'width:100%;margin-top:12px') + '</div></div></sc-if>')

def over_popup():
    return (f'<sc-if value="{{{{overShow}}}}" hint-placeholder-val="{{{{false}}}}"><div style="position:absolute;inset:0;z-index:95;display:flex;align-items:center;justify-content:center;background:rgba(20,10,4,.6)">'
            f'<div style="width:440px;background:#fbf3dd;border:4px solid #2b1a0f;border-radius:16px;padding:22px;box-sizing:border-box;text-align:center;color:#2b1a0f;animation:fgDeal .6s ease-out">'
            f'{crest("ov", 110, True)}<div style="font:400 34px/1.1 Rye,serif;margin-top:6px"><span style="{{{{winnerColor}}}}">{{{{winner}}}}</span> quits the town job!</div>'
            f'<div style="font:600 14px Bitter,serif;margin:6px 0 10px">First to reach the goal and farm full time.</div>'
            f'<sc-for list="{{{{standings}}}}" as="sd" hint-placeholder-count="4"><div style="display:flex;align-items:center;gap:10px;padding:6px 4px;border-top:1px dashed #b89a6a;font:700 15px Bitter,serif"><span style="font:400 20px Rye,serif;width:24px">{{{{sd.place}}}}</span><span style="{{{{sd.dot}}}}"></span>{{{{sd.name}}}}<span style="margin-left:auto">{{{{sd.net}}}}</span></div></sc-for>'
            + btn('Play again', 'again', 'gold', 'width:100%;margin-top:12px') + '</div></div></sc-if>')

def topbar(h, phone=False):
    fs = 12 if phone else 15
    lab = lambda on, off: f'<sc-if value="{{{{{on}}}}}" hint-placeholder-val="{{{{true}}}}">{{LABEL_ON}}</sc-if>'
    mic = (f'<button onClick="{{{{toggleMic}}}}" aria-label="Microphone" style="{{{{micStyle}}}}"><sc-if value="{{{{micOn}}}}" hint-placeholder-val="{{{{true}}}}">{ic(MIC_I,17)}</sc-if><sc-if value="{{{{micOff}}}}" hint-placeholder-val="{{{{false}}}}">{ic(MIC_X,17)}</sc-if>'
           + ('' if phone else '<span>{{micLabel}}</span>') + '</button>')
    cam = (f'<button onClick="{{{{toggleCam}}}}" aria-label="Camera" style="{{{{camStyle}}}}"><sc-if value="{{{{camOn}}}}" hint-placeholder-val="{{{{true}}}}">{ic(CAM_I,17)}</sc-if><sc-if value="{{{{camOff}}}}" hint-placeholder-val="{{{{false}}}}">{ic(CAM_X,17)}</sc-if>'
           + ('' if phone else '<span>{{camLabel}}</span>') + '</button>')
    sq = 'width:38px;height:38px;border-radius:10px;border:2px solid #6b4a2c;background:#2b1a0f;color:#f0d9a8;display:flex;align-items:center;justify-content:center;cursor:pointer;font:800 13px Bitter,serif'
    return (f'<div style="height:{h}px;flex:none;display:flex;align-items:center;gap:{8 if phone else 12}px;padding:0 {8 if phone else 14}px;background:linear-gradient(#4a2c16,#2b1a0f);border-bottom:3px solid #1c0f07;position:relative;z-index:50">'
            f'<a href="Main.dc.html" aria-label="Back to Homestead Harvest home" style="display:flex;align-items:center;gap:8px;text-decoration:none">{crest("tb", 36 if phone else 44, False)}'
            + ('' if phone else '<span style="font:400 22px Rye,serif;color:#fff1cf;letter-spacing:1px;white-space:nowrap">Homestead Harvest</span>') + '</a>'
            f'<div style="display:flex;flex-direction:column;line-height:1.1;margin-left:{4 if phone else 10}px"><span style="font:400 {fs+3}px Rye,serif;color:#f0cc6a">{{{{year}}}}</span><span style="font:700 {fs-2}px Bitter,serif;color:#e9d5aa;white-space:nowrap">{{{{secName}}}}</span></div>'
            f'<div style="flex:1;display:flex;justify-content:center"><div style="{{{{turnStyle}}}}"><span style="{{{{turnDot}}}}"></span>{{{{turnName}}}}</div></div>'
            + mic + cam
            + f'<button onClick="{{{{openAV}}}}" aria-label="Audio and video settings" style="{sq}">{ic(GEAR,18)}</button>'
            + ('' if phone else f'<button onClick="{{{{toggleChart}}}}" aria-label="Harvest rate chart" style="{sq};width:auto;padding:0 10px">Chart</button>')
            + f'<button onClick="{{{{toggleHelp}}}}" aria-label="How to play" style="{sq}">?</button></div>')
