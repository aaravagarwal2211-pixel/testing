> **OLD, kept for history only.** This is about the first design, whose print files the user rejected on 22 December 2026. Use prices, shop links and lessons; do not use its files, sizes or code.

# Ronin HUD helmet: build notes

Cosplay prop only. It gives no impact or ballistic protection.

## Credit and use

The outer shape is based on "Devtac Ronin Respirator Helmet"
(https://sketchfab.com/3d-models/devtac-ronin-respirator-helmet-8d7f944f214e45ef94269fe21f24b16e)
by Just/SDA (https://sketchfab.com/j87872776), licensed under CC-BY-4.0
(http://creativecommons.org/licenses/by/4.0/). Changes: scaled, cut into a fixed shell and a moving
eye openings joined into one open visor, mechanism, vents, fan mounts and mounts added. Keep this credit wherever you share it.
The model resembles a game asset (Escape from Tarkov), so treat it as personal use and do not sell it.

## At a glance

| Item | Value |
|---|---|
| Overall size, closed | about 282 mm wide, 312 mm front to back, 329 mm tall |
| Opening | one four-bar linkage and one servo on each side |
| Stage 1 | crank 0 to 33 deg: faceplate moves about 40 mm forward |
| Stage 2 | crank 33 to 115 deg: faceplate lifts about 16 cm |
| Servo load | estimated 3.1 kg.cm each with a 0.35 kg faceplate, 4.4 with 0.5 kg; highest when fully open |
| Pivots (forward, up from ear canal) | A 67.8, 62.6 · B 93.6, 70.9 · C 30.0, 3.5 · D 69.9, 30.5 mm |
| Eye opening | one open visor, no lenses; only the glasses are in front of your eyes |
| Glasses | worn on your face, lined up by a small guide at each temple |
| View when open | straight ahead is clear; the jaw sides hang into the lower edges of your vision |

## What has and has not been checked

- Checked: no overlap between moving and fixed parts at 289 positions from closed to open,
  using the exported solids. The Fusion joints follow the calculated path.
- Checked: nothing on the helmet blocks the glasses screen with the face closed, for eye spacings
  of 58 to 68 mm. This assumes a 50 degree screen and pupils 90 mm ahead of and 33 mm above the
  ear canal (2 mm either way).
- Checked: the face opens and closes without touching glasses that sit up to 7.5 mm further
  forward than modelled and up to 3 mm lower, or 4 mm forward and 3 mm higher. At 7.5 mm forward
  and 3 mm higher they touch the faceplate.
- Checked: with the face fully open the glasses slide forward out of the helmet when lowered
  3 to 10 mm on the way. Lifting the arms over your ears is not modelled.
- Estimated only: head shape, XREAL One size, servo size, faceplate weight.
- Not checked: nothing has been printed or tested. Printed strength, friction, servo heating,
  airflow, noise and fit on your head are unknown.

## Parts to buy

| Qty | Part | Modelled as |
|---|---|---|
| 2 | Low-profile metal-gear servo, 180 deg, 10 kg.cm or more | body 40 x 20 x 26 mm, flange 54 mm, holes 47.6 x 10 mm |
| 2 | 20 mm round 25T servo horn | 2 mm thick, screws on a 14 mm circle |
| 2 | 30 x 30 x 7 mm 5 V fan | exhaust, blowing up through the crown vents |
| 1 | Arduino Nano | 18 x 45 x 8 mm |
| 1 | 2S LiPo battery, protected | up to 70 x 36 x 18 mm |
| 1 | 5 V 5 A UBEC | up to 18 x 45 x 10 mm |
| 1 | 12 mm momentary push button | right side, behind the ear |
| 1 | Logic-level MOSFET module and 1N5819 diode | fan switch |
| 1 each | Power switch and 5 A inline fuse | not modelled; mount near the battery |
| 10 | M3 heat-set insert, 4 mm hole | pivots B, C, D and the glasses guides |
| set | M3 screws: about 6 mm (pivots C, D), 8 to 10 mm (pivot B, glasses guides) | |
| 6 | Brass sleeve 4 mm outside, 3 mm inside | pivot bearings |
| 8 | M2 self-tapping screw | servo flanges |
| 8 | M2.5 self-tapping screw | horns to crank links |
| 8 | M3 x 12 mm screw | fans |

Check every servo and horn dimension against the real parts before printing the mechanism.
Screw lengths are from the model; trial-fit them.

## Printing (`print/` folder, all pieces fit a 220 mm printer)

| Folder | Contents | Suggested |
|---|---|---|
| shell | 6 shell pieces, night-vision mount (2), vent rings | PETG, 3 walls, 15 % |
| faceplate | 4 faceplate pieces (linkage brackets included) | PETG, 2 to 3 walls, 10 to 15 %; solid at the visor sides (see below). Keep it under 0.5 kg |
| side_pods | left and right ear armour with glue posts | PETG |
| mechanism | crank links, follower links, servo plates | PETG or nylon, 5 walls, 60 % or more |
| glasses | 2 temple guides | PETG, 100 % |
| electronics | 3 mounting sleds | PETG |
| cushions_TPU | 8 head pads | TPU, gyroid 8 to 12 %, or use them as templates for foam |

- Pieces are cut flat with no pins. Glue the seams with epoxy and back them with tape or putty inside.
- Files are positioned as in the model, so set the print orientation in your slicer.
- With the open visor, the top and bottom of the faceplate join only through a thin rim at each
  side, only about 90 square mm in cross-section. Add a solid-infill modifier there, and epoxy a short wire or thin carbon
  rod along the inside of each rim.
- Texture wear from the original model does not print; paint it.

## Assembly order

Screw order and screwdriver access have not been checked, so dry-assemble on the bench first.

1. Dry-fit the shell, then glue it.
2. Press in the heat-set inserts.
3. Screw the crank and follower links to the faceplate brackets. These screws go in from the inner side.
4. Screw each servo to its plate. Glue the three posts of each plate into the sockets in the shell
   with epoxy and add putty around them. These carry the whole faceplate, so test them before wearing.
5. Screw the follower links to pivot B. Leave the cranks off the horns.
6. Calibrate the servos (below), then fit the cranks.
7. Glue the side pods in by their posts.
8. Fit fans, sleds, electronics, glasses guides and pads.

## Glasses

The glasses rest on your nose and ears. The helmet does not clamp or carry them. Each guide covers
the top and outer side of one arm and is open underneath and in front, with a flared mouth.

- Fit: the guides leave 165 mm between their outer walls, with their undersides 50.5 mm above the ear canal
  (the arms are modelled 48 mm high).
  They slide about 8 mm fore and aft. Measure across your glasses' arms while wearing them before
  printing.
- Putting on: open the face, put the helmet on, then slide the glasses in from the front under
  the guides.
- Taking off: open the face fully, tip the front of the glasses down slightly and pull forward.
  The first push step alone does not give enough room.
- Cable: leave slack for taking the glasses off, or unplug it first.

## Wiring

| From | To |
|---|---|
| Battery + through fuse and switch | UBEC input and Nano VIN |
| UBEC 5 V | both servo power leads, fans, MOSFET module supply |
| Nano D9 / D10 | right / left servo signal |
| Nano D2 | button, other side to ground |
| Nano D5 | MOSFET module input |
| All grounds | joined together |

Fit the diode across the fan leads (stripe to +5 V). The glasses keep their own USB-C cable to your
phone or computer; run it out the back with some slack.

## Firmware: `firmware/ronin_helmet/ronin_helmet.ino`

- Short press: open or close. Hold 0.8 s: fans on or off.
- The syntax check passed against placeholder libraries. It has not been compiled with the
  Arduino tools or run on a board.

### Calibration (cranks removed from the horns, helmet off your head)

1. Upload, then press the button so both servos go through one cycle.
2. With the servos at "closed", fit each crank with the faceplate shut.
3. Adjust `RIGHT_CLOSED` and `LEFT_CLOSED` until neither side strains or hums.
4. Adjust the `_OPEN` values until both reach the open position together.
5. Run ten cycles off your head and touch the servos to check for heat.

## Safety

- Keep fingers clear of the linkage while it moves.
- The servos stay powered when the face is closed, so it cannot drift open (gravity would open it about 20 mm
  upright and about 70 mm with your head bowed). With the rocker switch off you can pull it open by hand.
  Try this before first wear.
- Powered servos hum slightly and draw a little current while holding. Touch them after ten minutes:
  if they are hot, add a small latch at the brow seam instead.
- Open faces are held by the powered servos. Do not walk around open for long periods.
- A lithium battery sits behind your head: use a protected pack in a hard case, keep the fuse,
  do not charge it inside the helmet, and recharge before it drops below 3.3 V per cell.
