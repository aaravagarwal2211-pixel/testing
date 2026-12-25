import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { mkdirSync, existsSync } from 'node:fs';
import { dirname } from 'node:path';
import QRCode from 'qrcode';
import { open, get, insert } from './src/db.js';
import * as d from './src/domain.js';
import { routes } from './src/api.js';
import * as auth from './src/auth.js';
import * as account from './src/account.js';

if (existsSync('.env')) process.loadEnvFile('.env');
const PORT = Number(process.env.PORT || 3000);
const PUBLIC_URL = (process.env.PUBLIC_URL || `http://localhost:${PORT}`).replace(/\/$/, '');
const DB_PATH = process.env.DB_PATH || 'data/vitals.db';
const local = /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(PUBLIC_URL);
if (process.env.NODE_ENV === 'production' && !PUBLIC_URL.startsWith('https://') && !local) {
  throw new Error('Set PUBLIC_URL to the https:// address of the app, so sign-ins are never sent unprotected');
}
mkdirSync(dirname(DB_PATH), { recursive: true });
const db = open(DB_PATH);

// First start: create the administrator from the environment, never from a public page.
if (!get(db, 'SELECT 1 FROM users')) {
  const { ADMIN_EMAIL, ADMIN_PASSWORD } = process.env;
  if (ADMIN_EMAIL && ADMIN_PASSWORD?.length >= 10) {
    insert(db, 'users', { name: 'Administrator', email: ADMIN_EMAIL, pass: auth.hashPassword(ADMIN_PASSWORD), role: 'admin' });
  } else console.warn('No users yet. Set ADMIN_EMAIL and ADMIN_PASSWORD (10+ characters) and restart.');
}

const loginLimit = auth.limiter(8, 15 * 60e3);
const addressLimit = auth.limiter(30, 15 * 60e3); // one address trying many accounts
const codeLimit = auth.limiter(10, 15 * 60e3); // guesses at one account's codes or current password
const joinLimit = auth.limiter(10, 60 * 60e3);
const botLimit = auth.limiter(300, 60e3);
const FILES = {
  '/': ['index.html', 'text/html'], '/join': ['join.html', 'text/html'], '/app.js': ['app.js', 'text/javascript'],
  '/join.js': ['join.js', 'text/javascript'], '/app.css': ['app.css', 'text/css'], '/favicon.svg': ['favicon.svg', 'image/svg+xml'],
  '/barcode.js': ['barcode.js', 'text/javascript'], '/manifest.webmanifest': ['manifest.webmanifest', 'application/manifest+json'],
  '/icon-192.png': ['icon-192.png', 'image/png'], '/icon-512.png': ['icon-512.png', 'image/png'],
  '/og.png': ['og.png', 'image/png'],
};

function send(res, status, body, type = 'application/json', extra = {}) {
  res.writeHead(status, {
    'content-type': type.startsWith('image/png') ? type : `${type}; charset=utf-8`,
    'x-content-type-options': 'nosniff', 'x-frame-options': 'DENY', 'referrer-policy': 'same-origin',
    'content-security-policy': "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
    'cache-control': 'no-store',
    ...(PUBLIC_URL.startsWith('https') ? { 'strict-transport-security': 'max-age=31536000' } : {}),
    ...extra,
  });
  res.end(body);
}
const json = (res, status, data, extra) => send(res, status, JSON.stringify(data ?? { ok: true }), 'application/json', extra);

async function readBody(req) {
  if (!String(req.headers['content-type']).startsWith('application/json')) throw new d.UserError('Send JSON');
  let size = 0;
  const chunks = [];
  for await (const c of req) {
    size += c.length;
    if (size > 2e6) throw new d.UserError('That is too large');
    chunks.push(c);
  }
  try {
    const v = JSON.parse(Buffer.concat(chunks).toString() || '{}');
    if (v && typeof v === 'object') return v;
  } catch { /* handled below */ }
  throw new d.UserError('That is not valid JSON');
}

