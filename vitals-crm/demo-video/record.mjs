// Records a narrated walkthrough of Vitals CRM. Free tools only: Playwright, macOS `say`, ffmpeg.
import { chromium } from 'playwright';
import ffmpeg from 'ffmpeg-static';
import { execFileSync, spawn } from 'node:child_process';
import { mkdtempSync, rmSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const app = join(here, '..');
const work = mkdtempSync(join(tmpdir(), 'vitals-video-'));
const PORT = 3100, BASE = `http://localhost:${PORT}`, SIZE = { width: 1280, height: 720 };
mkdirSync(join(here, 'out'), { recursive: true });

// A fresh, throwaway copy of the sample data, so the recording never touches real records.
const env = { ...process.env, PORT: String(PORT), DB_PATH: join(work, 'demo.db'), DEMO_DB: join(work, 'demo.db'), PUBLIC_URL: BASE, ANTHROPIC_API_KEY: '' };
execFileSync(process.execPath, ['scripts/demo.js'], { cwd: app, env });
const server = spawn(process.execPath, ['server.js'], { cwd: app, env });
await new Promise(r => server.stdout.once('data', r));

/** Speaks one line to a file and returns its length in milliseconds. */
function speak(text, i) {
  const file = join(work, `line-${i}.aiff`);
  execFileSync('say', ['-v', 'Samantha', '-r', '172', '-o', file, text]);
  const seconds = Number(/duration: ([\d.]+)/.exec(execFileSync('afinfo', [file]).toString())[1]);
  return { file, ms: seconds * 1000 };
}

// Cursor and captions. They are popovers so they stay above the app's dialogs.
function overlay() {
  const start = () => {
    const make = (id, css) => {
      const el = document.createElement('div');
      el.id = id;
      el.popover = 'manual';
      el.style.cssText = `position:fixed;inset:auto;margin:0;border:0;padding:0;overflow:visible;pointer-events:none;${css}`;
      document.body.append(el);
      el.showPopover();
      return el;
    };
    const caption = make('vid-caption', 'left:50%;bottom:22px;transform:translateX(-50%);width:max-content;max-width:900px;background:#06262b;color:#fff;font:600 20px/1.4 system-ui;padding:12px 22px;border-radius:10px;text-align:center;opacity:0;');
    const cursor = make('vid-cursor', 'left:640px;top:360px;width:26px;height:26px;background:transparent;transition:left .6s ease-in-out,top .6s ease-in-out;');
    cursor.innerHTML = '<svg width="26" height="26" viewBox="0 0 24 24"><path d="M5 3l14 9-7 1-3 7z" fill="#fff" stroke="#000" stroke-width="1.5"/></svg>';
    const raise = () => { for (const el of [caption, cursor]) { el.hidePopover(); el.showPopover(); } };
    new MutationObserver(m => m.some(x => x.target.tagName === 'DIALOG') && raise())
      .observe(document.body, { attributes: true, attributeFilter: ['open'], subtree: true });
    window.vid = {
      move: (x, y) => { cursor.style.left = `${x}px`; cursor.style.top = `${y}px`; },
      say: t => { caption.textContent = t; caption.style.opacity = t ? '1' : '0'; },
      card: (title, sub) => {
        const el = make('vid-card', 'inset:0;width:100vw;height:100vh;max-width:none;max-height:none;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;background:#00474f;color:#fff;font-family:system-ui;text-align:center;');
        for (const [text, css] of [[title, 'font-size:64px;font-weight:700'], [sub, 'font-size:26px']]) {
          const line = document.createElement('div');
          line.textContent = text;
          line.style.cssText = css;
          el.append(line);
        }
        raise();
      },
      uncard: () => document.querySelector('#vid-card')?.remove(),
    };
  };
  if (document.readyState === 'loading') addEventListener('DOMContentLoaded', start); else start();
}

const browser = await chromium.launch();
const context = await browser.newContext({ viewport: SIZE, bypassCSP: true, recordVideo: { dir: work, size: SIZE } });
await context.addInitScript(overlay);
const page = await context.newPage();
const t0 = Date.now();
page.setDefaultTimeout(15_000);
page.on('dialog', d => d.accept());
const errors = [];
page.on('pageerror', e => errors.push(e.message));

const wait = ms => page.waitForTimeout(ms);
const audio = [];
/** One beat: show the caption, speak the line, run the actions, and hold until the line is over. */
async function scene(caption, line, actions = async () => {}) {
  const voice = speak(line, audio.length);
  await page.evaluate(t => window.vid.say(t), caption);
  const start = Date.now();
  audio.push({ file: voice.file, at: start - t0 });
  await actions();
  await wait(Math.max(0, voice.ms - (Date.now() - start)) + 500);
  console.log(`${((start - t0) / 1000).toFixed(1)}s ${caption}`);
}

async function point(locator) {
  const el = typeof locator === 'string' ? page.locator(locator).first() : locator;
  await el.scrollIntoViewIfNeeded();
  const box = await el.boundingBox();
  await page.evaluate(([x, y]) => window.vid.move(x, y), [box.x + Math.min(box.width / 2, 120), box.y + box.height / 2]);
  await wait(700);
  return el;
}
const click = async locator => { await (await point(locator)).click(); await wait(600); };
const type = async (locator, text) => { const el = await point(locator); await el.click(); await el.pressSequentially(text, { delay: 45 }); };
const choose = async (locator, contains) => {
  const el = await point(locator);
  const value = await el.evaluate((s, t) => [...s.options].find(o => o.text.includes(t)).value, contains);
  await el.selectOption(value);
  await wait(400);
};
const fill = async (locator, value) => { await (await point(locator)).fill(value); await wait(250); };
const nav = name => click(page.locator('nav a', { hasText: name }));
const btn = name => page.getByRole('button', { name, exact: true }).first();
const dlg = sel => page.locator(`#dialog ${sel}`).first();
const scrollTo = async text => {
  await page.getByRole('heading', { name: text }).evaluate(el => el.scrollIntoView({ behavior: 'smooth', block: 'start' }));
  await wait(1200);
};
const top = () => page.evaluate(() => scrollTo({ top: 0, behavior: 'smooth' }));

await page.goto(BASE);
await page.evaluate(() => window.vid.card('Vitals CRM', 'Stock, orders, customers and loyalty for Vitals Drug Store'));
await scene('', 'This is Vitals C R M. One place for your stock, your orders, your customers, and your loyalty programme. Everything you will see uses made up sample data.');
await page.evaluate(() => window.vid.uncard());

await scene('Sign in', 'Each staff member signs in with their own login. Sales, warehouse and administrators each get their own level of access.', async () => {
  await type('input[name=email]', 'demo@example.test');
  await type('input[name=password]', 'demo-password-local');
  await click(btn('Sign in'));
});

await scene('Dashboard: what needs attention today', 'The dashboard starts with what needs attention: medicines running low, and batches close to expiry.', async () => {
  await point('.table >> nth=0');
  await wait(1200);
  await point('.table >> nth=1');
});
await scene('Reports: sales, unpaid amounts, loyalty, representatives', 'Below are the business numbers, sales by representative, and your best selling medicines.', async () => {
  await scrollTo('Business');
  await wait(1500);
  await scrollTo('Top medicines');
});

await top();
await scene('Stock: what you have in hand right now', 'The stock page shows every medicine, its composition, price, and how many units are free to sell.', async () => {
  await nav('Stock');
  await type('input[type=search]', 'para');
  await wait(800);
  await fill('input[type=search]', '');
});

await scene('Add a medicine: type the name', 'To add a medicine, type its name and press find composition. The system looks it up for you.', async () => {
  await click(btn('Add medicine'));
  await type('#dialog input[name=name]', 'Lipitor');
  await click(btn('Find composition'));
  await page.locator('#dialog .error', { hasText: /Filled in|Nothing reliable/ }).waitFor({ timeout: 40_000 });
});
if (!await dlg('textarea[name=composition]').inputValue()) throw new Error('The composition search returned nothing. Run again.');
await scene('Always check the composition against the pack', 'It fills in the details, but a person must check them against the pack and tick the box. Buyers will rely on this information.', async () => {
  await point('#dialog textarea[name=composition]');
});
await scene('Add price, quantity, batch and expiry', 'Then add the selling price, and the stock you hold, with its batch number and expiry date.', async () => {
  await fill('#dialog input[name=price]', '45');
  await fill('#dialog input[name=qty]', '600');
  await fill('#dialog input[name=batch_no]', 'LP-2210');
  await fill('#dialog input[name=expiry]', '2028-08-31');
  await click(dlg('input[name=confirmed]'));
  await click(dlg('button[type=submit]'));
});
await scene('Every batch and every change is recorded', 'Each batch is tracked separately, with a history of who changed what, and why. Expired units are never offered for sale.', async () => {
  await point('.table >> nth=0');
  await scrollTo('History');
});

await top();
await scene('Incoming shipments add stock when received', 'When a supplier shipment arrives, mark it received, enter the batch details, and the stock goes up by itself.', async () => {
  await nav('Shipments');
  await click(btn('Receive'));
  await fill('#dialog input[name=batch_no]', 'IB-1209');
  await fill('#dialog input[name=expiry]', '2028-05-31');
  await click(dlg('button[type=submit]'));
});

await scene('New order: stock is reserved at once', 'Now an order. Choose the pharmacy, the medicine, and the number of units. This customer also uses five hundred loyalty points as a discount.', async () => {
  await nav('Orders');
  await click(btn('New order'));
  await choose('#dialog select[name=customer_id]', 'Al Noor');
  await choose('#dialog select[name=medicine_id]', 'Sample Para');
  await fill('#dialog input[name=qty]', '700');
  await fill('#dialog input[name=redeem]', '500');
  await click(dlg('button[type=submit]'));
  await page.locator('.invoice').waitFor();
});
await scene('A tax invoice with VAT, ready to print', 'The units are reserved straight away, and the system writes a tax invoice, with the points discount and V A T.', async () => {
  await point('.totals');
  await wait(1500);
  await point(btn('Print invoice'));
});
await scene('Delivery removes the stock and awards points', 'When the order is delivered, the units leave stock. Because this is a bulk order, the customer earns new points.', async () => {
  await click(btn('Mark delivered'));
  await point(page.getByText(/Earned \d+ loyalty points/));
});

await scene('Customers, segments, tiers and points', 'The customer list shows who is active, who is slipping away, their loyalty tier, and their points.', async () => {
  await nav('Customers');
  await point('.table');
});
await scene('One page per pharmacy', 'Open a customer to see their orders, follow ups, every contact with them, and each point earned or spent.', async () => {
  await click(page.getByRole('link', { name: 'Sample Al Noor Pharmacy' }));
  await scrollTo('Tasks and follow-ups');
  await wait(900);
  await scrollTo('Loyalty history');
});
await top();
await scene('QR sign-up and referrals', 'New buyers can register by scanning a Q R code. A referral code rewards the customer who introduced them.', async () => {
  await click(btn('Referral QR'));
  await wait(2500);
  await click(btn('Close'));
});

await scene('Sales pipeline', 'The pipeline follows possible deals from first contact through to won or lost.', async () => {
  await nav('Pipeline');
  await click(btn('New opportunity'));
  await choose('#dialog select[name=customer_id]', 'Marina');
  await type('#dialog input[name=title]', 'Monthly supply contract');
  await fill('#dialog input[name=value]', '25000');
  await click(dlg('button[type=submit]'));
});
await scene('Follow-ups so nobody is forgotten', 'Follow ups are created automatically for new customers and after deliveries, so nobody is forgotten.', async () => {
  await nav('Follow-ups');
  await point('.table');
});
await scene('Messages: queued here, sent by your staff', 'Welcome, reward and campaign messages wait in a queue. Nothing sends itself yet. A staff member opens each one in WhatsApp and sends it.', async () => {
  await nav('Messages');
  await point(page.getByRole('link', { name: 'Open WhatsApp' }).first());
});

await scene('Settings: loyalty rules and staff logins', 'The administrator sets the loyalty rules and V A T, and creates staff logins.', async () => {
  await nav('Settings');
  await point('input[name=bulk_min_aed]');
  await wait(1200);
  await scrollTo('Staff');
});
await scene('Import, export, and the future WhatsApp bot', 'You can import your existing lists, and export everything. A feed of prices, composition and available units is ready for the WhatsApp bot, once that is built.', async () => {
  await scrollTo('Connections');
});

await page.evaluate(() => { window.vid.say(''); window.vid.card('Vitals CRM', 'Next step: put it online and load your real stock'); });
await scene('', 'That is Vitals C R M. The next step is to put it online, and load your real stock.');
await wait(800);

const video = page.video();
await context.close();
const raw = await video.path();
await browser.close();
server.kill();

// Lay each spoken line at the moment its scene started.
const output = join(here, 'out', 'vitals-crm-demo.mp4');
const delays = audio.map((a, i) => `[${i + 1}:a]adelay=${Math.round(a.at)}:all=1[a${i}]`);
execFileSync(ffmpeg, [
  '-y', '-i', raw, ...audio.flatMap(a => ['-i', a.file]),
  '-filter_complex', `${delays.join(';')};${audio.map((_, i) => `[a${i}]`).join('')}amix=inputs=${audio.length}:normalize=0[mix]`,
  '-map', '0:v', '-map', '[mix]', '-r', '30', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', output,
], { stdio: 'pipe' });
rmSync(work, { recursive: true, force: true }); // the temporary folder made above
console.log('Saved', output, errors.length ? `Page errors: ${errors.join('; ')}` : 'No page errors');
