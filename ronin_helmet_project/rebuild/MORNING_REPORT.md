# What I did on your helmet, 23 December

**First, the bad news about the night: your Mac was asleep from about 1:14 to 10:24** (lid closed, on battery).
Nothing ran in that time. The work below was done before it slept and this morning.

**Do not print from the old set.** It had three faults that would have stopped the face from opening. All three are fixed
in the new files.

## Faults that would have stopped it working

| # | Problem | Fix |
|---|---|---|
| 1 | The two links on each side sit in the same plane. From about 80 degrees they hit each other and the opening jams. My earlier check never tested one link against the other. | The servo link now steps out over the guide link. The ear pods are carved a little deeper inside to make room. |
| 2 | A real MG995 servo is 9 to 11 mm taller at the horn than I had allowed. The links could not be bolted on. | New drive: servo, arm, push rod and crank. |
| 3 | A real MG995 is deeper than I had assumed. It touched a 56 cm head and pressed into a 58 cm one. | The servos moved forward and up, above the temples. Gap to the head: 6.9 mm at 56 cm, 4.3 at 58, 1.9 at 60. |

## Smaller faults, also fixed

- **Pivot nuts:** lock nuts are too thick for the two pivots on the face. The README now says plain nuts, with a full screw list.
- **Crown pin:** one alignment pin was where the servo arm swings. It moved.
- **Crank:** it could have slipped inwards out of its hole. It now has a thin cap.
- **Servo frame:** it had edges down to 0.1 mm. I trimmed them: 98 % of it is now at least 1.3 mm thick, with a few thinner spots on the glued side.
- **Servo code, rewritten:**
  - The first button press moved the face with numbers that were only guesses. Now nothing moves until you set up both servos.
  - Each servo gets its own closed, middle and open setting. Three degrees of difference twists the open face by almost 20 mm.
  - After a power cut with the face open, it waits for your press instead of moving by itself.
  - A press while the face moves turns it round.
  - The face closes itself after 5 minutes open, with a 30 second fan warning, because hot servos can soften PLA.
- **Arduino:** there was no place for it. It fits inside the left side, above the ear. The battery and 5 V regulator go in a pocket.
- **Magnets (optional):** holes for 6 x 3 mm magnets help hold the face shut.

## What I simulated

| Test | Result |
|---|---|
| Opening, with real servo, screws, nuts, fan and flashlight sizes | no parts overlap from closed to fully open |
| Servo strength | the face needs about 25 % of the servos' stall torque, at the fully open end |
| Drive parts with a servo stalled | 3 to 23 MPa. Printed PLA breaks at roughly 45 MPa, or about 20 between layers; highest between layers was 7 |
| Putting the helmet on, face open | the way in is never tighter than the final fit |
| Seeing out | clear straight ahead if your eyes sit 25 to 33 mm above your ear canals. At 12 mm the jaw blocks the view, so foam height matters |
| Servo code, on a simulated Arduino | 1.3 million checks, 400 random power cuts, no failures |
| The two servos 3 degrees apart | the open face hangs crooked, but it bends so easily that nothing breaks (about 1 N extra) |
| Pulling the sides apart with 2 kg each to put it on | they open 2.3 mm in all, and the stress is low (3.5 MPa) |

## What I could not check

- Nothing has been printed, and the code has not run on a real Arduino.
- The servo sizes come from a data sheet. Measure yours before printing the servo arms, plates and frames.
- **A 60 cm head is the limit:** the glasses guides touch and the back has 1.5 mm. There is no room for foam there.
- The strength figures are for solid PLA. A real print is weaker.
- Heat is an estimate: about 2 W per servo while the face is held open.

## What to print

1. `00_JOINT_TEST_print_first.stl`
2. One side's moving parts: crank, crank cap, push rod, servo arm, plate, frame and both links. Try them with your servo.
3. The big parts, once those work.

The whole set is now 1,035 g and about 48 hours, up from 987 g because of the new drive. The old helmet was 1,176 g.

Changed since the last set: sides, crown, pods, tabs and servo links. New: cranks, caps, push rods, servo arms,
plates and frames. All other parts are the same files as before.
