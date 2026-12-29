#!/usr/bin/env python3
"""Turn a game into a PWA: it works offline and installs on a phone.

  python make_pwa.py <game_dir> --name "My Game" --short "My Game" --color "#0b1410" [--icon icon.png]

Run it after every change: the cache version is a hash of the files, so players get the update.
If the game folder has release.txt (a list of files or masks), only those are cached.
Safe to run again (its lines in index.html are marked with <!--pwa--> comments).
"""
import argparse, hashlib, json, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('game_dir')
ap.add_argument('--name', required=True)
ap.add_argument('--short', required=True)
ap.add_argument('--color', default='#0b1410')
ap.add_argument('--accent', default='#e8c35a')
ap.add_argument('--icon', help='square PNG, 512 or larger; drawn from initials if missing')
a = ap.parse_args()
G = Path(a.game_dir)
(G / 'icons').mkdir(exist_ok=True)

# --- icons
if a.icon:
    base = Image.open(a.icon).convert('RGBA')
else:
    base = Image.new('RGBA', (512, 512), a.color)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((40, 40, 472, 472), 60, outline=a.accent, width=14)
    initials = ''.join(w[0] for w in a.short.split()[:2]).upper()
    try:
        f = ImageFont.truetype('DejaVuSans-Bold.ttf', 220)
    except OSError:
        f = ImageFont.load_default()
    d.text((256, 266), initials, fill=a.accent, font=f, anchor='mm')
for s in (192, 512):
    base.resize((s, s), Image.LANCZOS).save(G / 'icons' / f'icon-{s}.png')

# --- manifest
manifest = {
    'name': a.name, 'short_name': a.short, 'start_url': './', 'scope': './', 'display': 'standalone',
    'orientation': 'any', 'background_color': a.color, 'theme_color': a.color,
    'icons': [{'src': f'icons/icon-{s}.png', 'sizes': f'{s}x{s}', 'type': 'image/png', 'purpose': 'any maskable'}
              for s in (192, 512)],
}
(G / 'manifest.webmanifest').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')

# --- index.html: remove the old lines, add new ones
idx = G / 'index.html'
html = re.sub(r'<!--pwa-->.*?<!--/pwa-->\n?', '', idx.read_text(encoding='utf-8'), flags=re.S)
head = (f'<!--pwa--><link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="{a.color}">'
        '<link rel="apple-touch-icon" href="icons/icon-192.png"><meta name="mobile-web-app-capable" content="yes"><!--/pwa-->\n')
body = ("<!--pwa--><script>if('serviceWorker' in navigator&&/^https?:/.test(location.protocol))"
        "addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))</script><!--/pwa-->\n")
html = html.replace('</head>', head + '</head>', 1).replace('</body>', body + '</body>', 1)
idx.write_text(html, encoding='utf-8')

# --- service worker: cache every game file
skip = {'sw.js', 'release.txt'}
rel = G / 'release.txt'
if rel.exists():  # release files only (plus what the PWA adds)
    pats = [l.strip() for l in rel.read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')]
    pats += ['manifest.webmanifest', 'icons/*']
    files = sorted({p for pat in pats for p in G.glob(pat) if p.is_file() and p.name not in skip})
else:
    files = sorted(p for p in G.rglob('*') if p.is_file() and p.name not in skip and not any(
        part.startswith('.') or part in ('dist', 'node_modules') for part in p.relative_to(G).parts) and p.suffix != '.md')
h = hashlib.sha1()
for p in files:
    h.update(p.read_bytes())
ver = h.hexdigest()[:10]
urls = ['./'] + [str(p.relative_to(G)).replace('\\', '/') for p in files]
sw = f"""const C='game-{ver}',F={json.dumps(urls)};
self.addEventListener('install',e=>{{e.waitUntil(caches.open(C).then(c=>c.addAll(F)).then(()=>self.skipWaiting()))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{if(e.request.method!=='GET')return;e.respondWith(caches.match(e.request,{{ignoreSearch:true}}).then(r=>r||fetch(e.request)))}});
"""
(G / 'sw.js').write_text(sw, encoding='utf-8')
print(f'OK: PWA version {ver}, files cached: {len(urls)}')
