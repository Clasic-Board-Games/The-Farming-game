import sys, json, re
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from gen_game import *

def js_bundle(*_args):
    """The mockup embedded the rules engine here; the real client imports @homestead/rules instead."""
    return ''

def panel_desktop():
    row = lambda k, v: f'<div style="display:flex;justify-content:space-between;font:700 13px Bitter,serif;color:#5a3d24"><span>{k}</span><b style="color:#2b1a0f">{{{{{v}}}}}</b></div>'
    chip = lambda ic_, v: f'<div style="display:flex;align-items:center;gap:5px;padding:4px 7px;border-radius:8px;background:#fff8e6;border:1.5px solid #c9ad7c;font:700 12px Bitter,serif;color:#2b1a0f">{icon(ic_, 15, "#5a3d24", 2.2)}{{{{{v}}}}}</div>'
    hand = ('<sc-for list="{{hand}}" as="hc" hint-placeholder-count="2"><div style="border:2px solid #3b1d0e;border-radius:6px;background:linear-gradient(#f6e7c1,#e6cf9a);padding:7px 9px;display:flex;flex-direction:column;gap:2px">'
            '<div style="display:flex;justify-content:space-between;gap:6px"><span style="font:400 13px Rye,serif;color:#9e2b1f">{{hc.title}}</span><b style="font:800 12px Bitter,serif">{{hc.price}}</b></div>'
            '<div style="font:600 12px/1.25 Bitter,serif;color:#3b1d0e">{{hc.what}}</div>'
            '<div style="display:flex;align-items:center;justify-content:space-between;gap:6px;margin-top:2px"><span style="font:700 11px Bitter,serif;color:#7a4a28">{{hc.down}}</span>'
            '<sc-if value="{{hc.can}}" hint-placeholder-val="{{false}}"><button onClick="{{hc.buy}}" style="min-height:30px;padding:0 12px;border-radius:7px;border:2px solid #2b1a0f;background:#2f6b25;color:#eaffdf;font:800 12px Bitter,serif;cursor:pointer">Buy</button></sc-if>'
            '<sc-if value="{{hc.cant}}" hint-placeholder-val="{{true}}"><span style="font:700 11px Bitter,serif;color:#9e2b1f">{{hc.why}}</span></sc-if></div></div></sc-for>')
    bank = lambda label, h: f'<button onClick="{{{{{h}}}}}" style="flex:1;min-height:32px;border-radius:7px;border:2px solid #2b1a0f;background:#fff8e6;font:800 11px Bitter,serif;cursor:pointer;color:#2b1a0f">{label}</button>'
    actions = (f'<sc-if value="{{{{showRoll}}}}" hint-placeholder-val="{{{{true}}}}">{btn("Roll the die", "roll", "primary", "width:100%;min-height:52px;font-size:18px")}</sc-if>'
               f'<sc-if value="{{{{showHv}}}}" hint-placeholder-val="{{{{false}}}}">{btn("Roll for harvest", "rollHarvest", "primary", "width:100%;min-height:52px;font-size:18px")}</sc-if>'
               f'<sc-if value="{{{{showOk}}}}" hint-placeholder-val="{{{{false}}}}">{btn("Continue", "doOk", "gold", "width:100%;min-height:52px;font-size:18px")}</sc-if>'
               f'<sc-if value="{{{{showEnd}}}}" hint-placeholder-val="{{{{false}}}}">{btn("End turn", "endTurn", "gold", "width:100%;min-height:52px;font-size:18px")}</sc-if>'
               f'<sc-if value="{{{{showWait}}}}" hint-placeholder-val="{{{{false}}}}"><div style="min-height:52px;border-radius:10px;border:2px dashed #8a6a44;display:flex;align-items:center;justify-content:center;font:700 15px Bitter,serif;color:#5a3d24">{{{{waitText}}}}</div></sc-if>')
    return (f'<div style="width:280px;flex:none;display:flex;flex-direction:column;gap:9px;padding:12px;box-sizing:border-box;background:linear-gradient(#efe0bd,#e2cc9c);border-left:4px solid #2b1a0f;overflow:hidden">'
            f'<div style="display:flex;align-items:baseline;justify-content:space-between"><span style="font:400 20px Rye,serif;color:#2b1a0f">Your farm</span><span style="font:700 11px Bitter,serif;color:#7a4a28">GOAL {{{{myGoal}}}}</span></div>'
            f'<div style="font:400 30px/1 Rye,serif;color:#2f6b25">{{{{myNet}}}}</div>'
            f'<div style="height:12px;border-radius:6px;background:#c9ad7c;border:2px solid #2b1a0f;overflow:hidden"><div style="{{{{myBar}}}}"></div></div>'
            + row('Cash', 'myCash') + row('Bank notes', 'myNotes') + row('Credit left', 'myCredit')
            + f'<div style="display:flex;flex-wrap:wrap;gap:5px">{chip("hay","myHay")}{chip("wheat","myGrain")}{chip("tree","myFruit")}{chip("cow","myCows")}{chip("tractor","myTractor")}{chip("tractor","myHarv")}</div>'
            + '<div style="display:flex;flex-wrap:wrap;gap:4px"><sc-for list="{{myFlags}}" as="fl" hint-placeholder-count="0"><span style="padding:2px 7px;border-radius:999px;background:#2b1a0f;color:#f0cc6a;font:700 11px Bitter,serif">{{fl.t}}</span></sc-for></div>'
            + f'<div style="display:flex;align-items:baseline;justify-content:space-between;border-top:2px solid #b89a6a;padding-top:7px"><span style="font:400 15px Rye,serif">Sale Bills ({{{{handCount}}}})</span></div>'
            + f'<div style="display:flex;flex-direction:column;gap:6px;max-height:212px;overflow:auto">{hand}<sc-if value="{{{{noHand}}}}" hint-placeholder-val="{{{{false}}}}"><div style="font:600 12px Bitter,serif;color:#7a4a28">No Sale Bills. Land on a Sale Bill square to draw one.</div></sc-if></div>'
            + f'<div style="font:600 11px/1.3 Bitter,serif;color:#7a4a28">{{{{buyHint}}}}</div>'
            + f'<div style="display:flex;flex-direction:column;gap:4px"><span style="font:800 11px Bitter,serif;letter-spacing:1px;color:#5a3d24">VALLEY FARMERS BANK</span><div style="display:flex;gap:4px">{bank("Borrow $1k","b1")}{bank("Borrow $5k","b5")}{bank("Repay $1k","r1")}{bank("Repay $5k","r5")}</div></div>'
            + f'<div style="margin-top:auto;display:flex;flex-direction:column;gap:6px">{actions}</div>'
            + '<div style="height:118px;overflow:hidden;display:flex;flex-direction:column;gap:3px;border-top:2px solid #b89a6a;padding-top:6px"><sc-for list="{{log}}" as="lg" hint-placeholder-count="5"><div style="display:flex;gap:6px;font:600 11px/1.3 Bitter,serif;color:#3b2213"><span style="{{lg.dot}}"></span><span>{{lg.t}}</span></div></sc-for></div>'
            + '</div>')

