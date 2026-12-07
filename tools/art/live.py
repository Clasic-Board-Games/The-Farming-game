"""Builds packages/client/src/tpl.ts: the game table markup (desktop 1440x900 and phone 844x390) from the same
generators as the design mockup, with live camera slots, six seats and the real end-of-game card.

Run after building the rules package:  npm run build -w @homestead/rules && python3 tools/art/live.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402
from gen_game import CXY, KEYF, MIC_X, CAM_X, ic, btn, crest  # noqa: E402
from valley import FARM_POS, RIDGE_X, IY0  # noqa: E402

SIL = ('<svg viewBox="0 0 100 80" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
       '<rect width="100" height="80" fill="#3b2213"></rect><circle cx="50" cy="34" r="15" fill="#6b4a2c"></circle>'
       '<path d="M18 80 Q20 56 50 54 Q80 56 82 80 Z" fill="#6b4a2c"></path></svg>')

_right_x = {}


def cam(key, seat, x, y, w, h, small=False):
    """A tin-type camera frame for one seat. The player's <video> is moved into the data-cam box by the client."""
    vid_h = h - (34 if not small else 24)
    fs = 13 if not small else 10
    if key == 'cC':
        _right_x['x'] = x
    k = key
    out = (f'<sc-if value="{{{{{k}.show}}}}" hint-placeholder-val="{{{{true}}}}"><div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:30;animation:fgRise .5s ease-out">'
           f'<div style="{{{{{k}.frame}}}}">'
           f'<div style="position:relative;width:100%;height:{vid_h}px;border-radius:50% / 46%;overflow:hidden;border:3px solid #e2b04a;box-sizing:border-box;background:#2b1a0f">'
           f'<div style="position:absolute;inset:0">{SIL}</div>'
           f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font:400 {22 if not small else 15}px Rye,serif;color:#f3e6c4;text-shadow:0 2px 0 #1c0f07">{{{{{k}.init}}}}</div>'
           f'<div class="camslot" data-cam="{{{{{k}.seat}}}}" data-keep="1"></div>'
           f'<sc-if value="{{{{{k}.camOff}}}}" hint-placeholder-val="{{{{false}}}}"><div style="position:absolute;inset:0;background:rgba(43,26,15,.82);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;color:#e9d5aa;font:700 {fs}px Bitter,serif">{ic(CAM_X, 22 if not small else 16)}Camera off</div></sc-if>'
           f'<div style="position:absolute;inset:0;border-radius:50% / 46%;box-shadow:inset 0 0 22px rgba(40,20,5,.7);pointer-events:none"></div>'
           f'<sc-if value="{{{{{k}.muted}}}}" hint-placeholder-val="{{{{false}}}}"><span style="position:absolute;right:6px;top:6px;width:24px;height:24px;border-radius:50%;background:#7c1f16;color:#fff;display:flex;align-items:center;justify-content:center;border:2px solid #fff4d8">{ic(MIC_X, 14)}</span></sc-if>'
           f'<sc-if value="{{{{{k}.talk}}}}" hint-placeholder-val="{{{{false}}}}"><span style="position:absolute;right:6px;top:6px;height:22px;padding:0 6px;border-radius:11px;background:#2f6b25;display:flex;align-items:center;gap:2px;border:2px solid #fff4d8">'
           + ''.join(f'<i style="display:block;width:3px;height:12px;background:#eaffdf;border-radius:2px;animation:fgTalk .{4 + n}s ease-in-out infinite"></i>' for n in range(3)) + '</span></sc-if>'
           f'<sc-if value="{{{{{k}.tagShow}}}}" hint-placeholder-val="{{{{false}}}}"><span style="position:absolute;left:50%;bottom:4px;transform:translateX(-50%);padding:1px 7px;border-radius:8px;background:#2b1a0f;color:#f0cc6a;font:800 {fs - 2}px Bitter,serif;white-space:nowrap">{{{{{k}.tag}}}}</span></sc-if>'
           f'</div>'
           f'<div style="display:flex;align-items:center;gap:6px;margin-top:4px;font:800 {fs}px Bitter,serif;color:#fff1cf;white-space:nowrap;overflow:hidden"><span style="{{{{{k}.dot}}}}"></span><span style="overflow:hidden;text-overflow:ellipsis">{{{{{k}.name}}}}</span>'
           + ('' if small else f'<span style="margin-left:auto;color:#f0cc6a">{{{{{k}.nw}}}}</span>') + '</div>'
           f'<div style="height:5px;margin-top:3px;border-radius:4px;background:#2b1a0f;overflow:hidden"><div style="{{{{{k}.bar}}}}"></div></div>'
           f'</div></div></sc-if>')
    if key == 'cA':
        # Two more seats for five and six farmers: left and right, halfway up.
        sh = y + (h + 10 if not small else 80)
        my = round(sh / 2 - h / 2 - (20 if not small else 6))
        out += cam('cE', 4, x, my, w, h, small) + cam('cF', 5, _right_x.get('x', x), my + (30 if not small else 6), w, h, small)
    return out


