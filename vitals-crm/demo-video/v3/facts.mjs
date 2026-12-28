// Collects what the backend slides show, from a real server on throwaway data. Nothing on those slides is typed by hand.
//   node facts.mjs <work folder> [large database for the speed test]
import { spawn, spawnSync } from 'node:child_process';
import { copyFileSync, readdirSync, readFileSync, rmSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { DatabaseSync } from 'node:sqlite';

const app = join(dirname(fileURLToPath(import.meta.url)), '../..'), [work, big] = process.argv.slice(2), KEY = 'sample-key';
async function serve(source, port, name) {
  const db = join(work, 'db', `${name}.db`), backups = join(work, 'db', `${name}-backups`);
  for (const end of ['', '-wal', '-shm']) rmSync(db + end, { force: true });
  copyFileSync(source, db);
  const server = spawn(process.execPath, ['server.js'], { cwd: app, env: { ...process.env, PORT: port, DB_PATH: db, BACKUP_DIR: backups, PUBLIC_URL: `http://localhost:${port}`, ANTHROPIC_API_KEY: '', BOT_API_KEY: KEY } });
  const base = `http://localhost:${port}`;
  for (let i = 0; i < 80; i++) { try { await fetch(`${base}/healthz`); break; } catch { await new Promise(r => setTimeout(r, 100)); } }
  const login = async (email, password = 'demo-password-local') => { const r = await fetch(`${base}/api/login`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ email, password }) }); return { status: r.status, body: await r.json(), cookie: r.headers.get('set-cookie')?.split(';')[0] }; };
  return { base, server, db, backups, login };
}
const bot = { authorization: `Bearer ${KEY}`, 'content-type': 'application/json' }, facts = {};
const s = await serve(join(work, 'base.db'), 3380, 'facts');
facts.products = await (await fetch(`${s.base}/api/bot/products?q=amox`, { headers: bot })).json();
facts.noKey = (await fetch(`${s.base}/api/bot/products`)).status;
facts.enquiry = await (await fetch(`${s.base}/api/bot/enquiry`, { method: 'POST', headers: bot, body: JSON.stringify({ phone: '0500000088', name: 'Cedar Pharmacy', message: 'Can I order 20 Omeprazole?', order_request: true }) })).json();
const store = await s.login('store@example.test');
const refused = await fetch(`${s.base}/api/changes`, { headers: { cookie: store.cookie } });
facts.refused = { status: refused.status, body: await refused.json() };
facts.tries = []; for (let i = 0; i < 9; i++) { const r = await s.login('sales@example.test', 'wrong'); facts.tries.push([r.status, r.body.error]); }
const head = await fetch(s.base); facts.csp = head.headers.get('content-security-policy');
facts.health = await (await fetch(`${s.base}/healthz`)).text();
facts.backups = readdirSync(s.backups);
const db = new DatabaseSync(s.db);
facts.tables = db.prepare("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name").all().map(t => t.name);
facts.password = db.prepare("SELECT pass FROM users WHERE email='sales@example.test'").get().pass.slice(0, 40);
facts.botTask = db.prepare("SELECT title FROM tasks WHERE title LIKE 'WhatsApp%'").get().title;
db.close(); s.server.kill();
const routes = readFileSync(join(app, 'src/api.js'), 'utf8'); facts.api = (routes.match(/^\s*\['(GET|POST|PATCH|DELETE)'/gm) ?? []).length;
facts.packages = Object.keys(JSON.parse(readFileSync(join(app, 'package.json'), 'utf8')).dependencies);

const t = spawnSync(process.execPath, ['--test', '--test-reporter=spec', 'test/*.test.js'], { cwd: app, encoding: 'utf8' });
facts.tests = { names: [...t.stdout.matchAll(/^\s*✔ (.+?) \(/gm)].map(m => m[1]), pass: Number(/pass (\d+)/.exec(t.stdout)[1]), fail: Number(/fail (\d+)/.exec(t.stdout)[1]) };

if (big && existsSync(big)) {
  const b = await serve(big, 3381, 'big'), d = new DatabaseSync(b.db);
  facts.size = Object.fromEntries(['medicines', 'customers', 'orders'].map(x => [x, d.prepare(`SELECT COUNT(*) n FROM ${x}`).get().n]));
  facts.bigUser = d.prepare("SELECT email FROM users WHERE role='admin'").get().email; d.close();
  const me = await b.login(facts.bigUser, process.env.BIG_PASSWORD), get = { headers: { cookie: me.cookie } };
  facts.bigLogin = me.status; facts.speed = {};
  for (const [label, path] of [['Dashboard', 'reports'], ['Stock list', 'medicines'], ['Orders', 'orders'], ['Customers', 'customers'], ['What to order', 'reorder']]) {
    const times = []; let ok = true;
    for (let i = 0; i < 12; i++) { const t0 = performance.now(), r = await fetch(`${b.base}/api/${path}`, get); await r.text(); ok &&= r.ok; times.push(performance.now() - t0); }
    facts.speed[label] = ok ? Math.round(times.sort((x, y) => x - y)[6]) : 'failed';
  }
  b.server.kill();
}
writeFileSync(join(work, 'facts.json'), JSON.stringify(facts, null, 1));
console.log(JSON.stringify(facts, null, 1));
process.exit(0);