const clientIp = req => (process.env.TRUST_PROXY && req.headers['x-forwarded-for']?.split(',').at(-1).trim()) || req.socket.remoteAddress;
const cookie = req => /(?:^|;\s*)sid=([a-f0-9]{64})/.exec(req.headers.cookie ?? '')?.[1];
const setCookie = (value, maxAge) => ({ 'set-cookie': `sid=${value}; HttpOnly; SameSite=Strict; Path=/; Max-Age=${maxAge}${PUBLIC_URL.startsWith('https') ? '; Secure' : ''}` });

// The WhatsApp bot talks to these. It reads stock and records enquiries; it never changes stock.
async function bot(req, res, path, query) {
  const key = process.env.BOT_API_KEY;
  if (!key || !auth.safeEqual(req.headers.authorization ?? '', `Bearer ${key}`)) return json(res, 401, { error: 'Not allowed' });
  if (!botLimit(clientIp(req))) return json(res, 429, { error: 'Too many requests' });
  if (req.method === 'GET' && path === 'products') {
    return json(res, 200, d.stock(db, query.get('q') ?? '').map(m => ({
      id: m.id, name: m.name, composition: m.composition, strength: m.strength, form: m.form, pack: m.pack,
      price_aed: m.price / 100, available_units: m.available,
    })));
  }
  if (req.method === 'POST' && path === 'enquiry') {
    const body = await readBody(req);
    const phone = d.normalizePhone(body.phone);
    const message = String(body.message ?? '').trim().slice(0, 2000);
    if (!phone || !message) return json(res, 400, { error: 'phone and message are required' });
    const id = get(db, 'SELECT id FROM customers WHERE phone=?', phone)?.id
      ?? d.createCustomer(db, { name: String(body.name || phone).slice(0, 120), phone });
    insert(db, 'interactions', { customer_id: id, kind: 'whatsapp', body: message });
    if (body.order_request) {
      const rep = get(db, 'SELECT rep_id FROM customers WHERE id=?', id).rep_id;
      insert(db, 'tasks', { customer_id: id, rep_id: rep, title: `WhatsApp order request: ${message.slice(0, 80)}`, due: d.today() });
    }
    return json(res, 200, { customer_id: id, points: d.balance(db, id) });
  }
  json(res, 404, { error: 'Not found' });
}

