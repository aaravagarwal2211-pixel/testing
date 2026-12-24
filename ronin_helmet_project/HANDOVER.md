# HANDOVER: Ronin HUD helmet

Written 23 December 2026, **brought up to date 24 December 2026** (new drive, new small parts, build guide), for an AI that has never seen this project. You were given two files: this one and
`ronin_helmet_project.zip`. Together they hold everything. You need nothing from the old chat.

The user's prompt will be close to this: *"continue the project here, find every single mistake and opportunities to improve
the present product, give me a better product"*. **They do not want to explain anything again.** Section 1 says what that
prompt means and how to start. Do not ask for facts that are in here.

**Contents:** 1 What to do · 2 The product in one page · 3 Rules and approvals · 4 Where everything is · 5 Build, check, slice ·
6 Dimensions and mechanism · 7 Parts and printing · 8 Electronics and code · 9 What has been tested, with results ·
10 Known weak points and ideas, ranked · 11 Tried and rejected · 12 History · 13 Working with this user ·
Appendix A: README (part table, screws, assembly) · Appendix B: everything the user wrote, word for word

---

## 1. What to do

**The task:** find what is still wrong with this helmet, fix it, improve it, and hand over a better set of print files, source,
code and instructions. Do the work; do not only write a list. Do not start over: the outside shape is approved (section 3).

**First ten minutes:**

1. Unzip `ronin_helmet_project.zip` into a normal folder that will still be there tomorrow, not a temporary one.
2. `python3 -m pip install -r requirements.txt` (numpy, scipy, manifold3d, pillow; Python 3.9 or newer).
3. `python3 setup_project.py` unpacks the 42 print files into `rebuild/print_parts/` and checks each one.
4. `python3 checks/run_all.py quick` (about 1 minute). It must end with "stopped with an error: none" and "Overlapping parts: none".
5. Look at `rebuild/front_side_back.png`, `rebuild/exploded.png` and `reference/original_vs_rebuilt.jpg`. Then read
   `rebuild/ronin_helmet.py` and `rebuild/ronin_parts.py`.

If packages cannot be installed where you are, setup still unpacks the print files with numpy alone, but you cannot rebuild
or check. Say so to the user plainly instead of guessing at results.

**Then, in this order:**

1. **Audit it yourself.** Section 10 lists the weak points already known. Treat it as a start, not as the whole answer: the
   checks here only find what they were written to look for (section 9 says what they cannot see). Go through every request in
   Appendix B and confirm the product does it.
2. **Fix what stops it working first**, then what makes it hard to print or assemble, then comfort, then extras.
3. **Try changes as a trial build** (section 5), check them, and only then change the real source.
4. **After the last change** run the full checks and the slicer on the final files, not on an earlier build.
5. **Deliver** in the way section 13 describes.

**You may decide without asking:** anything inside the helmet, joints, clearances, pins, screws, print direction, supports,
the drive, the code, new small parts such as pads or holders.
**Ask first:** a visible change to the outside, dropping a feature from section 2, buying anything, a new material or printer.

---

## 2. The product in one page

A wearable costume helmet, 3D printed in PLA, styled on the Devtac Ronin with Cyberpunk 2077 influence. Wearer: 6 ft (183 cm), 68 kg, slim.
**Costume and display use only. It is not protective headgear.** Say so wherever the files are shared.

What it must do (all of these were asked for by the user):

| Feature | State today |
|---|---|
| Devtac Ronin look, sleek, not bulky, not toy-like | Done, shape approved 22 December |
| **The whole face opens**: it pushes forward, then lifts. Two servos, one button | Designed and simulated, never built |
| XREAL One glasses (not the Pro) stay on the wearer's face when the helmet opens. The helmet has **no lens** in front of them | Openings and temple guides are there. Real glasses never measured or tried |
| Glasses cable runs down to a pocket | Ten cable clips, routes described in the build guide; no wire has been modelled |
| Side rails that really hold clip-on flashlights | Rails printed separately, screwed on. Load never tested |
| Two small fans at the top, with vents | Fan seats and slots are there |
| **Designed cushioning** | Foam plan with thickness per head size (`checks/cushions.py`) and cutting templates (`docs/foam_templates.pdf`). Never tried on a head |
| One size fits most, "not obnoxiously huge" | 54 to 58 cm heads. 60 cm needs `Glasses_Guide_Wide` and is snug: 0.5 mm at the servos |
| Smooth, clean, easy to print on a Kobra 4 | 40 files, sliced; nothing printed yet |
| Chin strap, place for the electronics, pocket box, wiring diagram | New on 24 December, never printed |

**State:** complete set of files, every simulated check passes, **nothing from this set has been printed**, and the code has
never run on a real Arduino. Servos, horns, fans and glasses have not been measured. Nothing has been ordered as far as I know.

---

## 3. Rules and approvals

**Approved, do not reopen:**

- **The outside shape** ("Approve the shape", 22 December). It copies the original Ronin surface on purpose. Three restyled versions
  were rejected before it: too bulky, too much like a toy, too flat. `checks/visible.py` tells you if the outside has changed.
- 272 wide x 300 long x 316 tall mm is the **maximum** outside size. Now 261.3 x 299.6 x 315.6, so length and height are full.
- Long original mouthpiece. Simplified forehead mount as a separate part, without fake bolts.
- Source is a Python script with all sizes at the top, not Fusion 360.
- PLA on the Anycubic Kobra 4. The user also owns a Bambu H2 (model not said) and a P2S, but said only the Kobra with PLA
  can be used for now.

