"""Compiles the real sketch for the real chip (Arduino Nano, ATmega328P, 16 MHz) and runs the machine code in simavr for a few seconds.
python3 firmware_build.py      needs: apt install gcc-avr avr-libc arduino-core-avr simavr; and SERVO_LIB = folder of github.com/arduino-libraries/Servo.  Not needed to use the helmet: the Arduino IDE does the same."""
import glob, os, re, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); ino = os.path.join(here, '..', 'rebuild', 'ronin_helmet_rebuild', 'ronin_helmet_rebuild.ino'); tmp = os.path.join(here, 'cache', 'avr'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
core = '/usr/share/arduino/hardware/arduino/avr'; servo = os.environ.get('SERVO_LIB', '')
if not (shutil.which('avr-g++') and os.path.isdir(core) and os.path.isdir(servo + '/src')): (print('compiler, Arduino core or SERVO_LIB not found: skipped'), sys.exit(0))
s = open(ino).read(); fn = re.findall(r'^((?:int|void|bool|float|byte|long|unsigned long)\s+\w+\([^;{)]*\))\s*\{', s, flags=re.M); at = s.rindex('\n', 0, s.index(fn[0])) + 1; open(tmp + '/sketch.cpp', 'w').write('#include <Arduino.h>\n' + s[:at] + ''.join(f + ';\n' for f in fn) + s[at:])
inc = ['-I' + q for q in (core + '/cores/arduino', core + '/variants/eightanaloginputs', core + '/variants/standard', core + '/libraries/EEPROM/src', servo + '/src')]
flags = ['-mmcu=atmega328p', '-DF_CPU=16000000L', '-DARDUINO=10819', '-DARDUINO_AVR_NANO', '-DARDUINO_ARCH_AVR', '-Os', '-ffunction-sections', '-fdata-sections', '-w']; objs = []
for f in [tmp + '/sketch.cpp', servo + '/src/avr/Servo.cpp'] + glob.glob(core + '/cores/arduino/*.c*') + glob.glob(core + '/cores/arduino/*.S'):
    o = os.path.join(tmp, os.path.basename(f) + '.o'); subprocess.run((['avr-gcc'] + flags + ['-x', 'assembler-with-cpp'] if f.endswith('.S') else ['avr-gcc'] + flags + ['-std=gnu11'] if f.endswith('.c') else ['avr-g++'] + flags + ['-std=gnu++11', '-fno-exceptions', '-fno-threadsafe-statics']) + inc + (['-Wall', '-Wextra', '-Wno-unused-parameter'] if f.endswith('sketch.cpp') else []) + ['-c', f, '-o', o], check=True); objs.append(o)
elf = tmp + '/sketch.elf'; subprocess.run(['avr-gcc', '-mmcu=atmega328p', '-Os', '-Wl,--gc-sections', '-o', elf] + objs + ['-lm'], check=True); q = subprocess.run(['avr-size', elf], capture_output=True, text=True).stdout.split('\n')[1].split(); fl, ram = int(q[0]) + int(q[1]), int(q[1]) + int(q[2])
print('compiled for the ATmega328P: %d of 30720 bytes of program memory (%d %%), %d of 2048 bytes of RAM (%d %%)' % (fl, 100 * fl / 30720, ram, 100 * ram / 2048))
if shutil.which('simavr'):
    try: r = subprocess.run(['simavr', '-m', 'atmega328p', '-f', '16000000', elf], capture_output=True, timeout=6); t = r.stdout + r.stderr
    except subprocess.TimeoutExpired as e: t = (e.stdout or b'') + (e.stderr or b'')
    t = re.sub(r'\x1b\[[0-9;]*m', '', t.decode(errors='ignore')); ok = 'Servos not set up yet' in t; print('machine code run on a simulated new board:', 'starts and asks for the set-up' if ok else 'NO ANSWER: ' + t[-300:]); sys.exit(0 if ok else 1)
