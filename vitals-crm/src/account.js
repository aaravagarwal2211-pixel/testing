// Passwords and two-step sign-in (the 6-digit codes of Google Authenticator and similar apps, RFC 6238).
import { createHmac, createHash, randomBytes } from 'node:crypto';
import { get, run } from './db.js';
import { UserError } from './domain.js';
import { hashPassword, checkPassword, safeEqual, endOtherSessions } from './auth.js';

const need = (c, m) => { if (!c) throw new UserError(m); };
const sha = s => createHash('sha256').update(s).digest('hex');
const ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
const toBase32 = buf => [...buf].map(b => b.toString(2).padStart(8, '0')).join('').match(/.{1,5}/g).map(bits => ABC[parseInt(bits.padEnd(5, '0'), 2)]).join('');
const fromBase32 = text => Buffer.from([...text].map(c => ABC.indexOf(c).toString(2).padStart(5, '0')).join('').match(/.{8}/g).map(b => parseInt(b, 2)));

export function totpAt(secret, step) {
  const counter = Buffer.alloc(8);
  counter.writeBigUInt64BE(BigInt(step));
  const mac = createHmac('sha1', fromBase32(secret)).update(counter).digest();
  return String((mac.readUInt32BE(mac.at(-1) & 15) & 0x7fffffff) % 1e6).padStart(6, '0');
}

/** The time step a code belongs to (one step either side for a slow clock), or null. A used step is refused. */
function matchStep(secret, code, lastStep = 0) {
  const now = Math.floor(Date.now() / 30_000);
  return [now - 1, now, now + 1].find(step => step > lastStep && safeEqual(totpAt(secret, step), code)) ?? null;
}

/** Checks a sign-in code: from the app, or one of the backup codes, which work once each. */
export function secondFactor(db, user, input) {
  const code = String(input).replace(/[\s-]/g, '').toLowerCase();
  if (/^\d{6}$/.test(code)) {
    const step = matchStep(user.totp_secret, code, user.totp_step ?? 0);
    if (step !== null) run(db, 'UPDATE users SET totp_step=? WHERE id=?', step, user.id);
    return step !== null;
  }
  const left = JSON.parse(user.recovery ?? '[]');
  if (!left.includes(sha(code))) return false;
  run(db, 'UPDATE users SET recovery=? WHERE id=?', JSON.stringify(left.filter(x => x !== sha(code))), user.id);
  return true;
}

export const validPassword = pw => need(String(pw ?? '').length >= 10, 'Password needs at least 10 characters');

function owner(db, userId, password) {
  const u = get(db, 'SELECT * FROM users WHERE id=?', userId);
  need(checkPassword(String(password ?? ''), u.pass), 'Your current password is wrong');
  return u;
}

/** Things a signed-in person can do to their own account. Each gets the request body and their session token. */
export const actions = {
  password(db, userId, { current, password }, token) {
    owner(db, userId, current);
    validPassword(password);
    run(db, 'UPDATE users SET pass=? WHERE id=?', hashPassword(String(password)), userId);
    endOtherSessions(db, userId, token);
  },
  // The password is asked again, so a computer left signed in cannot be used to lock its owner out.
  'two-step/start'(db, userId, { password }) {
    const u = owner(db, userId, password);
    need(!u.totp_secret, 'Two-step sign-in is already on');
    const secret = toBase32(randomBytes(20));
    run(db, 'UPDATE users SET totp_pending=? WHERE id=?', secret, userId);
    return { secret, uri: `otpauth://totp/${encodeURIComponent(`Vitals CRM:${u.email}`)}?secret=${secret}&issuer=Vitals%20CRM` };
  },
  'two-step/confirm'(db, userId, { code }, token) {
    const { totp_pending } = get(db, 'SELECT totp_pending FROM users WHERE id=?', userId);
    need(totp_pending, 'Start the setup again');
    const step = matchStep(totp_pending, String(code ?? '').replace(/\s/g, ''));
    need(step !== null, 'That code is not right. Check the newest code in the app');
    const backup = Array.from({ length: 8 }, () => randomBytes(5).toString('hex'));
    run(db, 'UPDATE users SET totp_secret=?, totp_pending=NULL, totp_step=?, recovery=? WHERE id=?', totp_pending, step, JSON.stringify(backup.map(sha)), userId);
    endOtherSessions(db, userId, token);
    return { backup };
  },
  'two-step/off'(db, userId, { password }) {
    owner(db, userId, password);
    clearTwoStep(db, userId);
  },
};

export const clearTwoStep = (db, userId) => run(db, 'UPDATE users SET totp_secret=NULL, totp_pending=NULL, totp_step=NULL, recovery=NULL WHERE id=?', userId);
