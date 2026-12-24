> **OLD, kept for history only.** This is about the first design, whose print files the user rejected on 22 December 2026. Use prices, shop links and lessons; do not use its files, sizes or code.

# Printing everything on the Anycubic Kobra 4, in PLA

3 December 2026. Use the files in `print_kobra/`, in number order. They are already turned and arranged: do not rotate
or rescale them. This replaces the three-printer plan. Picture: `report/kobra_plates.png`.

| Order | File | Size on bed, height (mm) | Rough PLA | Rough time |
|---|---|---|---|---|
| 1 | `1_Rails_and_small_TEST_FIRST` (rails, followers, guide straps, vent rings, Nano sled, shims) | 228 x 68, 21 | 35 g | under 1 h |
| 2 | `2_Shell_Front` | 255 x 248, 162 | 510 g | 7 to 13 h |
| 3 | `3_Shell_Rear` | 243 x 248, 107 | 525 g | 7 to 13 h |
| 4 | `4_Faceplate` | 240 x 169, 210 | 305 g | 4 to 8 h |
| 5 | `5_Side_Pods_and_Guides` | 236 x 110, 26 | 70 g | 1 to 2 h |
| 6 | `6_NVG_Mount` | 248 x 33, 98 | 50 g | 1 h |
| 7 | `7_WAIT_measure_servo_first` (mount plates, cranks, servo spacers) | 240 x 117, 25 | 40 g | 1 h |

**Totals:** about 1.5 kg and 22 to 38 h with 3 walls and 15 % infill. About 1.05 kg and 15 to 26 h with 2 walls and
8 % infill. These are my estimates from the model's volume and area, **not a slice**. Trust the slicer's figures.

## Settings

- **Plate 1:** 0.2 mm layers, 4 walls, 40 % infill or more (the rails and followers carry load), **supports off**
  (the only overhang is a 3 mm bridge under each rail), 4 mm brim.
- **Shells and faceplate:** 0.2 mm layers, 2 walls and 8 % gyroid infill if time or filament is short, tree supports.
- **Faceplate:** 1.5 mm is shaved off the bottom of the chin to give it a flat. Add a brim. Keep the thin rims round the eye opening solid.
- **Plate 5:** the pods lie with the visible face up, so supports go underneath: tree supports and a brim.

## Shell front: tight fit

It is 255 mm wide on a 260 mm bed, about 2.5 mm each side. Use no brim or skirt, and check in the slicer that nothing
falls outside the printable area before starting. If it does, print the two files in `backup_front_in_two/` instead
(128 x 248, 162 high each). That adds a seam down the middle of the forehead, with no alignment holes: glue it on a flat
surface.

**7 December:** use the `_clean` files for plates 2, 3 and 4 (`2_Shell_Front_clean.stl`, `3_Shell_Rear_clean.stl`,
`4_Faceplate_clean.stl`) instead of the originals. Same size and orientation, but the tiny sharp slivers and hairline gaps
are removed (slivers under 1.2 mm: front 724 to 53 mm3, rear 156 to 14, faceplate 66 to 3; gaps under 0.8 mm: front 151 to 7,
rear 44 to 3, faceplate 158 to 2). Each is one piece. They look stepped in a 3D viewer because they are built in 0.2 mm
layers: slice them at 0.2 mm layer height. Not yet sliced in OrcaSlicer.
The original rear shell had its 9 dowel holes sealed by a 0.2 mm first layer; in the clean file they are open, like the
front shell's. The seam holes match in count, but I have not checked that front and rear holes line up.
Plates 1 and 7 have not been cleaned.

**8 December: sharp corners and overhangs.** Picture: `overhang_map.png` (blue = on the bed, yellow 45-60 deg, orange
60-75, red 75+).

- **Sharp corners.** I counted convex corners sharper than 50 degrees in plan view, sampled every 4 mm of height.
  Originals: front 18, rear 4, faceplate 3, pods 4, NVG mount 0. The `_clean` files have 0, 0, 1, 0, 0. Plates 5 and 6
  now have `_clean` files too (`5_Side_Pods_and_Guides_clean.stl`, `6_NVG_Mount_clean.stl`): one piece per part kept,
  slivers 177 to 4 mm3 (plate 5) and 288 to 17 mm3 (plate 6), hairline gaps 71 to 1 and 14 to 2. The NVG mount lost its top
  0.4 mm (98.4 to 98.0 mm high) because the last two layers were only thin slivers.
- **Overhangs are not changed in the files.** Most of the steep area is the inside of the domes, which cannot be raised
  to 45 degrees without taking head room. I tried 45-50 degree wedges under the small steep features: on the rear shell
  that removed only 14 % of the unsupported area and added 9 cm3 of material in places I cannot check against your parts,
  so I dropped it. Fixing the worst features properly needs the design edited at the source.