async function api(req, res, url) {
  const path = url.pathname.slice(5);
  if (path.startsWith('bot/')) return bot(req, res, path.slice(4), url.searchParams);
  if (req.method !== 'GET' && req.headers.origin && URL.parse(req.headers.origin)?.host !== req.headers.host) {
    return json(res, 403, { error: 'Not allowed' });
  }

  if (path === 'login' && req.method === 'POST') {
    const { email = '', password = '', code = '' } = await readBody(req);
    if (!addressLimit(clientIp(req)) || !loginLimit(`${clientIp(req)}|${String(email).toLowerCase()}`)) return json(res, 429, { error: 'Too many tries. Wait 15 minutes.' });
    const u = get(db, 'SELECT * FROM users WHERE email=? AND active=1', String(email));
    if (!auth.verifyLogin(u, String(password))) return json(res, 401, { error: 'Email or password is wrong' });
    // Asked only after the password is right, so this does not show who uses two-step sign-in.
    if (u.totp_secret) {
      if (!code) return json(res, 401, { needCode: true, error: 'Enter the code from your authenticator app' });
      if (!codeLimit(u.id)) return json(res, 429, { error: 'Too many tries. Wait 15 minutes.' });
      if (!account.secondFactor(db, u, code)) return json(res, 401, { needCode: true, error: 'That code is not right' });
    }
    return json(res, 200, { name: u.name, role: u.role }, setCookie(auth.startSession(db, u.id), 43200));
  }
  if (path === 'join' && req.method === 'POST') {
    if (!joinLimit(clientIp(req))) return json(res, 429, { error: 'Too many sign-ups. Try again later.' });
    const b = await readBody(req);
    const phone = d.normalizePhone(b.phone);
    if (!String(b.name ?? '').trim() || !phone || phone.replace(/\D/g, '').length < 9) return json(res, 400, { error: 'Enter your business name and phone number' });
    // Same answer for a known number, so the form cannot be used to check who is a customer.
    if (!get(db, 'SELECT 1 FROM customers WHERE phone=?', phone)) {
      const ref = get(db, 'SELECT id FROM customers WHERE id=?', Number(b.ref) || 0)?.id ?? null;
      d.createCustomer(db, { name: String(b.name).slice(0, 120), phone, email: String(b.email ?? '').slice(0, 120) || null, consent: b.consent ? 1 : 0, referred_by: ref });
    }
    return json(res, 200);
  }

  const user = auth.sessionUser(db, cookie(req));
  if (!user) return json(res, 401, { error: 'Please sign in' });
  if (path === 'me') return json(res, 200, user);
  if (path === 'logout' && req.method === 'POST') { auth.endSession(db, cookie(req)); return json(res, 200, null, setCookie('', 0)); }
  if (path.startsWith('account/') && req.method === 'POST') {
    const name = path.slice(8);
    if (!Object.hasOwn(account.actions, name)) return json(res, 404, { error: 'Not found' });
    if (!codeLimit(`own|${user.id}`)) return json(res, 429, { error: 'Too many tries. Wait 15 minutes.' });
    const out = account.actions[name](db, user.id, await readBody(req), cookie(req));
    if (out?.uri) out.image = await QRCode.toDataURL(out.uri, { margin: 1, width: 480 });
    return json(res, 200, out);
  }
  if (path === 'qr') {
    const ref = Number(url.searchParams.get('ref')) || '';
    const link = `${PUBLIC_URL}/join${ref ? `?ref=${ref}` : ''}`;
    return json(res, 200, { link, image: await QRCode.toDataURL(link, { margin: 1, width: 480 }) });
  }

  const parts = path.split('/');
  for (const [method, pattern, roles, handler] of routes) {
    const p = pattern.split('/');
    if (method !== req.method || p.length !== parts.length) continue;
    const params = {};
    if (!p.every((seg, i) => {
      if (seg === ':id') { params.id = Number(parts[i]); return /^\d+$/.test(parts[i]); }
      if (seg === ':name') { params.name = parts[i]; return true; }
      return seg === parts[i];
    })) continue;
    if (!roles.includes(user.role)) return json(res, 403, { error: 'Your role does not allow this' });
    const body = req.method === 'GET' ? {} : await readBody(req);
    return json(res, 200, await handler({ db, user, body, query: url.searchParams, ...params }));
  }
  json(res, 404, { error: 'Not found' });
}

const server = createServer(async (req, res) => {
  try {
    const url = new URL(req.url, 'http://localhost');
    if (url.pathname.startsWith('/api/')) return await api(req, res, url);
    const file = Object.hasOwn(FILES, url.pathname) && FILES[url.pathname];
    if (!file || req.method !== 'GET') return send(res, 404, 'Not found', 'text/plain');
    let body = await readFile(new URL(`./public/${file[0]}`, import.meta.url));
    if (file[1] === 'text/html') body = body.toString().replaceAll('__PUBLIC_URL__', PUBLIC_URL);
    send(res, 200, body, file[1], file[1] === 'image/png' ? { 'cache-control': 'public, max-age=86400' } : {});
  } catch (e) {
    if (e instanceof d.UserError) return json(res, 400, { error: e.message });
    if (String(e.message).includes('UNIQUE constraint')) return json(res, 400, { error: 'That already exists' });
    if (String(e.message).includes('constraint')) return json(res, 400, { error: 'Some fields are missing or not valid' });
    console.error(e);
    json(res, 500, { error: 'Something went wrong on the server' });
  }
});
server.requestTimeout = 30_000; // drops clients that trickle a request to tie up connections
server.listen(PORT, () => console.log(`Vitals CRM on ${PUBLIC_URL}`));
