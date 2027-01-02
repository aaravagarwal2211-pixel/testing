# Stitch It Up

Private prototype. Turn old cloth into something new, or recreate a garment from a picture.

- **Use my fabric:** add a photo of a curtain, shirt or offcut. You get six ideas, shown in 3D in that fabric, and a check on whether each one fits the cloth.
- **Copy a garment:** add any garment picture. You get how it is made, a 3D rebuild, a pattern in your size, and a shopping list with estimated costs.
- **For every design:** sliders, "ask for a change", a full-size PDF pattern (A4 or Letter), a cutting layout, costs, and sewing steps.

## How it works

Claude looks at the photos and fills in a small design description (`js/spec.js`). Ordinary code does everything that has to be exact.

| File | Job |
| --- | --- |
| `js/spec.js` | What a design can contain, and the checks on anything the AI sends back |
| `js/draft.js` | Pattern pieces from measurements, the cutting layout, metres needed |
| `js/pdf.js` | Full-size PDF tiles with a 5 cm test square |
| `js/garment3d.js` | 3D garments wrapped in the photo of your cloth |
| `js/ai.js` | Every prompt and every AI call. To run it on your own server, replace `ask` here |
| `js/app.js` | The page |
| `js/sample.js` | The example shown before you add photos |

There is no build step. AI features run only when the page is opened on claude.ai, on the viewer's own Claude account. Projects are saved in the browser.

## Run it

```bash
node --test
```

```bash
python3 -m http.server 8000
```

Opened locally, everything works except the AI buttons.

## Known limits

- Patterns are drafted by formula and have not been sewn yet. Make a test version in scrap cloth first.
- It cannot draft tailored lapels, linings, shaped bust darts, lace or stretch sportswear. It says so when a picture needs one.
- Fibre type is a guess from a photo. Costs are estimates unless you use "Check shop prices online".
