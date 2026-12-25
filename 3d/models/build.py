"""Rebuild model packs:  python build.py [pets people props sets ...]  (parallel, cached by source text)"""
import sys, os, hashlib, subprocess
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, '..', 'assets'); os.makedirs(A, exist_ok=True)
src = lambda n: open(os.path.join(H, n + '.py')).read()
DEPS = {'pets': ['tk'], 'people': ['tk', 'pets'], 'props': ['tk', 'pets'], 'home': ['tk', 'props'], 'shelter': ['tk', 'props'], 'cafe': ['tk', 'props'], 'outdoor': ['tk', 'props'], 'town': ['tk', 'props'], 'trips': ['tk', 'props', 'outdoor']}
want = sys.argv[1:] or [n for n in DEPS if os.path.exists(os.path.join(H, n + '.py'))]; run = []
for n in want:
    h = hashlib.md5(''.join(src(d) for d in [n, *DEPS[n]]).encode()).hexdigest(); f = os.path.join(A, n + '.bin'); st = os.path.join(A, '.' + n + '.md5')
    if os.path.exists(f) and os.path.exists(st) and open(st).read() == h: continue
    run.append((n, h, st, subprocess.Popen([sys.executable, os.path.join(H, n + '.py'), f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
bad = 0
for n, h, st, p in run:
    o = p.communicate()[0]; print(o, end='')
    if p.returncode: bad = 1; print('FAILED', n)
    else: open(st, 'w').write(h)
sys.exit(bad)