**The user's design rules** (22 December, full text in Appendix B):

- Build volume 260 x 260 x 260 mm, 0.4 mm nozzle; every part within 250 mm on each axis.
- Rounded outer edges and inside corners. No knife edges or spikes. 45 degree chamfer, not a fillet, on edges touching the bed.
- Hollow shell with 2.4 to 3 mm walls. No solid blocks.
- Overhangs within 45 degrees of vertical. If impossible, change the split or the print direction before adding supports.
- No surface texture, no tiny engraving, no visible facets.
- Parts with a flat bed face that glue together, seams hidden along design lines, pins or keys with 0.2 mm clearance per side.
- Every part a watertight, manifold solid.
- Do not patch the old meshes.
- Deliver: one STL per part in print orientation, editable source, a joint test piece, and a table of size, direction, supports
  and filament compared with the old model. Show front, side, back and exploded views. Say what could not be checked.

**Never:**

- Propose a fixed or detachable chin, or a visor-only opening. It was built once and rejected ("this is stupid ngl").
- Put a lens or cover in front of the glasses.
- Ask the user for their head measurements, or propose a head-size ring. Design from standard head sizes.
- Use geometry from the Cosplus helmet (MakerWorld 3666845). Its licence forbids commercial use and use on other sites.
- Use anything from the old print folders or the old Arduino code. The old code turns 115 degrees; this linkage stops at 101.
- Claim it protects the wearer.

**Credit that must stay:** outer surface from "Devtac Ronin Respirator Helmet" by Just/SDA (sketchfab.com/j87872776), CC-BY-4.0,
https://sketchfab.com/3d-models/devtac-ronin-respirator-helmet-8d7f944f214e45ef94269fe21f24b16e . Changes made: scaled, new walls,
edges rounded, cut into parts, mechanism, vents and rails added.

**Later, not now:** the user wants to grow this into a search-and-rescue or defence helmet (thermal and night cameras, own HUD, local AI,
communications, real protection). On 7 December they said to stay with the costume plan. Do not design for it unless asked. If it comes up:
an X-ray source on a helmet would irradiate people, and printed PLA is not head protection.

---

## 4. Where everything is

Everything needed is inside the zip. The project folder is wherever you unzip it.

| Path in the zip | What it is |
|---|---|
| `HANDOVER.md` | This file |
| `setup_project.py`, `requirements.txt` | First step after unzipping |
| `rebuild/ronin_helmet.py` | Source, part 1: **all sizes (`SIZES`)**, outside shape, walls, moving gap, rails |
| `rebuild/ronin_parts.py` | Source, part 2: cuts, pins, print aids, links, drive, servo mounts, small parts, STL writing. **Run this one to build** |
| `rebuild/ronin_surface.npz` | The original outer surface the source reads |
| `rebuild/print_parts/` | The 42 STLs. Appears after `setup_project.py` |
| `rebuild/print_parts/only_for_low_profile_servos/` | 2 trays, only for flat servos 26 mm deep |
| `rebuild/ronin_helmet_rebuild/ronin_helmet_rebuild.ino` | Arduino code |
| `rebuild/README.md` | For the user: the build guide |
| `rebuild/MORNING_REPORT.md` | What was found and fixed on 23 December (older) |
| `rebuild/ronin_extras.py` | Source, part 3: strap anchors, electronics tray, wide glasses guide, pocket box |
| `docs/` | Build guide (template, PDF), wiring diagram, foam templates and the scripts that make them |
| `CHANGES.md` | What was wrong and what changed on 24 December |
| `rebuild/*.png` | Current pictures |
| `checks/` | All tests, `run_all.py` to run them, `build.py` to rebuild |
| `checks/results_delivered/` | The answers for the delivered files. Compare yours with these |
| `checks/approved_shape.bin` | The outside the user approved, for `visible.py` |
| `packed/` | The STLs in compressed form, with fingerprints |
| `reference/` | The user's two example pictures, original against rebuilt, the first design, servo sizes with sources |
| `history/USER_MESSAGES.md`, `history/working_notes.md` | Every user message; my notes and the log of the last two days |
| `history/old_design_notes/` | Notes on the first design, each marked OLD. Still useful for shop links and lessons |

**On the user's Mac** (only if you are working there; nothing below is required):

- `~/Downloads/devtac_ronin_respirator_helmet.zip`: the original download the shape comes from.
- `~/Downloads/Helmet (1).3mf` and copies: the Cosplus model, looked at and not used.
- `~/Downloads/Eye_Mask_XREAL_*.stl`, `XREAL_One_ghost_*.stl` and the `Hud_Project` folder were not made in this chat and look like another project of
  the user's. Do not change them. The "ghost" files may be a rough shape of the glasses: ask before relying on them.
- The first version of this project sits in a folder the app made for the old chat. It goes away if that chat is deleted. It holds only
  old designs that are not in the zip: `print*/`, `fusion/`, `nusa/`, `animations/`, `firmware/`. You do not need them.
- A Fusion 360 document of the first design exists too. Do not use or save it.
- Slicers installed: Anycubic Slicer Next (has the Kobra 4 profile), OrcaSlicer, Bambu Studio.

---

## 5. Build, check, slice

