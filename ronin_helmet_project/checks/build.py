"""Builds all print files from the source (rebuild/ronin_helmet.py, ronin_parts.py) and writes the index the checks need.   4 to 8 minutes.
python3 checks/build.py                                    replaces rebuild/print_parts
python3 checks/build.py --trial name --set WALL=2.8        writes trials/name/print_parts instead; check it with  PARTS_DIR=trials/name/print_parts python3 checks/run_all.py
--grid 1.6 = coarse and quick, for a first look only"""
import argparse, glob, hashlib, json, os, pickle, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); src = os.path.join(root, 'rebuild'); sys.path.insert(0, src)
import numpy as np
np.seterr(all='ignore')
a = argparse.ArgumentParser(); a.add_argument('--trial'); a.add_argument('--grid', default='0.8'); a.add_argument('--set', nargs='*', default=[]); a = a.parse_args()
sizes = {q.split('=')[0]: float(q.split('=')[1]) for q in a.set}; dest = os.path.join(root, 'trials', a.trial, 'print_parts') if a.trial else os.path.join(src, 'print_parts'); tmp = dest + '_new'
if not a.trial and (sizes or a.grid != '0.8'): sys.exit('Use --trial for other sizes or a coarse grid. To change the real helmet, edit SIZES in rebuild/ronin_helmet.py and run this without options.')
for f in glob.glob(tmp + '/**/*.stl', recursive=True): os.remove(f)          # left over from a build that was stopped
os.makedirs(tmp, exist_ok=True); pk = os.path.join(os.path.dirname(dest), 'parts_tmp.pkl')
subprocess.run([sys.executable, os.path.join(src, 'ronin_parts.py'), '--grid', a.grid, *(['--set', *a.set] if a.set else []), '--out', tmp, '--save', pk], check=True, cwd=src)
import ronin_parts as Q
P = pickle.load(open(pk, 'rb'))[0]; os.remove(pk); ix = {}; low = os.path.join(tmp, 'only_for_low_profile_servos'); os.makedirs(low, exist_ok=True); sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
for k, (V, T, up, n) in P.items():
    f = k + ('_x%d' % n if n > 1 else '') + '.stl'; W = V @ Q.frame(up).T; lo, hi = W.min(0), W.max(0)
    if k.startswith('Servo_Tray'): os.replace(os.path.join(tmp, f), os.path.join(low, f)); f = 'only_for_low_profile_servos/' + f
    ix[k] = dict(file=f, count=n, up=[float(q) for q in up], shift=[-float(lo[0] + hi[0]) / 2, -float(lo[1] + hi[1]) / 2, -float(lo[2])], sha256=sha(os.path.join(tmp, *f.split('/'))))
old = {os.path.relpath(f, dest): sha(f) for f in glob.glob(dest + '/**/*.stl', recursive=True)}; new = {os.path.relpath(f, tmp): sha(f) for f in glob.glob(tmp + '/**/*.stl', recursive=True)}
json.dump(dict(sizes={**Q.R.SIZES, **sizes}, parts=ix), open(os.path.join(tmp, 'parts_index.json'), 'w'), indent=1); back = dest + '_before'
if os.path.isdir(back): shutil.rmtree(back)
if os.path.isdir(dest): os.replace(dest, back)          # the previous set is kept beside it
os.replace(tmp, dest); same = [f for f in new if old.get(f) == new[f]]
print('%d files written; the same as before: %d; changed: %s; gone: %s' % (len(new), len(same), sorted(f for f in new if f in old and old[f] != new[f]) or 'none', sorted(set(old) - set(new)) or 'none'))
if old: print('the previous set is in', os.path.relpath(back, root))
