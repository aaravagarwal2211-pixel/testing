"""Runs every check on the current print files, a few at a time, and writes the answers to checks/results/*.txt (for a trial build: trials/name/results).
python3 checks/run_all.py            all checks except slicing (about 2 to 5 minutes)
python3 checks/run_all.py quick      the ones that find most mistakes (about 1 minute)
python3 checks/run_all.py slice      only the slicer (macOS with Anycubic Slicer Next, about 1 to 3 minutes)"""
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
import common; OUT = common.RESULTS; os.makedirs(OUT, exist_ok=True); common.load_parts(); print('parts loaded from', os.path.relpath(common.PRINT, common.ROOT), flush=True)
QUICK = ['stlcheck', 'mech', 'firmware_sim', 'fit a', 'fit b', 'fit c', 'hw 0', 'hw 1', 'hw 2', 'hw 3', 'hw still', 'access', 'field_of_view', 'visible']
FULL = QUICK + ['firmware_build', 'measure', 'thick', 'islands', 'fem_cases small', 'fem_cases mount', 'fem_cases ear', 'fem_big links', 'fem_big twist', 'fem_big shell', 'fem', 'fields', 'don', 'holder', 'cushions', 'pics']
AFTER = {'don', 'holder'}; env = dict(os.environ, OMP_NUM_THREADS='2', VECLIB_MAXIMUM_THREADS='2', OPENBLAS_NUM_THREADS='2')
if 'PARTS_DIR' in env: env['PARTS_DIR'] = os.path.abspath(env['PARTS_DIR'])
def one(c):
    t = time.time()
    try: r = subprocess.run([sys.executable, here + '/' + c.split()[0] + '.py', *c.split()[1:]], capture_output=True, text=True, env=env, timeout=1500, cwd=here); txt, rc = r.stdout + ('\n' + r.stderr if r.returncode else ''), r.returncode
    except subprocess.TimeoutExpired: txt, rc = 'took longer than 25 minutes', 1
    open(OUT + '/' + c.replace(' ', '_') + '.txt', 'w').write(txt); print('%-18s %s  %4.0f s' % (c, 'done  ' if rc == 0 else 'FAILED', time.time() - t), flush=True); return c, rc, txt
todo = ['slice'] if mode == 'slice' else QUICK if mode == 'quick' else FULL; t0 = time.time()
with ThreadPoolExecutor(4) as p: res = list(p.map(one, [c for c in todo if c not in AFTER]))
with ThreadPoolExecutor(2) as p: res += list(p.map(one, [c for c in todo if c in AFTER]))
bad = [c for c, rc, _ in res if rc]; hits = [c for c, _, t in res if (c.startswith('hw') and ('none' not in t.split('close:')[0] if 'OVERLAP' in t else 'overlapping: none' not in t)) or (c.startswith('fit') and 'none' not in t)]
print('\n%.0f s. Checks that stopped with an error: %s. Overlapping parts: %s.\nRead %s/*.txt and compare with checks/results_delivered/.' % (time.time() - t0, bad or 'none', hits or 'none', os.path.relpath(OUT, common.ROOT))); sys.exit(bool(bad or hits))