```
python3 setup_project.py                    # unpack and verify the delivered STLs (--force puts them back later)
python3 checks/run_all.py quick             # the checks that find most mistakes, about 1 minute
python3 checks/run_all.py                   # everything except slicing, about 2 to 5 minutes
python3 checks/run_all.py slice             # slicing, macOS with Anycubic Slicer Next, about 1 minute
python3 checks/build.py                     # rebuild all STLs from source, about 3 to 5 minutes; the previous set is kept beside it
```

**Try a change without touching the real files:**

```
python3 checks/build.py --trial wall28 --set WALL=2.8
PARTS_DIR=trials/wall28/print_parts python3 checks/run_all.py quick
```

- `--set` takes any name from `SIZES`. For a change in the code itself, edit the source and build a trial without `--set`.
- Build with `checks/build.py`, not with the bare command in the README: only `build.py` writes the index the checks need.
- `--grid 1.6` is a fast rough build for a first look. Never deliver or judge fits from it: use the normal 0.8 mm grid.
- To change the real helmet: edit the source, run `checks/build.py`, then all checks, then slice, then pictures (`checks/pics.py`), README and tables.
- On the Mac where this was made, a rebuild gives all files back **byte for byte**. Another computer or other package versions may differ in the last digits; then rely on the checks. Versions used: Python 3.9.6, numpy 2.0.2, scipy 1.13.1, manifold3d 3.5.5, pillow 11.3.0.
- A trial's answers go to `trials/<name>/results/`, those of the real files to `checks/results/`.
- Times are from a 10-core Mac with 16 GB. The build needs a few GB of memory: run one build at a time.

**How the source works.** The original pieces are read from `ronin_surface.npz` and joined into closed forms (fixed shell, moving face,
ear pods, forehead mount) as distance fields on a grid. Edges are rounded, a wall is made underneath, and the space swept by the moving face plus
`MOVE_GAP` is removed from everything fixed. The fields become meshes; cuts, pins, screws and flat parts are then made as exact solids with manifold3d.

| To change | Look at |
|---|---|
| Any size | `SIZES` in `ronin_helmet.py` |
| Outline of the flat servo wall, face ear, moving seam | `SERVO_PAD`, `JOINT_EAR`, `MOVES`, `POD_MOVES` in `ronin_helmet.py` |
| Pivots and travel | `PIVOTS`, `PUSH_DEG`, `OPEN_DEG` in `ronin_helmet.py` (then also the angles in the Arduino code) |
| Linkage position at an angle | `pose(deg)` in `ronin_helmet.py` |
| Where the parts are cut, joint pins | `cut_parts`, `PINS` in `ronin_parts.py` |
| Overhang ribs and print feet | `gussets`, `feet` in `ronin_parts.py` |
| Links, glasses guide, fan seat, rail, pin, cable clip | `hardware` in `ronin_parts.py` |
| Servo arm, push rod, crank, plate, frame | `drive`, `drive_shapes`, `drive_levels` in `ronin_parts.py` |
| Space that must stay free inside, head shapes | `free_room`, `HEADS` in `ronin_parts.py` |

The code is dense, with long lines. Tidy a function when you work on it, but prove with `checks/build.py` that the STLs did not change by accident.

**Known quirks:** harmless numpy "matmul" warnings on some Macs; `visible.py`, `pics.py` and `firmware_sim.py` need a C or C++ compiler; checks look at
the left side only, since the helmet is symmetric except for the button hole in the rear part.

---

## 6. Dimensions and mechanism

**Axes:** x sideways, positive to the wearer's **left**; F forward; z up. Millimetres. Origin at the ear canals, on the centre line.

| Outside, assembled | x | F | z |
|---|---|---|---|
| From | -130.7 | -120.7 | -135.2 |
| To | 130.7 | 178.9 | 180.4 |
| Size | 261.3 | 299.6 | 315.6 |

Weight: printed parts 1,017 g without supports, 1,127 g with two 55 g servos, before fans, glasses, foam and screws.
Centre of gravity from the ear canals: 39 mm forward and 58 mm up with the face shut; 58 forward and 91 up with it open.

**Main sizes:** wall 2.65; outer radius 1.0; inner radius 2.0; gap round the moving face 1.6; joint clearance 0.2 per side; bed chamfer 0.4;
loose pins 4.0 diameter, 5.0 deep each side.

**Head shapes tested** (width, length, height above the ear canal): 54 cm 147, 192, 129; 56 cm 153, 200, 131; 58 cm 159, 208, 133; 60 cm 164, 215, 135.

**Glasses space kept free:** 151.6 wide, front at F 125, 23 deep, z 12 to 54, plus 2.5 all round. The width is a third-party figure for the folded XREAL One
(151.6 x 51 x 52 mm). Weight 82 g from XREAL. USB-C is at the end of the left temple, cable about 1.2 m. The guides sit at F 27 to 42, z 31 to 51 and
reach in to x 79.

**Linkage, per side** (F, z with the face shut):

| Point | Position | What it is |
|---|---|---|
| A | 51.6, 66.8 | crank centre, in a 22 mm hole in the side wall |
| B | 72.7, 53.1 | fixed pivot of the guide link |
| C | 14.3, 6.6 | servo link to face |
| D | 39.8, 8.1 | guide link to face |

