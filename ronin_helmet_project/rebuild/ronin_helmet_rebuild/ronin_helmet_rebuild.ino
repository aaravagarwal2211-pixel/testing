// Ronin HUD helmet: one button, two servos (push, then lift) and two crown fans.
// Board: Arduino Nano. Button between D2 and GND. Fans switched by a logic-level MOSFET on D5.
//   short press             open or close the faceplate (a press while it moves turns it round)
//   hold 0.8 seconds        fans on / off
//   keep holding, 3 seconds next opening style; the fans then pulse once, twice, three or four times to tell which
//
// THE FACEPLATE DOES NOT MOVE UNTIL BOTH SERVOS ARE SET UP. Do this first with the push rods NOT screwed on, then once more with
// them on.  First pull the wire off the Nano's 5V pin, so that USB feeds the Nano and the battery feeds only the servos (GND stays on).
// Then USB in, battery on, Serial Monitor at 115200, and type
//   k          start setting up (both servos go to "closed")
//   r or l     pick the right or the left servo (the wearer's right / left)
//   c m o      go to closed / end of push / open: the servo stands at 0, 44 and 125 degrees, the crank at 0, 33 and 101
//   + - > <    turn the picked servo a little (+ - : half a degree) or more (> < : 2 degrees)
//   s          save     x  leave without saving     ?  show the numbers
// and at any time, without k:
//   h          rest when shut: on / off. On = the servos are switched off a second after closing. Turn it on only if the face stays
//              shut by itself with the battery off when you shake the helmet; then the servos stay cool and silent
#include <Servo.h>
#include <EEPROM.h>

const byte PIN_RIGHT = 9, PIN_LEFT = 10, PIN_BUTTON = 2, PIN_FANS = 5;

// ---- things you may want to change ----
const unsigned long OPEN_LIMIT_S = 300;    // held open this long: the face closes itself, so the servos do not
const unsigned long WARN_S = 30;           //   overheat the plastic. The fans pulse during the last WARN_S. 0 = never
const float SLOW = 30;                     // servo degrees per second while setting up
const float ACCEL = 500;                   // servo degrees per second, per second
const unsigned long LONG_PRESS_MS = 800, STYLE_PRESS_MS = 3000, DEBOUNCE_MS = 30, SOFT_MS = 1500;
const byte STYLES = 4;
struct Style { float speed; unsigned int pause; float stop[3]; };   // servo degrees per second; ms at each stop; where it stops on the way open
const Style STYLE[STYLES] = {
  {120, 250, {43.8, 0, 0}},                  // 1  two steps: push, a short stop, lift
  {55, 900, {43.8, 0, 0}},                   // 2  slow and heavy
  {150, 140, {43.8, 70, 97}},               // 3  mechanical: lifts in notches
  {150, 0, {0, 0, 0}},                     // 4  one quick sweep
};                                         // closing always stops once, at the end of the push, at the style's speed
// ---------------------------------------

const float ANGLE[3] = {0, 43.8, 125};       // servo degrees: closed, end of push, open. Fixed by the printed parts (SERVO_SWING)
const int US_MIN = 500, US_MAX = 2500;
const int START_US[2][3] = {{806, 1293, 2194}, {2194, 1707, 806}};   // right, left (mirrored); 11.1 microseconds a degree

const byte CLOSED = 0, OPENED = 1, MOVING = 2;
const int ADDR_FACE = 0, ADDR_FANS = 1, ADDR_STYLE = 2, ADDR_REST = 3, ADDR_SETUP = 16;
struct Setup { byte mark; int us[2][3]; byte check; };

Servo servo[2];
int us[2][3];
bool restShut = false, ready = false, powered = false, fansOn = true, setupMode = false, wantOpen = false, atEnd = true;
float pos = 0, vel = 0, goal = 0;
unsigned long lastStep = 0, pauseFrom = 0, endSince = 0, softFrom = 0;
bool pausing = false, soft = false;
byte picked = 0, point = 0, style = 0, blinks = 0;
unsigned long blinkFrom = 0;

int pulse(byte s, float deg) {                               // straight lines through the three saved points
  byte k = deg > ANGLE[1] ? 1 : 0;
  float t = (deg - ANGLE[k]) / (ANGLE[k + 1] - ANGLE[k]);
  return constrain((int)(us[s][k] + (us[s][k + 1] - us[s][k]) * t + 0.5), US_MIN, US_MAX);
}
void pose() { for (byte s = 0; s < 2; s++) servo[s].writeMicroseconds(pulse(s, pos)); }
void on() {
  pose();                                                    // pulse first, so switching on does not jump
  servo[0].attach(PIN_RIGHT, US_MIN, US_MAX);
  servo[1].attach(PIN_LEFT, US_MIN, US_MAX);
  pose();
  powered = true;
}
void off() { servo[0].detach(); servo[1].detach(); powered = false; }

