# Ronin helmet, rebuilt for the Anycubic Kobra 4

Costume and display use only. This is not protective headgear.
Original helmet shape: CC-BY, Just/SDA. Keep that credit if you share the files.

## Files

| What | Where |
|---|---|
| Parts, one STL each, in mm, already turned the right way up | `print_parts/` |
| Only if you use flat (26 mm deep) servos | `print_parts/only_for_low_profile_servos/` |
| Joint test: print this first | `print_parts/00_JOINT_TEST_print_first.stl` |
| Editable source (all sizes are in `SIZES` at the top) | `ronin_helmet.py`, `ronin_parts.py`, `ronin_surface.npz` |
| Servo code for the new linkage | `ronin_helmet_rebuild/ronin_helmet_rebuild.ino` |
| Pictures | `front_side_back.png`, `exploded.png`, `print_positions.png` |

`_x2`, `_x3`, `_x34` in a file name is how many to print.

## Print settings

PLA, 0.4 mm nozzle, 0.2 mm layers, **3 walls**, 15 % infill. Do not rotate the parts.
Supports: tree (auto), with **"Support critical regions only" switched on**. The slicer then holds up only the spots that
would start in mid-air. With it off, the whole set needs about 120 g more, mostly tall trees inside the shells.
This has been sliced but not printed. If the first big part droops on the inside, switch it off for the rest.
Use a 5 mm brim on the jaw, sides, rear, crown and forehead mount: they are tall and stand on a thin wall.
Print the links, cranks, crank caps, push rods, servo arms, servo plates and rails with 100 % infill.
Tall parts need a clean bed: the sides stand 205 mm high on 7 cm2.

## Parts

Grams and times are the slicer's estimate for **one** piece, supports included.

| Part | Print | Size, mm | Stands on | Supports | Filament | Time |
|---|---|---|---|---|---|---|
| **Joint test (first)** | 1 | 77 x 20 x 30 | cut faces | 0.1 g | 4 g | 23 min |
| Jaw | 1 | 241 x 171 x 170 | its top cut, upside down | 1 g | 218 g | 8 h 05 |
| Brow | 1 | 233 x 78 x 46 | its bottom cut | 2 g | 34 g | 1 h 58 |
| Side, left and right | 1 + 1 | 127 x 184 x 205 | its top cut, upside down | 8.5 g | 140 g | 6 h 44 |
| Rear | 1 | 227 x 85 x 144 | its bottom cut | 8.5 g | 150 g | 5 h 07 |
| Crown, left and right | 1 + 1 | 203 x 44 x 108 | the centre cut | none | 73 g | 3 h 12 |
| Nape | 1 | 216 x 78 x 49 | its top cut, upside down | none | 42 g | 1 h 59 |
| Forehead mount, left and right | 1 + 1 | 60 x 90 x 61 | the centre cut | 1 g | 17 g | 1 h 13 |
| Ear pod, left and right | 1 + 1 | 19 x 63 x 52 | its bottom cut | 0.2 g | 11 g | 44 min |
| Pod tab, left and right | 1 + 1 | 12 x 19 x 21 | its top cut, upside down | none | 1 g | 11 min |
| Rail | 2 | 76 x 26 x 8 | flat | none | 6 g | 16 min |
| Servo link | 2 | 53 x 76 x 6 | flat, step upwards | 0.9 g | 4 g | 15 min |
| Guide link, left and right | 1 + 1 | 45 x 57 x 3 | flat | none | 2 g | 5 min |
| Crank, left and right | 1 + 1 | 28 x 33 x 7 | flat | none | 3 g | 10 min |
| Crank cap | 2 | 25 x 25 x 0.6 | flat | none | 0.3 g | 2 min |
| Push rod | 2 | 14 x 60 x 4 | flat | none | 2 g | 5 min |
| Servo arm, left and right | 1 + 1 | 28 x 33 x 4 | flat | none | 2 g | 7 min |
| Servo plate, left and right | 1 + 1 | 69 x 52 x 8 | flat | none | 5 g | 17 min |
| Servo frame, left and right | 1 + 1 | 75 x 52 x 36 | flat | 0.8 g | 16 g | 51 min |
| Fan seat, left and right | 1 + 1 | 37 x 37 x 10 | flat | none | 4 g | 13 min |
| Glasses guide | 2 | 24 x 21 x 15 | flat | none | 3 g | 13 min |
| Cable clip | 3 | 11 x 9 x 8 | flat | none | 0.5 g | 5 min |
| Pin | 34 | 4 x 9 x 3 | flat side | 0.1 g | 0.2 g | 2 min |

