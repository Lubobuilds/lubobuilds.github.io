#!/usr/bin/env python3
"""Run a bot on a list of configs in several browser processes.

  python run_battery.py --game my-game-test/index.html --bot bot.js --configs configs.json --out res.json --workers 3

The bot is a JS file with one function expression `(function(cfg){ ... return out })`, run through the hook T.
"""
import argparse, json, sys, time
from multiprocessing import Pool
from pathlib import Path


def run_chunk(args):
    game, bot, cfgs, viewport = args
    from playwright.sync_api import sync_playwright
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for cfg in cfgs:
            pg = b.new_page(viewport=viewport)
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.route('**/fonts.g*/**', lambda r: r.abort())
            pg.goto(Path(game).resolve().as_uri())
            t0 = time.time()
            try:
                r = pg.evaluate("([bot,cfg])=>T('('+bot+')')(cfg)", [bot, cfg])
            except Exception as e:  # the game crashed mid match
                r = {'cfg': cfg, 'errs': [str(e)[:500]], 'end': None, 'log': []}
            r['pageerrs'] = errs[:5]
            r['secs'] = round(time.time() - t0, 1)
            out.append(r)
            pg.close()
            print(f"  {cfg.get('grp', '')} {cfg.get('strat', '')} {cfg.get('c', cfg.get('level', ''))} -> "
                  f"{(r.get('end') or {}).get('t', '-')} ({r['secs']}s)", flush=True)
        b.close()
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', required=True)
    ap.add_argument('--bot', required=True)
    ap.add_argument('--configs', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--width', type=int, default=393)
    ap.add_argument('--height', type=int, default=852)
    a = ap.parse_args()
    bot = Path(a.bot).read_text(encoding='utf-8')
    cfgs = json.loads(Path(a.configs).read_text(encoding='utf-8'))
    vp = {'width': a.width, 'height': a.height}
    n = max(1, a.workers)
    chunks = [(a.game, bot, cfgs[i::n], vp) for i in range(n)]
    print(f'Matches: {len(cfgs)}, processes: {n}')
    with Pool(n) as pool:
        res = [r for part in pool.map(run_chunk, chunks) for r in part]
    Path(a.out).write_text(json.dumps(res, ensure_ascii=False), encoding='utf-8')
    errs = sum(1 for r in res if r.get('errs') or r.get('pageerrs'))
    print(f'Done: {len(res)} matches, with errors: {errs} -> {a.out}')
