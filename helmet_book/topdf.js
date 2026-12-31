// node topdf.js page.html out.pdf          turns the finished page into a PDF with Chromium
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); const bad = []; p.on('requestfailed', r => bad.push(r.url())); p.on('pageerror', e => bad.push(String(e)));
  await p.goto('file://' + path.resolve(process.argv[2]), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
  const over = await p.evaluate(() => { const out = []; for (const s of document.querySelectorAll('.sheet')) { const R = s.getBoundingClientRect(), mm = R.width / 297; for (const e of s.querySelectorAll(':scope > div, :scope > table')) { const r = e.getBoundingClientRect(); if (r.bottom - R.top > 194.5 * mm || r.right - R.left > 285 * mm) out.push(s.id + ': ' + (e.className || e.tagName) + ' ends at x ' + ((r.right - R.left) / mm).toFixed(1) + ' y ' + ((r.bottom - R.top) / mm).toFixed(1)); } for (const e of s.querySelectorAll('svg text')) { const r = e.getBoundingClientRect(); if (r.width && (r.right - R.left > 291 * mm || r.left - R.left < 6 * mm)) out.push(s.id + ': text runs out: ' + e.textContent.slice(0, 40)); } } return out; });
  over.forEach(o => console.log('TOO FAR  ' + o)); bad.forEach(o => console.log('FAILED  ' + o));
  await p.pdf({ path: process.argv[3], preferCSSPageSize: true, printBackground: true, outline: true, tagged: true }); await b.close();
})();
