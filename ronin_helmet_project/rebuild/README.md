# Ronin helmet: build guide

**Costume and display only. This is not protective headgear.**
Original helmet shape: "Devtac Ronin Respirator Helmet" by Just/SDA, CC-BY. Keep that credit if you share the files.

**Nothing in this set has been printed yet.** It has been checked on a computer only. That is why you print small test pieces first.

## 1. What to print first

| Order | Print | Why | Go on when |
|---|---|---|---|
| 1 | `00_JOINT_TEST_print_first` | shows how tight your printer makes the pins and joints | the pin pushes in by hand and the halves close flat |
| 2 | One side of the drive: `Servo_Frame_Left`, `Servo_Plate_Left`, `Servo_Arm_Left`, `Push_Rod`, `Crank_Left`, `Crank_Cap` (about 26 g, 1 h 15) | checks your real servo, horn and screws before the big parts | the servo fits its plate, the arm screws to your horn, and the rod turns freely on both screws |
| 3 | `Side_Left` | the tallest and riskiest big part; lets you try the drive in place | the crank turns freely in its hole |
| 4 | Everything else | | |

**Test the servos before step 2.** Upload the code, type `k`, then `o`: each servo must turn at least 125 degrees from `c`. Many MG995 do about 180, some less. If yours stops short, do not print the drive; tell Claude the angle, so the drive can be recalculated.

## 2. Print settings

PLA, 0.4 mm nozzle, 0.2 mm layers. Do not turn the parts: every file already lies the right way.

| | Shell parts | Drive and links |
|---|---|---|
| Which | everything not in the next column | links, cranks, crank caps, push rods, servo arms, plates and frames, rails, strap anchors |
| Walls | 3 | 5 |
| Infill | 15 % | 100 % |
| Supports | tree (auto), **"Support critical regions only" ON** | the same |
| Brim | **8 mm outer brim** on both Sides, Jaw, Rear and Crowns | none needed |

The Sides stand 205 mm high on a small foot. Clean the bed, use the brim, and slow the outer wall down to about 100 mm/s for them.

`_x2`, `_x10`, `_x34` in a file name is how many to print.

## 3. Parts

Grams and times are the slicer's estimate for **one** piece, supports included.

| Part | Print | Size, mm | Supports | Filament | Time |
|---|---|---|---|---|---|
| **00 JOINT TEST print first** | 1 | 77 x 20 x 30 | 0.1 g | 4.3 g | 21 min |
| Jaw | 1 | 241 x 171 x 170 | 1.4 g | 217 g | 5 h 53 |
| Rear | 1 | 227 x 85 x 144 | 7.8 g | 148 g | 3 h 57 |
| Side, left and right | 1 + 1 | 127 x 184 x 205 | 7.8 g | 139 g | 4 h 55 |
| Crown, left and right | 1 + 1 | 203 x 44 x 108 | none | 73 g | 2 h 23 |
| Nape | 1 | 216 x 78 x 49 | none | 43 g | 1 h 41 |
| Brow | 1 | 233 x 78 x 46 | 1.6 g | 34 g | 1 h 19 |
| Mount, left and right | 1 + 1 | 60 x 90 x 61 | 1.0 g | 17 g | 58 min |
| Servo Frame, left and right | 1 + 1 | 72 x 60 x 34 | 0.6 g | 16 g | 41 min |
| Pod, left and right | 1 + 1 | 19 x 63 x 52 | 0.2 g | 11 g | 39 min |
| Electronics Tray | 1 | 37 x 48 x 10 | none | 5.9 g | 16 min |
| Rail | 2 | 76 x 26 x 8 | none | 5.8 g | 15 min |
| Servo Plate, left and right | 1 + 1 | 68 x 60 x 8 | none | 5.1 g | 15 min |
| Strap Anchor, left and right | 1 + 1 | 16 x 25 x 30 | none | 4.6 g | 22 min |
| Fan Seat, left and right | 1 + 1 | 37 x 37 x 10 | none | 4.4 g | 11 min |
| Link Servo | 2 | 53 x 76 x 6 | 0.9 g | 3.6 g | 12 min |
| Glasses Guide | 2 | 24 x 21 x 15 | none | 3.2 g | 12 min |
| Crank, left and right | 1 + 1 | 28 x 29 x 6 | none | 2.3 g | 7 min |
| Push Rod | 2 | 15 x 62 x 7 | none | 1.9 g | 6 min |
| Link Guide, left and right | 1 + 1 | 45 x 57 x 3 | none | 1.8 g | 5 min |
| Servo Arm, left and right | 1 + 1 | 26 x 28 x 3 | none | 1.3 g | 4 min |
| Tab, left and right | 1 + 1 | 12 x 19 x 21 | none | 1.3 g | 10 min |
| Cable Clip | 10 | 11 x 9 x 8 | none | 0.5 g | 5 min |
| Crank Cap | 2 | 25 x 25 x 1 | none | 0.3 g | 1 min |
| Pin | 34 | 4 x 9 x 3 | 0.1 g | 0.2 g | 2 min |
| Pocket Box | 1 | 103 x 83 x 27 | none | 47 g | 1 h 31 |
| Pocket Box Lid | 1 | 103 x 83 x 4 | none | 17 g | 40 min |
| Glasses Guide Wide (only for 59 to 60 cm heads) | 2 | 21 x 21 x 15 | none | 2.9 g | 12 min |

