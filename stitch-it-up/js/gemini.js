// Runs the AI on Google Gemini, for the copy of the page that lives on your own computer.
// It offers the same two calls as Claude's `sample` (limits and json), so ai.js can use either.
// The key is typed into the page, kept in this browser, and sent only to Google.
const API = 'https://generativelanguage.googleapis.com/v1beta/';
const SAVED = 'stitch.gemini';
const NOT_TEXT = /tts|image|audio|live|embed|transcribe|robotics|omni|computer|nano|banana/;

export const saved = () => { try { return JSON.parse(localStorage.getItem(SAVED)) || {}; } catch { return {}; } };
const save = (v) => { try { localStorage.setItem(SAVED, JSON.stringify(v)); } catch { /* works until the page closes */ } };
export const forget = () => { try { localStorage.removeItem(SAVED); } catch { /* nothing was kept */ } };

// The newest plain Flash model comes first: those are the ones with a free tier.
export function pickModels(list) {
  const rank = ({ id }) => { const m = /^gemini-(\d+(?:\.\d+)?)-flash$/.exec(id); return m ? 1000 + Number(m[1]) : /flash/.test(id) ? 1 : 0; };
  return (Array.isArray(list) ? list : [])
    .map((m) => ({ id: String(m?.name || '').replace(/^models\//, ''), name: String(m?.displayName || ''), can: m?.supportedGenerationMethods || [] }))
    .filter((m) => /^gemini-[\w.-]+$/.test(m.id) && !NOT_TEXT.test(m.id) && m.can.includes('generateContent'))
    .sort((a, b) => rank(b) - rank(a) || a.id.localeCompare(b.id))
    .map(({ id, name }) => ({ id, name: name || id }));
}

export function errorCode(status, body) {
  const e = (Array.isArray(body) ? body[0] : body)?.error || {}, why = (Array.isArray(e.details) ? e.details : []).map((d) => d?.reason);
  if (status === 401 || status === 403 || why.includes('API_KEY_INVALID')) return 'bad_key';
  if (status === 404) return 'model_gone';
  if (status === 429) return 'rate_limited';
  if (status >= 500) return 'busy';
  return 'other';
}

async function call(path, key, init = {}) {
  let r;
  try { r = await fetch(API + path, { ...init, headers: { 'x-goog-api-key': key, 'content-type': 'application/json' } }); }
  catch (e) { throw { code: e?.name === 'AbortError' ? 'cancelled' : 'other' }; }
  if (!r.ok) throw { code: errorCode(r.status, await r.json().catch(() => null)) };
  return r;
}

// Checks the key by asking Google which models it can use. Costs nothing.
export async function connect(key, model) {
  const models = pickModels((await (await call('models?pageSize=1000', key)).json()).models);
  if (!models.length) throw { code: 'model_gone' };
  const now = { key, model: models.some((m) => m.id === model) ? model : models[0].id };
  save(now);
  return { ...now, models };
}

// Turns Google's event stream into text. `feed` takes raw chunks, which can stop anywhere, even mid-line.
export function reader() {
  let rest = '', text = '', end = '';
  const line = (l) => {
    if (!l.startsWith('data:')) return;
    let d; try { d = JSON.parse(l.slice(5)); } catch { return; }
    if (d.error) throw { code: errorCode(d.error.code, d) };
    if (d.promptFeedback?.blockReason) throw { code: 'refused' };
    const c = d.candidates?.[0];
    for (const p of c?.content?.parts || []) if (p.text && !p.thought) text += p.text;
    if (c?.finishReason) end = c.finishReason;
  };
  return {
    feed(chunk) { const lines = (rest + chunk).split(/\r?\n/); rest = lines.pop(); lines.forEach(line); return text; },
    finish() {
      line(rest);
      if (end && end !== 'STOP') throw { code: end === 'MAX_TOKENS' ? 'invalid_json' : 'refused' };
      try { return JSON.parse(text.trim().replace(/^```(?:json)?\s*|\s*```$/g, '')); } catch { throw { code: 'invalid_json' }; }
    },
  };
}

const base64 = (blob) => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result.split(',')[1]); r.onerror = () => no({ code: 'image_rejected' }); r.readAsDataURL(blob); });

export function gemini({ key, model }) {
  return {
    limits: async () => ({ images: { maxCount: 5 }, webSearch: null }), // Google's web search is not in the free tier
    async json(prompt, { images = [], signal, onText } = {}) {
      const parts = await Promise.all(images.map(async (b) => ({ inlineData: { mimeType: b.type || 'image/jpeg', data: await base64(b) } })));
      const r = await call(`models/${encodeURIComponent(model)}:streamGenerateContent?alt=sse`, key, { method: 'POST', signal,
        body: JSON.stringify({ contents: [{ role: 'user', parts: [...parts, { text: prompt }] }], generationConfig: { responseMimeType: 'application/json' } }) });
      const out = reader(), body = r.body.getReader(), utf8 = new TextDecoder();
      try {
        for (;;) { const { done, value } = await body.read(); if (done) break; const text = out.feed(utf8.decode(value, { stream: true })); onText?.({ text }); }
      } catch (e) { throw e?.code && typeof e.code === 'string' ? e : { code: signal?.aborted ? 'cancelled' : 'other' }; }
      return out.finish();
    },
  };
}
