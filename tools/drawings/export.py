"""Writes the drawing fragments the site includes, into src/generated/.

    python3 tools/drawings/export.py

Needs Python 3 and shapely (pip install shapely). Re-run after editing plans.py.
Colours come out as CSS custom properties (var(--w-top) ...), defined in src/styles/tokens.css.
The plan data was traced by hand from the portfolio PDF; replace it with her CAD exports.
"""
import os, re, json, sys
sys.path.insert(0, os.path.dirname(__file__))
import render as r
import footer as ft
from plans import *

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'src', 'generated')

def kebab(name):
    return re.sub(r'([A-Z])', lambda m: '-' + m.group(1).lower(), name)

def css_vars(html):
    return re.sub(r'\{\{(\w+)\}\}', lambda m: f'var(--{kebab(m.group(1))})', html)

def only(html, lang):
    other = 'en' if lang == 'es' else 'es'
    html = re.sub(r'<text class="l-' + other + r'"[^>]*>.*?</text>', '', html, flags=re.S)
    return html.replace(f' class="l-{lang}"', '')

LEVELS = {
    'es': {'ilalo_g': 'Planta baja\nla cabaña', 'ilalo_u': 'Planta alta\nañadida por Bold'},
    'en': {'ilalo_g': 'Ground floor\nthe cabin', 'ilalo_u': 'Upper floor\nadded by Bold'},
}

def plans(lang):
    out = {
        'canalla': r.iso([CANALLA], 'v', area_w=600, area_h=560),
        'ilalo': r.iso([ILALO_G, ILALO_U], 'v', levels={'ilalo_g': 0, 'ilalo_u': 8 * r.S}, new_keys=('ilalo_u',),
                       area_w=600, area_h=640, level_labels=LEVELS[lang], reg='ilalo_u')
                 .replace('white-space: nowrap; text-align: right', 'white-space: pre-line; text-align: right'),
        'tapia': r.iso([TAPIA], 'v', area_w=540, area_h=420),
        'centro': r.iso([CENTRO], 'v', area_w=380, area_h=300),
        'marin': r.iso([MARIN], 'v', area_w=480, area_h=340),
    }
    return {k: only(css_vars(v), lang) for k, v in out.items()}

def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as fh:
        fh.write(text)
    print('wrote', os.path.relpath(path, ROOT), len(text))

for lang in ('es', 'en'):
    for key, html in plans(lang).items():
        write(f'plans/{key}.{lang}.html', html)

for p in (CANALLA, ILALO_G, TAPIA, MARIN, CENTRO):
    key = 'ilalo' if p['key'].startswith('ilalo') else p['key']
    write(f'footprints/{key}.svg', r.footprint(p, s=8, color='currentColor').replace('<svg ', '<svg class="fp" '))

# Footer scene: a large one, and a small one for phones with lettering that stays readable
html, css, W, H = ft.scene()
mhtml, mcss, MW, MH = ft.scene(U=8, N=7, step=6, margin=16, cls='wlm', font=12)
for lang in ('es', 'en'):
    other = 'en' if lang == 'es' else 'es'
    for name, h, cls in (('footer', html, 'wl'), ('footer-m', mhtml, 'wlm')):
        fh = re.sub(r'<span class="' + cls + ' l-' + other + r'"[^>]*>.*?</span>', '', h)
        write(f'{name}.{lang}.html', fh.replace(f'{cls} l-{lang}', cls))
write('footer.css', css + mcss.split('@keyframes wrap')[0])
write('sizes.json', json.dumps({'footer': [W, H], 'footerM': [MW, MH], 'plans': {'canalla': [600, 560], 'ilalo': [600, 640], 'tapia': [540, 420], 'centro': [380, 300], 'marin': [480, 340]}}))
