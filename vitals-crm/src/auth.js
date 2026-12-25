import { randomBytes, scryptSync, timingSafeEqual, createHash } from 'node:crypto';
import { get, run, insert } from './db.js';

const sha = s => createHash('sha256').update(s).digest('hex');
export const safeEqual = (a, b) => timingSafeEqual(Buffer.from(sha(a)), Buffer.from(sha(b)));

export function hashPassword(pw) {
  const salt = randomBytes(16);
  return `${salt.toString('hex')}:${scryptSync(pw, salt, 32).toString('hex')}`;
}
export function checkPassword(pw, stored) {
  const [salt, hash] = stored.split(':');
  return timingSafeEqual(scryptSync(pw, Buffer.from(salt, 'hex'), 32), Buffer.from(hash, 'hex'));
}

// An unknown email costs the same work as a wrong password, so timing does not reveal who has an account.
const NOBODY = hashPassword(randomBytes(16).toString('hex'));
export const verifyLogin = (user, pw) => checkPassword(pw, user?.pass ?? NOBODY) && Boolean(user);

export function startSession(db, userId) {
  const token = randomBytes(32).toString('hex');
  run(db, 'DELETE FROM sessions WHERE expires<?', Date.now()); // expired sign-ins only
  insert(db, 'sessions', { token: sha(token), user_id: userId, expires: Date.now() + 12 * 3600e3 });
  return token;
}
export const sessionUser = (db, token) => token && get(db,
  `SELECT u.id,u.name,u.email,u.role,u.totp_secret IS NOT NULL two_step FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=? AND s.expires>? AND u.active=1`,
  sha(token), Date.now());
export const endOtherSessions = (db, userId, token) => run(db, 'DELETE FROM sessions WHERE user_id=? AND token<>?', userId, sha(token));
export const endSession = (db, token) => token && run(db, 'DELETE FROM sessions WHERE token=?', sha(token));

/** Counts hits per key in each window. Kept in memory: one server process. */
export function limiter(max, windowMs) {
  const hits = new Map();
  const current = key => { const h = hits.get(key); return h && h.reset >= Date.now() ? h : null; };
  return {
    full: key => (current(key)?.n ?? 0) >= max,
    /** Counts one, and says whether it was still within the limit. */
    hit(key) {
      const now = Date.now();
      // Make room by dropping old entries, never all of them: a flood of keys must not reset everyone's count.
      if (hits.size > 10_000) {
        for (const [k, v] of hits) if (v.reset < now) hits.delete(k);
        for (const k of hits.keys()) { if (hits.size <= 9_000) break; hits.delete(k); }
      }
      const h = current(key) ?? { n: 0, reset: now + windowMs };
      hits.set(key, h);
      return ++h.n <= max;
    },
  };
}
