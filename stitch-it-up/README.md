# Stitch It Up

Private prototype. Turn old cloth into something new, or recreate a garment from a picture.

- **Use my fabric:** add a photo of a curtain, shirt or offcut. You get six ideas, shown in 3D in that fabric, and a check on whether each one fits the cloth.
- **Copy a garment:** add any garment picture. You get how it is made, a 3D rebuild, a pattern in your size, and a shopping list with estimated costs.
- **For every design:** sliders, "ask for a change", a full-size PDF pattern (A4 or Letter), a cutting layout, costs, and sewing steps.

## How it works

The AI (Claude, or Gemini in the local copy) looks at the photos and fills in a small design description (`js/spec.js`). Ordinary code does everything that has to be exact.

| File | Job |
| --- | --- |
| `js/spec.js` | What a design can contain, and the checks on anything the AI sends back |
| `js/draft.js` | Pattern pieces from measurements, the cutting layout, metres needed |
| `js/pdf.js` | Full-size PDF tiles with a 5 cm test square |
| `js/garment3d.js` | 3D garments wrapped in the photo of your cloth |
| `js/ai.js` | Every prompt and every AI call, and the choice between Claude and Gemini |
| `js/gemini.js` | The Gemini connection: key, model list, requests and errors |
| `js/app.js` | The page |
| `js/sample.js` | The example shown before you add photos |

Inside claude.ai the page uses the viewer's own Claude account. Anywhere else it asks for a Gemini API key. Projects are saved in the browser.

## The copy for your own computer

```bash
npm install
```

```bash
npm run build
```

This makes `dist/Stitch It Up.html`, one file that opens with a double-click. Paste a key from [Google AI Studio](https://aistudio.google.com/apikey) into the page to turn the AI on.

- The key is saved in that browser and sent only to Google. Another web page opened from the same computer's disk may be able to read it, so use "Remove key" on a shared computer. Never put a key in the code.
- Live shop prices are off, because Google's web search is not part of the Gemini free tier.

## Test it

```bash
npm test
```

## Known limits

- Patterns are drafted by formula and have not been sewn yet. Make a test version in scrap cloth first.
- It cannot draft tailored lapels, linings, shaped bust darts, lace or stretch sportswear. It says so when a picture needs one.
- Fibre type is a guess from a photo. Costs are estimates unless you use "Check shop prices online".
