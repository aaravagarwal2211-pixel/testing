"""Film of the opening and closing: once round the helmet, open and shut, then the same with a see-through shell.
python3 film.py scene.npz     renders the single frames into WORK (it goes on where it stopped; needs BLENDER_PY, like pictures.py)
python3 film.py film          puts them together: ../pictures/opening.mp4 and opening.gif (needs ffmpeg)"""
from pictures import *
FPS, SIZE = 25, 1080; ease = lambda x: x * x * (3 - 2 * x); SPP_ = int(os.environ.get('SPP', 20)); OPEN_AT = 9.0          # from this angle on the hook is clear of the stud and the spring takes the slide back
def tips(n):
    """tip angles that carry the back piece along evenly, with a soft start and a soft stop"""
    a = np.linspace(0, END, 331); p = np.stack([where('Rear_Shell', (0, -110.0, 60.0), (q, 0, 0)) for q in a]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return np.interp(ease(np.arange(1, n + 1) / n) * s[-1], s, a)
PULLED = [(0, 0, TR * ease(i / 12)) for i in range(1, 13)]
SWING = [(0, f, TR * (1 - ease(np.clip((f - OPEN_AT) / (FL - OPEN_AT - 1), 0, 1)))) for f in FL * ease(np.arange(1, 25) / 24)]
LIFT = [(a, FL, 0) for a in tips(48)]; DOWN = [*LIFT[-2::-1], (0, FL, 0)]
PRESS = [(0, f, TR * ease(np.clip((5.5 - f) / 3.5, 0, 1))) for f in FL * ease(1 - np.arange(1, 25) / 24)]; SNAP = [(0, 0, TR * (1 - q)) for q in (.35, .8, 1)]
ACTS = [('1   Pull both red tabs', PULLED), ('2   Swing the strips out', SWING), ('3   Push the back piece up', LIFT), ('It clicks and stays up', [UP] * 28), ('4   Pull it down again', DOWN), ('5   Press the strips in: click', PRESS + SNAP + [SHUT] * 22)]
BACK = dict(az=226, el=-2, centre=(0, -14, 60), dist=1235, fill=.4, inner=1.5); FRONT = dict(az=334, el=4, centre=(0, 10, 24), dist=1170, fill=.3, inner=0.0); INSIDE = dict(az=270, el=4, centre=(0, -4, 62), dist=1330, fill=.6)
def mix(a, b, x): return {k: tuple(np.array(a[k], float) * (1 - x) + np.array(b[k], float) * x) if k == 'centre' else a[k] * (1 - x) + b[k] * x for k in a}
FILM = [('', [('back', FRONT, SHUT)] * 14 + [('back', mix(FRONT, BACK, ease(i / 64)), SHUT) for i in range(1, 65)] + [('back', BACK, SHUT)] * 8)] + [(t, [('back', BACK, p) for p in ps]) for t, ps in ACTS] + [('The same from the side, shell see-through', [('inside', INSIDE, SHUT)] * 24)] + [(t, [('inside', INSIDE, p) for p in ps]) for t, ps in ACTS]
def files(f):
    """the single pictures one frame needs: name, camera, pose, which parts"""
    kind, cam, pose = f; tag_ = '%s_%05d_%s' % (kind, round(cam['az'] * 100), '_'.join('%04d' % round(q * 100) for q in pose)); return [(tag_, cam, pose, None, None)] if kind == 'back' else [(tag_ + '_s', cam, pose, SHELLS, None), (tag_ + '_w', cam, pose, WORKS, XRAY)]
def frames(npz):
    J = {}
    for _, fs in FILM:
        for f in fs:
            for n, cam, pose, only, paint_ in files(f):
                out = os.path.join(WORK, 'film_%s.png' % n)
                if n not in J and not os.path.exists(out): J[n] = dict(out=out, lens=95, w=SIZE, h=SIZE, spp=SPP_, move=moves(tuple(pose)), **{**cam, 'centre': list(cam['centre'])}, **(dict(only=only) if only else {}), **(dict(paint=paint_) if paint_ else {}))
    print(len(J), 'pictures to render', flush=True); J = list(J.values())[:int(os.environ.get('MOST', 10 ** 6))]
    if J: p = os.path.join(WORK, 'film_jobs.json'); json.dump(dict(npz=[os.path.abspath(npz)], threads=int(os.environ.get('THREADS', 0)), jobs=J), open(p, 'w')); subprocess.run([os.environ['BLENDER_PY'], '-W', 'ignore', os.path.join(HERE, 'render.py'), p], stdout=subprocess.DEVNULL)
def picture(f, text):
    fs = [Image.open(os.path.join(WORK, 'film_%s.png' % n)).convert('RGBA') for n, *_ in files(f)]; g = ground(SIZE, SIZE)
    if len(fs) == 1: g.paste(fs[0], (0, 0), fs[0])
    else: s, m = fs; g.paste(s, (0, 0), s.split()[3].point(lambda q: int(q * .30))); g.paste(m, (0, 0), m)
    d = ImageDraw.Draw(g); d.text((40, 34), text, fill=INK, font=font(42)) if text else None; return g
def film():
    from concurrent.futures import ThreadPoolExecutor
    d = tempfile.mkdtemp(dir=WORK); L = [(f, t) for t, fs in FILM for f in fs]
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda q: picture(*q[1]).save(os.path.join(d, '%04d.png' % q[0])), enumerate(L)))
    out = os.path.join(PIC, 'opening.mp4'); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(d, '%04d.png'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
    a = len(FILM[0][1]) - 8; b = sum(len(fs) for _, fs in FILM[:1 + len(ACTS)]); gif = os.path.join(PIC, 'opening.gif'); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-start_number', str(a), '-t', str((b - a) / FPS), '-i', os.path.join(d, '%04d.png'), '-frames:v', str((b - a) // 2), '-vf', "select='not(mod(n\\,2))',setpts=N/(12.5*TB),scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle", '-r', '12.5', gif], check=True)
    [os.remove(os.path.join(d, q)) for q in os.listdir(d)]; os.rmdir(d); print('%d frames, %.1f s; film %.1f MB, gif %.1f MB' % (len(L), len(L) / FPS, os.path.getsize(out) / 1e6, os.path.getsize(gif) / 1e6))
if __name__ == '__main__': film() if sys.argv[1] == 'film' else frames(sys.argv[1])
