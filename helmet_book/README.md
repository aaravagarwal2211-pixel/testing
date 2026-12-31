# Novum Bellator: drawing book

**Open `Novum_Bellator_drawing_book.pdf`.** It has 52 pages, A4 sideways, with bookmarks and links.

| Sheets | What is on them |
|---|---|
| 1 to 2 | Cover and the project on one page |
| 3 to 11 | The old helmet (servos open the face): drawings with sizes, drive, wiring, exploded view, parts list |
| 12 to 22 | The new helmet (the back opens by hand): the same, plus lock and hinge at large scale and the moving parts at full size |
| 23 to 29 | Spec list, filament, weight and balance, head sizes, the glasses inside the helmet, strength |
| 30 to 46 | The way forward: XREAL One, heat camera, radar, lidar, water detection, computer, local AI, carbon and Kevlar, real protection, more ideas |
| 47 to 50 | Costs, risks, the stages, first steps |
| 51 to 52 | Sources and credits |

## What to know before you use the numbers

- **Nothing has been printed yet.** Sizes come from the 3D files, grams and hours from a slicer. Strength, balance and sensor reach are calculated.
- **Both helmets are costumes, not protection.** Sheet 45 says what is missing.
- Sheets 30 to 46 are ideas. Nothing on them is designed in detail, and nothing has been bought.
- Prices are from December 2026.
- The old helmet has two clip-on side rails. They copy the profile of a real gun rail, so they are not drawn here. The parts list counts them, because they are in the old print files.
- In the old print files, "Left" and "Right" are swapped. Sheet 9 says what that means for the wires.

## Build the PDF again

You need the Python packages numpy, scipy, pillow, scikit-image, shapely, manifold3d, fonttools and pymupdf, and Node with Playwright. The other helmet folders of this repository must stay next to this one.

The new helmet has to be built once before, because its finished shapes are too big for the repository:

```bash
cd ../ronin_split_back && python3 split_back.py && cd ../helmet_book
```

Everything from nothing, after a helmet has changed:

```bash
./rebuild.sh
```

Only new words or a new layout:

```bash
python3 finish.py
```

To see single sheets quickly, give their names. The result is `cache/part.pdf`:

```bash
python3 book.py spec filament
```

| File | What it does |
|---|---|
| `sheets_*.py` | The text and layout of the sheets |
| `data.py`, `boxes.py`, `head56.py` | Measure the parts, their movement and cuts, and place a 56 cm head |
| `make_drawings.py`, `lines.py`, `models.py` | Draw the pictures from the real 3D parts |
| `sums.py` | Filament, weight, balance, carbon and Kevlar walls, sensor reach, power |
| `costs.py` | One list of prices, used by every sheet that names a cost |
| `room.py` | How much padding fits between head and shell |
| `refs.py` | The sources with their links |
| `finish.py` | Builds everything, adds bookmarks, checks the result |

## Credits

- The face is based on "Devtac Ronin Respirator Helmet" by Just/SDA ([sketchfab.com/j87872776](https://sketchfab.com/j87872776)), licence CC BY 4.0, changed.
- The font is D-DIN-PRO, SIL Open Font License (`fonts/OFL.txt`).
- XREAL, ROOF and the other names belong to their owners. This book has no connection with them.
