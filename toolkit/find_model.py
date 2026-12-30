"""Find and download a few models from NVIDIA SimReady Assets (CC BY 4.0). No packages needed.
python find_model.py search office chair
python find_model.py get food_produce_apple_b01 powerTool_drill_a01 models
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

REPO = 'nvidia/simready-assets'
API = f'https://huggingface.co/api/datasets/{REPO}/tree/main'

def pages(url):
    out = []
    while url:
        req = urllib.request.Request(url, headers={'User-Agent': 'find-model'})
        with urllib.request.urlopen(req, timeout=60) as r:
            out += json.load(r)
            m = re.search(r'<([^>]+)>; rel="next"', r.headers.get('Link') or '')
        url = m and m[1]
    return out

def files(name):
    if not re.fullmatch(r'[\w.-]+', name):
        sys.exit('Bad model name')
    L = pages(f'{API}/{name}?recursive=true&limit=1000')
    return [x for x in L if x['type'] == 'file' and '/source_assets/' not in x['path']]

def search(words):
    names = [x['path'] for x in pages(API + '?limit=1000') if x['type'] == 'directory']
    hit = [n for n in names if all(w.lower() in n.lower() for w in words)]
    print(len(hit), 'of', len(names), 'models match')
    for n in hit[:15]:
        print(f'{n}  {sum(x["size"] for x in files(n)) / 1e6:.1f} MB')

def fetch(job):
    path, size, p = job
    if os.path.exists(p) and os.path.getsize(p) == size:
        return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    url = f'https://huggingface.co/datasets/{REPO}/resolve/main/' + urllib.parse.quote(path)
    for left in (2, 1, 0):
        try:
            urllib.request.urlretrieve(url, p)
            return
        except OSError:
            if not left:
                raise
            time.sleep(2)

def get(names, folder):
    root, jobs, start = os.path.abspath(folder), [], time.time()
    for name in names:
        for x in files(name):
            p = os.path.abspath(os.path.join(root, x['path']))
            if not p.startswith(root + os.sep):
                sys.exit('Unexpected path: ' + x['path'])
            jobs.append((x['path'], x['size'], p))
    with ThreadPoolExecutor(12) as pool:
        list(pool.map(fetch, jobs))
    for path, _, p in jobs:
        if re.fullmatch(r'[^/]+/simready_usd/sm_[^/]+\.usd', path):
            print('main file:', p)
    print(f'{len(names)} models, {sum(j[1] for j in jobs) / 1e6:.0f} MB, {time.time() - start:.0f} s')

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) > 1 and a[0] == 'search': search(a[1:])
    elif len(a) > 2 and a[0] == 'get': get(a[1:-1], a[-1])
    else: print(__doc__)
