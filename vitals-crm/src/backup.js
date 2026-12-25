// Copies of the database that open as a working system. Live sign-ins are left out.
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, renameSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { run } from './db.js';
import { today } from './domain.js';

/** Writes a complete copy to `path`. The name appears only once the copy is finished and checked. */
export function backupTo(db, path) {
  const part = `${path}.part`;
  rmSync(part, { force: true });
  run(db, 'VACUUM INTO ?', part);
  const copy = new DatabaseSync(part);
  try {
    copy.exec('PRAGMA secure_delete=ON; DELETE FROM sessions;');
    const { integrity_check: state } = copy.prepare('PRAGMA integrity_check').get();
    if (state !== 'ok') throw new Error(`Backup is damaged: ${state}`);
  } finally { copy.close(); }
  renameSync(part, path);
}

/** The same copy as bytes, for an administrator to download. */
export function backupCopy(db) {
  const dir = mkdtempSync(join(tmpdir(), 'vitals-backup-'));
  try {
    backupTo(db, join(dir, 'copy.db'));
    return readFileSync(join(dir, 'copy.db'));
  } finally { rmSync(dir, { recursive: true, force: true }); }
}

const DAILY = /^vitals-\d{4}-\d{2}-\d{2}\.db$/;
/** Makes today's copy if there is none yet, and keeps the newest `keep`. */
export function dailyBackup(db, dir, keep) {
  mkdirSync(dir, { recursive: true });
  const name = `vitals-${today()}.db`;
  if (!readdirSync(dir).includes(name)) backupTo(db, join(dir, name));
  for (const old of readdirSync(dir).filter(f => DAILY.test(f)).sort().slice(0, -keep)) rmSync(join(dir, old));
}

/** Starts now and looks again every hour, so a server left running still gets one copy a day. A failure is reported, never fatal. */
export function scheduleBackups(db, dir, keep) {
  const state = { last: null, error: null };
  const go = () => {
    try { dailyBackup(db, dir, keep); state.last = today(); state.error = null; }
    catch (e) { state.error = e.message; console.error('Backup failed:', e.message); }
  };
  go();
  setInterval(go, 3600e3).unref();
  return state;
}