**Helmet in total: 1041 g, of that 34 g supports, about 38 hours.** The times are for the Kobra 3 V2 profile, since no Kobra 4 profile is public for Linux; your slicer will show slightly different ones. All figures use 3 walls and 15 % infill everywhere; printing the drive parts solid, as advised above, adds about 30 g and 1 hour.

### Old against new

| Same slicer, same settings | Old | New |
|---|---|---|
| Filament | 1025 g | 1041 g |
| Of that supports | 35 g | 34 g |
| Print time | 36.6 h | 38.1 h |
| Print files | 33 | 36 |
| Pieces in the helmet, with pins | 73 | 83 |
| Pocket box (new, not in the figures above) | did not exist | 64 g, 2.2 h |

## 4. Shopping list

Nothing has been ordered. Prices are from Robu.in on 2 December 2026 and may have changed. Parts without a price are cheap hardware-shop items.

| Part | How many | Rs | Note |
|---|---|---|---|
| Servo MG995 or MG996R, **180 degree** type | 2 | 738 | not the "360 degree" version: it cannot hold a position |
| Arduino Nano V3 (CH340) and pin headers | 1 | 244 | |
| XL4015 5 A regulator with display | 1 | 259 | set it to 5.2 V before connecting anything |
| 2S LiPo battery, 1300 mAh | 1 | 1,181 | up to 76 x 36 x 20 mm fits the pocket box |
| LiPo balance charger (B3) | 1 | 349 | |
| **New:** LiPo low-voltage alarm | 1 | | plugs on the white connector; a LiPo dies if drained too far |
| Fan 30 x 30 x 10 mm, 5 V | 2 | 138 | |
| Push button, 12 mm | 1 | 19 | |
| Fan switch IRLZ44N | 1 | 38 | |
| Resistor 10 kohm | 1 | 11 | pack |
| **New:** capacitor 1000 uF, 10 V or more | 1 | | stops the Arduino from restarting when both servos start |
| Round rocker switch, 10 A, 20 mm hole | 1 | 16 | |
| Fuse holder and 5 A fuse | 1 + 2 | 50 | |
| 20 AWG wire, red and black | 2 m each | 160 | |
| **New:** XT30 plug pair, small 2-pin plug pair | 1 + 1 | | |
| Jumper wires | 1 pack | 49 | |
| **New:** black EVA foam, 10 mm, about 50 x 50 cm; soft foam, 10 mm, about 30 x 30 cm | 1 each | | a yoga mat works for the EVA |
| **New:** webbing 20 mm, about 60 cm, with a 20 mm side-release buckle | 1 | | chin strap |
| **New:** cable ties 2.5 to 3 mm | 10 | | |
| **New:** super glue gel or 2-part epoxy, contact glue for foam, thread lock | 1 each | | |

**Do not buy** the heat-set inserts, the magnets or the socket-head screw kit from the old cart: this design does not use them.

