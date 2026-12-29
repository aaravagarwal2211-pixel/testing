"""Slices every file the way it should be printed, supports OFF.  Then asks the slicer where it would still put supports by itself.   python3 slicing.py [name ...]
Needs a slicer: ORCA_BIN=program and ORCA_PROFILES=folder .../profiles/Anycubic of OrcaSlicer (it has no Kobra 4: the Kobra 3 V2 is used, with a 260 mm bed), or Anycubic Slicer Next on a Mac.  Jobs at once: N=3
Writes print_parts/READ_ME_FIRST.txt (what to print how, with grams and hours) and parts_index.json (the same for the parts sheet)."""
import glob, json, os, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import files as F
from names import printed, word, side
PRINT = F.PARTS; ONLY = sys.argv[1:]; MAC = '/Applications/AnycubicSlicerNext.app/Contents/'; EXE = os.environ.get('ORCA_BIN', MAC + 'MacOS/AnycubicSlicerNext'); PROFILES = os.environ.get('ORCA_PROFILES', MAC + 'Resources/profiles/Anycubic'); LINUX = 'ORCA_BIN' in os.environ; PRINTER = 'Anycubic Kobra %s 0.4 nozzle' % ('3 V2' if LINUX else '4')
STL = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]); GRAM = 2.405 * 1.24 / 1000          # mm of 1.75 mm filament to grams of PLA
WALLS = dict(shell_3_walls=dict(wall_loops='3', sparse_infill_density='15%'), solid_6_walls=dict(wall_loops='6', sparse_infill_density='100%', sparse_infill_pattern='zig-zag'))
SNAP = dict(Rear_Shell='snap off the thin wall under it and the three bars in the grille opening', Tray='snap off the small foot', Jaw='snap off two small feet', Mount='snap off the small wall', Side_Bracket='snap off the ribs; cut the springy finger free from its little cone', Knee_Rear='snap off the ribs')


def settings(kind, name):
    idx = {os.path.basename(f)[:-5]: f for f in glob.glob('%s/%s/**/*.json' % (PROFILES, kind), recursive=True)}; d = json.load(open(idx[name])); out = settings(kind, d['inherits']) if d.get('inherits') in idx else {}; out.update(d); out.pop('inherits', None); return out


def slice_one(job):
    """(key, file, changes to the normal settings) -> grams, of that supports and brim, hours"""
    key, path, change = job; o = tempfile.mkdtemp(dir=WORK); p = dict(PROCESS, **change)
    for n, d in (('m', MACHINE), ('p', p), ('f', FILAMENT)): json.dump(dict(d, **{'from': 'system'}), open('%s/%s.json' % (o, n), 'w'))
    d = np.fromfile(path, STL, offset=84); v = d['v'].reshape(-1, 3); lo, hi = v.min(0), v.max(0); d['v'] += np.array([130 - (lo[0] + hi[0]) / 2, 130 - (lo[1] + hi[1]) / 2, -lo[2]], np.float32); head = open(path, 'rb').read(84); s = o + '/part.stl'; open(s, 'wb').write(head + d.tobytes())          # in the middle of the bed
    r = subprocess.run([EXE, '--load-settings', o + '/m.json;' + o + '/p.json', '--load-filaments', o + '/f.json', '--datadir', o, '--arrange', '0', '--ensure-on-bed', '--slice', '0', '--outputdir', o, s], capture_output=True, text=True, timeout=600, cwd=o); g = o + '/plate_1.gcode'
    if not os.path.exists(g): return key, None, (r.stdout + r.stderr)[-300:]
    kind, e, hours = '', {}, 0.0
    for l in open(g, errors='ignore'):
        if l.startswith((';TYPE:', '; FEATURE:')): kind = l.split(':', 1)[1].strip()
        elif l[:3] in ('G1 ', 'G2 ', 'G3 '):
            q = re.search(r' E(-?[\d.]+)', l)
            if q: e[kind] = e.get(kind, 0) + float(q.group(1))
        elif not hours and (q := re.search(r'total estimated time: (.*)|estimated printing time[^=]*= (.*)', l)): hours = sum(int(a) * dict(d=24, h=1, m=1 / 60, s=1 / 3600)[b] for a, b in re.findall(r'(\d+)([dhms])', q.group(1) or q.group(2)))
    subprocess.run(['rm', '-rf', o]); return key, dict(grams=sum(e.values()) * GRAM, support=sum(v for k, v in e.items() if 'upport' in k) * GRAM, brim=sum(v for k, v in e.items() if k in ('Brim', 'Skirt')) * GRAM, hours=hours), ''


def clock(h): m = max(1, round(h * 60)); return '%d min' % m if m < 60 else '%d h %02d' % divmod(m, 60)