byte sum(const Setup &d) { byte c = 0x5A; for (byte s = 0; s < 2; s++) for (byte k = 0; k < 3; k++) c = c * 31 + (d.us[s][k] & 255) + (d.us[s][k] >> 8); return c; }
bool sane() {                                                // both servos: in range, in order, about 125 degrees apart
  for (byte s = 0; s < 2; s++) {
    for (byte k = 0; k < 3; k++) if (us[s][k] < US_MIN || us[s][k] > US_MAX) return false;
    int a = us[s][1] - us[s][0], b = us[s][2] - us[s][1];
    if ((a > 0) != (b > 0) || abs(a) < 280 || abs(b) < 550 || abs(a + b) < 1000 || abs(a + b) > 1750) return false;
  }
  return (us[0][2] > us[0][0]) != (us[1][2] > us[1][0]);     // the two servos must turn opposite ways
}
bool load() {
  Setup d; EEPROM.get(ADDR_SETUP, d);
  bool ok = d.mark == 0xB4 && d.check == sum(d);
  for (byte s = 0; s < 2; s++) for (byte k = 0; k < 3; k++) us[s][k] = ok ? d.us[s][k] : START_US[s][k];
  return ok && sane();
}
void store() { Setup d; d.mark = 0xB4; memcpy(d.us, us, sizeof us); d.check = sum(d); EEPROM.put(ADDR_SETUP, d); }

void fans(bool v) { digitalWrite(PIN_FANS, v ? HIGH : LOW); }
void setFans(bool v) { fansOn = v; fans(v); EEPROM.update(ADDR_FANS, v ? 1 : 0); }

void go(bool open) {
  wantOpen = open; goal = open ? ANGLE[2] : ANGLE[0]; atEnd = false; pausing = false;
  EEPROM.update(ADDR_FACE, MOVING);
  if (!powered) on();
}

// one step of the motion: speeds up, slows down, stops where the style says, goes on
void step(float dt) {
  float target = goal;
  if (!setupMode) {
    if (wantOpen) { for (byte k = 3; k > 0; k--) { float p = STYLE[style].stop[k - 1]; if (p > 0 && pos < p - 0.05) target = p; } }
    else if (pos > ANGLE[1] + 0.05) target = ANGLE[1];
  }
  float left = target - pos, top = setupMode ? SLOW : STYLE[style].speed;
  float want = left > 0 ? 1 : -1;
  want *= min(top, (float)sqrt(2 * ACCEL * 0.8 * fabs(left)));
  vel += constrain(want - vel, -ACCEL * dt, ACCEL * dt);
  float next = pos + vel * dt;
  if (fabs(left) < 0.1 || (next - target) * (pos - target) <= 0) {
    if (fabs(vel) <= ACCEL * dt * 2 + 6) {
      pos = target; vel = 0;
      if (target != goal) { pausing = true; pauseFrom = millis(); pos = target + (wantOpen ? 0.06 : -0.06); }
    } else pos = next;
  } else pos = next;
  pos = constrain(pos, ANGLE[0], ANGLE[2]);
  pose();
}

void moveFace() {
  unsigned long now = millis();
  if (now - lastStep < 10) return;
  float dt = min(0.03, (now - lastStep) / 1000.0); lastStep = now;
  if (soft) {                                                // after switching on: short pushes only, because the servo's place is not known
    unsigned long t = now - softFrom;
    if (t > SOFT_MS) { soft = false; if (!powered) on(); }
    else { bool want = t % 100 < 25 + 50 * t / SOFT_MS; if (want && !powered) on(); if (!want && powered) off(); }
    return;
  }
  if (atEnd || !powered) return;
  if (pausing) { if (now - pauseFrom < STYLE[style].pause) return; pausing = false; }
  step(dt);
  if (pos == goal && vel == 0 && !setupMode) {
    atEnd = true; endSince = now;
    EEPROM.update(ADDR_FACE, wantOpen ? OPENED : CLOSED);
  }
}

void atRest() {
  if (!atEnd || setupMode || soft || !ready) return;
  unsigned long t = millis() - endSince;
  if (!wantOpen) { if (restShut && powered && t > 1000) off(); return; }
  if (OPEN_LIMIT_S == 0 || !powered) return;
  if (t > OPEN_LIMIT_S * 1000) { fans(fansOn); go(false); }
  else if (t > (OPEN_LIMIT_S - WARN_S) * 1000) fans((t / 400) % 2);
}

