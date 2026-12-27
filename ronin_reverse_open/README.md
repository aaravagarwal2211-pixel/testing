# Ronin, reverse-opening and strap-free

The face is fixed and looks the same as before. The back of the helmet is a door on a **hidden hinge** under the crown. It moves back, then up. No strap, no motors.

> **This is a prototype of a mechanism, not a motorcycle helmet. Do not ride with it.** It is 3 mm PLA with no impact liner. Section 9 says what stands between this and a road helmet.
>
> **Nothing here has been printed or worn.** Every result comes from the computer model.

![opening](pictures/opening.gif)

## 1. How the reference mechanism works

**What I could read.** The Facebook reel and the Motorcycle News page are blocked from where I work, so I have seen neither. This section comes from search-engine summaries of [Motorcycle News](https://www.motorcyclenews.com/bike-kit/news/2026-kit-news/october/roof-djagger-adv/), [New Atlas](https://newatlas.com/motorcycles/roof-helmets-djagger/), [Visordown](https://www.visordown.com/news/new-roof-djagger-motorcycle-helmet-features-no-chin-strap), [Motorcycle Magazine](https://www.motorcycle-magazine.com/roofs-djagger-helmet-to-launch-in-2027-with-rear-entry-design-omitting-a-chin-strap/) and [ROOF](https://www.roof.fr/en/djagger/682-ro340-djagger-carbon.html). Please check it against the video.

| Question | ROOF DJagger, as reported | What we take from it |
|---|---|---|
| How it opens | The rear of the shell moves back and up on an articulated, purely mechanical hinge | Back first, then up, so the edges part without scraping |
| How the front separates | The front stays whole; the rear and side panels move. Sources disagree on how many pieces move | One moving piece: fewer joints and less play |
| Locking | Closing the side panels locks the rear shell through a toggle system | One lock on each side, and pulling on the door must not open it |
| Staying on without a strap | A collar closes round the base of the head and neck. It is set once to the wearer | The opening for the neck becomes smaller than the head |
| Emergency | Two side screws release the front so rescuers can reach the face | There must be a second way out that does not need the buttons |
| Approval | Reported as passing ECE 22.06, on sale from 2027. Older articles say approval was pending | Approval belongs to that tested helmet, not to the idea |

The older Vozz RS 1.0 works on the same principle: top hinge, two side latches, a chin cup and a small neck opening ([Bennetts](https://www.bennetts.co.uk/bikesocial/reviews/products/helmets/tested-vozz-rs-motorcycle-helmet-first-impressions), [Fundación MAPFRE](https://fundacionmapfre.org/en/education-outreach/road-safety/vulnerable-groups/motorcyclists/equipment/vozz-modular-helmet)).

**The principle in one line:** a strap pulls the helmet onto the head; a reverse-opening helmet closes *around* the head, so the skull and chin cannot get back out through the neck hole. The hinge and locks then carry the load a strap would carry.

I copied neither maker's parts. ROOF is reported to hold many patents, so have a patent check done before selling anything like this.

## 2. Our old helmet: what goes, what changes, what stays

![old parts](pictures/old_parts.png)

| Removed | Changed | Kept as it was |
|---|---|---|
| Two servos with frames, plates, arms and push rods | **Crown:** split at the seam; the rear strip belongs to the door | **Jaw** and **Brow** (the face) |
| Cranks, crank caps, lifting links, guide links | **Rear and nape:** now one door | Mounts, tabs, rails |
| Electronics tray, Arduino and its code | **Sides:** one button hole and one 3.2 mm pin hole each | Glasses guides, fan seats |
| Strap anchors and strap | **Pods:** inside only, where the face is now fixed | Outside size: 261 x 300 x 316 mm |

**What you will see from outside:** a thin seam behind the ears, one round button and one small hole on each side, and eight flush screws on top. The face surface moved 0.00 %, and the outline differs by less than 0.1 % from the front, side and back.

![before and after](pictures/front_before_after.png)

## 3. The design I chose

| Hinge idea | Result |
|---|---|
| One pivot on top (the first version, in `../ronin_rear_open`) | Works, but the hinge sticks out of the crown |
| One pivot sunk inside | The door's front edge would cut into the crown as it turns |
| **Two links, four joints, inside the crown** | **Chosen.** Nothing shows, and the door moves back before it rises |

![hinge path](pictures/hinge_path.png)

A1 and A2 are fixed under the crown. B1 and B2 travel with the door along the red lines. The door opens 84 degrees and its lower edge rises about 21 cm.

![lock](pictures/lock.png)

- **Two locks, two teeth each.** Any one tooth holds the door in the model.
- **Pulling does not open it.** The teeth sit square in their windows.
- **Accidental opening:** both buttons must be pressed together. A quarter turn sets a button to *safe*, and then pressing it does nothing.

## 4. The 3D model

- `model/helmet_shut.glb` and `model/helmet_open.glb`: the whole helmet in colour, for any 3D viewer.
- `print_parts/`: every part, already lying the right way up. `_x2` means print two.

## 5. Exploded views

![mechanism](pictures/exploded_mechanism.png)
![helmet](pictures/exploded_helmet.png)

## 6. Shut and open

![shut](pictures/shut.png)
![opening](pictures/opening.png)
![open](pictures/open_views.png)

## 7. The parts of the mechanism

| Part | Job |
|---|---|
| `Hinge_Front` | Bracket under the crown, holds joints A1 and A2 |
| `Hinge_Door` | Bracket in the door, holds joints B1 and B2 |
| `Link_Rear` | Single link in the middle, A1 to B1 |
| `Link_Front_Left`, `_Right` | Pair of links, A2 to B2; their spacing stops the door twisting |
| `Latch_Frame_Left`, `_Right` | Holds lever and spring, glued inside the side wall |
| `Latch_Lever` x2 | Upright lever with two teeth |
| `Latch_Button` x2 | Push to open, quarter turn for safe |
| `Striker_Left`, `_Right` | Tongue on the door with two windows for the teeth |
| `Chin_Cradle`, `Chin_Mount` x2 | Sits under the chin bone; moves 10 mm, set once |
| `Nape_Shelf` | On the door, sits under the bump at the back of the skull |

## 8. How it works, step by step

**Putting it on**

1. Turn both button slots upright (live). Press both buttons together.
2. Each button turns its lever 8 degrees and the teeth leave their windows.
3. Pull the back of the helmet. It moves back, then swings up to its stop. Friction in the hinge holds it there.
4. Put your face in from behind, chin into the cradle.
5. Swing the door down and push. The teeth ride over the tongues and click in.
6. Tug the door on both sides. Turn both slots level (safe).

**Taking it off:** slots upright, press both, lift the back, pull your head out backwards.

**If a lock jams:**

- Push a 3 mm pin or hex key into the small hole above the button. It moves the lever directly, even when the button is on safe. Do both sides.
- If the hinge jams, also undo the four screws on top of the crown. The door then comes away with its hinge. **So never glue the front bracket or fill those four screws.**

## 9. What must happen before this could be a motorcycle helmet

**The biggest problem is space, not the hinge.** The estimates below are simple arithmetic, not tests.

| Issue | Now | Needed | Who |
|---|---|---|---|
| Room for an impact liner, 58 cm head | about 11 mm at the back, 26 mm at the sides, 37 mm on top | roughly 30 to 36 mm of the right foam everywhere | Helmet engineer. This shell would need to be about 26 % longer and 15 % wider, so the look would change in size |
| Shell | printed PLA, 3 mm, glued | Fibre composite or moulded shell, tested | Composites and helmet engineer |
| Hinge and locks | PLA, checked for 100 N | A drop like the [strap test](https://www.canariasenmoto.com/documentos/Homologacion_Cascos_ECE22-06.pdf) (10 kg falling 0.75 m) means about 2200 N on average: 22 times more | Mechanical engineer; metal parts |
| Hard parts above the head | Hinge sits right over the skull | Must be behind liner, or moved | Impact testing |
| Split shell | Opens along a seam | Must not open or fold in an impact, also a sideways or twisting one | Impact and rotation testing |
| Staying on | Shown for a simple head shape only | Roll-off tests, forwards and backwards, on several head sizes | Test laboratory |
| No strap | I could not confirm from the rule text how a strapless helmet is approved | Ask before designing further | Approval authority |
| Emergency removal | Pin holes and four screws | Trials with rescuers; the head must not move | Medical and rescue experts |
| Visor | Open eye holes, no visor | Approved visor | Helmet engineer |
| Patents | Not checked | Search | Patent lawyer |

Also watch your fingers: the gap between door and crown closes when you open or shut the door, and hair can be caught in the hinge.

## 10. What was checked

| Check | Result |
|---|---|
| Whole swing, 28 positions | nothing touches; smallest hinge gap 0.3 mm |
| Shut, buttons not pressed | held; any single tooth holds |
| Buttons pressed | teeth move 3.6 mm, 3.3 mm needed. **Only 0.3 mm to spare** |
| Button on safe, pushed fully in | does not touch the lever |
| Fully open | stops about 2 degrees later, door edge against crown |
| Head going in, 54 / 56 / 58 / 60 cm | 10 / 6.6 / 4 / 2 mm to spare, before foam |
| Head slipping out when shut, 8 mm foam | would have to be squeezed 26 / 30 / 33 / 36 mm |
| 100 N (10 kg) pull | links 21 MPa, PLA breaks at about 45: about 2 times spare. Locks and brackets at least 4 times. Chin cradle 2.7 times (same part, from the first version) |
| Slicing | every part slices: 1160 g in total, 53 g of it supports, 46 hours |

Full numbers are in `checks/results/`.

**Not known yet**

- Real fit, glue strength, wear, and play after many openings.
- Whether friction holds the door up. Its weight pulls with up to 0.3 Nm, so the nuts at A2 and B2 must be set by feel. If it slips, it drops shut.
- The lower edge of the door has no lock of its own and may flex.
- Comfort, real chins and necks, hair and glasses. At 58 cm, 8 mm foam is already squeezed to about 4 mm; at 60 cm there is almost no room for foam.

## 11. Print this first

| Set | Parts | Plastic and time |
|---|---|---|
| Hinge | `Hinge_Front`, `Hinge_Door`, `Link_Rear`, both `Link_Front`, `Test_Crown`, `Test_Top` | 61 g, 3 h 15 min |
| One lock | `Latch_Lever`, `Latch_Button`, `Latch_Frame_Left`, `Striker_Left`, `Test_Side`, `Test_Door` | 45 g, 3 h 25 min |

The test pieces are cut from the real walls. Print the big parts only when both sets work.

PLA, 0.4 nozzle, 0.2 mm layers, 3 walls, 15 % infill, tree supports on critical areas only. **Links, brackets, levers, strikers and cradle: 6 walls and 100 % infill**, because their strength was worked out as solid plastic. The times above are for normal infill, so allow more. Sliced with OrcaSlicer and a similar Anycubic profile, because it has no Kobra 4 profile.

**Hardware (nothing has been ordered)**

| What | How many | Where |
|---|---|---|
| M3 x 16 countersunk + nut | 2 | joints A1, B1 |
| M3 x 30 countersunk + lock nut | 2 | joints A2, B2; these set the friction |
| M3 x 8 countersunk + nut | 8 | brackets to crown and door |
| M3 x 16 | 4 | lever axles, one from each end |
| Light spring, at most 5.5 mm wide | 2 | behind the levers |
| M3 x 12 countersunk + nut | 4 | face to sides, through `Face_Spacer` |
| M4 x 16, nut, washer | 2 | chin cradle |
| 8 mm soft foam, glue, and the old pod and rail screws | | |

## 12. Putting it together

1. **Hinge on the bench.** Join the brackets with the three links. Tighten A2 and B2 until the door bracket stays where you leave it.
2. **Front shell.** Glue sides and crowns, then mounts. Fix the face to the sides with `Face_Spacer`, glue the two `Face_Splice` patches inside, then add pods and rails.
3. **Door.** Glue `Door_Back`, `Door_Top` and `Door_Nape`. Glue `Nape_Shelf` across the inside seam.
4. **Hinge in.** Four screws into the crown, no glue. Four screws and glue into the door.
5. **Locks.** Button in from inside with a dot of soft foam under its rim. Lever, spring and axle screws into the frame, then glue the frame in. Glue the strikers with the door shut, so they line up.
6. **Chin mounts and cradle, then foam.** The cradle goes under the chin **bone**, never on the throat.

Open and shut it 50 times on a table before wearing it. Try the pin release too. Wear it first with someone beside you.

## 13. Changing it

`python3 reverse_open.py` rebuilds everything in about 2 minutes. Sizes are in `LINK` and `LOCK` at the top. Then run the scripts in `checks/`. The earlier versions in `../ronin_helmet_project` and `../ronin_rear_open` are untouched; the chin cradle, nape shelf and face mounting come from the second one.

Outer surface: "Devtac Ronin Respirator Helmet" by Just/SDA (sketchfab.com/j87872776), CC-BY-4.0, changed.
