> **OLD, kept for history only.** This is about the first design, whose print files the user rejected on 22 December 2026. Use prices, shop links and lessons; do not use its files, sizes or code.

# Robu parts version (MG995 servos), split for your printers

Built 2 December 2026. The 260 mm slim version (`SLIM_VERSION.md`, `print_slim/`) is unchanged; it needs low-profile
servos, and I found none on Robu that were both strong enough and affordable.

**Chosen design (confirmed 2 December 2026).** Size: 272 mm wide, 300 mm front to back, 316 mm tall (slim: 260;
first design: 282).

**3 December:** only the Kobra 4 is available for now. Print from `KOBRA_PRINTING.md` and `print_kobra/`; the
three-printer sections below are kept for later.

## Ready to print now

The three big files are already turned the right way and sit on the bed. Do not rotate or rescale them.

| Printer | File | Footprint, height (mm) | Flat on bed | Overhang to support |
|---|---|---|---|---|
| H2 | `1_H2/Shell_Front` | 255 x 248, 162 | 54 cm2 (cut face) | 209 cm2, mostly inside the dome |
| Kobra 4 | `2_Kobra4/Shell_Rear` | 243 x 248, 107 | 54 cm2 (cut face) | 372 cm2, mostly inside the dome |
| P2S | `3_P2S/Faceplate` | 240 x 169, 212 | 6 cm2: use a brim | 70 cm2 |

- The shell and faceplate have 1.5 mm spare room round the servos, so they can be printed before the servos arrive.
- Beside each servo, one small spot of shell thins to about 0.3 mm. If it prints as a pinhole, fill it.
- On the Kobra 4 there is only about 8 mm to spare each side: keep any brim to 5 mm and check that it fits.
- The faceplate has the original long mouthpiece.

## Robu cart (in the Browser pane; nothing ordered)

| Part | Qty | Rs | Size from the listing |
|---|---|---|---|
| TowerPro MG995 servo, 180 deg (Robu says it is not an original TowerPro) | 2 | 738 | 40.5 x 20 mm; height not listed |
| Arduino Nano V3 CH340 with cable, unsoldered | 1 | 225.72 | 45 x 18 x 5 |
| Pin header strip | 2 | 18 | |
| XL4015 5 A regulator with voltmeter (goes in the pocket) | 1 | 259 | 61 x 38 |
| Bonka 2S 1300 mAh LiPo (goes in the pocket) | 1 | 1,181 | 75 x 33 |
| IMAX B3 balance charger | 1 | 349 | |
| 3010 5 V fan, with bolts | 2 | 138 | 30 x 30 x 10, holes 25 apart |
| 12 mm push button | 1 | 19 | 12 |
| IRLZ44N MOSFET | 1 | 38 | |
| 10 kohm resistor (7 to pass the Rs 10 line minimum) | 7 | 11.13 | |
| Rocker switch KCD1 | 1 | 16 | |
| 5 x 20 mm fuse holder | 1 | 34 | 29 x 20 |
| 5 A time-delay fuse | 2 | 16 | 5 x 20 |
| M3 x 4 mm heat-set inserts, 25 pack | 1 | 91 | outside diameter not listed |
| M3 socket-head screw kit (25 each of 6, 8, 10, 12 mm) | 1 | 359 | |
| 20 AWG silicone wire, black, 1 m units | 2 | 80 | |
| 20 AWG silicone wire, **white = positive** (red was out of stock) | 2 | 80 | |
| Male-female jumper wires, 40 pack | 1 | 49 | |
| **Total (cart subtotal)** | | **3,701.85** | |

I did not check delivery dates for your pin code.

**Not in the cart:** foam or velcro pads, a chin strap, 6 brass sleeves (4 mm outside, 3 mm inside), a battery connector
(check what the battery comes with), flashlight mounts, solder, epoxy, filament.

## What is assumed and must be checked when parts arrive

- MG995 height 42.9 mm: from other sellers' listings, not Robu.
- MG995 flange position and hole spacing (49.5 x 10): my assumption. Spacers of 4, 5 and 6 mm are provided.
- Servo horn: the model expects a 20 mm round disc with 4 screws on a 14 mm circle. Check what is in the servo box.
  **Do not print the crank links or mount plates until you have measured the servo and horn.**
- Insert holes are 4.0 mm. Try one insert in a test print.

## Print plan (`print_mg995/`)

| Printer | File | Size (mm) | Model volume |
|---|---|---|---|
| H2 | `1_H2/Shell_Front` | 255 x 162 x 248 | 641 cm3 |
| Kobra 4 | `2_Kobra4/Shell_Rear` | 243 x 107 x 248 | 555 cm3 |
| P2S | `3_P2S/Faceplate` (one piece) | 240 x 169 x 212 | 526 cm3 |
| any, afterwards | `4_then_any/` | all under 125 | about 230 cm3 |

- One shell seam instead of nine, on a panel line, with 9 holes for 1.75 mm filament dowels. No faceplate seam.
- I assumed your H2 prints at least 300 x 320 x 320 mm.
- Suggested for PLA: 0.2 mm layers, 3 to 4 walls, 15 % infill, tree supports; brow rims of the faceplate solid;
  cranks, followers and mount plates solid. Not yet sliced, so no print times. Have about 2 kg of PLA (my estimate).
- PLA softens at roughly 55 to 60 C: do not leave the helmet in a car or strong sun.

## Assembly changes

- Fit the 4 side-pod screws (M3 x 6, from inside) **before** the servos.
- Servos mount with M3 x 12 through flange and spacer into the plate.
- Rails: M3 x 10.
- Pocket box: battery, rocker switch, fuse, regulator. Set the regulator to **5.2 V** on its display before connecting
  anything. Run about 1 m of two-core 20 AWG to the helmet. Unplug that lead before connecting the Nano by USB.
- 10 kohm resistor from the MOSFET gate to ground.

## Checks run

- No overlap between moving and fixed parts at 97 positions from closed to open.
- 54 cm head clear; 56 cm: glasses guide lips touch slightly; 58 cm: guides and servos touch slightly.
- Glasses up to 5 mm further forward, or 3 mm higher or lower, are not touched.
- A 36 mm wide object up to 40 mm proud on either rail is not hit by the opening face.
- Nothing has been printed or tested. Keep flashlights light (my guess: under about 150 g per side).
