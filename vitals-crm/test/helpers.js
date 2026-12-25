import { spawn } from 'node:child_process';
import { copyFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

export const PASSWORD = 'demo-password-local';

/** Starts the real server on a copy of the older database, so every test here also runs on upgraded data. */
export async function start(t, port, env = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'vitals-api-')), base = `http://localhost:${port}`;
  copyFileSync(new URL('./fixtures/received-version.db', import.meta.url), join(dir, 'v.db'));
  const server = spawn(process.execPath, ['server.js'], { env: { ...process.env, PORT: port, DB_PATH: join(dir, 'v.db'), PUBLIC_URL: base,
    BOT_API_KEY: 'test-bot-key', ANTHROPIC_API_KEY: '', ...env } });
  t.after(() => { server.kill('SIGKILL'); rmSync(dir, { recursive: true, force: true }); });
  await new Promise((ok, no) => { server.stdout.once('data', ok); server.once('exit', code => no(new Error(`server stopped: ${code}`))); });
  const raw = (path, { body, cookie, headers = {}, method = body ? 'POST' : 'GET' } = {}) => fetch(base + path, { method, body: body && JSON.stringify(body),
    headers: { ...(body && { 'content-type': 'application/json' }), ...(cookie && { cookie }), ...headers } });
  const call = async (path, options) => {
    const res = await raw(path, options);
    return { status: res.status, cookie: res.headers.get('set-cookie')?.split(';')[0], data: res.headers.get('content-type').includes('json') ? await res.json() : null };
  };
  const signIn = async who => {
    const { cookie } = await call('/api/login', { body: { email: `${who}@example.test`, password: PASSWORD } });
    const as = (path, body, method) => call(`/api/${path}`, { cookie, body, method });
    as.cookie = cookie;
    return as;
  };
  return { call, raw, signIn, dir, server };
}
