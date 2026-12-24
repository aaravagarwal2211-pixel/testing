# Working notes kept during the old chat

Kept as they were written. Notes from before 22 December are about the FIRST design (the files the user rejected); "scratchpad" files named here no longer exist.

## cosplus helmet evaluation

On 2026-12-07 the user shared the MakerWorld model "Helmet (1) by Cosplus" (makerworld.com/en/models/3666845) as a cleaner-looking alternative and said to switch only if it is more efficient in cost, time and energy.

It is a full-face Nothing-headphones mask, about 195 x 294 x 289 mm assembled (my reconstruction), 9 plates, 22.5 h on a Bambu H2D at 0.24 mm, 16 magnets and 18 M4x6 screws, sized to the designer's head (forehead under 61 cm), fine mesh eye lenses, TPU hinge and magnetic latch, no whole-face opening. Not adopted: it would need a new faceplate, servo mounts and glasses room, and print time is similar to ours.

**Why:** the licence is MakerWorld Exclusive: derivatives only on MakerWorld with credit, no other platform, no commercial use. That would block the later defense and search-and-rescue product idea (see "rescue-helmet-direction").
**How to apply:** keep the current design ("slim-version"). Do not build the product on Cosplus geometry. Its cleaner finish comes from smooth, high-resolution sculpted surfaces, which our faceted shells lack.

## engineering audit

The user added a claude.ai skill `mech-engineer` (OpenSCAD/DFM/thermal/tolerance reference; files under the plugin_01L7... rpm folder, not loadable through the Skill tool). On 2026-12-08 they asked me to use it to find issues in the model. I applied its FDM DFM tables, PLA properties, beam formulas and tolerance stack-up to the real files.

**Found (all estimates, nothing printed):**
- Plate 7 mount-plate posts: three 8 mm round posts, 11 / 15 / 21 mm free length, standing straight up in print Z from a 3.6 mm plate, no root fillet. Servo reaction loads them sideways, so tension across layers. Estimated 2-9 MPa normal, 7-28 MPa at servo stall vs PLA cross-layer strength of about 20-30 MPa. Fix: 3 mm root fillets, 6+ walls or solid, or print on its side. Plate 7 waits for servo measurement anyway.
- Servo holding heat inside PLA: hold current unknown; 0.3 A gives about 1.5 W per servo and a case near 70 C in a pocket, above PLA's 55-60 C. Needs a 10 min bench soak with a thermometer; fix is a latch or detach() after closing.
- Head fit with foam: bare limit about 56 cm (glasses guides touch), 1 cm of circumference is about 1.4 mm per side, so 3-5 mm of foam at the temples drops the limit to about 52-54 cm. "Fits most" is not met at the temples.
- Dowel holes 2.0 mm for 1.75 mm filament: prints about 1.8-1.9, front/rear hole positions agree only to about 0.5 mm, so 9 pins at once will bind. Suggest 2.2 mm. Same for the crown cap holes (rear_in_two).
- Average wall is about 7 mm (2V/A) everywhere; prop weight 1.05-1.5 kg printed plus hardware.

**Checked fine:** front and rear seam holes line up (rear flipped about x, 9 of 9, constant 2 mm bed offset); front holes 7.5-8 mm deep, rear 8-8.5 mm; faceplate side rims (min 315 mm2 total at z 165) and crank links are fine in static strength; closed-position gap faceplate to shell/pods is 0.5-0.75 mm over most of the area (from the slim files), only about 1.4 cm2 under 0.3 mm; no snap-fits (PLA would fail them); fan intake is the open visor, vent rings 27 mm opening match the fan.

**Not verified:** where the 3010 fans (10 mm thick, modelled 7 mm) get screwed in; vent rings have no screw holes. Slim files used for the gap check, not the 272 mm MG995 version. The skill excludes FEA, so strengths are hand calculations.

**Applied 2026-12-08 (user said "apply both"):** dowel holes 2.0 -> 2.2 mm in 2_Shell_Front_clean, 3_Shell_Rear_clean and both rear_in_two files (originals without _clean keep 2.0); plate 7 posts got a tapered root (8 mm widening to 10.8 mm over 9 mm; the plate arms are only 11 mm wide so no room for a real round fillet). Pre-change copies are in the scratchpad `backup_before_fix/`. KOBRA_PRINTING.md updated.