- Lengths: A to C 70.8, B to D 55.7, A to B 25.2, C to D 25.5.
- The crank turns 0 to 33 degrees for the push, then to 101 for the lift. The face turns 65 degrees; its centre of mass goes from F 112, z -36 to F 198, z 113.
- **Two links cannot share one plane here.** The servo link passes over pivot B from about 80 degrees, so it steps outwards by 3.4 mm between 14.5 and 52.5 mm from A.

**Side stack from the inside out (x):** servo bottom 45.3; horn face 92.5; servo arm 92.5 to 95.7; push rod 96.15 to 99.25 (its rib reaches in to 92.55 where the
arm never passes); crank 99.7 to 102.9; side wall 103.35 to 106.0; links 106.8 to 109.6, the servo link's stepped part outside that.

**Drive (24 December):** servo shaft at F 54, z 119.5, body pointing to 326 degrees. The servo arm is now **shorter than the crank**: arm 9.59 mm, rod 52.74 mm, crank 11 mm.
The servo turns **125 degrees** for 101 at the crank (0, 43.8, 125 at crank 0, 33, 101). Close to in line at both ends, so the servo holds the face shut and open with less
torque and an error between the servos shows less. All numbers follow from `ARM_R, ARM_FROM, SERVO_SWING, BIG_F, BIG_Z, BIG_DEG` through `drive_solve`; the three angles in the
Arduino code must be changed with them.

**Forces:** each servo carries 0.45 kgf.cm shut (0.78 without the new geometry), 1.89 open (2.68), 2.16 at most; it stalls near 10. To stay shut unpowered each servo must resist 0.56 kgf.cm
when turned by hand: measure it, then the code's `h` setting may be used. A stalled servo pushes 16 N at C in mid travel and 25 N if the face jams in the last millimetres.
3 degrees between the servos sets the front corners 1.3 mm apart shut and 3.7 mm open (`fem_big links`). The older "18 mm" and "39 mm" figures ignored the stiffness of the face or clamped it wrongly.

---

## 7. Parts and printing

The full table with size, print direction, supports, grams and time is in Appendix A. In short:

- **Fixed shell:** Side left and right, Crown left and right, Rear, Nape, forehead Mount left and right, ear Pods. Glued, except the pods, which are screwed on from inside.
- **Moving face:** Jaw, Brow and two small pod Tabs, glued.
- **Mechanism, each side:** Servo_Frame (glued in), Servo_Plate, Servo_Arm, Push_Rod, Crank, Crank_Cap, Link_Servo, Link_Guide.
- **Small parts:** 2 Rails, 2 Fan seats, 2 Glasses guides (and 2 wide ones for big heads), 10 Cable clips, 34 Pins, 2 Strap anchors, Electronics tray, Pocket box with lid, 1 joint test.
- Weight, time and supports: table in `rebuild/README.md`, made from the slicer's results by `docs/make_guide.py`.
- Settings: 0.2 mm layers, 3 walls, 15 % infill, tree supports with **"support critical regions only"**, 8 mm outer brim on tall parts, 100 % infill for links, cranks, rods, arms, plates, rails.

Print the joint test first, then one side's moving parts with a real servo, then the big parts.

---

## 8. Electronics and code

**Wiring (Arduino Nano):**

| Pin | Goes to |
|---|---|
| D9 | right servo signal |
| D10 | left servo signal |
| D2 | push button, other side to ground |
| D5 | gate of the fan MOSFET (IRLZ44N), with a 10 kohm resistor from gate to ground |
| 5V | regulator output, set to 5.2 V **before** connecting anything |
| GND | common ground: regulator, servos, MOSFET source, Nano |

- Servo power comes straight from the regulator, not through the Nano. Fans go from +5 V to the MOSFET drain.
- In a pocket: battery (2S LiPo), rocker switch, 5 A fuse, regulator. About 1 m of two-core 20 AWG to the helmet. **Unplug it before connecting the Nano by USB.**
- In the helmet: Nano and fan MOSFET on `Electronics_Tray` inside the **right** side in front of the ear, USB socket down; button in the 12.2 mm hole behind the right ear.
- 1000 uF capacitor near the servos. A small plug in the Nano's 5V wire, pulled whenever USB is in. Diagram: `docs/wiring.png` (made by `docs/make_wiring.py`).

**What the code does:** short press opens or closes; a press while moving turns it round; hold 0.8 s for the fans; the face closes itself after 5 minutes open, with a
30 second fan warning; soft start; after a power cut with the face open it waits for a press. **It refuses to move until both servos have been set up** over USB:
Serial Monitor at 115200, type `k`, then use the letters in the comment at the top of the file. Three saved positions per servo: 0, 43.8 and 125 servo degrees (crank 0, 33, 101). Four opening styles (hold the button 3 seconds), and `h` lets the servos rest when shut.

**Shopping (Robu.in, seen 2 December 2026, total Rs 3,701.85, a cart was filled but nothing was ordered):** 2 TowerPro MG995 180 degree servos 738; Nano V3 CH340 225.72; headers 18;
XL4015 5 A regulator with display 259; Bonka 2S 1300 mAh LiPo 1,181; IMAX B3 charger 349; two 3010 5 V fans 138; 12 mm button 19; IRLZ44N 38; 10 kohm resistors 11.13;
rocker switch 16; fuse holder 34; two 5 A fuses 16; M3 inserts 91; M3 socket screw kit 359; 20 AWG wire 160 (white is positive, red was sold out); jumper wires 49.
Links are in `history/old_design_notes/ELECTRONICS_ROBU.md`.

