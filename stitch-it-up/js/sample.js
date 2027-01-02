// The project shown before you add your own photos. Written by hand, drafted by the real pattern code.
export const SAMPLE = {
  title: 'Curtain skirt', about: 'An example: one old striped curtain, turned into a gathered skirt with pockets.', example: true,
  spec: { kind: 'skirt', length: 66, skirtShape: 'gathered', waist: 'elastic', pockets: 2, pattern: 'stripes', main: '#ece3cf', accent: '#b8403a' },
  cloth: { width: 130, length: 210, count: 1 }, own: true, stretch: 'none', clothName: 'Striped cotton curtain', item: 'Curtain',
};
export const SAMPLE_PLAN = {
  fabric: { name: 'Medium-weight cotton', low: 180, high: 400 }, currency: 'INR',
  materials: [
    { name: 'Wide elastic, 3 cm', qty: '75 cm', low: 20, high: 45, have: false, note: '' },
    { name: 'Matching thread', qty: '1 reel', low: 15, high: 40, have: false, note: '' },
  ],
  tools: ['Scissors', 'Pins', 'Iron', 'Safety pin for the elastic', 'Measuring tape'],
  steps: [
    { title: 'Turn the curtain back into cloth', do: 'Unpick the header tape and the side hems. Wash and dry the curtain, then iron it flat so the stripes run straight.', pieces: [], minutes: 40, tip: 'Hold it up to a window. Sun-faded patches show up straight away, so you can cut around them.' },
    { title: 'Cut the pieces', do: 'Lay the pattern out as the cutting layout shows, with the arrows running along the stripes. Cut on the solid line.', pieces: ['Skirt panel', 'Waistband', 'Pocket'], minutes: 30, tip: '' },
    { title: 'Add the pockets', do: 'Fold the pocket tops down 2 cm and stitch. Press the other three edges under, pin both pockets to one panel, and sew close to the edge.', pieces: ['Pocket', 'Skirt panel'], minutes: 35, tip: 'Line the stripes up and the pockets almost disappear.' },
    { title: 'Sew the side seams', do: 'Put the two panels right sides together. Sew both sides, 1.5 cm from the edge, and zigzag the raw edges.', pieces: ['Skirt panel'], minutes: 20, tip: '' },
    { title: 'Gather the top', do: 'Sew two rows of long stitches around the top edge. Pull the bobbin threads until the top matches the waistband, then spread the gathers evenly.', pieces: ['Skirt panel', 'Waistband'], minutes: 25, tip: '' },
    { title: 'Attach the waistband', do: 'Join the waistband into a loop and fold it in half lengthways. Sew it to the gathered edge, leaving a 5 cm gap. Thread the elastic through with a safety pin, join the ends, and close the gap.', pieces: ['Waistband'], minutes: 35, tip: '' },
    { title: 'Hem it', do: 'Try the skirt on. Fold the bottom edge up 1.5 cm, then 1.5 cm again, press it, and stitch.', pieces: ['Skirt panel'], minutes: 25, tip: '' },
  ],
  mistakes: ['Cutting before washing. Cotton can shrink, so wash first.', 'Gathering with short stitches. They will not pull up. Use the longest stitch you have.'],
};
