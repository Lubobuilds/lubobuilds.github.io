#!/usr/bin/env python3
"""Check that a PWA game opens with no internet: local server, cache, offline, reload.

  python check_pwa.py <game_dir>
"""
import functools, http.server, sys, threading
from playwright.sync_api import sync_playwright

game = sys.argv[1]
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=game)
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_address[1]}/'
ok = False
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context()
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
    pg.goto(url)
    pg.evaluate('navigator.serviceWorker.ready.then(()=>1)')
    pg.reload()
    pg.wait_for_timeout(500)
    has_manifest = pg.evaluate("!!document.querySelector('link[rel=manifest]')")
    ctx.set_offline(True)
    srv.shutdown()
    pg.reload()
    pg.wait_for_timeout(800)
    text = pg.inner_text('body')[:200].replace('\n', ' ')
    ok = has_manifest and len(text.strip()) > 20 and not errs
    print('manifest:', has_manifest)
    print('offline text:', text[:120])
    print('errors:', errs[:3] or 'none')
    b.close()
print('PWA OK: the game works offline' if ok else 'PWA NOT OK')
sys.exit(0 if ok else 1)