| Whole helmet, same settings | Filament | Of that supports | Print time |
|---|---|---|---|
| New | 1,035 g | 36 g | about 48 h |
| Old | 1,176 g | 90 g | about 51 h |

The old front shell does not fit the Kobra 4 in one piece, so the old figure uses its two backup halves.

## Parts to buy, and the sizes used

Measure your own before printing the servo arms, plates and frames. Change `SIZES` if they differ.

| Part | Size used, and where it comes from |
|---|---|
| 2 servos, MG995 or MG996R | MG995 drawing: body 40 x 20 mm, 28 mm from bottom to ears, 47.2 mm to the top of the horn, ear holes 49.5 x 10 mm apart |
| Servo horn | any round or cross horn with screws on a 13 to 18 mm circle |
| 2 fans, 3010 | 30 x 30 x 10 mm, holes 24 mm apart |
| Button | 12.2 mm hole behind the right ear (`BUTTON_D=0` leaves it out) |
| Arduino Nano | fits inside the left side, above the ear, on foam tape: 52 x 24 x 14 mm is free there |
| Battery, 5 V regulator, switch, fuse | do not fit in the helmet. Carry them in a pocket |
| 2 or 4 magnets, 6 x 3 mm (optional) | hole in each servo link and behind it in the side: they help hold the face shut |

| Screws, both sides together | Where |
|---|---|
| 2 M3 x 6 countersunk + 2 plain nuts | servo link to face |
| 2 M3 x 8 countersunk + 2 plain nuts | guide link to face |
| 2 M3 x 12 countersunk + 2 lock nuts | guide link to side, nut inside the helmet |
| 8 M3 x 10 countersunk | servo link to crank |
| 4 M3 x 8 countersunk + 2 plain nuts | push rod: into the crank, and through the servo arm |
| 8 M3 x 10 countersunk | servo plate to frame |
| 8 M3 x 12 | servo ears to plate |

**Lock nuts are too thick for the two pivots on the face.** Use plain M3 nuts (2.4 mm) there with a drop of thread lock,
and keep thread lock off the plastic.

## Changing a size

    pip install numpy scipy manifold3d
    python3 ronin_parts.py --set JOINT_CLEARANCE=0.25

It takes 4 to 8 minutes and writes new files to `print_parts/`. The two `Servo_Tray` files it writes there are the ones
for low-profile servos: skip them if you use MG995 or MG996R servos.

## Putting it together

1. Dry-fit with the loose pins. If they are tight in the joint test, set `JOINT_CLEARANCE=0.25` and run again.
2. Glue the two crown halves. Glue left side, right side, rear and nape together, then the crown on top.
3. Glue the forehead mount halves on. Glue brow to jaw: that is the face that opens.
4. Glue the servo frames, glasses guides, fan seats and cable clips inside. The guides and frames sit on pins.
5. Glue each pod tab under its pod with an 8 mm cut of filament as the pin. Screw the rails on from inside the pods (M3)
   with a little glue, since the front hole of the rail has nothing behind it.
6. On the table: screw each push rod to its servo arm (the screw head ends up against the wall, so you cannot reach it
   later). Bolt each servo to its plate.
7. Upload `ronin_helmet_rebuild.ino`, open the Serial Monitor at 115200 and type `k`: both servos go to "closed".
   Now put the horns on, screw the arms to them, and screw the plates to the frames. The text at the top of the code
   explains the other letters. Nothing moves with the button until this set-up is saved.
8. Push the crank through the round hole from inside, lay the cap on it outside, and screw the servo link on top.
   It must turn freely. Fit the guide link **under** the step of the servo link.
9. Fit the face to both links. Move it by hand from shut to open and back: it must not touch anything.
10. Screw the push rods to the cranks from inside, check closed, 33 degrees and open once more with `k`, and save.
    Then screw the pods on from inside. Do the first power-ups with the helmet off your head.

**Do not use the older code**: it turns the servos 115 degrees and this linkage stops at 101.

## Using it

- Short press: open or close. A press while it moves turns it round. Long press: fans on or off.
- The face closes by itself after 5 minutes open, so the servos do not overheat the PLA. The fans pulse for the last
  30 seconds as a warning. Change `OPEN_LIMIT_S` in the code (0 = never).
- Put the helmet on and take it off with the face open.
- Do not leave it in a hot car: PLA goes soft at about 55 to 60 C.