void shortPress() {
  if (setupMode || soft) return;
  if (!ready) { for (byte i = 0; i < 6; i++) { fans(i % 2); delay(150); } fans(fansOn); return; }   // not set up: fans blink, nothing moves
  fans(fansOn);
  if (!powered && !atEnd) { pos = ANGLE[2]; vel = 0; wantOpen = true; goal = pos; atEnd = true; endSince = millis(); soft = true; softFrom = millis(); EEPROM.update(ADDR_FACE, OPENED); return; }
  go(!wantOpen);
}

void button() {
  static bool down = true, used = true, held = false;                      // a button already held at switch-on is ignored
  static unsigned long changed = 0, since = 0;
  static bool raw = true;
  unsigned long now = millis(); bool r = digitalRead(PIN_BUTTON) == LOW;
  if (r != raw) { raw = r; changed = now; }
  if (raw != down && now - changed >= DEBOUNCE_MS) {
    down = raw;
    if (down) { since = now; used = false; } else if (!used) shortPress();
  }
  if (down && !used && now - since >= LONG_PRESS_MS) { used = true; held = !setupMode; if (held) setFans(!fansOn); }
  if (!down) held = false;
  if (held && now - since >= STYLE_PRESS_MS) {               // held on: the fans go back to what they were, the style changes
    held = false; setFans(!fansOn); style = (style + 1) % STYLES; EEPROM.update(ADDR_STYLE, style); blinks = 2 * (style + 1); blinkFrom = now;
  }
}

void blink() {                                               // tells the style: the fans pulse, without stopping anything else
  if (!blinks || millis() - blinkFrom < 260) return;
  blinkFrom = millis(); blinks--; fans(blinks % 2 ? !fansOn : fansOn); if (!blinks) fans(fansOn);
}

void show() {
  for (byte s = 0; s < 2; s++) { Serial.print(s ? F("left  ") : F("right ")); for (byte k = 0; k < 3; k++) { Serial.print(us[s][k]); Serial.print(k < 2 ? F(", ") : F("\n")); } }
  Serial.println(sane() ? F("numbers look right") : F("numbers NOT right yet: they cannot be saved"));
}
void serial() {
  if (!Serial.available()) return;
  char c = Serial.read();
  if (c == '?') { show(); return; }
  if (!setupMode) {
    if (c == 'h') { restShut = !restShut; EEPROM.update(ADDR_REST, restShut ? 1 : 0); if (!restShut && ready && atEnd && !wantOpen && !powered && EEPROM.read(ADDR_FACE) == CLOSED) on(); Serial.println(restShut ? F("servos rest when shut: on") : F("servos rest when shut: off, they hold the face")); return; }
    if (c == 'k') { setupMode = true; soft = false; pos = 0; vel = 0; goal = 0; point = 0; atEnd = false; pausing = false; on(); Serial.println(F("setting up: both servos at closed. r l, c m o, + - > <, s, x")); }
    return;
  }
  if (c == 'r' || c == 'l') picked = c == 'l';
  if (c == 'c') point = 0;
  if (c == 'm') point = 1;
  if (c == 'o') point = 2;
  goal = ANGLE[point];
  int d = c == '+' ? 6 : c == '-' ? -6 : c == '>' ? 22 : c == '<' ? -22 : 0;
  if (d && vel == 0 && pos == goal) { us[picked][point] = constrain(us[picked][point] + d, US_MIN, US_MAX); pose(); show(); }
  if (c == 's' && !sane()) Serial.println(F("not saved: the numbers are not right yet"));
  if ((c == 's' && sane()) || c == 'x') {
    if (c == 's') { store(); Serial.println(F("saved. Switch off and on again before using the button")); }
    off(); ready = false; setupMode = false; atEnd = true; wantOpen = false; vel = 0; pos = 0;   // ready again only after the next switch-on
    EEPROM.update(ADDR_FACE, CLOSED);
  }
}

void setup() {
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  pinMode(PIN_FANS, OUTPUT);
  Serial.begin(115200);
  fansOn = EEPROM.read(ADDR_FANS) != 0; fans(fansOn);
  restShut = EEPROM.read(ADDR_REST) == 1; style = EEPROM.read(ADDR_STYLE); if (style >= STYLES) style = 0;
  ready = load();
  if (!ready) { Serial.println(F("Servos not set up yet. Type k to start.")); return; }
  byte face = EEPROM.read(ADDR_FACE);
  if (face == CLOSED) { soft = true; softFrom = millis(); endSince = softFrom; }        // hold it shut, gently at first
  else atEnd = false;                                                                  // was open or moving: wait for a press, then open
  lastStep = millis();
}
void loop() { button(); serial(); moveFace(); atRest(); blink(); }