| Screws and nuts | How many | Where |
|---|---|---|
| M3 x 6 countersunk | 6 | servo link to face 2, push rods 4 |
| M3 x 8 countersunk | 2 | guide link to face |
| M3 x 10 countersunk | 20 | servo link to crank 8, servo plate to frame 8, pocket box lid 4 |
| M3 x 12 countersunk | 2 | guide link to side |
| M3 x 8 pan head | 5 | rails 4, fan switch 1 |
| M3 x 12 pan head | 12 | servos to plates 8, ear pods 4 |
| M3 x 14 pan head | 8 | fans; or stick the fans on with foam tape |
| M3 plain nut, 2.4 mm | 8 | servo links 2, guide links 2, cranks 2, servo arms 2 |
| M3 lock nut | 2 | guide link to side, inside the helmet |
| M3 washer, 0.5 mm | 6 | under the links at the face and at the side |

Buy a few spares. The screws that came with the servo horns fix the horns.

## 5. Putting it together

![Exploded view](exploded.png)

**A. Shell**

1. Dry-fit everything with the loose pins first. No glue yet.
2. Glue the fan seats into the crown halves while they lie open. Then glue the two crown halves together.
3. Glue a servo frame, a glasses guide and a strap anchor into each side. Frames and guides sit on pins. The strap anchor goes at the bottom of the lobe behind the ear, loop downwards.
4. Glue the electronics tray inside the **right** side, in front of the ear, open end down.
5. Glue left side, right side, rear and nape together, then the crown on top, then the forehead mount halves.
6. Glue brow to jaw. That is the face that opens.
7. Ear pods: glue the pod tab under the pod with an 8 mm piece of filament as a pin. Screw the rail on from inside the pod.
8. Sand and paint now (section 8), before any moving part goes in. Keep paint off the crank holes.

**B. Drive, one side at a time**

9. On the table: screw the servo to its plate. Join rod and servo arm (M3 x 6 and nut). **This screw cannot be reached later.** Tighten until the rod has no play but still swings by its own weight.
10. Set the servo to "closed" with the code (section 7), then screw horn and arm on so that the arm points as in the left picture below (left side of the helmet, seen from inside; the right side is a mirror image). The horn has teeth, so you will not hit it exactly; the last few degrees are set in the code.

![Drive positions](drive_positions.png)

11. From inside the helmet, push the crank through its round hole. Outside, lay the crank cap on it and screw the servo link on with 4 screws. It must turn freely.
12. Screw the guide link to the side (M3 x 12, washer, lock nut inside). It goes **under** the step of the servo link.
13. Slide the servo with plate, arm and rod into the frame from inside and fix the plate with 4 screws.
14. Fit the face: guide link first, from inside. Then push the face forward by hand until the cranks have turned about 40 degrees. Only there can you reach the last screw, from the servo link to the face.
15. Move the face by hand from shut to open. It must not rub anywhere.
16. Set up both servos with the rods still loose (section 7). Then screw the rods to the cranks and check all three positions again.
17. Screw the ear pods on from inside, **before** the Nano goes into its tray.

Put a drop of thread lock on the four nuts at the face. Keep it off the plastic: it can crack PLA.

**C. Wires**

18. Clip the cables down with the 10 glued cable clips, along these routes:
    - Left servo: up the left side, over the crown **behind** the fans, down the right side to the tray. 4 clips.
    - Right servo and fans: straight down to the tray. 2 clips.
    - Button: along the rear edge of the right side to the tray. 1 clip.
    - Power: from the tray back along the right side, out at the bottom of the right lobe. 1 clip. Tie a knot or cable tie inside, so a tug pulls on the shell and not on the solder.
    - XREAL cable: from the end of the **left** temple down the left lobe. 2 clips. Leave a loop of about 10 cm, so the helmet can come off without pulling the glasses.
19. Keep every wire at least 10 mm away from the round cranks and the arms next to the servos. Open and shut the face by hand and watch the wires.

## 6. Wiring

![Wiring diagram](../docs/wiring.png)

1. Set the regulator to 5.2 V with nothing connected to its output. Use its display, better a multimeter.
2. Solder and check plus against ground with a multimeter: no beep. Then connect the battery.
3. **Pull the small plug in the Nano's 5V wire whenever the USB cable is in.** Otherwise the computer feeds the servos.
4. Battery, fuse, switch and regulator go in the pocket box. Never charge or store the LiPo in the helmet.

