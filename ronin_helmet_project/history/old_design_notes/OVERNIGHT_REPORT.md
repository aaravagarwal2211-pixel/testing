> **OLD, kept for history only.** This is about the first design, whose print files the user rejected on 22 December 2026. Use prices, shop links and lessons; do not use its files, sizes or code.

# Overnight report: five tasks on the Ronin HUD helmet

Written 2 December 2026. The helmet design itself is unchanged (whole face opens, open visor, glasses guides).
New files: this report, `print_pinned/` (print pieces with alignment holes), `report/` (cable pictures, seam plan).
One unsaved addition to the Fusion model: a reference cable (`REF_Cable`) for the glasses.

---

## 1. Structural scan: what needs reinforcing

**How I checked.** I measured wall thickness on 1 mm voxels (smallest run through each voxel along x, y, z; it can
overstate slanted walls by up to 1.7 times), took cross-sections of the faceplate, checked glue overlaps between parts, and
worked out how the faceplate's weight acts on the crank over the whole travel. I did not run a finite-element analysis.

**The big picture is fine.** The shell, faceplate, side pods and night-vision mount are thick solid-model bodies
(median thickness 11 to 18 mm; only 2 to 3 % of voxels are under 4 mm). Whole-part bending from the faceplate's own weight is
tiny (well under 1 MPa). The weak points are all local joints, listed worst first.

| # | Finding | Evidence | Fix |
|---|---|---|---|
| 1 | **The face will not stay shut with the servos off.** The firmware unpowers the servos when closed, but gravity pulls the faceplate open. | Using the faceplate's centre of mass (F 124, z -51), the face settles at crank 13 deg (chin front 20 mm forward) with the head upright, 25 deg (43 mm) with the head bowed 15 deg, and 40 deg (71 mm) at 30 deg. Servo gear friction will resist some of this, but I could not quantify it. | **Done (2 December):** the firmware no longer unpowers the servos when closed, and powers them at start-up if the face was closed. Optionally add a small latch or catch at the brow seam. |
| 2 | **Servo plates hang on three butt-glued posts per side.** | The posts stop 0.6 to 1 mm short of the shell with no sockets (overlap 0 mm3), about 50 mm2 of glue each. At stall torque each post sees roughly 17 N, which epoxy handles, but peel and print-layer direction make this the likeliest joint to fail. | Cut 4 mm deep sockets about 10 mm wide at each post, or add an M3 screw and insert through the shell behind each post. Print the plates with layers along the posts' length. |
| 3 | **Eye-line section of the faceplate is only about 182 mm2** (two rims of about 91 mm2). | Horizontal slices: 184 mm2 at z=20, 182 at z=30, against 3000 to 4600 below. The lower mask hanging on it (0.29 kg) loads it at 0.08 MPa at 5 g, which is fine for static load, but a knock to the brow could snap a rim. | Print the faceplate with solid infill there, and epoxy a short rod or carbon strip along each rim (already in the notes). |
| 4 | **Heat-set inserts in 4 mm plates.** The brackets and crank links are 4 mm thick with 4 mm insert holes. | Standard M3 inserts are 4 to 6 mm long and would break through. | Buy short inserts (3 mm long) or tap the PETG with M3 screws and use thread-locker. |
| 5 | **Holding the face open takes about 2.8 kg.cm per servo** (0.31 kg faceplate; 4.1 with 0.45 kg), about 4.3 with the head bowed 30 deg. | Torque from the centre-of-mass motion over the linkage path. | A 10 kg.cm servo is enough, but expect the servos to run warm if held open for a long time. Add a limit on open time in firmware. |
| 6 | **Glasses guides are about 10 mm too wide for the real glasses** (see section 5). | The model's glasses are 162 mm across; XREAL's folded width is 151.6 mm. | Measure your glasses (form item 14), then narrow the guides or make them adjustable sideways. |
| 7 | Thin spots that are fine: vent grille ribs at the fans, the lower edge of the cheek bands near the ears, the window edges. | Under 2 mm in under 1 % of each body. | Print with 3 or more walls. |

---

## 2. Printing in parts and joining the seams

