"""Runs the real Arduino sketch on the computer: fake clock, servos, memory, a bouncing button and 400 random power cuts.   python3 firmware_sim.py   (needs g++ or clang++)"""
import os, re, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); ino = os.path.join(here, '..', 'rebuild', 'ronin_helmet_rebuild', 'ronin_helmet_rebuild.ino'); tmp = os.path.join(here, 'cache', 'firmware'); os.makedirs(tmp, exist_ok=True)
s = open(ino).read(); s = re.sub(r'^#include <(Servo|EEPROM)\.h>\n', '', s, flags=re.M)
fn = re.findall(r'^((?:int|void|bool|float|byte|long|unsigned long)\s+\w+\([^;{)]*\))\s*\{', s, flags=re.M); at = s.index(fn[0]); at = s.rindex('\n', 0, at) + 1
s = s[:at] + ''.join(f + ';\n' for f in fn) + s[at:]          # the Arduino tools write these lines by themselves
open(os.path.join(tmp, 'sketch.inc'), 'w').write(s); shutil.copy(os.path.join(here, 'firmware_test.cpp'), os.path.join(tmp, 'test.cpp')); cc = next((c for c in ('g++', 'clang++', 'c++') if shutil.which(c)), None)
if not cc: sys.exit('no C++ compiler found: skipped')
subprocess.run([cc, '-O2', '-std=c++17', '-w', '-o', os.path.join(tmp, 'test'), os.path.join(tmp, 'test.cpp')], check=True); sys.exit(subprocess.run([os.path.join(tmp, 'test')]).returncode)