**Still open, not fixed:** servo heat soak test (user must run it), foam at the temples, fan screw location.

**How to apply:** don't re-propose the head-fit ring, it was passed over earlier "slim-version". Related: "overhang-findings".

## helmet deadline

Asked on 2026-12-01: final 3D-printable files that same night and a working helmet by 2026-12-04. Fit should be like a motorcycle helmet, mostly one size fits all. The user plans to give access to OrcaSlicer so the parts can be divided, arranged and sliced.

**Why:** the user wants a physical, working cosplay model quickly.
**How to apply:** plan around print hours and parts delivery and say early if the date is at risk. On 2026-12-02 the user repeated that they want a universal one-size-fits-most helmet rather than sizing to their own head, so design the fit from standard head sizes and don't ask for their head measurements again. Printer and real servo dimensions are still needed. See "watch-long-jobs".

## overhang findings

On 2026-12-08 the user asked to fix overhangs and sharp corners ("make the print less annoying"). Sharp corners are already gone from the `_clean` files (acute convex corners under 50 deg: originals front 18, rear 4, faceplate 3, pods 4; clean files 0, 0, 1, 0). Plates 5 and 6 got `_clean` files the same day.

**Why overhangs mostly stay:** most steep area is the inside of the shell domes (60-70 deg), and raising it would cost head room. 45-50 deg wedge fills removed only 14 % on the rear shell. Smoothing failed too, see "smoothing-test-result". The Fusion tools were not connected and `slim_build.py` is gone, so all edits are mesh CSG on the print files.

**Redesign pass (user said "yes, redesign them" for fan recess, brow ledge, pod pockets), same day:**
- Rear crown channel: its floor hangs 9-22 mm below the dome's inner surface (floating island, supports up to 92 mm tall). Wedges cannot reach it. Built `print_kobra/rear_in_two/` = lower body + crown cap cut flat at z 85.2 mm, 7 dowel holes of 2 mm. Estimated support volume (layer model) at 70 deg threshold 47 cm3 -> 9 + 2; at 60 deg 94 -> 39 + 4. Costs one glued seam and a part; the one-piece clean rear is kept as the alternative. Not sliced or test-fitted. The user has NOT yet said which rear version to print.
- Front brow ledge: a rounded inner bead, 7-13 mm deep; a fillet under it eats clearance I can't check (glasses and forehead not in the model), and it is only 800 mm2 of rim-level support. Left unchanged. A front crown split would cut support volume only about 40 %: not done.
- Pods: not hollow pockets; the whole underside is the concave shell-fit surface on three round feet, supports 1-9 mm tall on the hidden face. Left unchanged.

**How to apply:** don't retry wedge fills, smoothing, or a front split. Advise the slicer threshold (70 deg from vertical: front shell supports -63 %, rear -49 % on the one-piece files), an 8 mm brim or raft for plate 5, an 8 mm brim for the faceplate. If the user picks the split rear, remind them of the glue seam and 5 mm dowel pieces. Numbers are in KOBRA_PRINTING.md. Normal-based overhang metrics are meaningless on the stepped `_clean` files; use the layer model (`orient_eval.py` style) there.

## rebuild from scratch

On 2026-12-22 the user said the current model doesn't work ("too many sharp corners, too much wasted filament, and bad texturing") and asked for a rebuild from scratch, same design, not patched from the old mesh. Costume or display use, not protective.

**Order and gates:** (1) report first, wait for OK; (2) rebuild parametrically (size, wall, clearance, split positions as variables) and show the overall shape for approval BEFORE splitting; (3) measure parts, walls, overhangs, watertightness, collisions, show front/side/back/exploded; (4) one STL per part in print orientation, editable source, small joint test piece, table versus old model.

**Rules:** Kobra 4, 0.4 mm nozzle, each part within 250 mm on every axis; fillets on outer edges and inside corners; 45 deg chamfer on bed edges; hollow shell 2.4-3 mm; overhangs within 45 deg of vertical, change split or direction before supports; no textures or tiny engraving, no visible facets; flat bed face per part, glued, seams on design lines; pins or keys starting at 0.2 mm per side; watertight manifold.

