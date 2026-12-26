"""Slices every part (PrusaSlicer, 0.4 nozzle, 0.2 layers, 3 walls, 15 % infill, supports where needed) and lists time, plastic and problems."""
import json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'print_parts'); ix = json.load(open(os.path.join(D, 'parts_index.json')))['parts']; T = tempfile.mkdtemp()
def one(kv):
    k, v = kv; g = os.path.join(T, k + '.gcode'); a = ['prusa-slicer', '-g', os.path.join(D, v['file']), '-o', g, '--bed-shape', '0x0,260x0,260x260,0x260', '--max-print-height', '260', '--center', '130,130', '--nozzle-diameter', '0.4', '--layer-height', '0.2', '--first-layer-height', '0.2', '--perimeters', '3', '--fill-density', '15%', '--filament-density', '1.24', '--support-material', '--support-material-auto', '--support-material-threshold', '40', '--support-material-style', 'organic', '--temperature', '210', '--bed-temperature', '60', '--perimeter-speed', '120', '--external-perimeter-speed', '80', '--infill-speed', '180', '--travel-speed', '250', '--threads', '1']
    r = subprocess.run(a, capture_output=True, text=True); s = open(g).read() if os.path.exists(g) else ''; f = lambda p: (re.search(p, s) or [0, '?'])[1]; support = s.count(';TYPE:Support material') > 0
    w = [q for q in (r.stdout + r.stderr).splitlines() if re.search('error|empty|not fit|outside|manifold|floating|stability', q, re.I)]; return k, v['count'], f(r'filament used \[g\] = ([\d.]+)'), f(r'estimated printing time \(normal mode\) = (.*)'), support, r.returncode, w[:2]
tot = 0
if sys.argv[1:]: ix = {k: v for k, v in ix.items() if k.startswith(tuple(sys.argv[1:]))}
with ThreadPoolExecutor(4) as ex:
    for k, n, g, t, su, rc, w in ex.map(one, sorted(ix.items(), key=lambda q: -q[1]['cm3'])): tot += n * float(g) if g != '?' else 0; print('%-20s x%-2d %7s g each  %-12s %s %s %s' % (k, n, g, t, 'supports' if su else '-', '' if rc == 0 else 'FAILED', w or ''), flush=True)
print('all parts together %.0f g with supports' % tot)
