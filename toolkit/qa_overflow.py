#!/usr/bin/env python3
"""Check that nothing runs off the screen, at several widths and languages. Takes screenshots.

  python qa_overflow.py --game my-game-test/index.html --langs uk,en,es --widths 360,393 \
      --lang-key my-lang-key --setup setup.js --screens screens.json --shots shots
"""
import argparse, json
from pathlib import Path
from playwright.sync_api import sync_playwright

JS = """()=>{const W=innerWidth,o=[];document.querySelectorAll('body *').forEach(e=>{if(!e.offsetParent&&e.tagName!=='BODY')return;
const r=e.getBoundingClientRect();if(!r.width||getComputedStyle(e).position==='fixed')return;
if(r.right>W+2||r.left<-2){let p=e.parentElement,clip=false;while(p){const s=getComputedStyle(p).overflowX;
if(s==='auto'||s==='scroll'||s==='hidden'){clip=true;break}p=p.parentElement}
if(!clip)o.push(e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+' «'+(e.textContent||'').trim().slice(0,30)+'»')}});
return {page:document.documentElement.scrollWidth>W,items:o.slice(0,6)}}"""

ap = argparse.ArgumentParser()
ap.add_argument('--game', required=True)
ap.add_argument('--langs', default='uk,en')
ap.add_argument('--widths', default='360,393')
ap.add_argument('--height', type=int, default=780)
ap.add_argument('--lang-key', required=True)
ap.add_argument('--prep', default='')
ap.add_argument('--setup')
ap.add_argument('--screens')
ap.add_argument('--shots', help='folder for screenshots')
a = ap.parse_args()
setup = Path(a.setup).read_text(encoding='utf-8') if a.setup else ''
screens = json.loads(Path(a.screens).read_text(encoding='utf-8')) if a.screens else []
shots = Path(a.shots) if a.shots else None
if shots:
    shots.mkdir(parents=True, exist_ok=True)
problems = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in map(int, a.widths.split(',')):
        for lang in a.langs.split(','):
            pg = b.new_page(viewport={'width': w, 'height': a.height}, device_scale_factor=2)
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
            pg.route('**/fonts.g*/**', lambda r: r.abort())
            pg.goto(Path(a.game).resolve().as_uri())
            pg.evaluate(f"localStorage.clear();localStorage.setItem({json.dumps(a.lang_key)},{json.dumps(lang)});{a.prep}")
            pg.reload()
            bad = {}

            def check(tag):
                r = pg.evaluate(JS)
                if r['page'] or r['items']:
                    bad[tag] = r['items'] or ['page is wider than the screen']
                if shots:
                    pg.screenshot(path=str(shots / f'{w}_{lang}_{tag}.jpg'), type='jpeg', quality=60)

            check('start')
            if setup:
                pg.evaluate('c=>T(c)', setup)
                pg.wait_for_timeout(150)
                check('setup')
            for s in screens:
                try:
                    pg.evaluate('c=>T(c)', s['js'])
                    pg.wait_for_timeout(120)
                    check(s['name'])
                except Exception as e:
                    bad[s['name']] = ['error: ' + str(e)[:100]]
            problems += len(bad) + len(errs)
            print(f'{w}px {lang}: ' + ('OK' if not bad and not errs else f'{bad} errors={errs[:3]}'))
            pg.close()
    b.close()
raise SystemExit(1 if problems else 0)