- **That cart is out of date for this design.** The rebuild uses no heat-set inserts and needs **countersunk** M3 screws, plain nuts and two lock nuts (list in Appendix A).
- Not in the cart: foam, chin strap, magnets, battery connector, flashlight mounts, solder, glue, filament.
- Avoid the "MG996R 360 degree" listing: probably continuous rotation, which cannot hold a position.
- Fan holes: that listing says 25 mm apart, data sheets for this size say 24, the model uses 24. Measure.
- **Never place an order.** The user does that.

---

## 9. What has been tested, with results

All simulation, on the files of 24 December. Full output: `checks/results_delivered/`. New checks: `access` (order of assembly, screwdriver to every screw), `air_supports`
(does the slicer support every spot that starts in mid-air), `cushions`, `firmware_build` (real compiler and a simulated Arduino), `fem_big links`.

| Check | Result |
|---|---|
| `stlcheck` | 42 files (40 and 2 for flat servos), all watertight, one piece each, within 250 mm |
| `fit`, `hw` | no overlap from 0 to 101 degrees |
| Smallest running gaps, mm | crank to side 0.39; crank cap to side 0.40; rod to crank, rod to arm, link to link 0.45; guide link to jaw 0.50; crank screws to rod 0.35. Before: 0.14 to 0.33 |
| Gap to a 56 / 58 / 60 cm head sitting 5 mm up, mm | servo 5.7 / 3.0 / 0.5 |
| `access` | every screw reachable; one rail screw needs a thin driver tilted 6 degrees; screw C only with the face pushed out to 40 degrees; screw rod-arm only on the bench |
| `field_of_view` | clear straight ahead from 20 mm eye height above the ear canals; 81 % of a 60 x 40 degree field at 25 to 28 mm. Below 20 mm the jaw blocks the view |
| `visible` | outside the same as the approved shape. Only difference: the electronics tray can be glimpsed through the eye opening |
| `fem_cases`, servo stalled and face jammed | servo link 39 MPa, push rod 21, crank 45 (70 at one point), servo arm 43 (57 at one point), frame 5, face ear 2. **Crank and arm are near the limit of PLA when a servo stalls** |
| `fem_cases`, normal lifting | servo link 7 MPa |
| `fem_cases`, 10 N sideways on an unguided servo link | 37 MPa and 12 mm bend |
| `air_supports` | all 12 spots of Jaw, Brow and Side have support under them with "critical regions only" on |
| `firmware_sim`, `firmware_build` | 1.3 million checks, no failure; compiles for the Nano, 36 % of its memory, starts on a simulated board |

Printed PLA breaks at roughly 45 MPa along the layers and 20 across them. The figures assume solid plastic; a real print is weaker.

**What these checks cannot see:** print tolerance, warping and rough supported surfaces; whether the real servo turns 125 degrees and how hard it is to turn by hand; real horns, fans, buttons, glasses,
flashlights; wires; foam, hair, comfort, balance; heat; wear, drops, glue.

---

## 10. Known weak points and ideas, ranked

1. **Nothing has been printed.** Print the joint test and one side's drive first.
2. The servo's range (125 degrees needed) and its friction are unmeasured. If the range is short, lower `SERVO_SWING` and change the code's angles.
3. A stalled servo loads crank and servo arm close to what PLA takes. The code cannot feel a jam. PETG for those two parts would help, if the user agrees.
4. Whether the face stays shut unpowered depends on the servo's friction. Otherwise the servos hold it.
5. 60 cm heads: 0.5 mm at the servos, no foam there.
6. Wires are not modelled; the route text keeps them 10 mm from the cranks.
7. Slicing used the Kobra 3 V2 profile. Slice again with the Kobra 4 profile on the user's Mac.
8. Glued shell with 34 loose pins; printed-in keys could save work.
9. The two trays for flat servos are unchanged from 23 December and were not checked against the new drive.
10. A 3MF with parts arranged on plates would save clicks.

Claims in older versions of this file that were wrong: the front rail screw does have 2.7 mm of plastic behind it; the thin crown spots are mostly a measuring effect near the seam
(real wall about 2.8 mm, few spots of 1.8 to 2); a fresh install did not work until the package versions were pinned; the twist figures (see section 6).

---

## 11. Tried and rejected

| Idea | Why it was dropped |
|---|---|
| Own block-shaped first design (1 December) | "very bad", not the Ronin |
| NUSA Infiltrator mask copy | user went back to the Ronin |
| Lens in front of the glasses | darkens the display; user wants it open |
| Fixed chin with lifting visor | built, then rejected; whole face must open |
| Heads measured to the user's own size | user wants one size fits most |
| Cosplus helmet as a base | licence, no whole-face opening, no gain in time |
| Cleaning, smoothing or adding wedges to the old meshes | made stair steps or changed almost nothing |
| Rounded "slim", detailed, and protruding-muzzle restyles (22 December) | bulky, toy-like, flat. The user wanted the original look back |
| Servo directly on the crank axis | a real MG995 is too tall and pushes into the head |
| Both links in one plane | they collide from about 80 degrees |
| Equal servo arm and crank (23 December) | more holding torque and more visible servo mismatch than the short arm |
| Stiffening ridge in the jaw | the face is stiff enough on its real links; would add 75 to 150 g |
| Servo swing of 140 or 160 degrees | up to 37 N on a jammed face, and many servos do not turn that far |
| Magnets | not needed for the new drive; holes removed |
| Lock nuts at the two pivots on the face | 4 mm thick, only 2.8 mm of room |

