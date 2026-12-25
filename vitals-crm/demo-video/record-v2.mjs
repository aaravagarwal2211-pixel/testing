// Records the full narrated walkthrough of Vitals CRM. Free tools only: Playwright, macOS `say`, ffmpeg.
// Run:  node record-v2.mjs        (FAST=1 node record-v2.mjs  rehearses quickly, to check every step works)
import { chromium } from 'playwright';
import ffmpeg from 'ffmpeg-static';
import { execFileSync, spawn } from 'node:child_process';
import { mkdtempSync, rmSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const FAST = Boolean(process.env.FAST);
const S = FAST ? 0.12 : 1; // every pause is multiplied by this
const here = dirname(fileURLToPath(import.meta.url));
const app = join(here, '..');
const work = mkdtempSync(join(tmpdir(), 'vitals-video-'));
const PORT = 3100, BASE = `http://localhost:${PORT}`, SIZE = { width: 1280, height: 720 };
mkdirSync(join(here, 'out'), { recursive: true });

// A fresh, throwaway copy of the sample data, so the recording never touches real records.
const env = { ...process.env, PORT: String(PORT), DB_PATH: join(work, 'demo.db'), DEMO_DB: join(work, 'demo.db'), PUBLIC_URL: BASE, ANTHROPIC_API_KEY: '' };
execFileSync(process.execPath, ['scripts/demo.js'], { cwd: app, env });
execFileSync(process.execPath, [join(here, 'prep.mjs')], { cwd: here, env });
const server = spawn(process.execPath, ['server.js'], { cwd: app, env });
await new Promise(r => server.stdout.once('data', r));

/** Speaks one line to a file and returns its length in milliseconds. */
function speak(text, i) {
  const file = join(work, `line-${i}.aiff`);
  execFileSync('say', ['-v', 'Samantha', '-r', '168', '-o', file, text]);
  const seconds = Number(/duration: ([\d.]+)/.exec(execFileSync('afinfo', [file]).toString())[1]);
  return { file, ms: seconds * 1000 };
}

// Everything drawn on top of the app: cursor, click ripples, lower-third caption, spotlight, progress bar, chapter cards.
// They are popovers so they stay above the app's dialogs.
function overlay() {
  const start = () => {
    const style = document.createElement('style');
    style.textContent = `
      @keyframes v-rise { from { opacity: 0; transform: translateY(26px); } }
      @keyframes v-ripple { from { opacity: .7; transform: scale(.2); } to { opacity: 0; transform: scale(1.6); } }
      #vid-card > * { animation: v-rise .7s cubic-bezier(.2,.7,.2,1) backwards; }
      #vid-card > :nth-child(2) { animation-delay: .12s; } #vid-card > :nth-child(3) { animation-delay: .24s; }`;
    document.head.append(style);
    const make = (id, css) => {
      const el = document.createElement('div');
      el.id = id;
      el.popover = 'manual';
      el.style.cssText = `position:fixed;inset:auto;margin:0;border:0;padding:0;overflow:visible;pointer-events:none;${css}`;
      document.body.append(el);
      el.showPopover();
      return el;
    };
    const bar = make('vid-progress', 'left:0;top:0;width:100vw;height:5px;background:rgba(255,255,255,.25);');
    const fill = document.createElement('div');
    fill.style.cssText = 'height:100%;width:0;background:#7fe3ee;transition:width 1.2s ease-in-out;';
    bar.append(fill);
    const spot = make('vid-spot', 'left:0;top:0;width:0;height:0;border-radius:12px;border:3px solid #fff;box-shadow:0 0 0 100vmax rgba(3,22,26,.58);opacity:0;transition:all .6s cubic-bezier(.4,0,.2,1);background:transparent;');
    const caption = make('vid-caption', 'left:36px;bottom:28px;width:max-content;max-width:780px;background:rgba(5,34,39,.94);color:#fff;font-family:system-ui;padding:12px 22px 14px;border-radius:10px;border-left:6px solid #7fe3ee;opacity:0;transition:opacity .4s;');
    const label = document.createElement('div');
    label.style.cssText = 'font:700 15px/1.4 system-ui;letter-spacing:.08em;text-transform:uppercase;color:#7fe3ee;';
    const text = document.createElement('div');
    text.style.cssText = 'font:600 24px/1.35 system-ui;';
    caption.append(label, text);
    const cursor = make('vid-cursor', 'left:640px;top:360px;width:26px;height:26px;background:transparent;transition:left .7s cubic-bezier(.4,0,.2,1),top .7s cubic-bezier(.4,0,.2,1);');
    cursor.innerHTML = '<svg width="26" height="26" viewBox="0 0 24 24"><path d="M5 3l14 9-7 1-3 7z" fill="#fff" stroke="#000" stroke-width="1.5"/></svg>';
    const raise = () => { for (const el of document.querySelectorAll('#vid-progress,#vid-spot,#vid-caption,#vid-cursor,#vid-card')) { el.hidePopover(); el.showPopover(); } };
    new MutationObserver(m => m.some(x => x.target.tagName === 'DIALOG') && raise())
      .observe(document.body, { attributes: true, attributeFilter: ['open'], subtree: true });
    const app = () => document.querySelector('#app');
    window.vid = {
      move: (x, y) => { cursor.style.left = `${x}px`; cursor.style.top = `${y}px`; },
      ripple: (x, y) => {
        const r = make('vid-ripple', `left:${x - 28}px;top:${y - 28}px;width:56px;height:56px;border-radius:50%;border:3px solid #7fe3ee;animation:v-ripple .6s ease-out forwards;`);
        raise();
        setTimeout(() => r.remove(), 700);
      },
      say: (chapter, t) => { label.textContent = chapter; text.textContent = t; caption.style.opacity = t ? '1' : '0'; },
      progress: share => { fill.style.width = `${share * 100}%`; },
      ring: (x, y, w, h) => { Object.assign(spot.style, { left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px`, opacity: '1' }); },
      unring: () => { spot.style.opacity = '0'; },
      zoom: (cx, cy, scale) => {
        document.documentElement.style.overflowX = 'hidden';
        Object.assign(app().style, { transformOrigin: `${cx}px ${cy + scrollY}px`, transition: 'transform 1s cubic-bezier(.4,0,.2,1)', transform: `scale(${scale})` });
      },
      unzoom: () => { app().style.transform = 'scale(1)'; },
      card: (number, title, sub, dark) => {
        document.querySelector('#vid-card')?.remove();
        const bg = dark ? '#031c20' : 'linear-gradient(150deg,#00323a,#00525b 60%,#2a8a96)';
        const el = make('vid-card', `inset:0;width:100vw;height:100vh;max-width:none;max-height:none;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;background:${bg};color:#fff;font-family:system-ui;text-align:center;opacity:0;transition:opacity .5s ease;`);
        for (const [t, css] of [[number, 'font-size:26px;font-weight:700;letter-spacing:.3em;color:#7fe3ee'], [title, 'font-size:68px;font-weight:700;line-height:1.1;max-width:1000px'], [sub, 'font-size:28px;color:#cfeff3;max-width:900px']]) {
          if (!t) continue;
          const line = document.createElement('div');
          line.textContent = t;
          line.style.cssText = css;
          el.append(line);
        }
        raise();
        requestAnimationFrame(() => requestAnimationFrame(() => { el.style.opacity = '1'; }));
      },
      uncard: () => { const el = document.querySelector('#vid-card'); if (el) { el.style.opacity = '0'; setTimeout(() => el.remove(), 550); } },
    };
  };
  if (document.readyState === 'loading') addEventListener('DOMContentLoaded', start); else start();
}

const browser = await chromium.launch();
const context = await browser.newContext({ viewport: SIZE, bypassCSP: true, recordVideo: { dir: work, size: SIZE } });
await context.addInitScript(overlay);
const t0 = Date.now();
const page = await context.newPage();
page.setDefaultTimeout(15_000);
page.on('dialog', d => d.accept());
const errors = [];
page.on('pageerror', e => errors.push(e.message));

const wait = ms => page.waitForTimeout(ms * S);
const audio = [];
let chapter = '', chapters = 0, chapterNo = 0;
const TOTAL_CHAPTERS = 13;

/** One beat: show the caption, speak the line, run the actions, and hold until the line is over. */
async function scene(caption, line, actions = async () => {}) {
  const voice = speak(line, audio.length);
  await page.evaluate(([c, t]) => window.vid.say(c, t), [chapter, caption]);
  const start = Date.now();
  audio.push({ file: voice.file, at: start - t0 });
  await actions();
  if (!FAST) await page.waitForTimeout(Math.max(0, voice.ms - (Date.now() - start)) + 450);
  console.log(`${((start - t0) / 1000).toFixed(1)}s  ${chapter ? `[${chapter}] ` : ''}${caption}`);
}

/** A chapter opener: a full-screen card with the chapter name, spoken over, then a fade back to the app. */
async function openChapter(title, sub, line) {
  chapterNo++;
  chapter = title;
  await page.evaluate(([n, t, s]) => { window.vid.say('', ''); window.vid.unring(); window.vid.unzoom(); window.vid.card(n, t, s); window.vid.progress(0); }, [String(chapterNo).padStart(2, '0'), title, sub]);
  await page.evaluate(share => window.vid.progress(share), (chapterNo - 1) / TOTAL_CHAPTERS);
  await scene('', line);
  await page.evaluate(share => { window.vid.uncard(); window.vid.progress(share); }, chapterNo / TOTAL_CHAPTERS);
  await wait(700);
}

async function locate(locator) {
  const el = typeof locator === 'string' ? page.locator(locator).first() : locator;
  await el.scrollIntoViewIfNeeded();
  return el;
}
async function point(locator) {
  const el = await locate(locator);
  const box = await el.boundingBox();
  await page.evaluate(([x, y]) => window.vid.move(x, y), [box.x + Math.min(box.width / 2, 120), box.y + box.height / 2]);
  await wait(800);
  return el;
}
const click = async locator => {
  const el = await point(locator);
  const box = await el.boundingBox();
  await page.evaluate(([x, y]) => window.vid.ripple(x, y), [box.x + Math.min(box.width / 2, 120), box.y + box.height / 2]);
  await el.click();
  await wait(700);
};
const type = async (locator, text) => { const el = await point(locator); await el.click(); await el.pressSequentially(text, { delay: 55 * S }); await wait(300); };
const choose = async (locator, contains) => {
  const el = await point(locator);
  const value = await el.evaluate((s, t) => [...s.options].find(o => o.text.includes(t)).value, contains);
  await el.selectOption(value);
  await wait(450);
};
const fill = async (locator, value) => { await (await point(locator)).fill(value); await wait(300); };
const nav = name => click(page.locator('nav').getByRole('link', { name, exact: true }));
const btn = name => page.getByRole('button', { name, exact: true }).first();
const dlg = sel => page.locator(`#dialog ${sel}`).first();
const heading = text => page.getByRole('heading', { name: text }).first();
/** A spotlight: the rest of the screen dims, and a white outline holds the thing being talked about. */
async function ring(locator, pad = 10) {
  const el = await locate(locator);
  await wait(300);
  const b = await el.boundingBox();
  await page.evaluate(r => window.vid.ring(...r), [b.x - pad, b.y - pad, b.width + 2 * pad, b.height + 2 * pad]);
  await wait(900);
}
const unring = () => page.evaluate(() => window.vid.unring());
/** A slow push-in on part of the screen. */
async function zoom(locator, scale = 1.3) {
  const el = await locate(locator);
  await wait(300);
  const b = await el.boundingBox();
  await page.evaluate(a => window.vid.zoom(...a), [b.x + b.width / 2, b.y + b.height / 2, scale]);
  await wait(1100);
}
const unzoom = async () => { await page.evaluate(() => window.vid.unzoom()); await wait(1000); };
const scrollTo = async text => {
  await heading(text).evaluate(el => el.scrollIntoView({ behavior: 'smooth', block: 'start' }));
  await wait(1300);
};
const top = async () => { await page.evaluate(() => scrollTo({ top: 0, behavior: 'smooth' })); await wait(900); };
const go = async hash => { await page.evaluate(h => { location.hash = h; }, hash); await wait(1000); };
const closeDialog = () => click(btn('Close'));

// ============================================================ INTRO
await page.goto(BASE);
await page.evaluate(() => window.vid.card('', 'Vitals CRM', 'Stock, orders, customers and payments in one place', true));
await scene('', 'This is Vitals C R M, built for Vitals Drug Store. One place to see your stock, sell it, get paid for it, and keep your customers coming back. In the next few minutes, we will go through every feature. Everything you see is made up sample data.');
await page.evaluate(() => window.vid.uncard());
await wait(700);

// ============================================================ 1 SIGN IN
await openChapter('Signing in', 'A login for every person, with the right access', 'First, signing in. Every member of staff has their own login.');
await scene('Each person has their own login and role', 'Sales staff handle customers and orders. Warehouse staff handle stock and deliveries. Administrators see everything, and only they can change prices and credit terms.', async () => {
  await type('input[name=email]', 'demo@example.test');
  await type('input[name=password]', 'demo-password-local');
  await click(btn('Sign in'));
});

// ============================================================ 2 DASHBOARD
await openChapter('The dashboard', 'What needs you today, and how the business is doing', 'The dashboard is the first thing you see each morning.');
await scene('What needs attention, in plain words', 'At the top is everything that needs attention. Medicines running low. Customers who have not paid on time. Pharmacy licences close to running out. And batches that are about to expire.', async () => {
  await zoom('section:has(h2:text("Needs attention")) .table >> nth=0', 1.25);
  await wait(1200);
  await unzoom();
  await ring('.table >> nth=1');
  await wait(1500);
  await unring();
  await ring('.table >> nth=2');
  await wait(1200);
  await unring();
});
await scene('Graphs: sales, stock, best sellers, pipeline', 'Below are four graphs. Sales for each of the last six months. How much of each medicine is free to sell. Your best sellers. And the value of deals still in the pipeline.', async () => {
  await scrollTo('Sales by month');
  await ring('.charts .chart >> nth=0');
  await wait(800);
  await unring();
  await point('.charts .chart >> nth=1');
  await wait(1500);
  await point('.charts .chart >> nth=2');
  await wait(1500);
  await point('.charts .chart >> nth=3');
});
await scene('Business numbers and sales representatives', 'Then the business numbers, such as unpaid amounts and repeat customers, and how each sales representative is doing.', async () => {
  await scrollTo('Business');
  await wait(1800);
  await scrollTo('Sales representatives');
});
await top();

// ============================================================ 3 STOCK
await openChapter('Stock', 'Always know exactly what you have, and what it is', 'Now stock. The number one job of this system.');
await scene('Every medicine, price and units free to sell', 'The stock page shows every medicine, its composition, its price, and how many units are free to sell right now. Units reserved for orders, or already expired, are not counted.', async () => {
  await nav('Stock');
  await type('input[type=search]', 'amox');
  await wait(900);
  await fill('input[type=search]', '');
});
await scene('Add a medicine: type its name', 'To add a new medicine, just type its name, and press find composition. The system looks it up for you.', async () => {
  await click(btn('Add medicine'));
  await type('#dialog input[name=name]', 'Lipitor');
  await click(btn('Find composition'));
  try {
    await page.locator('#dialog .error', { hasText: /Filled in|Nothing reliable/ }).waitFor({ timeout: 40_000 });
  } catch { /* the search service did not answer; the next scene fills it in by hand */ }
  if (!await dlg('textarea[name=composition]').inputValue()) {
    await fill('#dialog textarea[name=composition]', 'Atorvastatin 20 mg');
    await fill('#dialog input[name=strength]', '20 mg');
    await fill('#dialog input[name=form]', 'tablet');
  }
});
await scene('A person always checks the composition', 'It fills in the details, but a person must check them against the pack, and tick the box. A wrong composition sent to a buyer is a real risk, so the system never skips this step.', async () => {
  await ring('#dialog textarea[name=composition]');
  await wait(1000);
  await unring();
});
await scene('Price, quantity, batch and expiry date', 'Then add the selling price, and the stock you hold, with its batch number and expiry date.', async () => {
  await fill('#dialog input[name=price]', '45');
  await fill('#dialog input[name=qty]', '600');
  await fill('#dialog input[name=batch_no]', 'LP-2210');
  await fill('#dialog input[name=expiry]', '2028-08-31');
  await click(dlg('input[name=confirmed]'));
  await click(dlg('button[type=submit]'));
});
await scene('Every batch and every change is recorded', 'Each batch is tracked separately, with its own expiry date. A history shows who changed what, and why. Expired units are never offered for sale.', async () => {
  await ring('section:has(h2:text("Batches")) .table');
  await wait(1200);
  await unring();
  await scrollTo('History');
});
await top();

// ============================================================ 4 SCAN
await openChapter('Scan stock', 'Count a delivery with the phone camera', 'Warehouse staff do not need to type long codes. They can scan the box.');
await scene('Scan the barcode, type the number', 'On a phone, press scan a box, and point the camera at the barcode. Then type how many units there are. Here we type the barcode number instead, because this video was recorded on a computer.', async () => {
  await nav('Scan stock');
  await type('input[aria-label="Barcode number"]', '6291041500213');
  await click(btn('Find'));
});
await scene('The first time, say which medicine it is', 'The first time a box is scanned, pick which medicine it is. The system remembers it from then on.', async () => {
  await choose('main select', 'Sample Ibu');
  await click(btn('Link barcode'));
});
await scene('Some boxes fill in batch and expiry by themselves', 'Many medicine boxes carry a small square code that already holds the batch and expiry date, and the app reads those for you. Otherwise, type them in, and choose whether this is new stock, or a recount.', async () => {
  await fill('main input[name=qty]', '25');
  await fill('main input[name=batch_no]', 'IB-1301');
  await fill('main input[name=expiry]', '2028-09-30');
  await ring('main form >> nth=1');
  await wait(900);
  await unring();
  await click(btn('Save stock'));
});

// ============================================================ 5 RECALL
await openChapter('Batch recall', 'If a batch is bad, find every customer in seconds', 'Now the feature that matters most in a medicine business. Batch recall.');
await scene('Trace a batch to every customer', 'Say the supplier warns about one batch. Open the medicine, and press trace or recall. The system lists every order that used this batch, with the customer and their phone number.', async () => {
  await nav('Stock');
  await click(page.getByRole('link', { name: 'Sample Amox 500' }));
  await click(page.getByRole('link', { name: 'Trace or recall' }));
  await ring('.tiles');
  await wait(1000);
  await unring();
  await point('.table');
});
await scene('One press stops it being sold', 'Press recall this batch, and give a reason. The batch stops being sold at once, even through the future WhatsApp bot. Orders waiting for it cannot be sent out.', async () => {
  await click(btn('Recall this batch'));
  await type('#dialog input[name=reason]', 'Supplier safety notice');
  await click(dlg('button[type=submit]'));
  await point('p.error');
});
await scene('Customers are warned, with a follow-up task', 'Every customer who received the batch gets an urgent notice in the message queue, and a follow-up task is created to confirm they have returned it. Staff send the notices themselves.', async () => {
  await nav('Messages');
  await ring('.table tbody tr >> nth=0');
  await wait(1200);
  await unring();
});
await scene('An administrator can undo a mistake', 'If a recall was entered by mistake, an administrator can cancel it, and the batch can be sold again.', async () => {
  await go('#/batches/2');
  await click(btn('Cancel recall'));
});

// ============================================================ 6 SHIPMENTS
await openChapter('Shipments and reordering', 'Stock goes up when the delivery arrives, and the app tells you what to order', 'Next, incoming shipments, and knowing what to order.');
await scene('Receiving a shipment adds the stock', 'When a supplier shipment arrives, mark it received, enter the batch details, and the stock goes up by itself.', async () => {
  await nav('Shipments');
  await click(btn('Receive'));
  await fill('#dialog input[name=batch_no]', 'IB-1209');
  await fill('#dialog input[name=expiry]', '2028-05-31');
  await click(dlg('button[type=submit]'));
});
await scene('Suggested orders, from your real sales', 'Below, the system suggests what to order now. It looks at how fast each medicine really sells, allows for the supplier delivery time, adds a safety margin, and subtracts what is already on its way.', async () => {
  await scrollTo('Suggested to order now');
  await ring('section:has(h2:text("Suggested to order now")) .table');
  await wait(1500);
  await unring();
});
await top();

// ============================================================ 7 ORDERS
await openChapter('Orders and invoices', 'From order to delivery to payment', 'Now the heart of the business. Selling.');
await scene('A new order reserves the stock at once', 'To place an order, choose the pharmacy, the medicine, and the number of units. This customer also uses five hundred loyalty points as a discount. The units are reserved straight away, so nobody can sell them twice.', async () => {
  await nav('Orders');
  await click(btn('New order'));
  await choose('#dialog select[name=customer_id]', 'Al Noor');
  await choose('#dialog select[name=medicine_id]', 'Sample Para');
  await fill('#dialog input[name=qty]', '700');
  await fill('#dialog input[name=redeem]', '500');
  await click(dlg('button[type=submit]'));
  await page.locator('.invoice').waitFor();
});
await scene('A tax invoice with V A T, ready to print', 'The system writes the tax invoice, with the loyalty discount and V A T worked out. Print it, or save it as a P D F.', async () => {
  await zoom('.totals', 1.4);
  await wait(900);
  await unzoom();
  await point(btn('Print invoice'));
});
await scene('Delivery removes the stock and earns points', 'When the order is delivered, the units leave your stock. Because this is a bulk order, the customer earns new loyalty points.', async () => {
  await click(btn('Mark delivered'));
  await point(page.getByText(/Earned \d+ loyalty points/));
});
await scene('Record payments, and see what is owed', 'When money arrives, record the payment. The order shows what is still unpaid, and when the payment is due.', async () => {
  await click(btn('Record payment'));
  await fill('#dialog input[name=amount]', '3000');
  await click(dlg('button[type=submit]'));
  await point(page.getByText(/Payment due/).first());
});

// ============================================================ 8 CUSTOMERS
await openChapter('Customers', 'Every pharmacy and clinic, and the rules you set for them', 'Now your customers.');
await scene('Segments, loyalty tiers and points', 'The customer list shows who is active, who is slipping away, their loyalty tier, and their points. Licences that are ending soon are marked.', async () => {
  await nav('Customers');
  await point('.table');
  await ring('.table tbody tr >> nth=1');
  await wait(1200);
  await unring();
});
await scene('One page for each pharmacy', 'Open a customer to see their orders, what they owe, their credit limit, every contact with them, and every loyalty point earned or spent.', async () => {
  await click(page.getByRole('link', { name: 'Sample Marina Clinic' }));
  await ring('.tiles');
  await wait(1500);
  await unring();
  await scrollTo('Loyalty history');
});
await top();
await scene('A credit limit protects you', 'An administrator can set a credit limit for each customer. Here the limit is one thousand dirhams. An order that would take them over it is stopped, and the system says why.', async () => {
  await click(btn('Edit'));
  await fill('#dialog input[name=credit_limit]', '1000');
  await click(dlg('button[type=submit]'));
  await click(btn('New order'));
  await choose('#dialog select[name=medicine_id]', 'Sample Amox');
  await fill('#dialog input[name=qty]', '100');
  await click(dlg('button[type=submit]'));
  await page.locator('#dialog .error:not(:empty)').waitFor();
  await ring('#dialog .error');
  await wait(1200);
  await unring();
  await closeDialog();
});
await scene('An expired licence blocks sales', 'The same goes for pharmacy licences. This customer has a licence that ran out three days ago, so no order can be placed, or delivered, until an administrator updates it.', async () => {
  await nav('Customers');
  await click(page.getByRole('link', { name: 'Sample Gulf Care Pharmacy' }));
  await click(btn('New order'));
  await choose('#dialog select[name=medicine_id]', 'Sample Para');
  await fill('#dialog input[name=qty]', '5');
  await click(dlg('button[type=submit]'));
  await page.locator('#dialog .error:not(:empty)').waitFor();
  await ring('#dialog .error');
  await wait(1200);
  await unring();
  await closeDialog();
});
await scene('Overdue payments, in one list', 'And late payments appear on the dashboard, so nobody has to chase them from memory.', async () => {
  await nav('Dashboard');
  await ring('.table >> nth=1');
  await wait(1500);
  await unring();
});
await scene('QR sign-up and referrals', 'New buyers can register themselves by scanning a Q R code. Each customer also has a referral code, which rewards them when someone they introduce places an order.', async () => {
  await nav('Customers');
  await click(btn('Sign-up QR code'));
  await wait(2500);
  await closeDialog();
});

// ============================================================ 9 QUOTATIONS
await openChapter('Quotations', 'Send a price, and turn it into an order in one click', 'Not every buyer is ready to order straight away. That is what quotations are for.');
await scene('Make a quotation', 'Choose the customer, and the medicines. A quotation holds your price for fourteen days, and reserves no stock.', async () => {
  await nav('Quotations');
  await click(btn('New quotation'));
  await choose('#dialog select[name=customer_id]', 'Al Noor');
  await choose('#dialog select[name=medicine_id]', 'Sample Para');
  await fill('#dialog input[name=qty]', '300');
  await click(dlg('button[type=submit]'));
  await page.locator('.invoice').waitFor();
});
await scene('Send it on WhatsApp, or print it', 'Send it to the buyer on WhatsApp with one press, or print it.', async () => {
  await point(page.getByRole('link', { name: 'Send on WhatsApp' }));
  await zoom('.totals', 1.4);
  await unzoom();
});
await scene('When they accept, it becomes an order', 'When the buyer says yes, press turn into order. The order is made at the quoted price, with all the usual stock, licence and credit checks.', async () => {
  await click(btn('Turn into order'));
  await page.locator('.invoice').waitFor();
  await point(page.getByText(/Reserved/).first());
});

// ============================================================ 10 PIPELINE
await openChapter('Pipeline, follow-ups and messages', 'Nobody gets forgotten', 'Now, keeping every relationship moving.');
await scene('Track possible deals', 'The pipeline follows possible deals from the first conversation through to won, or lost.', async () => {
  await nav('Pipeline');
  await click(btn('New opportunity'));
  await choose('#dialog select[name=customer_id]', 'Marina');
  await type('#dialog input[name=title]', 'Monthly supply contract');
  await fill('#dialog input[name=value]', '25000');
  await click(dlg('button[type=submit]'));
  await ring('.tiles');
  await wait(1200);
  await unring();
});
await scene('Follow-ups are created for you', 'Follow ups are created automatically for new customers, and after each delivery, to ask about a repeat order. Anything late is marked.', async () => {
  await nav('Follow-ups');
  await point('.table');
});
await scene('Messages wait for your staff to send', 'Welcome messages, reward messages and campaigns wait in a queue. Nothing sends itself yet. A member of staff opens each one in WhatsApp, checks it, and sends it.', async () => {
  await nav('Messages');
  await point(page.getByRole('link', { name: 'Open WhatsApp' }).first());
});

// ============================================================ 11 SETTINGS
await openChapter('Settings and staff', 'You set the rules', 'The administrator sets the rules of the business.');
await scene('Loyalty, V A T, payment terms and ordering', 'Here the administrator sets the loyalty rules, V A T, how many days customers have to pay, how long a quotation lasts, and how the reorder suggestions work.', async () => {
  await nav('Settings');
  await ring('.row');
  await wait(1800);
  await unring();
});
await scene('Staff logins, and reset a sign-in', 'Below are the staff logins. An administrator can add a person, switch one off, or reset a forgotten password. If someone loses their phone, that reset also turns off their two-step sign-in.', async () => {
  await scrollTo('Staff');
  await ring('section:has(h2:text("Staff")) .table');
  await wait(1400);
  await unring();
});
await scene('Bring data in, take data out', 'Existing lists of medicines and customers can be imported from a spreadsheet, and everything can be exported again. A feed of prices, compositions and available units is also ready for the WhatsApp bot, once it is built.', async () => {
  await scrollTo('Bring data in');
  await wait(900);
  await scrollTo('Connections');
});

// ============================================================ 12 ACCOUNT
await openChapter('Your account and security', 'Passwords and two-step sign-in', 'And keeping all of this safe.');
await scene('Change your own password', 'Everyone can change their own password. Doing so signs them out of every other device.', async () => {
  await nav('My account');
  await click(btn('Change password'));
  await wait(1500);
  await closeDialog();
});
await scene('Two-step sign-in with an authenticator app', 'Turn on two-step sign-in, and a stolen password is no longer enough. Scan this code with Google Authenticator, or a similar app, and from then on, signing in also needs a six digit code from your phone.', async () => {
  await click(btn('Turn on'));
  await fill('#dialog input[name=password]', 'demo-password-local');
  await click(dlg('button[type=submit]'));
  await page.locator('#dialog img.qr').waitFor();
  await wait(2200);
  await closeDialog();
});
await scene('Backup codes, and protection against guessing', 'You also get eight backup codes, in case you lose your phone. And the system blocks anyone who keeps guessing passwords.', async () => {
  await wait(1200);
});

// ============================================================ 13 PHONE + BOT
await openChapter('On a phone, and on WhatsApp', 'Installs like an app, and a bot is ready to connect', 'Last, two things for later.');
await page.evaluate(() => window.vid.card('', 'Install it on a phone', 'Open the address in Chrome on Android, and choose Add to Home screen. It then opens full screen, like an app.', false));
await scene('', 'This is a web app, so it works on any phone. In Chrome on Android, choose add to home screen, and it opens full screen, with its own icon, like an app. The camera scanning you saw works there too.');
await page.evaluate(() => window.vid.card('', 'WhatsApp bot, ready to connect', 'It reads prices, compositions and available units. It never changes stock.', false));
await scene('', 'The WhatsApp bot you plan to build can connect to a read only feed of your medicines, prices and available units. It can record buyer enquiries, but it can never change your stock.');

// ============================================================ OUTRO
await page.evaluate(() => window.vid.card('', 'Vitals CRM', 'Next step: put it online, and load your real stock', true));
await page.evaluate(() => window.vid.progress(1));
await scene('', 'That is Vitals C R M. Stock, orders, payments and customers, in one place. The next step is to put it online, and load your real stock. Thank you for watching.');
await wait(1200);
const length = (Date.now() - t0) / 1000;

const video = page.video();
await context.close();
const raw = await video.path();
await browser.close();
server.kill();

// ============================================================ EDIT: voice, music, video fades
// 1. Each spoken line is cleaned up and laid at the moment its scene started.
// 2. A quiet chord pad is made from plain sine waves (no music is downloaded), and ducks under the voice.
// 3. Loudness is levelled, and the picture fades in and out.
const run = args => execFileSync(ffmpeg, ['-y', ...args], { stdio: 'pipe' });
const chords = [[110, 130.81, 164.81, 220], [87.31, 110, 130.81, 174.61], [130.81, 164.81, 196, 261.63], [98, 123.47, 146.83, 196]];
const padParts = chords.map((notes, i) => {
  const out = join(work, `chord-${i}.wav`);
  run([...notes.flatMap(f => ['-f', 'lavfi', '-i', `sine=frequency=${f}:duration=9`]),
    '-filter_complex', `${notes.map((_, k) => `[${k}:a]volume=0.05[n${k}]`).join(';')};${notes.map((_, k) => `[n${k}]`).join('')}amix=inputs=${notes.length}:normalize=0,afade=t=in:d=2.5,afade=t=out:st=6.5:d=2.5,lowpass=f=1100[o]`,
    '-map', '[o]', out]);
  return out;
});
const pad = join(work, 'pad.wav');
run([...padParts.flatMap(p => ['-i', p]), '-filter_complex', `${padParts.map((_, i) => `[${i}:a]`).join('')}concat=n=${padParts.length}:v=0:a=1,aecho=0.8:0.6:700|1100:0.3|0.2[o]`, '-map', '[o]', pad]);

const voiceChain = audio.map((a, i) => `[${i + 1}:a]highpass=f=90,acompressor=threshold=-20dB:ratio=3:attack=10:release=150,volume=1.5,adelay=${Math.round(a.at)}:all=1[a${i}]`);
const musicIndex = audio.length + 1;
const output = join(here, 'out', 'vitals-crm-demo-2.mp4');
run([
  '-i', raw, ...audio.flatMap(a => ['-i', a.file]), '-stream_loop', '-1', '-i', pad,
  '-filter_complex', [
    ...voiceChain,
    `${audio.map((_, i) => `[a${i}]`).join('')}amix=inputs=${audio.length}:normalize=0[voice]`,
    `[${musicIndex}:a]atrim=0:${length + 1},volume=0.9,afade=t=in:d=2,afade=t=out:st=${Math.max(0, length - 3)}:d=3[music]`,
    '[voice]asplit=2[v1][v2]',
    '[music][v2]sidechaincompress=threshold=0.02:ratio=9:attack=40:release=600[ducked]',
    '[v1][ducked]amix=inputs=2:normalize=0:duration=first[mix]',
    '[mix]loudnorm=I=-16:TP=-1.5:LRA=11[audio]',
    `[0:v]fade=t=in:d=0.6,fade=t=out:st=${Math.max(0, length - 0.9)}:d=0.9[video]`,
  ].join(';'),
  '-map', '[video]', '-map', '[audio]', '-r', '30', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', String(length), output,
]);
rmSync(work, { recursive: true, force: true }); // the temporary folder made above
console.log('Saved', output, `${length.toFixed(0)}s`, errors.length ? `Page errors: ${errors.join('; ')}` : 'No page errors');
