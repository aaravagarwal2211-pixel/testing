"""Speaks every line of the story with Kokoro, a free voice that runs on this computer (Apache 2.0 licence).
  python voice.py lines.json out_folder model_folder      Lines already spoken are kept."""
import sys, json, os, hashlib, re
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
lines, out, models = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
k = Kokoro(f'{models}/kokoro-v1.0.onnx', f'{models}/voices-v1.0.bin')
FIX = [('vˈat', 'vˌiːˌeɪtˈiː'), ('pˈaɹəsˌɛtɐmˌɒl', 'pˌaɹəsˈiːtəmˌɒl'), ('pˌaɹəsˌɛtɐmˌɒl', 'pˌaɹəsˈiːtəmˌɒl')]
for n, text in enumerate(lines):
    path = f"{out}/{hashlib.sha1(text.encode()).hexdigest()[:12]}.wav"
    if os.path.exists(path): continue
    ph = k.tokenizer.phonemize(text, 'en-gb')
    for a, b in FIX: ph = ph.replace(a, b)
    a, sr = k.create(ph, voice='bf_emma', speed=1.0, lang='en-gb', is_phonemes=True)
    loud = np.where(np.abs(a) > .01)[0]                       # trim the silence at both ends
    a = a[max(loud[0] - 600, 0):loud[-1] + 1800]
    a[:240] *= np.linspace(0, 1, 240); a[-960:] *= np.linspace(1, 0, 960)
    sf.write(path, a, sr)
    print(n + 1, len(lines), round(len(a) / sr, 1), text[:50], flush=True)