def build_desktop():
    W, H, TOP, PANEL = 1440, 900, 60, 280
    SW, SH = W - PANEL, H - TOP
    PCX, PCY, TILT, Z0 = SW // 2, 378, 24, 0.415
    stage = (f'<div style="position:relative;flex:1;height:{SH}px;overflow:hidden;background:radial-gradient(ellipse at 50% 55%,#6b4426,#3b2213 62%,#22120a);">'
             f'<div style="position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(0,0,0,.0) 0 118px,rgba(0,0,0,.18) 118px 121px);opacity:.7"></div>'
             f'<div style="position:absolute;inset:0;perspective:1900px;perspective-origin:50% 30%"><div style="{{{{planeStyle}}}}">{static_plane()}{dyn_plane()}</div></div>'
             + cam_card('cB', 1, 10, 10, 158, 140)
             + cam_card('cC', 2, SW - 168, 10, 158, 140)
             + cam_card('cD', 3, SW - 168, SH - 214, 158, 140)
             + cam_card('cA', 0, 10, SH - 150, 158, 140)
             + f'<div style="position:absolute;right:14px;bottom:14px;z-index:40;display:flex;align-items:center;gap:6px;padding:5px;border-radius:12px;background:rgba(43,26,15,.85);border:2px solid #6b4a2c">'
               f'<button onClick="{{{{zoomOut}}}}" aria-label="Zoom out" style="width:38px;height:38px;border-radius:9px;border:2px solid #6b4a2c;background:#3b2213;color:#fff1cf;font:800 20px Bitter,serif;cursor:pointer">−</button>'
               f'<span style="font:800 13px Bitter,serif;color:#fff1cf;width:44px;text-align:center">{{{{zoomLabel}}}}</span>'
               f'<button onClick="{{{{zoomIn}}}}" aria-label="Zoom in" style="width:38px;height:38px;border-radius:9px;border:2px solid #6b4a2c;background:#3b2213;color:#fff1cf;font:800 20px Bitter,serif;cursor:pointer">+</button></div>'
             + f'<div style="position:absolute;left:0;right:0;text-align:center;bottom:6px;z-index:40;pointer-events:none;font:700 12px Bitter,serif;color:#e9d5aa;opacity:.85">Tap any square to read it · zoom in to follow your farmer</div>'
             + dice(SW - 150, 200, 84)
             + f'<sc-if value="{{{{flashShow}}}}" hint-placeholder-val="{{{{false}}}}"><div style="{{{{flashStyle}}}}">{{{{flashText}}}}</div></sc-if>'
             + f'<div style="position:absolute;left:0;right:0;top:120px;bottom:40px;z-index:70;display:flex;align-items:center;justify-content:center;pointer-events:none"><div style="pointer-events:auto">{modals(1.0)}</div></div>'
             + info_popup() + help_popup() + chart_popup() + av_popup() + over_popup()
             + '</div>')
    body = (f'<div style="width:{W}px;height:{H}px;display:flex;flex-direction:column;overflow:hidden;background:#22120a;font-family:Bitter,serif;position:relative">'
            + topbar(TOP) + f'<div style="flex:1;display:flex;min-height:0">{stage}{panel_desktop()}</div></div>')
    return wrap('Homestead Harvest, desktop game', body, js_bundle(Z0, 0.4, 0.95, PCX, PCY, TILT, 7), W, H)

