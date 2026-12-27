# Ronin, rear-opening and strap-free

The Ronin helmet with a fixed face. The back is a door on a hinge at the top. No motors, no Arduino, no chin strap.

**For costume and display only. It is not protective headgear: never use it on a motorbike or bicycle, or for any impact.**
**Nothing here has been printed or worn yet. All results come from the computer model.**

![opening](pictures/opening.gif)

## How it works
1. **Open:** press the two side buttons together. Each pushes a lever whose tooth leaves a window in the door's tongue.
2. **Swing:** the door goes back first, then up, to 115 degrees. A stop hidden in the hinge ends the swing. The hinge screw is tightened until friction holds the door up.
3. **Put on:** face first, from behind.
4. **Shut:** push the door closed. The teeth ride over the tongues and click in. Pulling the door pulls the teeth deeper in.
5. **No strap:** a cradle sits under the chin and a shelf on the door sits under the bump at the back of the skull. The neck passes between them; the skull and chin do not.

The cradle moves 10 mm up or down and is set once with two screws. It belongs under the chin **bone**, never on the throat.

![catch](pictures/catch_and_section.png)
![parts](pictures/exploded.png)

## Videos
- [How it opens and closes](videos/1_how_it_opens_and_closes.mp4), 1 min 3 s
- [Old and new side by side](videos/2_old_and_new_side_by_side.mp4), 47 s
- [Old and new: what is inside](videos/3_old_and_new_inside.mp4), 51 s

Made from the print files by `videos/prepare.py` and `videos/make_videos.py` (also needs `opencv-python-headless` and ffmpeg). No sound.

## Print this first
`Hinge_Front`, `Hinge_Door`, `Latch_Lever`, `Latch_Button`, `Latch_Frame_Left`, `Striker_Left`, `Test_Side`, `Test_Door`: about 53 g, 5 hours.
`Test_Side` and `Test_Door` are small pieces of the real walls. Glue the frame into one and the striker into the other. Print the big parts only once it clicks, holds and lets go cleanly.

## Print settings
PLA, 0.4 nozzle, 0.2 mm layers, 3 walls, 15 % infill, supports from 40 degrees; hinge, levers, strikers and cradle with 5 walls. The files already lie the right way up.
All of it: about 1.3 kg with supports, so more than one 1 kg spool. `_x2` in a file name means print two.
PrusaSlicer warned about one support branch on `Door_Back`, `Nape_Shelf` and `Mount_Left`: look at their preview, or use normal supports.

## To buy
| What | How many | Where |
|---|---|---|
| M4 x 40 socket screw, spring washer, lock nut | 1 | hinge |
| M3 x 8 countersunk + nut | 8 | hinge leaves |
| M3 x 20 | 2 | lever pivots, screwed into the plastic |
| Light springs, at most 5.5 mm wide, about 12 mm long (a cut ballpen spring) | 2 | behind the levers |
| M3 x 12 countersunk + nut | 4 | face to sides, through `Face_Spacer` |
| M4 x 16 + nut + washer | 2 | chin cradle |
| Foam: 8 mm on cradle and shelf, the rest as in the old plan | | |
| Pod and rail screws, two 30 mm 5 V fans, glue | | as in the old helmet |

The fans only need 5 V and a switch now.

## Putting it together
1. Front shell: glue Sides and Crowns with the pins, then the Mounts. Glue Jaw and Brow together.
2. Put the face in place and screw its ears to the Sides with `Face_Spacer` between. Glue the two `Face_Splice` patches over the inside of the seam. Then screw the Pods and Rails on.
3. Door: glue Door_Back, Door_Top and Door_Nape. Glue `Nape_Shelf` across the seam between back and nape; that patch carries the load there.
4. Hinge: screw and glue the leaves under front crown and door. Fit the M4 screw. Tighten until the door stays where you leave it.
5. Catches: button into its hole from inside; lever, spring and M3 screw into the frame; glue the frame behind the button. Glue the strikers in with the door shut, so that they line up.
6. Glue the `Chin_Mount`s in the jaw, drop in the M4 nuts, screw on the cradle. Foam last.

**Before you wear it:** open and shut it 50 times on the table, then practise pressing both buttons with it on, with someone beside you.
If a catch jams, the door comes off by taking out the hinge screw; keep the hex key at hand.

## What was checked (`checks/results/results.txt`)
| Check | Result |
|---|---|
| Face parts against the old helmet | outside unchanged; from the front only the hinge on top and the side buttons differ |
| Door swing 0 to 115 degrees, 19 positions | nothing touches |
| Catch | holds when pulled; free when pressed (button 1.7 mm, tooth moves 3.6 mm out of 3.3 mm needed) |
| Door open, 54 / 56 / 58 / 60 cm head | goes in with 11 / 8 / 5 / 2 mm to spare, before foam |
| Door shut, 8 mm foam | head would have to be squeezed 26 / 30 / 33 / 36 mm to slip out |
| 100 N (10 kg) pull, hand calculation | weakest new part has 2.7 times spare |
| Size | 261 x 300 x 316 mm, as before; all parts under 250 mm |
| Slicing | every part slices |

## Not known yet
- Real printed fit. The spare 0.3 mm at the catch is small: that is what the test pieces are for.
- Whether friction holds the door up. Its weight pulls it shut with up to 0.3 Nm.
- Comfort, real chins and necks, hair, glasses while putting it on. The head is a simple model.
- Glue strength, wear, drops. A 60 cm head has almost no room for foam at the sides.
- The lower edge of the door has no catch of its own and may flex a little.

## Changing it
`python3 rear_open.py` (needs `../ronin_helmet_project/requirements.txt`; about 9 minutes). Sizes are in `DOOR` at the top. Then run `checks/motion.py`, `head_test.py`, `strength.py`, `face_same.py`, `slice.py`, `pics.py`.
The old project in `../ronin_helmet_project` is untouched.

Outer surface: "Devtac Ronin Respirator Helmet" by Just/SDA (sketchfab.com/j87872776), CC-BY-4.0, changed.