## 7. Setting up the servos and using the helmet

Open `ronin_helmet_rebuild/ronin_helmet_rebuild.ino` in the Arduino IDE, board "Arduino Nano", and upload. If it fails, pick "ATmega328P (Old Bootloader)". Open the Serial Monitor at 115200.

| Type | What happens |
|---|---|
| `k` | start the set-up, both servos go to closed |
| `r` / `l` | pick the wearer's right / left servo |
| `c` `m` `o` | go to closed / end of push / open |
| `+` `-` `>` `<` | turn the picked servo a little / more |
| `s` / `x` | save / leave without saving |
| `h` | "rest when shut" on or off |

The face does not move by the button until this set-up has been saved. Both sides must reach shut, 33 degrees and open **together**. Three degrees of difference between the servos sets the front corners of the open face about 4 mm apart, and about 1 mm when shut.

**"Rest when shut":** switch the battery off with the face shut and shake the helmet. If the face stays shut, type `h`: the servos then switch off after closing and stay cool and silent. If it falls open, leave `h` off.

| Button | Does |
|---|---|
| Short press | open or close; while moving: turn round |
| Hold 0.8 s | fans on or off |
| Keep holding, 3 s | next opening style: two steps, slow and heavy, mechanical notches, quick sweep. The fans pulse 1 to 4 times |

- Put the helmet on and take it off with the face **open**. First power-ups with the helmet off your head, fingers out of the way.
- The face closes by itself after 5 minutes open, to keep the servos from cooking the plastic.
- Never leave it in a hot car: PLA goes soft at 55 to 60 C.

## 8. Cushions, chin strap, finish

**Cushions.** Cut the pads with `docs/foam_templates.pdf` (print at 100 %, check the 50 mm line). Stack 10 mm EVA for the thickness and finish with one layer of soft foam on the head side.

| Pad | Size, mm | How many | 54 cm head | 56 cm | 58 cm | 60 cm |
|---|---|---|---|---|---|---|
| Forehead | 80 x 35 | 1 | 53 | 49 | 45 | 42 |
| Top, in front of the fans | 36 x 50 | 1 | 50 | 46 | 44 | 42 |
| Top, behind the fans | 90 x 40 | 1 | 42 | 40 | 37 | 35 |
| Back | 110 x 55 | 1 | 26 | 22 | 18 | 15 |
| Nape | 100 x 35 | 1 | 27 | 22 | 18 | 14 |
| Side, behind the ear, above | 45 x 55 | 2 | 40 | 36 | 33 | 29 |

These are the free depths in millimetres from a smooth, average head to the shell. Hair takes some of it. Start one layer thinner and add.

- **The two top pads set your eye height, so fit them first.** Your eyes should look straight out of the middle of the openings, 20 to 30 mm above your ear canals. Too low: add foam on top.
- The servos sit at the temples and are the tightest place: about 6 mm free for a 56 cm head, 3 mm for 58 cm and almost nothing for 60 cm. Stick 2 mm felt on their lower corners, no thick foam.
- 60 cm heads: print `Glasses_Guide_Wide_x2` instead of `Glasses_Guide_x2`. It is snug; I cannot promise it is comfortable.

**Chin strap.** Thread 20 mm webbing through the two loops, fold it back and sew it, buckle on one side. The strap keeps the helmet from tipping when the face opens and its weight moves forward.

**Finish.** Sand 120, 240, 400. Fill the seams with spot putty. Two coats of filler primer, sand 400 wet, then colour and matt clear coat. Mask the rails, crank holes and the inside of the ear openings. Paint the inside matt black: then the tray and the servos disappear behind the eye openings.

## 9. If something does not fit

All sizes are in `SIZES` at the top of `ronin_helmet.py`. Pins too tight: `python3 checks/build.py --trial loose --set JOINT_CLEARANCE=0.25` writes new files to `trials/loose/print_parts`. Servo sizes: `BIG_...`; horn: `HORN_...`. Only the small parts change for a different servo, not the shell.