def over(*_a, **_k):
    return (f'<sc-if value="{{{{overShow}}}}" hint-placeholder-val="{{{{false}}}}"><div style="position:absolute;inset:0;z-index:95;background:rgba(20,10,4,.6);display:flex;align-items:center;justify-content:center">'
            f'<div style="width:440px;background:#fbf3dd;border:4px solid #2b1a0f;border-radius:16px;padding:22px;box-sizing:border-box;text-align:center;color:#2b1a0f;animation:fgDeal .6s ease-out">'
            f'{crest("ov", 110, True)}<div style="font:400 30px/1.1 Rye,serif;margin-top:6px"><span style="{{{{winnerColor}}}}">{{{{winner}}}}</span></div>'
            f'<div style="font:600 14px Bitter,serif;margin:6px 0 10px">{{{{overReason}}}}</div>'
            f'<sc-for list="{{{{standings}}}}" as="sd" hint-placeholder-count="4"><div style="display:flex;align-items:center;gap:10px;padding:6px 4px;border-top:1px dashed #b89a6a;font:700 15px Bitter,serif"><span style="font:400 20px Rye,serif;width:24px">{{{{sd.place}}}}</span><span style="{{{{sd.dot}}}}"></span>{{{{sd.name}}}}<span style="margin-left:auto">{{{{sd.net}}}}</span><span style="{{{{sd.dstyle}}}}">{{{{sd.delta}}}}</span></div></sc-for>'
            f'<div style="font:600 12px Bitter,serif;margin-top:8px;color:#7a4a28">{{{{overNote}}}}</div>'
            f'<div style="display:flex;gap:8px;margin-top:12px">'
            f'<sc-if value="{{{{isHost}}}}" hint-placeholder-val="{{{{true}}}}">{btn("Play again", "again", "gold", "flex:1")}</sc-if>'
            f'{btn("Lobby", "toLobby", "plain", "flex:1")}{btn("See the board", "closeOver", "plain", "flex:1")}</div></div></div></sc-if>')


def body_of(html):
    return html.split('</helmet>', 1)[1].split('</x-dc>', 1)[0].strip()


build.cam_card = cam
build.over_popup = over
build.av_popup = lambda *a, **k: ''
desk = body_of(build.build_desktop()).replace('href="Main.dc.html"', 'href="#lobby"')
phone = body_of(build.build_phone()).replace('href="Main.dc.html"', 'href="#lobby"')

FP6 = [(272, 900), (272, 680), (272, 460), (1229, 460), (1229, 680), (1229, 900)]
geom = {
    'CXY': CXY, 'FARM_POS': FARM_POS, 'FARM_POS6': FP6, 'RIDGE_X': RIDGE_X, 'IY0': IY0,
    'desktop': {'W': 1440, 'H': 900, 'PCX': (1440 - 280) // 2, 'PCY': 378, 'TILT': 24, 'Z0': 0.415, 'ZMIN': 0.4, 'ZMAX': 0.95, 'LOGN': 7},
    'phone': {'W': 844, 'H': 390, 'PCX': (844 - 212) // 2, 'PCY': 150, 'TILT': 24, 'Z0': 0.2, 'ZMIN': 0.2, 'ZMAX': 0.6, 'LOGN': 3},
}
out = ('// Generated by tools/art/live.py from the same markup as the design mockup. Do not edit by hand.\n'
       '/* eslint-disable */\n'
       f'export const KEYF = {json.dumps(KEYF)};\n'
       f'export const GEOM = {json.dumps(geom)} as const;\n'
       f'export const DESKTOP = {json.dumps(desk)};\n'
       f'export const PHONE = {json.dumps(phone)};\n')
dest = os.path.join(HERE, '..', '..', 'packages', 'client', 'src', 'tpl.ts')
open(dest, 'w').write(out)
print('wrote', os.path.relpath(dest), len(out) // 1024, 'KB')