---

## 12. History

- **1 Dec:** first design in Fusion 360 from the user's Ronin download; open visor; glasses stay on the face. **2 Dec:** chin version built and reverted; slim version; 272 mm size; Robu cart.
- **3 to 8 Dec:** files for the Kobra 4. User printed something ("i got these printed", 7 December, probably the first plate of small parts). Files cleaned, smoothing and overhang work, engineering audit.
- **22 Dec:** user rejected the old files and asked for a rebuild from scratch. Four rounds on the shape, then approved. Split into parts and delivered.
- **23 Dec:** that first set would have jammed. Links, drive, servo position, code and screw list redesigned. This is the set you have.

**Lessons that cost time:**

- Test every moving part against every other one, with real screws, nuts, horns and servo bodies in place. The jam was missed because one link was never tested against the other.
- Look at pictures as well as numbers. A print aid once passed every check and looked like loose wires.
- Use data-sheet heights to the **top of the horn**, not the body.
- Run checks on the finished final build, never on an earlier one.
- When a check disagrees with an earlier result, find out why first. While making this bundle two scripts read a 0.8 mm grid as if it were 1.0 mm and gave false answers. That is fixed.

---

## 13. Working with this user

- Writes short, informal messages, sometimes by voice with speech-to-text mistakes. Read for the meaning.
- Wants results, not questions, and does not want to explain again. Ask only when section 1 says so, one question at a time.
- Judges by look first. **Show pictures** of anything visible, next to the original.
- Plain, short language. Put the outcome first. Say honestly what is not tested; an unproven "works perfectly" will cost them two days of printing and a roll of filament.
- Values: clean smooth surfaces, realistic detail, a slim shape, little waste, easy printing, low cost. Shops at Robu.in in India, prices in rupees.
- Long jobs: report early if something stalls. A Mac with its lid closed sleeps and the work stops.
- Keep commands short and light on the computer. Do not delete files you did not make.
- Do not put the user's name or details into web searches or outside services.

**What to hand over at the end:** the new print files, one STL per part in print orientation; updated source, code and README; a joint test; current pictures; a table old against new
(weight, hours, supports, part count, gaps); a short list of what was wrong and what you changed; what you could not check; and what to print first.
Put everything in one lasting folder and give the user the files.

---

## Appendix A: the user's guide

It is `rebuild/README.md`, made from `docs/README.template.md` by `docs/make_guide.py` (tables from the slicer), and `docs/BUILD_GUIDE.pdf`. Change the template, not the README.

---

## Appendix B: everything the user wrote, word for word

Oldest first. Times are Indian time (UTC+5:30). Spelling is the user's own. Later messages overrule earlier ones; the current rules are in HANDOVER.md.

**2026-12-01 02:43**

> I want you to design me a helmet which can hold the X-Real One glasses and appears to be like a military helmet for cosplay purposes. And the X-Real One glasses can sit inside them and work as the HUD element for this helmet. Um, Look at the uh, the DevTack Ronin. Helmet, as well as take inspiration from helmets from Cyberpunk 2077 and design an opening system which uses two servo motors and a two-step motion, kind of like an Iron Man helmet, but not exactly that, which can open on the command of one button, which is separate from the glasses itself. Do this in Fusion CAD.

**2026-12-01 02:44**

> 1: Push and lift

**2026-12-01 03:27**  (with 2 pictures: reference/user_picture_1.jpg and _2.jpg)

> Ok, no, this is very bad, I clearly asked you to take inspiration from the devtac Ronin, i want something sleek and not like a block like this one, Ive also atached images of the Anduril eagle eye as well as the devtac ronin itself. also ive attached the link of a helmet that i thought was cool https://www.youtube.com/watch?v=AWW5yYr4WJ4&t=105s, try taking inspiraton from all these preexisting helmets and make me one
> 
> Analyze all of them first, do more reserch on them, try finding their 3d files if possible, copy it and add the features i asked you to ask.
> 
> https://sketchfab.com/3d-models/bounty-hunter-helmet-devtac-ronin-606b45e75b6f475bb3e4ea7f6f11f2e4 here i found a link for the devtec mask itself, something like this is what im looking for, use all this inspiration and remake everything.

**2026-12-01 03:41**

> @"~/Downloads/devtac_ronin_respirator_helmet.zip"
> I dowenloaded the file, also make the other verson too, ill compare between both and see which one is better for my prefrence

**2026-12-01 03:58**

> Firstly, it looks weirid and low quality. secondly i dont want the verson B anymore. Thirdly do you have the files for the Zibartas's motorised NUSA Infiltrator mask from Cyberpunk 2077, if not try and recreate that and add the space for my glasses on that once

**2026-12-01 04:22**

> yea sure but im not satisfied with this either, lets go back to the devtec model, because in the video this model is so detailed, here it looks like a kid cut it out of cardboard, either you make it exactly like the video or you tell me that you cant

**2026-12-01 04:27**

> yep this looks great, also keep in mind i want one thing more, ill need 2 small fans on the top of the helmet for ventilation and designed cushioning. Also take some creative freedom and create some fun opening animations of not only the face and jaw style but other sopening styles of your own imagination. ty

**2026-12-01 12:41**

> its been multiple hours, there is nothing on my fusion screen

