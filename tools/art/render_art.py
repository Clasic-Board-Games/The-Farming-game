import os, subprocess
from art import scene
from brand import crest, wordmark_html
CSS = open('fonts/fonts.css').read()
def page(w, h, body):
    return f'<!DOCTYPE html><html><head><style>{CSS}html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:#1c0f07}}</style></head><body>{body}</body></html>'
def tag(size, color='#f3e6c4'):
    return f'<div style="font:700 {size}px Bitter,serif;letter-spacing:{size*0.35:.0f}px;color:{color};text-transform:uppercase;text-shadow:0 2px 6px rgba(0,0,0,.6)">Buy · Plant · Harvest · Get rich</div>'
def cover(w, h):
    return page(w, h, f'''<div style="position:relative;width:{w}px;height:{h}px">{scene(w,h,'cv',0.70,0.56)}
<div style="position:absolute;left:{w*0.05}px;top:{h*0.05}px;display:flex;flex-direction:column;align-items:center;gap:{h*0.015}px">
{crest('cv1', int(h*0.44), True)}{wordmark_html(int(h*0.12))}{tag(int(h*0.025))}</div></div>''')
def banner(w, h):
    return page(w, h, f'''<div style="position:relative;width:{w}px;height:{h}px">{scene(w,h,'bn',0.80,0.62,0.78,0.93,1.3)}
<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(28,15,7,.75),rgba(28,15,7,.15) 55%,rgba(0,0,0,0))"></div>
<div style="position:absolute;left:{w*0.04}px;top:0;height:{h}px;display:flex;align-items:center;gap:{w*0.025}px">
{crest('bn1', int(h*0.78), True)}<div style="display:flex;flex-direction:column;gap:{h*0.04}px">{wordmark_html(int(h*0.22))}{tag(int(h*0.04))}</div></div></div>''')
def icon(s):
    return page(s, s, f'''<div style="width:{s}px;height:{s}px;border-radius:{s*0.18}px;overflow:hidden;position:relative;background:radial-gradient(circle at 50% 40%,#f0a650,#9e4a26 60%,#3d1d0e)">
<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center">{crest('ic1', int(s*0.86), True)}</div></div>''')
out = '/mnt/project-files/homestead-harvest/'
os.makedirs(out, exist_ok=True)
for name, (html, w, h) in {'library-cover': (cover(1600,900),1600,900), 'banner-wide': (banner(2400,700),2400,700), 'icon-512': (icon(512),512,512)}.items():
    p = f'/tmp/{name}.html'; open(p,'w').write(html)
    png = f'/tmp/{name}.png'
    subprocess.run(['node','shot.js',p,str(w),str(h),png],check=True)
    if name == 'icon-512':
        subprocess.run(['cp',png,out+'icon-512.png'],check=True)
    else:
        from PIL import Image
        Image.open(png).convert('RGB').save(out+name+'.jpg', quality=90)
print('done')
