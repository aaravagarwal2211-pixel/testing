#!/usr/bin/env python3
"""First step after unzipping:   python3 setup_project.py
Writes the 36 print files (STL) into rebuild/print_parts, checks every one against its fingerprint, and says what is missing on this computer."""
import hashlib, importlib, json, os, shutil, sys
root = os.path.dirname(os.path.abspath(__file__)); miss = []
for m in ('numpy', 'scipy', 'manifold3d', 'PIL'):
    try: importlib.import_module(m)
    except ImportError: miss.append({'PIL': 'pillow'}.get(m, m))
if miss: print('Missing Python packages:', ', '.join(miss), '\nInstall them:   python3 -m pip install -r requirements.txt')
if 'numpy' in miss: sys.exit(1)          # the print files can be unpacked with numpy alone; building and checking need all of them
sys.path.insert(0, os.path.join(root, 'checks')); import packing
out = os.path.join(root, 'rebuild', 'print_parts'); ix = os.path.join(out, 'parts_index.json'); src = os.path.join(root, 'packed')
if os.path.exists(ix) and '--force' not in sys.argv and open(ix).read() != open(src + '/parts_index.json').read(): print('rebuild/print_parts holds a newer build: left alone (use --force to put the delivered files back)')
else:
    names = packing.unpack_stls(src + '/print_parts.bin', out); shutil.copy(src + '/parts_index.json', ix); want = json.load(open(src + '/sha256.json')); bad = [k for k in want if hashlib.sha256(open(os.path.join(out, k), 'rb').read()).hexdigest() != want[k]]
    print('%d print files written to rebuild/print_parts; wrong: %s' % (len(names), bad or 'none'))
    if bad: sys.exit(1)
print('C compiler:', next((c for c in ('cc', 'clang', 'gcc') if shutil.which(c)), 'none (pictures, visible.py and firmware_sim.py will not run)')); print('Slicer:', 'Anycubic Slicer Next found' if os.path.isdir('/Applications/AnycubicSlicerNext.app') else 'not found (slice.py will be skipped)')
print('Next:   install the missing packages, then   python3 checks/run_all.py quick' if miss else 'Next:   python3 checks/run_all.py quick')