**Current state.** 35 pieces. The shell is 6 pieces, the faceplate 4, the side pods 2, all cut on flat planes with no
alignment features, so the pieces could slip while the glue cures. Contacts: 9 shell seams, 4 faceplate seams.

**What I did.** `print_pinned/` is a copy of the print files with **27 alignment holes (2 mm wide, 8 mm deep each side)**
across 8 of the 10 flat seams. Put a 16 mm piece of 1.75 mm filament in each pair of holes as a dowel. The other two flat
seams (small, at z=77.8) had no room for a hole. Three seams are not flat (Shell_01 to Shell_02, Shell_03 to Shell_05, Shell_04 to Shell_06) and need
hand-made keys; I have not done these. The plan is in `report/seam_plan.json`.

**Where the seams are.** The planes are x=0, y=-14 and z=-30. The y=-14 cut matches the model's own panel line between the
cheek bands and rear dome, and x=0 is the centre line. Hiding a seam on a panel line is the standard advice.

**Orientation.** With the best axis-aligned orientation, the large shell pieces still have 74 to 93 cm2 of overhang and almost
no flat bed area; the faceplate pieces have 25 to 40 cm2. Expect supports on every big piece (tree supports in OrcaSlicer),
or tilt them 30 to 45 deg. I have not tried to set support settings.