**Why:** measured 2026-12-22 on print_kobra originals: median wall 8-10 mm on the three big parts, 90-95 % of surface over 3 mm; surface past 45 deg 210 / 372 / 63 cm2 (front/rear/faceplate); the _clean files are 0.2 mm stair steps, so my clean-up added to the bad texture.

**How to apply:** no more mesh edits on the old files. The old build scratchpad is wiped; motion numbers to reuse (forward F, up Z from ear canal, mm, first 282 mm design; multiply by 0.96 for the 272 mm one): A 67.8,62.6; B 93.6,70.9; C 30.0,3.5; D 69.9,30.5; crank 0-33 deg pushes about 40 mm, 33-115 deg lifts. AnycubicSlicerNext has a Kobra 4 0.4 profile (OrcaSlicer's copy was not seen to), so real slicing may be possible. Builds on "slim-version", "visor-chin-split", "engineering-audit", "overhang-findings".

**Approved 2026-12-22 ("Use your picks"):** worn costume with the powered two-servo opening; 272 wide x 300 long x 316 tall mm is the MAXIMUM outside size; flat cheek/jaw planes with rounded edges; forehead mount kept but simplified, no fake bolts; long mouthpiece; source is one Python script with all sizes at the top (not Fusion). Still unanswered: what was printed and how it failed, and the real servo / horn / fan / glasses sizes.

**New shape (step 2a):** script `rebuild/ronin_helmet.py` in the session folder (numpy, scipy, manifold3d). Flat servo wall at 104.5 mm from centre is built into the shell; links run between it and the face; pods sit outside. The overall shape needs the user's OK before any splitting.

**Shape feedback 2026-12-22 (by voice, about the first rebuilt shape):** "looks extremely bulky", and "the old one was much more detailed and it felt realistic. The new one just looks like a toy. I want the actual feeling."
**Why:** the first rebuild rounded every edge heavily (2.5 mm) and dropped screws, eye rims, slots and shadow gaps, on a 270 x 297 x 314 mm body.
**How to apply:** keep it slim and keep real hardware detail: crisp raised plates with shadow gaps, eye rims, recessed seats for real M3 screws, breathing slots, open bolted forehead mount. This replaces the earlier "no fake bolts, simplified mount" pick (the screws are real ones, not modelled bolts). Details must stay big enough for a 0.4 mm nozzle; the no-texture / no-tiny-engraving rule still holds.

**Shape feedback 2 (2026-12-22, by voice, after the slim detailed version):** "It looks really flat in the front, can you make it protrude a bit more to the outer side, such that it looks more refined and 3D?" Answered with a faceted muzzle 9 mm further forward (FRONT_OUT in the script), nose ridge, brow ridges and swept cheeks; about 256 x 297 x 284 mm, so the length is nearly at the 300 mm limit. Superseded by feedback 3.

**Shape feedback 3 (2026-12-22, by voice, REPLACES feedback 1 and 2 as the look to aim for):** "I don't really like the new look. Try making it as similar to the original one as possible. Because that was the one I was most satisfied with."
**Why:** every restyled version (slim, detailed, protruding muzzle) was a reinterpretation; the original Devtac Ronin surface by Just/SDA is what the user likes.
**How to apply:** do not restyle. The rebuild now takes the outside from the original surface (`rebuild/ronin_surface.npz`, CC-BY credit must stay) and only makes new walls, rounded edges, movement gaps, vents and rails. Judge every change against the original side by side.

**Shape feedback 4 (2026-12-22):** "Fix the ear pods first" was the answer when asked to approve the overall shape, so the pods had to match the original before anything else.

**State after the pod fix (2026-12-22):** 261 x 300 x 316 mm, 2.5 mm walls, about 863 g if solid PLA; 96.5 % of the visible surface and 94 % of the ear pods within 1 mm of the original (pods were 53 %). The lower half and front bevel of each pod now move WITH the face; the seam is hidden under the rail, then follows the pod's own crease line up to the rim. Links sweep everything below about z 64 in front, so a fixed pod rim there always gets notched: keep the seam where it is. Nothing sits under the rail's front lug (screw the rail from inside at about F 35 and F 70-75). Pivots moved 4 mm back, servo angle 120 deg.
**Overall shape APPROVED by the user on 2026-12-22 ("Approve the shape")**: splitting into parts is now allowed; keep the outside as approved.

**Split into parts and delivered 2026-12-22** (session folder `rebuild/`: `ronin_parts.py`, `print_parts/` with 26 STLs, `README.md` with the table and assembly steps, `ronin_helmet_rebuild/` servo code). Not printed yet; the joint test piece is to be printed first. Slicer estimate 987 g, 39 g of it supports, against 1,176 g and 90 g for the old files with the same settings.
Servo travel is now 101 deg, not the old 115. Servo, horn, fan and button sizes are still assumed (MG995-like); the user has not measured theirs.
**Lesson:** look at the pictures as well as the numbers after adding print aids: free-standing 45 deg feet passed every check but looked like loose wires. Ribs must lie against the wall and stay off the jaw, brow and forehead mount, where they would show. An earlier build must be finished before checks run on it.

**Mechanism fixed 2026-12-23** (user asked for every issue to be found and solved overnight; the Mac slept 01:14-10:24, so most was done that morning). The 2026-12-22 set could not have worked: the two links hit each other from about 80 deg, and a real MG995 (data sheet: 28 mm bottom to ears, 47.2 to horn top) was too tall at the horn and pressed into a 58 cm head. Now: stepped servo link, servos above the temples driving a crank by push rod, Nano inside the left side, battery in a pocket, servo code that will not move until each servo is calibrated. Details in `rebuild/MORNING_REPORT.md`; the previous set is in `overnight/rebuild_before_2026-12-23`. 1,035 g, about 48 h. Not printed, code not run on a real board, user's servos not measured. 60 cm head is the limit.
**Lesson:** test every moving part against every other one with real screws, nuts, horn and servo in place, not only against the shell.

## rescue helmet direction

On 2026-12-03 the user described where they want the project to go: a helmet for defense and search-and-rescue, with several sensing modes (infrared, radio, X-ray, night vision) switchable on a built-in HUD, the XREAL One removed so no bought consumer device is added, real head protection, and built-in comms and tracking. The user said they will design the cameras together with Claude later.

The user also wants an AI agent running locally and continuously that uses heat, sound, movement and vibration to work out where people are (including under rubble), predict where opponents or trapped people will move next, suggest solutions to the wearer's problems, and project the predicted picture onto the display.

On 2026-12-07 the user said this is only where they want the project to go later: for now the old cosplay plan stands (KOBRA_PRINTING.md, print_kobra, XREAL One), so do not hold prints or redesign for the rescue idea.

**Why:** the helmet should both protect the wearer and tell them about their surroundings.
**How to apply:** still in discussion (superpowers:brainstorming); no design doc approved, so build nothing for it yet. Concerns raised in reply: an X-ray source on a helmet would irradiate the wearer and bystanders; a printed PLA shell is not head protection. See "slim-version" for the cosplay design this grows from.

## slim version

On 2026-12-02 the user (6 ft, 68 kg, slim build) said the helmet must not look obnoxiously huge, chose the slim version, and asked to keep the side rails and make them functional.

**Why:** the 282 mm wide helmet was far bigger than the head inside it.
**How to apply:** continue from the slim set (SLIM_VERSION.md, print_slim folders, scratchpad slim/ built by tools/slim_build.py, checked by slim_check.py), not the older print folder. A shorter mouthpiece exists only as a trial (tools/muzzle.py) until the user accepts it. The user's printers are an Anycubic Kobra 4, a Bambu H2 (model not said) and a P2S; PLA on hand; XREAL One (not Pro); rails are mainly for flashlights. Because the user wants the cheapest Robu parts, a 272 mm MG995-servo variant was also built (MG995_VERSION.md, print_mg995, VARIANT=mg995 for slim_build.py and slim_check.py); on 2026-12-02 the user chose the 272 mm one, which is now the design to continue (print_mg995; the three big STLs are pre-oriented by tools/orient_fix.py and orient_face.py after print_printers.py). OrcaSlicer is installed in /Applications; the user said earlier they would give access for slicing. On 2026-12-03 the user said that for now only the Kobra 4 with PLA can be used, so printing follows KOBRA_PRINTING.md and print_kobra (built by tools/kobra_plates.py). A Robu cart was filled in the Browser pane on 2026-12-02, not ordered. See "helmet-deadline" and "visor-chin-split".

## smoothing test result

Smoothing the rear shell (manifold tangent smoothing) was tested on 2026-12-07 and NOT applied to any print file. The `_clean` files for plates 2, 3 and 4 stay as the print files (see "slim-version" for the design they belong to).

**Why:** smoothing moved the surface by only ~0.04 mm on average, so the visible gain was small. The panel look stays, and it softens fine detail near vents and mounts. Smooth then clean (small details kept sharp, bottom 3 mm kept exact) came out worse than the plain clean on every check: 3 pieces instead of 1, genus 23 vs 20, first-layer area 52.2 vs 53.2 cm², small holes at z=8 mm dropped from 8 to 0 (not traced), sliver volume 21 vs 14 mm3, gap volume 10 vs 3 mm3.

**How to apply:** if the user asks for smoother-looking shells again, don't redo this. The only real route to a sculpted look is remodelling the surface, not post-smoothing the mesh. The Cosplus model was also not adopted, see "cosplus-helmet-evaluation".

## visor chin split

On 2026-12-02 I rebuilt the Ronin helmet so only a visor lifted and a chin guard stayed on (screwed on, since magnets did not fit the 3 mm shell walls). The user then said it was "stupid" and asked to revert to the old design where the entire face opens.

**Why:** the user prefers the whole-face opening; the visor-only version looked like a thin frame and a fixed chin, not the solid look they wanted.
**How to apply:** keep the whole faceplate moving on the push-then-lift linkage; do not propose a fixed or detachable chin again. The reverted state is backup_visor in the scratchpad (open visor, glasses guides, no chin); the tools chin.py, chin_studs.py, update_chin.py and revert_chin.py are unused. Pipeline for resizing: visor.py (reads backup_lens) then the Fusion update scripts. Never save the Fusion document unprompted. See "helmet-deadline".

## watch long jobs

On 2026-12-01 the user complained that after multiple hours nothing showed on their Fusion screen: a background job running Fusion mesh combines had stalled (one cut took over 4 hours) while I waited only for a done/failed message.

**Why:** a wait that fires only on completion hides a stall, and the user is left with a blank, frozen app.
**How to apply:** put a time limit on any wait, check progress against the expected duration, and report a stall at once. Do heavy mesh cutting outside Fusion (the manifold3d library did the same cuts in seconds) and import the results.

## Log of 22 and 23 December (finding and fixing the faults)

# Overnight work, started 22 Dec 2026 22:08 (stop about 03:10)
User asked: find every issue, solve them, run simulations, list everything done for the morning.
Work area: scratchpad `work/` (stage/, slice/), new checks in scratchpad `work/night/`. Delivered files: `rebuild/`.
## Findings and status
(see below, newest last)
- [found] Servo horn stack: body top to horn's outer face on an MG995 is ~6-8 mm, the design leaves only 3.75 mm (wall 2.65 + gap 0.8 + 0.3). Link would not sit flat. FIX: new size HORN_TOP, thicker servo tray; radial slots in link for 13-17 mm horn circles, M3.
- [found] README says "lock nuts" at link joints: nyloc M3 is 4 mm thick, room is 2.8 mm. FIX: plain M3 nuts (2.4) + threadlocker at C and D; nyloc only at B (inside).
- [found] No place for the Arduino Nano + MOSFET in the rebuild. FIX: printed holder at a free spot (to find).
- [to do] motion/torque/tolerance sim; screws+nuts+horn+flashlight collision through the opening; donning path; FEM strength; servo heat/latch; pads map; field of view; bed adhesion; servo code sim.
- [sim done] night/mech.py: face 249 g. Gravity pushes the closed face OPEN (1.6 kgf.cm total upright, 2.0 nodding back), so unpowered it can drift open; open pose needs 5.4-5.9 kgf.cm total (25 % of stall each) = servos run warm. No dead point (margin 14.7 mm, 50 deg). Speed fine. 3 deg mismatch between the servos twists the face up to 18 mm near open: needs per-servo calibration in the code. FIX ideas: magnets hold it closed (needs ~2.2 N, aim 6 N) so servos can switch off; code: end-point + middle calibration, time limit on open hold.
- Servo sizes found: 40.7-40.9 x 19.7-20 x 42.9 (45 in one shop) with shaft; body 37-39; ears 54. Stall 9.4 kgf.cm at 4.8 V, 11 at 6 V; stall current 1.3-1.5 A measured. 3010 fan holes 24 x 24 (datasheets). Horn disc 20 mm, 4x M3 on 14 mm.
- **SHOW-STOPPER found**: MG995 drawing (Tower Pro sheet, scratch night/pdf/b.png): bottom to ears 28, to body top 38, to HORN TOP 47.2; body 40 x 20, ears 54. MG996R: 26.6 / 36.6 / 47.6. So horn face is 9.2-11 mm above the body top; design had 3.75. And body depth is 38, head check used 26. Preferred fix: keep servo body at the wall, make the link hub thicker OUTWARD with a pocket for the horn (needs room under pod at A), so the approved shell size stays.
- **SHOW-STOPPER 2**: with a real MG995 (38 mm deep) at the present place the servo gap to a 54 cm head is 2.1 mm, 56 cm touches, 58 cm overlaps 475 mm3. A 26 mm low-profile servo is fine (7.3 mm at 58).
- DECISION: keep all big shells and the look. Drive set A (default, MG995/MG996R): servo moves up-forward inside (search: F~70-80, z~95-108, x bottom ~44), printed crank through the existing 22 mm wall hole at A, equal-length push rod (parallelogram, stays 39.5 deg from dead points), adapter arm on any horn, bracket. x stack: servo bottom 44.1, ears 72.1-74.6, body top 82.1, horn top 91.3, arm -94.3, rod 94.6-98.6, crank arm 98.9-102.9, wall 103.35. Drive set B: low-profile servo direct on the wall as before.
- Search scripts: night/place.py (coarse), night/place2.py (servo + crank + rod with fixed x stack; first run found 0 because the crank sample at x 102.6 hits the wall in the 1 mm grid; use 101.9 and 0.3 margin).
- 22:50 usage at 94 % of the 5-hour limit; resets 01:10. A background timer and a one-shot timer wake the session after that.
## Next steps after the reset
1. Fix servo place (place2.py), design set A parts in ronin_parts.py hardware(): Crank, Push_Rod, Servo_Arm (slots for any horn), Servo_Bracket, washers; keep set B tray/link. Collision check with real servo, horn, screws, nuts through the opening.
2. Link holes: radial slots; plain M3 nuts; screw length table. 3. Hold-closed magnets, place for Nano holder. 4. Donning path, field of view, pads map. 5. FEM strength (own voxel solver) of link/crank/jaw ear/bracket/shell. 6. Heat estimate. 7. Servo code: rewrite + simulate with a host test (g++). 8. Rebuild, all checks, slice, README, MORNING_REPORT.md.
- **PLACE FOUND** for a full-size MG995 (place2.py): shaft at F 56, z 118, body angle 150 deg, bottom x 44.1, rod side +1 (left of A->A' line), crank/arm radius 15, distance 51: spare 2.1 mm beyond 3 mm to a 58 cm head and 0.8 beyond 2 mm to a 60 cm head. So the big shells can stay as delivered.
- set A drive written: function drive() + sizes BIG_*, ARM_*, MAGNET_* in stage/ronin_parts.py / stage/ronin_helmet.py (backups night/*_before.py); dev build night/dev.py -> night/drive.pkl. Next: night/hw.py collision check with real screws, nuts, servo, fans, flashlight.
- **SHOW-STOPPER 3 (time not certain)**: servo link and guide link sit in the same plane (x 106.8-109.8) and run into each other from ~80 deg on (up to 619 mm3 at 101): the servo link's line passes over pivot B. fit.py never tested link against link. FIX options: (d) other pivot pair with the same motion, (f) guide link stepped outward near B with B carried by the pod. hw.py also: Servo_Arm and rod touch the Side wall slightly in set A (move servo), washer must be trimmed, frame touches servo ear.
- FIX chosen for 3: servo link stepped outward (x 110.2-113.2) between 14 and ~52 mm from A, inner plane at both ends; only the pods need 0.5 cm3 more carved inside. night/step.py: 3.8 mm to jaw, 1.7+ mm to guide link. Crown pin (87,53) must move to F ~31 (hits servo arm). Crank needs a cap disc (link hub is smaller than the wall hole, crank could slip inwards). ARM_FROM 34. Magnet at r 57.
- (morning of the 23rd, about 10:30) full rebuild #1 with all drive fixes done: folder in night/build_dir.txt, dict in night/new.pkl. FEM solver night/fem.py checked against beam theory (6 % off). Next: hw.py + stlcheck on it, fem_cases.py, then code, Nano holder, report.
- (about 10:35) build #1 RESULTS: hw.py no overlaps at 32 angles with real servo, horn, screws, nuts, fans, flashlight; servo gap 6.9/4.3/1.9 mm at 56/58/60 cm. FEM: drive parts 7-23 MPa at full servo stall (PLA ~45 in layer, ~20 across), frame 3.3, face ear 1.1; servo link sideways 10 N = 35 MPa if nothing guided it (it is guided by wall and ear, 0.4-0.8 mm).
- **FACT: the Mac slept (lid closed, battery) from ~01:14 to 10:24 on the 23rd; no overnight work ran in that time. Must be told plainly in the report. It is past the 03:10 stop: only finish what is needed to hand over working files.**
- Build #1 = night/build_dir.txt (36 STLs all "ok" in stlcheck: watertight). Names new: Crank_L/R, Crank_Cap_x2, Push_Rod_x2, Servo_Arm_L/R, Servo_Plate_L/R, Servo_Frame_L/R; Link_Servo_x2 now stepped (needs a little support), Pods carved inside, Sides+Crowns changed (crown pin moved, magnet holes 6.2 mm, crank room). Servo_Tray_L/R only for low-profile servos -> put into rebuild/print_parts/only_for_low_profile_servos/.
- Putting on (night/don.py, head with ears+nose, face open): never tighter on the way in than in its final place; 58 cm 0.2 mm (glasses guide/ear side), 56 cm 0.9 mm, 60 cm 0 = touches. View (night/view.py): eye 25-33 mm above ear canal: clear ahead, 81 %/74 % of a 60x40 deg field open; eye only 12 mm above: straight ahead blocked by the jaw -> pad height matters.
- Arduino place (night/holder.py): inside the left wall above the ear, x 104 F 6 z 50, upright, 52x24x14 mm free with 2.4 mm spare for 58 cm head: foam tape, no printed part. Battery + 5 V regulator stay in the pocket (as in MG995_VERSION.md).
- Screws: C M3x6 csk + plain nut; D M3x8 csk + plain nut; B M3x12 csk + lock nut inside; link-crank 4x M3x10 csk; rod joints 2x M3x8 csk + plain nut per side; servo ears 4x M3x10-12; plate-frame 4x M3x10 csk.
- STILL TO DO: fem_big (night/fem_big_twist.txt, _shell.txt), servo code rewrite (per-servo calibration of 3 points, soft start, release when closed optional, open time limit) + host simulation, slice new parts (slice/slice.py), pictures (stage/pics.py), copy to rebuild/, README + MORNING_REPORT.md, memory, send files.
- 10:50 new servo code night/fw/ronin_helmet_rebuild/ronin_helmet_rebuild.ino + host simulation night/fw/test.cpp: all pass (1.3 M checks). NOT compiled for a real Nano (no toolchain here). Slicing of all 36 parts running -> slice/night1.txt.
- 11:00 checks on build #1: fit.py closed+25 positions no overlaps; outside look unchanged (visible.py); slicing all 36: 1021 g incl. 33 g supports (night1.txt; without low-profile trays 8.4 g less). Left: Servo_Frame feather edges 0.1 mm -> no_slivers() in ronin_parts.py, then rebuild; fem_big.py had variable clash (w) -> renamed.
- 10:55 FINAL build = night/build_dir2.txt (night/new2.pkl), 36 STLs ok. Drafts ready: night/README.md (made by night/readme.py), night/MORNING_REPORT.md (@FEM@ placeholder), code night/fw/. Left: final hw/fit/fem, slice frames, pictures, copy into rebuild/ (backup to overnight/rebuild_before first), memory, send files.
- 11:0x DONE: rebuild/ updated, report written, memory updated.