**2026-12-01 13:21**

> Yes, save it

**2026-12-01 14:43**

> Ok so one thing, having another layer infront of the glasses almost makes them useless because that would be too much opacity, what im thinking is that the The glasses sit separate from the helmet, but the helmet has a, a small guiding piece for the glasses to fit into, but there's no external lenses from the helmet itself. The glasses sit separate from the helmet itself, and when you open the helmet, the glasses stay on your face. And you can remove the glasses after you remove the first layer opening of the helmet.

**2026-12-01 15:00**

> Open visor

**2026-12-01 15:31**

> Not yet

**2026-12-01 16:00**

> Okay, this is good for now, but there are some other things that I want to clarify. I want this to be like a bike helmet, which a motorcycle helmet, i.e., that one size fits all. Mostly, are there any other measurements that you need from my side, or any other inputs that you need from my side to get the final 3D printable files for this product? Because I want to get it done by tonight and have a working model by the next 3 days. So give me all the things that you need, my measurements from the real world, and then I will give you access to um, Orca slicer, and then you can divide the entire helmet and give me files for slicing and printing them.

**2026-12-02 05:15**

> One last thing before doing anything else, can we make the opening mechanisim like this video's helmet which only uses 2 motors https://www.youtube.com/watch?v=7ycdqc_QIZ8, keeping the chin in place or detachable seperately, then the top visor/ glasses part opens up. also look at Robu.in and try finding all the electronics required for the cheapest price possible without comprimising on functionality, then after this il send in the measurements.

**2026-12-02 05:43**

> watch the video, underestand how the opening mechanism works and then see how we can implement that

**2026-12-02 05:51**

> Yes, rebuild it

**2026-12-02 06:56**

> Ok yeah, this is stupid ngl, sorry for making you do this, revert it back to the old design withour this new chin off changing mechanisim, the old one was better where the entire face opened

**2026-12-02 07:32**

> Not yet

**2026-12-02 07:36**

> Im gonna sleep for a couple hours now, so i have some tasks for you, they are a follows:
> 
> !. Scan the entire modle and try to understand if there are any structural issues which need reenforcing
> 
> 2. Figure out how this can be printed in parts and then glued together seamlessly
> 3. Reserch the internet on different types of helmets like this and try to get a deeper understanding of the project
> 4. Figure out ways where i can improve this model and make it modular
> 5. source the internet and find an Exact model for the Xreal one Glasses, also see how the wire will go down into my pocket through the helmet too.
> 
> Thats all for today, see you when i wake up

**2026-12-02 17:03**

> Yes, change it

**2026-12-02 21:31**

> Listen, instead of having a very customizable size for my head specifically, why dont we make it like a helmet where one size fits most people.

**2026-12-02 21:33**

> See, im 6 foot and 68 kilos, im relatively skinny and dont have huge proportions, I want a helmet which is not abnoxsly huge when it sits on my head

**2026-12-02 21:42**

> Id say keep the rails, and make sure they are functional, also id like the slim verson and remind me what all measurements you need again for the slim verson

**2026-12-02 22:35**

> ok so i have a anycubic kobra 4, a H2 and a P2S, idk what filament i have right now but PLA i deffinelty one of them, as i said look at Robu.in and try to get me a cart full of the cheapest working items and measure those, for the rails id mostly clip on flashlights, i have the Xreal one only, not the pros

**2026-12-02 23:23**

> Yes, go 272 mm

**2026-12-03 00:25**

> i can only use the Kobra with PLA rn

**2026-12-03 00:31**

> aight, orient everything perfectly and send me the first print file

**2026-12-03 01:32**

> also,what is that star on top of the helmet for?

**2026-12-03 01:33**

> So ill explain you how i wat to take this project moving along

**2026-12-03 23:55**

> So, how I want to take it further is to create a device which would work for both defense as well as the search and rescue purposes. So, it'll have different sorts of cameras which I'll design with you on call in the future, where it detects infrared, radio, um, as well as X ray and night vision signals throughout, displays it on the HUD where you can change the kind of view that you want, like a robot, and such that the component, the main component of the X-Real 1 glasses is removed, and everything is the helmet So there's nothing Externally bought to add into the helmet, and we manufacture the helmet in such a way where it is both used for protecting the wearer's head as well as giving them information about their surroundings, etc. Also, it'll have inbuilt comms as well as tracking, everything.

**2026-12-04 00:04**

> Also, a local AI agent will always be running programs to figure out and analyze where people might be located, as well as figuring out solutions to the problems that the user is having. And also predicting the movements of the opponents or people under the rubble or where the next movements are going to happen

**2026-12-04 00:06**

> Also, a local AI agent will always be running programs to figure out and analyze where people might be located, as well as figuring out solutions to the problems that the user is having. And also predicting the movements of the opponents or people under the rubble or where the next movements are going to happen
> 
> So it uses heat, it uses sound, it uses movements, it uses vibrations, and figures out the next image and projects it onto the display

**2026-12-07 00:33**

> i got these printed, what can i print next, i have PLA inly for now, on the kobra 4

**2026-12-07 00:37**

> nah listen, for now we stick to the old plan, i was just explaining you what i wanted next

**2026-12-07 00:38**

> gime the next print file

**2026-12-07 00:39**

> mate, the file looks tealluy unstable, check it our, clean out those sharp edeges and useless gaps and give me a neat tile

**2026-12-07 00:58**

