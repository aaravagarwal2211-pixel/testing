> **OLD, kept for history only.** This is about the first design, whose print files the user rejected on 22 December 2026. Use prices, shop links and lessons; do not use its files, sizes or code.

# HUD cosplay helmet: build notes

Cosplay prop only. It gives no impact or ballistic protection.

## Design

| Item | Value |
|---|---|
| Overall size | 249 mm wide, 288 mm deep, 281 mm tall including antenna |
| Wall | 4 mm |
| Opening | four-bar linkage each side, one servo each side |
| Stage 1 | crank 0 to 25 deg: faceplate moves 31 mm forward, 16 mm up, tilts 6 deg |
| Stage 2 | crank 25 to 125 deg: faceplate swings to 88 deg, lowest edge ends about 108 mm above ear level |
| Peak servo load | about 2.6 kg.cm each (solid PETG faceplate, 0.36 kg) |
| Pivots (forward, up from ear canal) | A 37.6, 39.7 · B 61.6, 71.5 · C 38.3, -40.7 · D 63.7, 23.9 mm |

Checked in Fusion at 11 positions from closed to open: no interference between modelled bodies.
The head was checked only in the Python model, as a simplified 58 cm shape with 5 to 8 mm margin.
Nothing has been printed or physically tested.

## Measure before printing

1. **Servos.** Modelled as low-profile 40 x 20 x 26 mm, flange 18 to 20.5 mm above the base,
   flange 54 mm long, holes 47.6 x 10 mm, a 20 mm round 25T horn 2 mm thick, spline and horn
   ending 28.5 mm above the base, horn screws on a 14 mm circle. Real servos differ here. Buy 180-degree metal-gear servos,
   10 kg.cm or more, and compare each number.
2. **Glasses.** The envelope is estimated from a quoted 151.6 mm width. Temple channel is
   9.5 mm wide and 16 mm deep. Fore-aft adjustment is +/-6 mm; height and width need shims
   or a model change.
3. **Head.** Print the lower ring at draft quality first and check fit and eye position.

## Printed parts (PETG or ASA, 256 mm bed)

| Body | Qty | Size (mm) |
|---|---|---|
| Shell_Lower_Ring | 1 | 240 x 208 x 194 |
| Shell_Top_L / R | 1 each | 109 x 250 x 87 (6 mm bed margin) |
| Shell_Brow_Strip | 1 | 218 x 55 x 20 |
| Faceplate | 1 | 222 x 98 x 193 |
| Bracket_L / R, Crank_Link_L / R, Follower_Link_L / R | 1 each | print flat, 100% infill |
| Temple_Carriage_L / R | 1 each | |
| Electronics_Tray | 1 | |
| Visor_Lens | 1 | clear resin, or thermoform tinted PETG over a printed buck |

Solid volumes give about 0.9 kg for the fixed shell and 0.36 kg for the faceplate. Expect
roughly 1.5 kg or more assembled. Join the fixed pieces with glue and short lengths of
1.75 mm filament in the alignment holes.

## Hardware

- 2 low-profile servos (above), 2 round 25T horns
- Arduino Nano, 6 V / 5 A UBEC, protected 2S battery pack up to 75 x 38 x 20 mm, inline fuse, power switch
- 12 mm momentary push button (mounts recessed in the right ear pod)
- Pivot B: 2 x 4 mm shoulder screws with M3 thread, M3 heat-set inserts
- Pivot D: 2 x 4 mm barrel (Chicago) screws, inner head no thicker than 1.8 mm
- Pivot C: 2 x 4 mm pull pins with ring heads, ending flush with the inner face of the crank
- Bracket to faceplate: 4 x M3 x 12; carriages and tray: 8 x M3 with inserts
- Servo flanges: 8 x M2 self-tapping; nylon washers at the pivots

## Wiring

- Battery to switch and fuse, then to the UBEC and to Nano VIN
- UBEC 6 V to both servo red wires; all grounds joined
- Right servo signal D9, left D10; button between D2 and GND
- Glasses USB-C runs from the left temple through the clip and out under the back of the neck

## Calibration (do this before linking the faceplate)

1. Unscrew both crank links from their horns.
2. Upload the sketch, press the button twice, and note where each servo rests when closed.
3. Fit each crank with the faceplate closed. Adjust `*_CLOSED` until neither servo buzzes.
4. Set `*_OPEN` to `*_CLOSED` plus or minus 1390, test in small steps, and match left to right.
5. If a servo turns the wrong way, move its `*_OPEN` to the other side of `*_CLOSED`.

## Safety

- The linkage is exposed at the temples and can pinch fingers or catch hair.
- Manual release: pull both ringed pins at pivot C, then lift the faceplate off your face by hand.
  Test that the pins stay in while moving and still pull out easily.
- Do the first 20 cycles with the helmet on a stand, not on your head.
- Vents are the only airflow. Add a small fan if the visor fogs.

## Fusion

- Drive the motion with joint `A_Servo_R` (limits 0 to -124.8 deg). Move it gradually: a large
  jump can make the solver flip to the mirror-image linkage position. Use undo if it does.
- Bodies named `REF_*` are stand-ins (glasses, servos, electronics) and are not printed.
- The model is script-generated direct bodies and sketches, not a parametric history. To change
  dimensions, edit `fusion/geom.py` or `fusion/build.py` and run `build.py` in an empty design.
  If you move the shell or pivots, re-run `solve.py` checks first.
