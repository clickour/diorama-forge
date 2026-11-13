"""把共用風格檔寫成 Diorama 專案的 src/theme.ts。用法：python3 studio/gen_theme.py <風格檔> <專案名>"""
import json, re, sys
S = json.load(open(sys.argv[1])); proj = sys.argv[2]
t = open('templates/project/src/theme.ts').read()
pal = S['palette']
p_lines = ''.join(f"  {k}Lit: '{v['lit']}',\n  {k}: '{v['base']}',\n  {k}Dark: '{v['dark']}',\n" for k, v in pal.items())
r_lines = ''.join(f"  {k}: {{ lit: PALETTES.{k}Lit, base: PALETTES.{k}, dark: PALETTES.{k}Dark }},\n" for k in pal)
v_lines = ''.join(f"  {k}: {{ ramp: RAMPS.{k}, stroke: inner(RAMPS.{k}, {S['inner']}), edge }},\n" for k in pal)
def insert_before_close(text, start_marker, close, addition):
    i = text.index(start_marker); j = text.index(close, i)
    return text[:j] + addition + text[j:]
t = insert_before_close(t, 'export const PALETTES', '};', '  // 以下由 studio/gen_theme.py 依共用風格檔產生\n' + p_lines)
t = insert_before_close(t, 'export const RAMPS', '};', r_lines)
t = insert_before_close(t, 'export const VOLUMES', '} satisfies', v_lines)
t = re.sub(r"ink: '#[0-9a-f]{6}'", f"ink: '{S['ink']}'", t, count=1)
t = re.sub(r"export const CONTOUR = \{ width: [\d.]+", f"export const CONTOUR = {{ width: {S['contour']}", t)
c, l = S['camera'], S['light']
t = re.sub(r"new Camera\(\{[^\n]*\}\);", f"new Camera({{ tilt: {c['tilt']}, heightBoost: {c['heightBoost']}, light: {{ azimuth: {l['azimuth']}, elevation: {l['elevation']}, ambient: {l['ambient']} }}, contour: CONTOUR }});", t)
open(f'projects/{proj}/src/theme.ts', 'w').write(t)
print('wrote', f'projects/{proj}/src/theme.ts', len(pal), 'roles')
