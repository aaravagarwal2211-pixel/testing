"""Mixes the voice with quiet music made here from plain sine waves, so there is no licence to worry about.
  python sound.py work_folder        Reads film.json and voice/, writes sound.wav, subtitles.srt and chapters.txt."""
import sys, json, hashlib, textwrap
import numpy as np, soundfile as sf
work = sys.argv[1]; film = json.load(open(f'{work}/film.json')); SR = 48000; N = int(film['total'] * SR)
voice = np.zeros(N, np.float32)
for v in film['voice']:
    a, sr = sf.read(f"{work}/voice/{hashlib.sha1(v['text'].encode()).hexdigest()[:12]}.wav", dtype='float32')
    x = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a) if sr * 2 != SR else np.fft.irfft(np.fft.rfft(a), 2 * len(a)) * 2
    i = int(v['at'] * SR); x = x[:N - i]; voice[i:i + len(x)] += x
# Music: slow soft chords, eight seconds each, with a few gentle high notes.
rng = np.random.default_rng(4); BAR = 8 * SR; left = np.zeros(N + 2 * BAR, np.float32); right = left.copy()
note = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [(45, 57, 60, 64, 71), (41, 53, 57, 60, 67), (48, 55, 60, 64, 71), (43, 55, 59, 62, 69)]
L = BAR + 4 * SR; t = np.arange(L) / SR; env = np.clip(t / 3, 0, 1) ** 2 * (3 - 2 * np.clip(t / 3, 0, 1)); tail = np.clip((L / SR - t) / 4, 0, 1); env *= tail ** 2 * (3 - 2 * tail)
pads = []
for c in chords:
    pl, pr = np.zeros(L), np.zeros(L)
    for k, m in enumerate(c):
        f = note(m)
        for d, side in ((-.13, 0), (.13, 1)):
            w = sum(np.sin(2 * np.pi * (f + d) * h * t + k) / h ** 2.4 for h in (1, 2, 3)) * (1 + .12 * np.sin(2 * np.pi * .13 * t + k + side)) / (1.4 if k else 1)
            if side: pr += w
            else: pl += w
    pads.append((pl * env, pr * env))
bt = np.arange(3 * SR) / SR
for n, at in enumerate(range(0, N, BAR)):
    pl, pr = pads[n % 4]; left[at:at + L] += pl[:len(left) - at]; right[at:at + L] += pr[:len(right) - at]
    for beat in (1, 3, 4.5, 6):
        if rng.random() < .55:
            f = note(rng.choice(chords[n % 4][1:]) + 12); b = np.sin(2 * np.pi * f * bt) * np.exp(-bt * 2.2) * np.clip(bt / .02, 0, 1) * .55; p = rng.uniform(.3, .7); i = at + int(beat * SR)
            left[i:i + len(b)] += (b * (1 - p))[:len(left) - i]; right[i:i + len(b)] += (b * p)[:len(right) - i]
music = np.stack([left[:N], right[:N]], 1); music /= np.abs(music).max()
# The music steps back while someone speaks: 200 ms ahead, and slowly up again.
hop = SR // 50; speaking = np.zeros(N // hop + 2)
for v in film['voice']: speaking[max(int((v['at'] - .2) * 50), 0):int((v['at'] + v['dur'] + .15) * 50)] = 1
duck = np.empty_like(speaking); g = 0.
for i, s in enumerate(speaking): g += (s - g) * (.16 if s > g else .035); duck[i] = g
gain = np.interp(np.arange(N) / hop, np.arange(len(duck)), .17 - .115 * duck); T = np.arange(N) / SR
gain *= np.clip(T / 2.5, 0, 1) * np.clip((film['total'] - T) / 3.5, 0, 1)
voice *= .8 / np.abs(voice).max()
sf.write(f'{work}/sound.wav', music * gain[:, None] + voice[:, None], SR, subtype='PCM_16')

stamp = lambda s: f'{int(s // 3600):02}:{int(s // 60 % 60):02}:{int(s % 60):02},{int(s % 1 * 1000):03}'
n, out = 1, []
for v in film['voice']:
    parts = textwrap.wrap(v['text'], 84); at = v['at']
    for p in parts:
        d = v['dur'] * len(p) / sum(map(len, parts)); out.append(f'{n}\n{stamp(at)} --> {stamp(at + d)}\n' + '\n'.join(textwrap.wrap(p, 44)) + '\n'); at += d; n += 1
open(f'{work}/subtitles.srt', 'w').write('\n'.join(out))
ch = [';FFMETADATA1', 'title=Vitals CRM: the full tour']; cs = film['chapters']
for i, c in enumerate(cs): ch += ['[CHAPTER]', 'TIMEBASE=1/1000', f"START={int(c['start'] * 1000) if i else 0}", f"END={int((cs[i + 1]['start'] if i + 1 < len(cs) else film['total']) * 1000)}", f"title={c['title']}"]
open(f'{work}/chapters.txt', 'w').write('\n'.join(ch) + '\n')
print('sound', round(N / SR, 1), 's;', n - 1, 'subtitles')
