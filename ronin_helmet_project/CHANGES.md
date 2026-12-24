# What was wrong and what changed, 24 December 2026

The outside is the shape you approved. Nothing here has been printed yet.

## Could have stopped it working

| Was wrong | Now |
|---|---|
| Moving parts had only 0.14 to 0.33 mm between them. A home printer is off by that much, so they would have rubbed or jammed. | 0.39 to 0.50 mm between everything that turns. |
| The servo with its arm could not be put into its frame, and one screw could never be reached afterwards. | The frame is open, the arm is smaller, and the whole unit slides in. A new check tries a screwdriver on every screw: all can be reached. |
| Gravity pulls the shut face open, and the servos held it with full lever. | A new lever drive: about 40 % less load shut, 30 % less open. The code can let the servos rest when shut, if a shake test shows the face stays closed. |
| A few degrees between the servos twists the face. | The new drive hides more of the error: 3 degrees now gives about 1 mm shut and 4 mm open at the front corners. The older "18 mm" ignored that the face is stiff. |
| Servos came too close to the head once it sits high enough to see out: 0.7 mm for a 58 cm head. | 3.0 mm for 58 cm, 5.7 mm for 56 cm. |
| The code let USB power fight the battery during set-up. | The guide and diagram add a small plug that you pull while USB is in. |
| The project could not be rebuilt on a fresh computer. | Package versions are fixed. |

## Printing and assembly

- 12 small spots start in mid-air. I looked in the sliced files: the slicer puts support under all of them.
- The tall parts now have a brim setting (8 mm), tested in the slicer.
- The link that carries the face has a rounder neck, where the stress was highest. The push rod has a rib.
- The old list missed the ear pod, rail and fan screws. The new one has every screw.
- The assembly order is new. The old order had steps that could not be done.

## New parts and features

- Foam plan with thickness for 54 to 60 cm heads, and templates to print on paper.
- Two chin strap anchors, for 20 mm webbing.
- A holder for the Arduino and the fan switch, inside the right side.
- A pocket box for battery, regulator, fuse and switch, with belt slots.
- 10 cable clips instead of 3, with routes. Wiring diagram.
- Wider glasses guides for 59 to 60 cm heads.
- Four opening styles, picked with the same button.
- Left out: the optional magnet holes. The new drive needs less holding force.

## Not tested

- **Nothing is printed**, so fit, friction, strength and comfort are computer results only.
- Your servos must turn at least 125 degrees. Many MG995 do; yours are not measured.
- If a servo jams at full force, the crank and servo arm come close to breaking strength for PLA. In normal use the load is far lower.
- Real sizes of horns, fans, button and your glasses are assumed from data sheets.
- Wires are not in the 3D model.
- Sliced with the Kobra 3 V2 profile, because I could not get the Kobra 4 one here. Slice once more in Anycubic Slicer Next.
