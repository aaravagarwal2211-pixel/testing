# Ronin with the ROOF-style split back

The front of the helmet never moves. A small back piece and two side strips come loose, slide back and up, and rest on top. You pull it down by hand and press the strips in. **No motors, no strap.**

> **This is a costume prototype, not a motorcycle helmet. Do not ride with it.** It is 3 mm PLA with no impact liner. Section 9 says what is missing.
>
> **Nothing here has been printed or worn.** Every result comes from the computer model.

![opening](pictures/opening.gif)

This replaces `../ronin_reverse_open`, which used the wrong mechanism (one big door on a hinge).

## 1. How the ROOF Djagger opens

I watched your [Facebook reel](https://www.facebook.com/reel/1914857552542298) frame by frame. I also read [Motorcycle News](https://www.motorcyclenews.com/bike-kit/news/2026-kit-news/october/roof-djagger-adv/), [ROOF](https://www.roof.fr/en/djagger/682-ro340-djagger-carbon.html), [New Atlas](https://newatlas.com/motorcycles/roof-helmets-djagger/) and [Visordown](https://www.visordown.com/news/new-roof-djagger-motorcycle-helmet-features-no-chin-strap), and studied ROOF's own photos.

| What the ROOF does | What ours does |
|---|---|
| Face, chin, crown and upper sides are one fixed front | The same |
| Three pieces move: a small back piece and two side strips | The same |
| Each strip is hinged to the back piece like a knee, with four small screws showing | The same, screws in the same places |
| Each strip sits on a round stud on the front, held by a lock with a red tab | The same: stud, sliding lock, red pull tab |
| Strips swing out, then the back piece goes back, up, and tips over the crown | The same order. It tips 32 degrees; I measured about 33 on ROOF's photos |
| It rises about 110 mm (my measurement from the photos, at our size) | **About 87 mm** |
| Thin bands and links guide it | **Two stiff arms on each side.** Easier to print, and the path is always the same |
| Closing the strips works a toggle that pulls the back piece tight | **Not copied.** Ours clicks shut but does not pull itself tight |
| A collar round the neck, set once | A chin cradle and a nape shelf, set once |

I could only see the outside of the ROOF, so the inside of ours is my own design. ROOF is reported to hold more than 20 patents. That matters if you ever want to sell this: have a patent check first.

## 2. Our old helmet: what goes, what changes, what stays

![old parts](pictures/old_parts.png)

| Removed | Changed | Kept |
|---|---|---|
| Servos, cranks, push rods, lifting links | **Crown and sides:** cut along the new seam | **Jaw** and **Brow** (the face) |
| Electronics and their code | **Rear and nape:** now the back piece and two strips | Mounts, tabs, rails |
| Strap and its anchors | **Pods:** on the hidden inside only | Glasses guides, fan seats |

**What looks different:** a seam behind the ears, two red tabs under the back edge, and four small screws on each side. The face surface moved 0.00 %, and the outside size is the same (261 x 300 x 316 mm).

![before and after](pictures/front_before_after.png)

## 3. The design

![path](pictures/path.png)

- **Arms.** A1 and A2 are fixed to the front, B1 and B2 travel with the back piece. The red lines show the path. It starts by moving back, so the edges part without scraping.
- **Click at the top.** A springy finger drops into a notch and holds the back piece up. By calculation it holds about 2.4 times the weight.
- **Knee hinges.** One on each side, between strip and back piece.
- **Locks.** One in each strip:

![lock](pictures/lock.png)

The red slide sits behind the head of the stud. Pull the tab down and the wide part of the hole lines up, so the strip comes off. Pressing the strip in pushes the slide aside, and a pen spring snaps it back.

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

## 7. Moving and locking parts

Each is made twice, left and right.

| Part | Job |
|---|---|
| `Door_Back`, `Door_Top`, `Door_Nape` | Glued together: the back piece |
| `Strip` | Side strip that locks the helmet shut |
| `Arm_Base` | Bracket inside the front shell, with the click finger |
| `Arm_Upper`, `Arm_Lower` | The two arms |
| `Knee_Rear` | Bracket in the back piece: both arms and half of the knee hinge |
| `Knee_Strip` | The strip's half of the knee hinge |
| `Stud_Arm` | Round stud on the front shell; also ties jaw and side together |
| `Lock_Body`, `Lock_Cover` | Housing of the lock, inside the strip |
| `Lock_Slide` | Red slide with pull tab. Print it in red |
| `Chin_Cradle`, `Nape_Shelf` | Keep the head from slipping out; the cradle is set once |

## 8. How to use it

**Opening**

1. Pull both red tabs down and swing the strips out, **at least 15 degrees**.
2. Lift the back piece with both hands. It goes back first, then up, and clicks.
3. Fold the strips in if they are in the way.

**Putting it on:** face first from behind, chin into the cradle. Swing the strips out again, pull the back piece down with both hands, and press each strip until it clicks. Tug both sides.

**If a lock jams:** undo the four outside screws on the **back piece** (two each side) and pull it straight back. It comes off while the strips stay locked. In the model this path is free. **So never glue the back piece to `Knee_Rear`, and never fill those screws.**

Watch your fingers and hair near the arms and the seam.

## 9. What stands between this and a motorcycle helmet

| Issue | Now | Needed | Who |
|---|---|---|---|
| Impact liner | None. The first version's estimate for this same outer shape: about 11 mm of room at the back for a 58 cm head | Roughly 30 to 36 mm of the right foam all round, so a bigger shell | Helmet engineer |
| Shell | Printed PLA, glued | Composite or moulded shell, tested | Composites engineer |
| Locks, hinges, arms | PLA, checked for 100 N | Loads around 20 times higher, so metal parts | Mechanical engineer |
| Hard parts next to the head | Arms and locks sit beside the ears | Behind liner, or moved | Impact testing |
| Split shell | Three seams | Must not open or fold in a crash | Impact and rotation testing |
| Staying on without a strap | Simple head shape only | Roll-off tests on several head sizes | Test laboratory |
| Emergency removal | Four screws | Trials with rescuers | Medical and rescue experts |
| Approval, visor | None | ECE 22.06 or your country's rule | Approval authority |

## 10. What was checked

| Check | Result |
|---|---|
| Shut, and 28 positions while opening | nothing overlaps; smallest gap 0.25 mm, between back piece and side |
| Tabs not pulled | strip held after 0.6 degrees, back piece after 0.3 to 0.6 mm |
| Pushed past the top | the arms stop each other about 2 degrees further |
| Head going in, 54 / 58 / 60 cm | 10.8 / 4.9 / 2.0 mm to spare, **before foam** |
| Head slipping out when shut, 8 mm foam | would have to be squeezed 26 / 33 / 36 mm |
| Back pulled with 100 N (10 kg) | stud arm 4 MPa. PLA breaks at about 45 |
| One strip pulled out with 50 N | 9 MPa |
| 10 N sideways on one arm | 11 MPa, but it bends 2 mm: expect some sideways play when open |
| Click finger bent | 23 MPa, about half of what PLA takes |
| Slicing | every part slices: 1124 g, 47 g of it supports, 43 hours |

Full numbers are in `checks/results/`.

**Not known until you print it**

- Real fit, friction and wear. Gaps of 0.25 to 0.4 mm depend on your printer.
- Whether the click finger stays springy. PLA slowly gives way when bent; shut and open it rests almost unbent.
- Whether the lock snaps shut smoothly with your spring.
- Comfort. At 58 cm, 8 mm foam is squeezed to about 4 mm; at 60 cm there is hardly room for foam. The tight spot is beside the ears.

## 11. Print this first

**One left side of the mechanism**: `Arm_Base_Left`, `Arm_Upper_Left`, `Arm_Lower_Left`, `Knee_Rear_Left`, `Knee_Strip_Left`, `Strip_Left`, `Stud_Arm_Left`, `Lock_Body_Left`, `Lock_Slide_Left`, `Lock_Cover_Left`. About 79 g and 4.5 hours. These are real parts, so nothing is wasted if they work. Try the arms, the click, the knee and the lock by hand before you print the big shells.

PLA, 0.4 nozzle, 0.2 mm layers, 3 walls, 15 % infill, tree supports on critical areas only. **Everything named `Arm`, `Knee`, `Stud` and `Lock`, and the cradle: 6 walls and 100 % infill**, because their strength was worked out as solid. The times are for normal infill, so allow more. Sliced with OrcaSlicer and a similar Anycubic profile, because it has no Kobra 4 profile.

**Hardware (nothing has been ordered)**

| What | How many | Where |
|---|---|---|
| M3 x 12 countersunk + nut | 8 | the ends of the four arms |
| M3 x 20 | 4 | knee hinges, one from each end |
| M3 x 8 countersunk + nut | 8 | outside: strips and back piece |
| M3 x 8 countersunk | 8 | lock covers, straight into the plastic |
| Ball-pen spring, at most 5 mm wide | 2 | locks; cut to about 20 mm |
| M3 x 12 countersunk + nut | 4 | face to sides, through `Face_Spacer` |
| M4 x 16, nut, washer | 2 | chin cradle |
| 8 mm soft foam, glue, old pod and rail screws | | |

## 12. Putting it together

1. **Locks.** Spring and slide into `Lock_Body`, cover on, four screws. The slide must run freely. Glue the lock into its strip; keep glue off the slide.
2. **Arms.** Put the nuts into `Arm_Base` and `Knee_Rear` from the outside with a drop of glue, **before** those parts go in. Screw on both arms so they swing freely.
3. **Knees.** Join `Knee_Strip` to `Knee_Rear` with two M3 x 20.
4. **Front shell.** Glue sides, crowns, mounts and `Stud_Arm`. Fix the face with `Face_Spacer`, then pods and rails. Glue `Arm_Base` into the sides.
5. **Back piece.** Glue `Door_Back`, `Door_Top`, `Door_Nape` and `Nape_Shelf`. **Screw** it to `Knee_Rear`, no glue.
6. **Strips.** Screw them to `Knee_Strip`, no glue. Shut the helmet and check that both locks click.
7. **Chin mounts, cradle, foam.** The cradle goes under the chin **bone**, never on the throat.

Open and shut it 50 times on a table before wearing it. The first time, have someone beside you with a screwdriver.

## 13. Changing it

`python3 occipital.py` rebuilds everything in about 2 minutes. Sizes are in `ARM`, `KNEE` and `LOCK` at the top. Then run the scripts in `checks/`. Older versions are untouched.

Outer surface: "Devtac Ronin Respirator Helmet" by Just/SDA (sketchfab.com/j87872776), CC-BY-4.0, changed.
