#!/usr/bin/env python3
"""Make a test copy of a game with the hook window.T=c=>eval(c), for bots and QA. Never ship the copy.

Example:
  python make_test_copy.py my-game my-game-test --after '^const sv=load\\(\\);' --offset 2
The hook goes in before line (found line + offset), inside the block that holds the game code.
"""
import argparse, re, shutil, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('game_dir')
ap.add_argument('out_dir')
ap.add_argument('--after', required=True, help='regex of the line that starts the game')
ap.add_argument('--offset', type=int, default=2)
ap.add_argument('--entry', default='index.html')
a = ap.parse_args()

src, dst = Path(a.game_dir), Path(a.out_dir)
if dst.exists():
    shutil.rmtree(dst)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns('.git', 'dist', 'node_modules'))
lines = (dst / a.entry).read_text(encoding='utf-8').split('\n')
rx = re.compile(a.after)
hits = [i for i, l in enumerate(lines) if rx.search(l)]
if len(hits) != 1:
    sys.exit(f'Found {len(hits)} lines for {a.after!r}, need exactly one.')
pos = hits[0] + a.offset  # before line (found + offset), counting from 1
lines.insert(pos, 'window.T=c=>eval(c);')
(dst / a.entry).write_text('\n'.join(lines), encoding='utf-8')
print(f'OK: {dst / a.entry} (hook before line {pos + 1})')