def read_me():
    """print_parts/READ_ME_FIRST.txt from the finished parts_index.json"""
    full = json.load(open(os.path.join(PRINT, 'parts_index.json'))); T = full['total']; row = '%-24s %-7s %-7s %-10s %-6s %s'
    out = ['HOW TO PRINT THESE FILES', '(Anycubic Kobra 4, PLA, 0.4 mm nozzle, 0.2 mm layers.  Costume and prototype only: it does not protect your head.)', '', '1. Print every part the way it lies in its file.  Do not turn it.', '2. Supports: OFF for every file.', '3. Folder shell_3_walls: 3 walls, 15 % infill.   Folder solid_6_walls: 6 walls, 100 % infill (these parts carry the load).', '4. Brim: %.0f mm, only where the list says "brim".  All other files: no brim.' % F.BRIM, '5. "x2" or "x26" in a name: print that many.', '',
        'The number in front of a name is the number of the part in the exploded view.  Left and right are your own sides when you wear the helmet.', 'Some files have very thin feet or ribs under the part.  They are meant to be there: they replace the supports.  Snap them off after printing.', '', row % ('file', 'copies', 'g each', 'time each', 'brim', 'what it is')]
    for f in WALLS:
        out += ['', f]
        for k, d in full['parts'].items():
            if d['file'].startswith(f): b = k.replace('_Left', '').replace('_Right', ''); out.append(row % (os.path.basename(d['file'])[:-4], d['count'], '%.1f' % d['grams'], clock(d['hours']), 'brim' if d['brim'] else '', word(k) + side(k, False) + ('.  After printing: ' + SNAP[b] if b in SNAP else '')))
    out += ['', 'All together: %d g and %d hours, sliced with OrcaSlicer and a similar Anycubic profile.  Your own slicer may say a little more or less.' % (T['grams'], T['hours']), 'In that: %.0f g of thin feet and ribs, %.0f g of brims, no supports.' % (T['feet'], T['brim']), '', 'The outer shape comes from "Devtac Ronin Respirator Helmet" by Just/SDA (sketchfab.com/j87872776), CC-BY-4.0, changed.']; open(os.path.join(PRINT, 'READ_ME_FIRST.txt'), 'w').write('\n'.join(out) + '\n')


if __name__ == '__main__':
    if not os.path.exists(EXE): sys.exit('no slicer found (see the top of this file)')
    t0 = time.time(); WORK = tempfile.mkdtemp(); MACHINE, PROCESS, FILAMENT = settings('machine', PRINTER), settings('process', '0.20mm Standard @' + PRINTER), settings('filament', 'Anycubic PLA @' + PRINTER)
    if LINUX: MACHINE.update(printable_area=['0x0', '260x0', '260x260', '0x260'], printable_height='260'); [q.pop('retraction_distances_when_cut', None) for q in (MACHINE, FILAMENT)]
    ix = {k: d for k, d in printed().items() if not ONLY or any(k.startswith(q) for q in ONLY)}; brims, wrong = F.table([os.path.join(PRINT, d['file']) for d in ix.values()], say=lambda *a: None); jobs = []
    for k, d in ix.items():
        path = os.path.join(PRINT, d['file']); brim = brims[os.path.basename(path)[:-4]]; kind = dict(WALLS[d['file'].split('/')[0]], brim_type='outer_only' if brim else 'no_brim', brim_width='%g' % F.BRIM); d['brim'] = bool(brim); jobs.append(((k, 0), path, dict(kind, enable_support='0')))
        if not k.endswith('_Right'): jobs.append(((k, 1), path, dict(kind, enable_support='1', support_type='tree(auto)', support_critical_regions_only='1')))
    bad = []; print('%-22s %6s %8s %8s %8s   %s' % ('file', 'copies', 'g each', 'h each', 'brim', 'supports the slicer would add by itself at "critical" places (not needed: see files.txt)')); res = {}
    with ThreadPoolExecutor(int(os.environ.get('N', '3'))) as ex:
        for key, r, err in ex.map(slice_one, jobs): res[key] = r; bad += [] if r else [(key, err)]
    for k, d in ix.items():
        r, ask = res[(k, 0)], res.get((k, 1))
        if not r: print(k, 'FAILED'); continue
        d.update(grams=round(r['grams'], 2), hours=round(r['hours'], 3)); print('%-22s %6d %8.1f %8.2f %8s   %s' % (k, d['count'], r['grams'], r['hours'], '%.1f g' % r['brim'] if d['brim'] else '-', 'as left' if (k, 1) not in res else '%.1f g' % ask['support'] if ask and ask['support'] > .05 else '-'), flush=True)
    n = lambda q, t=0: sum(d['count'] * res[(k, t)][q] for k, d in ix.items() if res.get((k, t))); feet = sum(d.get('feet_cm3', 0) for d in ix.values()) * 1.24; own = sum(res[(k, 1)]['support'] * (2 if k.endswith('_Left') else 1) for k in ix if res.get((k, 1)))
    print('\nwhole helmet: %.0f g, %.1f hours.  Supports from the slicer: %.0f g.  Thin feet and ribs that are part of the files and snap off: %.1f g.  Brims: %.1f g.' % (n('grams'), n('hours'), n('support'), feet, n('brim')))
    print('With its own supports at "critical" places the slicer would add %.0f g more.' % own); print('files that failed: %s   (%.0f s)' % (bad or 'none', time.time() - t0)); subprocess.run(['rm', '-rf', WORK])
    if ONLY or bad: sys.exit(bool(bad))
    full = json.load(open(os.path.join(PRINT, 'parts_index.json'))); full['parts'] = ix; full['total'] = dict(grams=round(n('grams')), hours=round(n('hours')), feet=round(feet, 1), brim=round(n('brim'), 1)); json.dump(full, open(os.path.join(PRINT, 'parts_index.json'), 'w'), indent=1); read_me()