> Yes, clean them

**2026-12-07 01:16**

> @"~/Downloads/Helmet (1) (2).3mf"
> Look at this model, the files are so clean without any 2d ish edeges or gaps and shi, make our model this clean and neat, remove any unnecessory shit if not needed, if needed, MAKE THIS FILE WORK LIKE OURS TOO, i wont mind that, add the servos to this and the glases integration too =, ONLY IF YOU BELIVE THIS IS MORE EFFICIENT ECONOMICALLY AND IN TIME AND ENEGRY, dont worry about the headphone gaps, fill them with the tech if needed for now(batterys, servos, controler, etc)https://makerworld.com/en/models/3666845-helmet-1-by-cosplus?from=search#profileId-4209137
> 
> Also this is the loink of the model too, try this path once

**2026-12-07 16:41**

> Test smoothing

**2026-12-08 03:54**

> Na, this looks decent and all but i know those overhangs and sharp corners are impossible to print, fix those first, make the print less annoying

**2026-12-08 12:41**

> Yes, redesign them

**2026-12-08 14:00**

> I added a new new engineering skill to this claude, use the new information you got from that and understand where there are issues in this model, if there arent any lmk

**2026-12-08 14:24**

> Yes, apply both

**2026-12-22 10:44**

> Remake my helmet from scratch for FDM 3D printing. The current model doesn't work: too many sharp corners, too much wasted filament, and bad texturing.
> 
> STEP 1: READ FIRST, DON'T MODEL YET
> Go through this whole chat, the project memory, and every helmet file and reference image. Then tell me:
> - the design features I asked for that must stay
> - the current size, and whether it's meant to be worn or displayed
> - which tool and files built the current model
> - exactly what makes it print badly
> List anything unclear as a question. Don't guess. Wait for my OK.
> 
> STEP 2: REBUILD
> Keep the design, but don't patch the old mesh. Build it parametrically, with size, wall thickness, clearance and split positions as variables.
> 
> Printer: Anycubic Kobra 4, 260 x 260 x 260 mm build volume, 0.4 mm nozzle. Keep each part within 250 mm on every axis.
> 
> Print rules:
> - Round all outer edges and inside corners with fillets. No knife edges or spikes.
> - On edges touching the bed, use a small 45-degree chamfer, because a fillet there creates an overhang.
> - Hollow shell, 2.4 to 3 mm walls. No solid blocks.
> - Keep overhangs within 45 degrees of vertical. Where that's impossible, change the split or the print direction before adding supports.
> - No surface textures or tiny engraved detail. Use smooth curves with no visible facets.
> - Split it into parts that each have a flat face for the bed and glue together. Hide seams along natural design lines.
> - Add alignment pins or keys at the joints, starting with 0.2 mm clearance per side.
> - Every part must be a watertight, manifold solid.
> 
> STEP 3: CHECK BEFORE EXPORT
> Measure these from the actual geometry: part sizes, minimum wall, overhang areas, watertightness, and whether the parts fit together without colliding. Show me front, side, back and exploded views. Fix any failures and tell me what you couldn't check.
> 
> STEP 4: DELIVER
> - one STL per part, in mm, already in its print orientation
> - the editable source file
> - a small joint test piece to print first
> - a table with each part's size, print direction, supports needed and estimated filament, compared with the old model
> 
> This is for costume or display use, not protective headgear. Show me the overall shape for approval before splitting it into parts.

**2026-12-22 10:50**

> Use your picks

**2026-12-22 12:18**

> (by voice) One looks extremely bulky. Could you change that?

**2026-12-22 12:19**

> (by voice) Like the old one was much more detailed and it felt realistic. The new one just looks like a toy. I want the actual feeling, you know?

**2026-12-22 13:19**

> (by voice) It looks really flat in the front, can you make it protrude a bit more to the outer side, such that it looks more refined and 3D?

**2026-12-22 13:30**

> I don't really like the new look. Try making it as similar to the original one as possible. Because that was the one I was most satisfied with.

**2026-12-22 14:26**

> Fix the ear pods first

**2026-12-22 15:34**

> Approve the shape

**2026-12-22 22:08**

> Im going to sleep now, use every last drop of usage for the next 5 hours and figure out every single issue and solve each and every single one of them, run simulations, or anything else and figure out all issues and sollutions, make a list of what all you did and tell me in the morning.

**2026-12-23 22:40**

> Give me a handover file with every single detail of this project because I want to start it freshly on a new chat with a better AI model. Give it every single detain such as folder location, etc. I dont want to prompt anything extra or do any extra work explaining it anything more, just giving it a file and code file and then ill prompt it "continue the project here, find every single mistake and opportunities to improve the present product, give me a better product" and it should work perfectly, make no mistakes. Thank you

**2026-12-24** (second chat, with this handover attached)

> Continue my helmet project. [...] Your job: find every mistake and every opportunity to improve this helmet, fix them, and give me a better product. Do the work, don't just give me a list. [...] Keep the outside look I approved. Ask me before any visible change to the outside. The whole face opens with two servos and one button. No fixed chin, no lens in front of my XREAL One glasses. It must print on my Anycubic Kobra 4 in PLA, with as little support and waste as possible. Don't buy anything. Don't drop a feature without asking. Decide everything else yourself. Only ask me if you are really stuck, one question at a time. Be honest. Tell me what you couldn't test, and never say it works perfectly if it hasn't been printed. [...]