def wrap(title, body, js, W, H, props=None):
    props = props or {}
    props['$preview'] = {'width': W, 'height': H}
    props['goal'] = {'editor': 'enum', 'options': ['250000', '150000', '100000'], 'default': '250000', 'section': 'Game'}
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title.replace('&', '&amp;')}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONTS}
<style>
body{{margin:0;background:#22120a}}
a{{color:#f0cc6a}}a:hover{{color:#fff1cf}}
button{{font-family:Bitter,serif}}
{KEYF}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{json.dumps(props)}'>
{js}
</script>
</body>
</html>
'''

def panel_phone():
    row = lambda k, v: f'<div style="display:flex;justify-content:space-between;font:700 11px Bitter,serif;color:#5a3d24"><span>{k}</span><b style="color:#2b1a0f">{{{{{v}}}}}</b></div>'
    actions = (f'<sc-if value="{{{{showRoll}}}}" hint-placeholder-val="{{{{true}}}}">{btn("Roll", "roll", "primary", "width:100%;min-height:46px;font-size:16px")}</sc-if>'
               f'<sc-if value="{{{{showHv}}}}" hint-placeholder-val="{{{{false}}}}">{btn("Roll harvest", "rollHarvest", "primary", "width:100%;min-height:46px;font-size:15px")}</sc-if>'
               f'<sc-if value="{{{{showOk}}}}" hint-placeholder-val="{{{{false}}}}">{btn("Continue", "doOk", "gold", "width:100%;min-height:46px;font-size:16px")}</sc-if>'
               f'<sc-if value="{{{{showEnd}}}}" hint-placeholder-val="{{{{false}}}}">{btn("End turn", "endTurn", "gold", "width:100%;min-height:46px;font-size:16px")}</sc-if>'
               f'<sc-if value="{{{{showWait}}}}" hint-placeholder-val="{{{{false}}}}"><div style="min-height:46px;border-radius:10px;border:2px dashed #8a6a44;display:flex;align-items:center;justify-content:center;text-align:center;font:700 12px Bitter,serif;color:#5a3d24">{{{{waitText}}}}</div></sc-if>')
    return (f'<div style="width:212px;flex:none;display:flex;flex-direction:column;gap:6px;padding:8px;box-sizing:border-box;background:linear-gradient(#efe0bd,#e2cc9c);border-left:3px solid #2b1a0f;overflow:hidden">'
            f'<div style="display:flex;align-items:baseline;justify-content:space-between"><span style="font:400 15px Rye,serif;color:#2b1a0f">Your farm</span><span style="font:700 9px Bitter,serif;color:#7a4a28">GOAL {{{{myGoal}}}}</span></div>'
            f'<div style="font:400 22px/1 Rye,serif;color:#2f6b25">{{{{myNet}}}}</div>'
            f'<div style="height:8px;border-radius:5px;background:#c9ad7c;border:2px solid #2b1a0f;overflow:hidden"><div style="{{{{myBar}}}}"></div></div>'
            + row('Cash', 'myCash') + row('Notes', 'myNotes') + row('Hay / grain', 'myHay') 
            + f'<button onClick="{{{{toggleDrawer}}}}" style="min-height:40px;border-radius:9px;border:2px solid #3b1d0e;background:linear-gradient(#f6e7c1,#e6cf9a);font:800 12px Bitter,serif;color:#3b1d0e;cursor:pointer">Sale Bills ({{{{handCount}}}}) &amp; bank</button>'
            + f'<div style="margin-top:auto;display:flex;flex-direction:column;gap:5px">{actions}</div>'
            + '<div style="height:52px;overflow:hidden;display:flex;flex-direction:column;gap:2px;border-top:2px solid #b89a6a;padding-top:4px"><sc-for list="{{log}}" as="lg" hint-placeholder-count="3"><div style="display:flex;gap:5px;font:600 9.5px/1.25 Bitter,serif;color:#3b2213"><span style="{{lg.dot}}"></span><span>{{lg.t}}</span></div></sc-for></div>'
            + '</div>')

def drawer_phone():
    hand = ('<sc-for list="{{hand}}" as="hc" hint-placeholder-count="2"><div style="border:2px solid #3b1d0e;border-radius:6px;background:linear-gradient(#f6e7c1,#e6cf9a);padding:6px 8px;display:flex;align-items:center;gap:8px">'
            '<div style="flex:1;min-width:0"><div style="font:400 12px Rye,serif;color:#9e2b1f">{{hc.title}} \u00b7 {{hc.price}}</div><div style="font:600 11px/1.2 Bitter,serif;color:#3b1d0e">{{hc.what}}</div><div style="font:700 10px Bitter,serif;color:#7a4a28">{{hc.down}}</div></div>'
            '<sc-if value="{{hc.can}}" hint-placeholder-val="{{false}}"><button onClick="{{hc.buy}}" style="min-height:36px;padding:0 12px;border-radius:7px;border:2px solid #2b1a0f;background:#2f6b25;color:#eaffdf;font:800 12px Bitter,serif">Buy</button></sc-if>'
            '<sc-if value="{{hc.cant}}" hint-placeholder-val="{{true}}"><span style="width:70px;font:700 10px Bitter,serif;color:#9e2b1f;text-align:right">{{hc.why}}</span></sc-if></div></sc-for>')
    bank = lambda label, h: f'<button onClick="{{{{{h}}}}}" style="flex:1;min-height:36px;border-radius:7px;border:2px solid #2b1a0f;background:#fff8e6;font:800 11px Bitter,serif;color:#2b1a0f">{label}</button>'
    return (f'<sc-if value="{{{{drawerShow}}}}" hint-placeholder-val="{{{{false}}}}"><div style="position:absolute;inset:0;z-index:88;background:rgba(20,10,4,.5);display:flex;justify-content:flex-end">'
            f'<div style="width:330px;height:100%;box-sizing:border-box;padding:10px;background:#fbf3dd;border-left:3px solid #2b1a0f;display:flex;flex-direction:column;gap:6px;overflow:auto;animation:fgRise .25s ease-out">'
            f'<div style="display:flex;justify-content:space-between;align-items:center"><span style="font:400 18px Rye,serif">Sale Bills</span>{btn("Close", "toggleDrawer", "plain", "min-height:34px;font-size:12px")}</div>'
            f'{hand}<div style="font:600 10px/1.3 Bitter,serif;color:#7a4a28">{{{{buyHint}}}}</div>'
            f'<div style="font:800 10px Bitter,serif;letter-spacing:1px;color:#5a3d24">VALLEY FARMERS BANK \u00b7 credit left {{{{myCredit}}}}</div><div style="display:flex;gap:4px">{bank("+$1k","b1")}{bank("+$5k","b5")}{bank("Repay $1k","r1")}{bank("Repay $5k","r5")}</div></div></div></sc-if>')

def build_phone():
    W, H, TOP, PANEL = 844, 390, 44, 212
    SW, SH = W - PANEL, H - TOP
    PCX, PCY, TILT, Z0 = SW // 2, 150, 24, 0.2
    stage = (f'<div style="position:relative;flex:1;height:{SH}px;overflow:hidden;background:radial-gradient(ellipse at 50% 55%,#6b4426,#3b2213 62%,#22120a);">'
             f'<div style="position:absolute;inset:0;perspective:1100px;perspective-origin:50% 30%"><div style="{{{{planeStyle}}}}">{static_plane()}{dyn_plane()}</div></div>'
             + cam_card('cB', 1, 4, 4, 92, 76, True)
             + cam_card('cC', 2, SW - 96, 4, 92, 76, True)
             + cam_card('cD', 3, SW - 96, SH - 132, 92, 76, True)
             + cam_card('cA', 0, 4, SH - 80, 92, 76, True)
             + f'<div style="position:absolute;right:4px;bottom:4px;z-index:40;display:flex;align-items:center;gap:3px;padding:3px;border-radius:10px;background:rgba(43,26,15,.85)">'
               f'<button onClick="{{{{zoomOut}}}}" aria-label="Zoom out" style="width:34px;height:34px;border-radius:8px;border:2px solid #6b4a2c;background:#3b2213;color:#fff1cf;font:800 18px Bitter,serif">\u2212</button>'
               f'<button onClick="{{{{zoomIn}}}}" aria-label="Zoom in" style="width:34px;height:34px;border-radius:8px;border:2px solid #6b4a2c;background:#3b2213;color:#fff1cf;font:800 18px Bitter,serif">+</button></div>'
             + dice(SW // 2 - 30, 90, 60)
             + f'<sc-if value="{{{{flashShow}}}}" hint-placeholder-val="{{{{false}}}}"><div style="{{{{flashStyle}}}}">{{{{flashText}}}}</div></sc-if>'
             + f'<div style="position:absolute;inset:0;z-index:70;display:flex;align-items:center;justify-content:center;pointer-events:none"><div style="pointer-events:auto;transform:scale(.66);transform-origin:50% 50%">{modals(1.0)}</div></div>'
             + info_popup(300, .8) + av_popup() .replace('width:400px','width:400px;transform:scale(.8)') + over_popup().replace('width:440px','width:440px;transform:scale(.72)') + drawer_phone()
             + '</div>')
    body = (f'<div style="width:{W}px;height:{H}px;display:flex;flex-direction:column;overflow:hidden;background:#22120a;font-family:Bitter,serif;position:relative">'
            + topbar(TOP, True) + f'<div style="flex:1;display:flex;min-height:0">{stage}{panel_phone()}</div></div>')
    return wrap('Homestead Harvest, phone game', body, js_bundle(Z0, 0.2, 0.6, PCX, PCY, TILT, 3), W, H)