**Joining and finishing**, from guides such as [Sovol's helmet guide](https://www.sovol3d.com/blogs/news/how-to-print-full-size-helmet-in-parts-and-seamless-join)
and [QIDI's cosplay helmet guide](https://qidi3d.com/blogs/news/how-to-3d-print-cosplay-helmet):
1. Test-fit every seam dry with the dowels.
2. Two-part epoxy, clamped until cured (tack with CA glue first if needed).
3. Epoxy putty or wood filler in the seam, then sand 120, 240, 400, 800.
4. Several rounds of filler primer and sanding; PETG sands more easily than PLA.
5. Plan on about an evening of work per seam.

---

## 3. What I learned about similar helmets

- **Devtac Ronin.** The real helmet is a [ballistic helmet](https://www.atomicdefense.com/products/devtac-ronin)
  with a separate Ronin mask; reports differ on whether it truly meets NIJ IIIA, and a [Task & Purpose report](https://taskandpurpose.com/tech-tactics/devtac-ronin-boba-fett-helmet/)
  says it was not adopted by the military. The Escape from Tarkov item is a game design, so ours is a cosplay interpretation.
- **Anduril EagleEye.** A [modular family](https://www.defenseone.com/defense-systems/2025/10/anduril-debuts-eagle-eye-modular-ai-powered-soldier-headset/408775/)
  (helmet, visor, glasses) with swappable display modules, one transparent AR for day and one passthrough for night. The
  lesson for us is modularity: one shell, several display modules.
- **Zibartas Arasaka helmet.** From the video: a jaw that snaps on with magnets, a faceplate lifted in two distinct actions,
  and a wireless control idea that failed because of motor interference. We tried the visor-only version and you preferred
  the whole-face opening.
- **Two-stage faceplates in general.** Builders use [four-bar linkages](https://hackaday.io/project/885/log/1677), separate
  servos for faceplate and chin so one opens first, and stronger servos (MG996R class) when the faceplate is heavy. Ours matches
  this pattern.
- **AR glasses in helmets.** Few precedents. The [Hacksmith Iron Man HUD](https://www.digikey.com/en/maker/projects/the-hacksmith-iron-man-helmet-hud/b5510a97c147496980a848817eca9e07)
  had to be taken apart to fit; one pilot [wore XREAL Air 2 Pro under a headset](https://vansairforce.net/goto/post?id=1791894).
  Ours, with the glasses worn on the face and a guide at each temple, is a sound approach.
- **Printing a helmet.** Cut along panel lines, pin the seams, epoxy, fill, sand and prime (see section 2). One guide warns
  these are not protective equipment.

---

## 4. Ways to improve the model and make it modular

Ranked by value for effort.

1. **Fix the face-drift problem** (section 1, finding 1): firmware change plus an optional latch. Small effort.
2. **Standard fit kit.** Swap the printed pads for stick-on foam in two or three thicknesses, or a printed ratchet band like
   commercial [one-size-fits-all systems](https://helmets.org/one-size-fits-all-helmets/). Helps your "one size fits most" goal.
3. **Sizing rings.** A 5 to 10 mm spacer ring between the cheek bands and rear dome gives a larger variant without redesigning.
4. **Visor-and-glasses module.** Keep the glasses guides on a plate that bolts to the temple pads, so another glasses model
   (Viture, Rokid) only needs a new plate. EagleEye's approach.
5. **Standard mounting grid.** Use one pattern (M3 insert bosses on a 20 mm grid) on the crown and sides for the night-vision
   mount, fans, battery sled, sensors or a light, so accessories bolt on and off.
6. **Plug-in electronics tray.** The Nano, regulator and battery on one sled with a single connector to the servos and fans,
   so the helmet can be taken apart without desoldering.
7. **Quick-release side pods and crown vents**, held by screws or magnets, for swapping looks.
8. **Cable keeper clip** on the inside rear shell (section 5).

---

## 5. XREAL One: exact model and cable route

**Exact model.** I found **no official or reliable 3D model**.
- [XREAL's spec page](https://tutorials.xreal.com/docs/glasses/one-series/spec/) gives 50 degree field of view, 82 g (the announcement says 84 g) and no millimetre sizes.
- Third-party spec tables give **151.6 × 51 × 52 mm** folded ([Skillsive](https://www.skillsive.com/tools/xr-compare/xreal-one-vs-xreal-one-pro)); XREAL's own One Pro figures
  are 151.6 × 51 × 50.5 mm folded and 164.9 × 148.3 × 52.15 mm unfolded.
- Printable accessories exist ([MakerWorld 1611789](https://makerworld.com/models/1611789), [MakerWorld 1675032](https://makerworld.com/models/1675032), [Printables 1410268](https://www.printables.com/model/1410268-xreal-one-pro-ear-supports)),
  but they are accessories, not models of the glasses, and I did not download any. CGTrader has Air 2 Pro and Aura models, not the One,
  and one buyer called the Air 2 Ultra dimensions inaccurate.
- **Our model is too wide**: 162 mm across the arms against about 152 mm. Next steps: measure yours with calipers
  (form items 13 to 18), or ask developer@xreal.com for a drawing. Tell me if you want me to download any file.

**Cable.** The USB-C port is at the end of the left temple, and the angled plug goes into it
([PhoneArena](https://www.phonearena.com/reviews/xreal-one-review_id6875), [Notebookcheck](https://www.notebookcheck.net/Xreal-One-Pro-AR-glasses-review-A-giant-external-display-wherever-you-go.1194048.0.html)).
The cable is about 1.2 m, and the glasses have no battery, so the cable also powers them
([XREAL guide](https://tutorials.xreal.com/docs/glasses/one-series/first-use/connect-device/)).

**Route (checked against the model).** My path search, with the head at 56 cm, found a clear **straight drop of 70 mm** from the
left temple end, behind the ear (x 76, F -38) down past the rear dome and out of the open bottom of the helmet:
- 8.9 mm from the head, 5 mm from the rear dome, no hole through the shell needed.
- It then runs down inside your collar to the pocket.
- Pictures: `report/cable_inside_left.png`, `report/cable_inside_back.png`, `report/cable_with_shell_back.png`.
  The cable and plug are in Fusion as `REF_Cable`.

What I would add (not modelled yet): a small printed clip on the inside of the rear shell about 30 mm below the port to take
the strain (a [helmet cord guide](https://aviationandaccessories.tpub.com/TM-1-8415-216-12P/css/TM-1-8415-216-12P_112.htm)
works the same way), and about 100 to 150 mm of slack so the glasses can slide 40 mm out of the guides. Cables that flex at one point fail
([a bike helmet example](https://softsolder.com/2011/10/20/flex-fatigued-helmet-cable)), so anchor at both ends. The ear and the real
head shape are not in my model, so check by hand first.

---

## What I need from you
1. Printer model, servo link, head and glasses measurements (the form).
2. ~~Whether to stop unpowering the servos when closed (finding 1).~~ Done.
3. Whether I may download an XREAL One accessory file or contact XREAL for a drawing.