- **What cuts the supports.** Steep area (mm2) by overhang angle, measured on the original files:

  | Plate | over 60 deg (the slicer's usual default) | over 65 | over 70 |
  |---|---|---|---|
  | 2 front shell | 11100 | 7600 | 4100 |
  | 3 rear shell | 7700 | 5400 | 3900 |
  | 4 faceplate | 2600 | 2300 | 2100 |
  | 5 pods and guides | 11000 | 10800 | 10500 |
  | 6 NVG mount | 1400 | 1300 | 1100 |

  On the shells, setting the support threshold so that only overhangs steeper than 70 degrees get supports (the angle
  setting is measured from flat, so 20 degrees instead of the usual 30) removes 60 % of the front shell's supports and
  half of the rear shell's. What is left is the steepest hidden crown, the ledge under the brow and the fan recess. I
  have not tried this in OrcaSlicer: check the setting name there, and look at the first layers of the crown on the
  front shell before trusting it for the rest.
- **Plate 5:** each pod touches the bed on only about 60 mm2, so print it on a raft or an 8 mm brim. Its supports are
  only 7 to 9 mm tall (the flat roofs of the pockets under the pods).
- **Faceplate:** 210 mm tall on a 1340 mm2 flat. Use an 8 mm brim and slow the outer walls.

**8 December, later: the three worst features.** Picture: `rear_crown_split.png`. I looked at cross-sections of each one.

- **Rear crown channel (the fan recess): fixed by splitting the shell.** The channel floor hangs 9 to 22 mm below the
  dome's own inner surface, so it starts in mid-air and every layer of it needs support, up to 92 mm tall inside the dome.
  Filling under it with 45 degree wedges cannot work (the dome surface is above it, so a wedge never meets it). Instead
  `rear_in_two/` cuts the clean rear shell flat at z = 85.2 mm into a lower body (`3a_Shell_Rear_lower_clean.stl`,
  243 x 248 x 85 mm) and a crown cap (`3b_Crown_Cap_clean.stl`, 119 x 139 x 22 mm, printed cut face down, flat on the bed).
  Glued back together the shape is exactly the one-piece shell (checked: the two volumes add up to the original, 556.4 cm3,
  minus the dowel holes). Estimated support volume, solid-equivalent, from a layer-by-layer model (not a slice):
  at the 70 degree threshold 47 cm3 down to 9 + 2 cm3; at the usual 60 degree threshold 94 down to 39 + 4 cm3. The
  tallest support under the cap is 14 mm, under the lower body about 85 mm (a small hood at the front end that needs a
  few thin trees). **Cost:** one extra part and a seam all round the crown (a 10 to 16 mm wide glued face, a visible
  panel line to fill and paint) and 7 dowel holes of 2.2 mm, 2.6 mm deep in each half, for 5 mm pieces of 1.75 mm
  filament. The one-piece `3_Shell_Rear_clean.stl` is unchanged and still works. Not sliced, not test-fitted.
- **Front brow ledge: not changed.** It is a rounded bead on the inside of the brow, 7 to 13 mm deep with a flat
  underside at z about 26 mm. A 45 to 58 degree fillet under it would fill 4 to 7 mm of the corner between the bead and
  the wall, which is clearance I cannot check: the glasses and forehead are not in the model. It is 800 mm2 of
  support, about 26 mm tall, at the rim where it is easy to reach. Splitting the front crown the same way would cut its
  estimated support volume by only about 40 %, for a seam across the visible dome, so I did not do it.
- **Side pods: not changed.** The pods are not hollow pockets: the whole underside is the concave surface that fits
  the shell, and the pod rests on three small round feet. Supports there are 1 to 9 mm tall on the hidden face. Use the
  raft or brim above.

**8 December, engineering review: two fixes made, three things still open.** Hand estimates, nothing sliced or printed.

- **Dowel holes are now 2.2 mm (were 2.0 mm).** A 2.0 mm hole prints about 1.8 to 1.9 mm, which leaves 0.05 to 0.1 mm
  round a 1.75 mm filament pin, less than the 0.5 mm or so by which the front and rear holes agree (they do line up:
  9 of 9, with the rear flipped over its x axis). Changed in `2_Shell_Front_clean.stl` (9 holes, 7.8 mm deep),
  `3_Shell_Rear_clean.stl` (9 holes, 8.2 mm deep, one 7.5 mm) and both `rear_in_two` files (7 holes, 2.6 mm deep). Every
  hole still has at least 0.8 mm of wall beside it. The original (not `_clean`) files keep 2.0 mm holes.
- **Plate 7, servo plates: the three 8 mm posts now have a tapered root.** They stand up in print Z from a 3.6 mm
  plate, so a sideways load from the servo pulls across the layers, the weakest direction in PLA. Each post now widens
  from 8 mm to 10.8 mm over its bottom 9 mm (the plate arm there is 11 mm wide, so nothing sticks out). The root is about
  2.5 times stiffer in bending and the sharp step is gone, so I estimate the peak stress is about a third of what it
  was. Print this plate with 6 walls or solid infill. Still waiting for the servo measurements.
- **Still open: servo heat.** If a servo holds the closed face at about 0.3 A it gives about 1.5 W, which in a closed
  pocket could take its case to about 70 C, above PLA's 55 to 60 C. Hold the servos closed on the bench for 10 minutes and
  feel or measure them before wearing it. Fixes if hot: a small latch, or release the servo after the face closes.
- **Still open: foam at the temples.** The glasses guides touch at a 56 cm head, and 3 to 5 mm of foam there lowers that
  to about 52 to 54 cm.
- **Still open: fans.** I could not find where the 3010 fans (10 mm thick, modelled 7 mm) screw in. The vent rings have
  no screw holes.

## Filament

Weigh your spool or read the slicer's figure before each long print. One 1 kg spool is not enough for the whole helmet at
the stronger settings.

## 4 December

A complete working helmet by 4 December is not realistic on one printer: even the light settings need 15 to 26 h of
printing, before gluing, wiring, and waiting for parts.
