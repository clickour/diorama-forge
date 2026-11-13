"""由材質基本色產生共用風格檔（三階色調）。用法：python3 studio/make_style.py"""
import json
def srgb(c): return [12.92*x if x <= 0.0031308 else 1.055*x**(1/2.4)-0.055 for x in c]
def hx(c): return '#' + ''.join(f'{max(0,min(255,round(x*255))):02x}' for x in c)
INK = '#15131a'
ink = [int(INK[i:i+2], 16)/255 for i in (1, 3, 5)]
ROLES = {  # 角色名: 線性基本色（取自素材庫的烘焙前材質）
 'steelBright': (0.44, 0.425, 0.38), 'steel': (0.275, 0.265, 0.24), 'steelShade': (0.215, 0.21, 0.19),
 'red': (0.477, 0.05, 0.05), 'woodRed': (0.38, 0.126, 0.05), 'cream': (0.955, 0.807, 0.554),
 'rubber': (0.05, 0.05, 0.05), 'braised': (0.12, 0.035, 0.008), 'gold': (0.36, 0.18, 0.065),
 'chicken': (0.78, 0.74, 0.6), 'green': (0.42, 0.65, 0.3), 'kelp': (0.02, 0.06, 0.02),
 'glass': (0.477, 0.748, 0.692), 'bulb': (0.92, 0.9, 0.8)}
pal = {}
for k, lin in ROLES.items():
    b = srgb(lin)
    d = [x*0.6*0.92 + i*0.08 for x, i in zip(b, ink)]
    l = [x + (1-x)*0.32 for x in b]
    pal[k] = {'lit': hx(l), 'base': hx(b), 'dark': hx(d)}
style = {'name': 'night-market',
 'camera': {'tilt': 48, 'heightBoost': 1.2}, 'light': {'azimuth': 140, 'elevation': 45, 'ambient': 0.35},
 'bands': {'dark': 0.22, 'lit': 0.62}, 'ink': INK, 'contour': 1.25, 'inner': 0.9, 'innerInkMix': 0.6,
 'unitsPerMeter': 47, 'exportScale': 2, 'emissive': ['bulb'], 'translucent': {'glass': 0.3}, 'palette': pal}
json.dump(style, open('studio/styles/night-market.style.json', 'w'), indent=1)
print(json.dumps(pal))
