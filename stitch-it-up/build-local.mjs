// Packs the whole app into one file you can double-click: dist/Stitch It Up.html
import { build } from 'esbuild';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';

const need = createRequire(import.meta.url).resolve, here = (f) => new URL(f, import.meta.url);
const js = (await build({
  entryPoints: [here('js/app.js').pathname], bundle: true, format: 'esm', minify: true, write: false, legalComments: 'inline', charset: 'utf8',
  plugins: [{ name: 'three', setup(b) { b.onResolve({ filter: /^https:.*three\.module/ }, () => ({ path: need('three').replace(/three\.cjs$/, 'three.module.min.js') })); } }],
})).outputFiles[0].text;
const font = (await readFile(need('@fontsource-variable/rethink-sans/files/rethink-sans-latin-wght-normal.woff2'))).toString('base64');
const css = `@font-face{font-family:"Rethink Sans";font-weight:400 800;src:url(data:font/woff2;base64,${font})}\n${await readFile(here('style.css'), 'utf8')}`;
// The page may talk to Google's Gemini address and nothing else.
const policy = "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; font-src data:; connect-src https://generativelanguage.googleapis.com; base-uri 'none'; form-action 'none'";

let html = await readFile(here('index.html'), 'utf8');
const swap = (from, to) => { const next = html.replace(from, () => to); if (next === html) throw new Error(`index.html no longer contains ${from}`); html = next; };
swap(/<link rel="preconnect"[^>]*>\n<link rel="stylesheet" href="https:[^>]*>\n/, `<meta http-equiv="Content-Security-Policy" content="${policy}">\n`);
swap('<link rel="stylesheet" href="style.css">', `<style>${css}</style>`);
swap('<script type="module" src="js/app.js"></script>', `<script type="module">${js.replace(/<\/script/gi, '<\\/script')}</script>`);
await mkdir(here('dist/'), { recursive: true });
await writeFile(here('dist/Stitch It Up.html'), html);
console.log(`dist/Stitch It Up.html, ${Math.round(html.length / 1024)} KB`);
