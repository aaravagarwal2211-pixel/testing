# Ronin helmet with a ROOF Djagger back

The face is still the Ronin. Everything behind the ears is new: the ROOF's shape, its split lines and its way of opening. Pull two red tabs, swing two side strips out, push the back up over the crown. To shut it, pull the back down and press the strips in. **No motors, no strap.**

> **This is a costume prototype, not a motorcycle helmet. Do not ride with it.** It is about 3 mm of PLA with no impact liner. Section 9 says what is missing.
>
> **Nothing here has been printed or worn.** Every result comes from the computer model.

![opening](pictures/opening.gif)

**Move it yourself:** open `model/helmet_3d.html` in any browser. You can turn it, open it, look inside and take it apart. It works without internet.

This replaces `../ronin_occipital_open` and `../ronin_reverse_open`. Neither looked or moved like the ROOF.

## 1. How the ROOF Djagger opens, and how ours does

I went through your [Facebook reel](https://www.facebook.com/reel/1914857552542298) frame by frame and studied the photos at [Motorcycle News](https://www.motorcyclenews.com/bike-kit/news/2026-kit-news/october/roof-djagger-adv/), [ROOF](https://www.roof.fr/en/djagger/682-ro340-djagger-carbon.html), [New Atlas](https://newatlas.com/motorcycles/roof-helmets-djagger/) and [Visordown](https://www.visordown.com/news/new-roof-djagger-motorcycle-helmet-features-no-chin-strap).

| The ROOF | Ours |
|---|---|
| Face, chin and crown are one fixed front | The same |
| Behind the ears sits one large back piece, with a slanted strip hinged to each side | The same split lines |
| The hinge line is a hairline with two silver screws on each side of it | The same, 0.4 mm wide |
| Big silver button, small screw and red tab on each strip | The same |
| Pull the tabs, swing the strips out, push the back: first backwards, then up and over the crown | The same order |
| The back rises about 111 mm and tips about 33 degrees (measured on photos, at our size) | It rises 100 mm and tips 33 degrees |
| Bands in the middle and at the sides carry it | Two bands in the middle, one at each side |
| Shutting the strips pulls the back tight through a toggle | A slanted wedge on each steel stud pulls it tight over the last bit |
| Raised panel with air grille and two screws, band above the neck, round cap over the ear | The same |
| Thin grey trim along the lower edge, light grey neck roll and strip pads, dark cheek pads | The same |

**What still differs**

- The front is the Ronin face, as you asked.
- The back rises about 10 mm less.
- I could only see the ROOF from outside. The bands, hinges and locks do the same job, but their insides are my own design.
- The pictures show a carbon look. **The print is plain PLA with layer lines.** Carbon needs vinyl wrap or paint. [This is the plain print.](pictures/plain_print.jpg)
- There is no ROOF logo on it. ROOF is reported to hold more than 20 patents, so have those checked before you sell this or share the files.

## 2. Our old helmet: what goes, what changes, what stays

| Removed | Changed | Kept |
|---|---|---|
| Servos, cranks, push rods, lifting links | **Crown and sides:** cut along the new line | **The whole face**, `Brow`, mounts, tabs |
| Electronics and their code | **Jaw:** only its back corners at the neck | Glasses guides, fan seats |
| Strap and its anchors | **Pods:** only on the hidden inside | Chin cradle |
| Old rear and nape | **Side rails:** now plain ribbed trim, so clip-on lights no longer fit. The old clip-on shape is the one used on guns, and I left it out for that reason | |

From the front you see three changes: the silver buttons at the cheeks, the ribbed trim at the temples, and small plugs in four holes that used to be open (you can leave the plugs out). The face keeps its shape, but its edges are cleaner: my older model had a fine grain on them. That moved 99 % of its outside by less than 0.15 mm. The slits in the old forehead seam are now closed from the inside with a soft black cord. The helmet is 261 x 308 x 316 mm. That is 8 mm longer at the back than before.

![front before and after](pictures/front_before_after.png)

## 3. The design

![mechanism](pictures/mechanism.jpg)

- **Bands.** Two in the middle and one at each side carry the back piece. Together they allow only one path: a little back, then up, then over the crown. It cannot scrape or go askew.
- **Click at the top.** A springy finger drops into a notch in each side band and holds the back up. By calculation it holds about twice the weight.
- **Hinges.** The strip's edge lies over the edge of the back piece like a scale. That keeps the line at 0.4 mm shut, and still covered when the strip is out.
- **Locks.** A red slide with a pen spring hooks under the head of a steel stud. The wedge below it pulls the strip and the back piece tight.
- **Seams.** The front rim reaches 8 mm under the back piece and carries foam tape. A foam cord closes the forehead seam. There is nothing to see through.

![cut through](pictures/sections.png)
![path](pictures/path.jpg)

## 4. The 3D model

- `model/helmet_3d.html`: the model in your browser, with buttons.
- `model/helmet.glb`: the same with its movement, for 3D programs and viewers.
- `print_parts/`: every part, already lying the right way up. `_x2` means print two.

## 5. Exploded views

![helmet](pictures/exploded_helmet.jpg)
![lock](pictures/exploded_lock.jpg)

## 6. Shut and open

![shut and open](pictures/shut_and_open.jpg)
![step by step](pictures/how_it_opens.jpg)
![all sides](pictures/all_sides.jpg)
![close up](pictures/close_ups.jpg)

## 7. Moving and locking parts

| Part | How many | Job |
|---|---|---|
| `Rear_Shell` | 1 | The back piece |
| `Strip` | 2 | Side strips. They lock the helmet shut |
| `Band`, `Crown_Bracket`, `Back_Bracket` | 2, 1, 1 | Middle bands and what they are screwed to |
| `Side_Band`, `Side_Bracket`, `Cap` | 2 each | Side bands, their bracket with the click finger, the round cap over the joint |
| `Knee_Rear`, `Knee_Strip` | 2 each | The two halves of the hinge between back piece and strip |
| `Tray`, `Stud_Base` | 2 each | Recess plate in the front, and the wedge that holds the steel stud |
| `Guide` | 2 | Keyhole on the front. A pin of the strip drops into it, so the middle stays tight too |
| `Lock_Body`, `Lock_Slide`, `Lock_Cover` | 2 each | The lock inside the strip. Print the slide in red |
| `Button` | 2 | Cover over the lock. It does not move |
| `Nape_Shelf`, `Chin_Cradle` | 1 each | Keep the head from slipping out. The cradle is set once |

## 8. How to use it

**Opening**

1. Pull both red tabs down and back.
2. Swing both strips out until they stop, about 15 degrees.
3. Push the back piece backwards and up with both hands. It clicks at the top.

**Putting it on and shutting it**

1. Face first from behind, chin into the cradle.
2. Strips out. Pull the back piece down with both hands until it stops.
3. Press each strip in until it clicks. Tug both.

Keep the strips out while the back moves, or they catch on the front. Do not carry the helmet by the open back piece: a push of about 8 N (0.8 kg) takes it past the click. Watch your fingers and hair near the bands and seams.

**If a lock jams:** undo the four silver screws on the **back piece** beside the hinges, two on each side. The back piece then swings up on the middle bands while the strips stay locked. Let it tip a little as it comes. In the model this path is free. **So never glue the back piece to `Knee_Rear`, and never fill those screws.**

## 9. What stands between this and a motorcycle helmet

| Issue | Now | Needed | Who |
|---|---|---|---|
| Impact liner | None. With a 58 cm head only 3 mm are free at the tightest spot | Roughly 30 to 36 mm of the right foam all round, so a much bigger shell | Helmet engineer |
| Shell | Printed PLA, glued | Composite or moulded shell, tested | Composites engineer |
| Locks, hinges, bands | PLA and small screws, checked for 50 to 100 N | Loads around 20 times higher, so metal parts | Mechanical engineer |
| Hard parts next to the head | Studs, hinges and bands sit beside the head | Behind liner, or moved | Impact testing |
| Split shell | The whole back half is a separate piece | Must not open or fold in a crash | Impact and rotation testing |
| Staying on without a strap | Simple head shape only | Roll-off tests on several head sizes | Test laboratory |
| Emergency removal | Four screws | Trials with rescuers | Medical and rescue experts |
| Approval, visor | None | ECE 22.06 or your country's rule | Approval authority |

## 10. What was checked

| Check | Result |
|---|---|
| Shut, and 36 positions while opening | no part touches another |
| Joints loose by 0.4 mm in any direction | still nothing scrapes on the way up |
| Tabs not pulled | the strip is held after 0.2 degrees, the back piece within about 1 mm |
| Pushed too far | strips stop at 17 to 18 degrees, the back at 34 |
| Width of the lines | back piece to front mostly 0.33 mm, widest 0.62. Strips to front 0.30, widest 0.34. Hinge line 0.32. The edge of the back piece is slightly rounded, so right at the surface its line looks about 0.6 mm wide, and 0.9 at the widest spot |
| Looking through the back half and its seams, 44 directions | nothing shows, even without foam tape |
| Looking through the front half, 65 directions | nothing shows with the foam cord in, apart from eyes and vents |
| Head going in, 54 / 58 / 60 cm | 9.0 / 3.0 / -0.2 mm to spare, **before foam**. 60 cm just touches |
| Head slipping out when shut, 8 mm foam | would have to be squeezed 25 / 32 / 34 mm |
| Putting it together | every screw, nut and part has a free way in, and a hex key reaches every screw |
| Studs and recess, back pulled with 100 N (10 kg) | breaks at about 8 times that or more |
| Brackets and hinges, 50 N | breaks at about 27 times that or more |
| Red slide, 50 N on its hook | breaks at about 4 times that |
| Red tab pulled 10 N too far outwards | breaks at about 3 times that, so do not force the strips |
| Side band pushed sideways, 10 N | bends 2.6 mm and breaks at about 3 times that. Expect some sideways play when open |
| Every part searched for hidden slits and walls too thin to print | no slit bigger than 3 mm², no wall under 0.45 mm bigger than 6 mm² (tiny nibs on hidden glue edges). Left and right parts match |
| Slicing | every part slices: 1.2 kg, 48 g of it supports, 47 hours |

Full numbers are in `checks/results/`.

**Not known until you print it**

- Real fit, friction and wear. The lines of 0.3 to 0.4 mm depend on your printer. Some edges may need a light sanding.
- Whether the click finger stays springy. PLA slowly gives way when bent; shut and open it rests almost unbent.
- Whether the lock snaps shut smoothly with your spring.
- Comfort. It suits heads up to about 58 cm. The tight spot is beside the ears.

## 11. Print this first

**One left lock, hinge and click:** `Strip_Left`, `Lock_Body_Left`, `Lock_Slide_Left`, `Lock_Cover_Left`, `Button_Left`, `Tray_Left`, `Stud_Base_Left`, `Guide_Left`, `Knee_Rear_Left`, `Knee_Strip_Left`, `Side_Band_Left`, `Side_Bracket_Left`. About 93 g and 6 hours. These are real parts, so nothing is wasted if they work. Try the lock, the swing and the click by hand before you print the big shells.

PLA, 0.4 nozzle, 0.2 mm layers, 3 walls, 15 % infill, tree supports on critical areas only. **Everything named `Band`, `Bracket`, `Knee`, `Lock`, `Stud`, `Tray` and `Guide`, and the cradle: 6 walls and 100 % infill**, because their strength was worked out as solid. The times are for normal infill, so allow more. Sliced with OrcaSlicer and a similar Anycubic profile, because it has no Kobra 4 profile.

**Hardware (nothing has been ordered)**

| What | How many | Where |
|---|---|---|
| M3 x 12 button head, silver, nut, cup washer | 11 | the screws you see: 8 at the hinges, 3 on the back |
| M3 x 50 button head, black, spring washer, lock nut | 2 | axles of the hinges |
| M3 x 25 button head, lock nut | 4 | ends of the middle bands |
| M3 x 30 button head, lock nut | 2 | side bands to the front, under the round caps |
| M3 x 12 button head, nut | 2 | side bands to the hinges |
| M5 x 20 button head, thin nut, washer, lock nut | 2 | the studs |
| M3 x 10 countersunk, washer, nut | 4 | stud bases |
| M3 x 10 countersunk | 2 | side brackets, straight into the plastic |
| M3 x 8 countersunk | 2 | crown bracket, straight into the plastic |
| M3 x 8 button head, silver | 2 | beside the buttons, straight into the plastic |
| M3 x 6 button head | 8 | lock covers, straight into the plastic |
| Ball-pen spring, at most 4.5 mm wide | 1 | cut into two pieces of about 12 mm, one for each lock |
| M3 x 12 countersunk, nut | 4 | face to sides, through `Face_Spacer` |
| M4 x 16, nut, washer | 2 | chin cradle |
| Foam tape, 7 to 8 mm wide, 1 mm thick | 0.8 m | rim of the front |
| Round foam cord, black, 6 mm | 0.4 m | forehead seam, from the inside |
| Grey U-shaped rubber edge trim for 2.5 to 3 mm sheet | 0.5 m | lower edge of the back piece and strips |
| Soft foam, 8 to 10 mm thick, dark | | pads inside. The cheek pads reach about 12 mm out behind the recess plate |
| Soft foam, 8 to 9 mm thick, light grey | | neck roll, and one pad low inside each strip |
| Glue, old pod and side rail screws | | |

## 12. Putting it together

1. **Locks.** Glue `Lock_Body` into its strip. Put in the spring and the red slide, then the cover with four M3 x 6. The slide must run freely. Glue on the `Button`, screw in the small M3 x 8.
2. **Hinges.** Push `Knee_Strip` into `Knee_Rear`. Slide the M3 x 50 in from the lower end and drop the lock nut in from the side. Screw `Side_Band` on from the inside, M3 x 12.
3. **Middle bands.** Screw both `Band`s to `Crown_Bracket` and `Back_Bracket`, M3 x 25 from the outer sides, lock nuts in the middle. They should swing freely without rattling.
4. **Studs.** M5 x 20 through `Stud_Base`, thin nut tight behind it.
5. **Front.** Glue crown, sides and mounts, screw on the face through `Face_Spacer`, then pods and `Ribbed_Trim`s. Slide each `Tray` in from the inside and glue it, then the `Guide`. Screw and glue in both `Side_Bracket`s and the `Crown_Bracket` with its bands. Screw the studs onto the trays, washer and lock nut behind.
6. **Hang it up.** Side bands to the front with M3 x 30 from the inside, lock nut outside. Glue the round `Cap`s over the nuts.
7. **Back piece.** Glue `Vent`, `Vent_Slot`s and `Nape_Shelf` into `Rear_Shell`. **Screw** it to `Back_Bracket` and to the hinges, no glue.
8. **Strips.** Put each finished strip on its hinge from outside, two silver screws, no glue. Shut the helmet and check that both locks click.
9. **Soft parts.** Press the foam cord into the forehead seam from the inside, from temple to temple, about 30 cm. Hold a lamp inside and close what still shines with short pieces of the cord. Foam tape on the rim, grey trim on the lower edge, pads, neck roll. One light pad goes low inside each strip, between the hinge and the lock, 8 mm longer than the edge. Keep it off the black hinge plate. The cradle goes under the chin **bone**, never on the throat.

Open and shut it 50 times on a table before wearing it. The first time, have someone beside you with a 2 mm hex key.

## 13. Changing it

`python3 split_back.py` rebuilds everything in 3 to 6 minutes. Sizes are in `LINK`, `KNEE` and `LOCK` at the top, the outer shape is in `shape.py`, the front shell comes from `base/`. It needs the folders `../ronin_rear_open` and `../ronin_helmet_project`. Then run the scripts in `checks/`. Older versions are untouched.

Outer surface: "Devtac Ronin Respirator Helmet" by Just/SDA (sketchfab.com/j87872776), CC-BY-4.0, changed.
