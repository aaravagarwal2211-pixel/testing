// Suggests the composition of a medicine. It is only a suggestion: a person confirms it before it is saved.
import Anthropic from '@anthropic-ai/sdk';

const tool = {
  name: 'record_composition',
  description: 'Record what you found about the medicine. Call once, after searching.',
  strict: true,
  input_schema: {
    type: 'object',
    additionalProperties: false,
    required: ['found', 'composition', 'strength', 'form', 'manufacturer', 'sources'],
    properties: {
      found: { type: 'boolean', description: 'false if no reliable source names this exact product' },
      composition: { type: 'string', description: 'Active ingredients with amount per unit' },
      strength: { type: 'string' },
      form: { type: 'string', description: 'tablet, capsule, syrup, injection ...' },
      manufacturer: { type: 'string' },
      sources: { type: 'array', items: { type: 'string' }, description: 'URLs that state the composition' },
    },
  },
};

async function askClaude(name) {
  const client = new Anthropic({ timeout: 60_000, maxRetries: 1 });
  const messages = [{
    role: 'user',
    content: `Search the web for the medicine sold in the United Arab Emirates as "${name.replace(/"/g, '')}". ` +
      'Prefer manufacturer leaflets and health regulator pages. Brand names differ between countries, so say found=false ' +
      'rather than guess. Then call record_composition.',
  }];
  for (let turn = 0; turn < 4; turn++) {
    const res = await client.beta.messages.create({
      model: 'claude-opus-5-5',
      max_tokens: 8000,
      thinking: { type: 'adaptive' },
      output_config: { effort: 'low' },
      betas: ['server-side-fallback-2026-07-01'],
      fallbacks: 'default',
      tools: [{ type: 'web_search_20260318', name: 'web_search', max_uses: 4 }, tool],
      messages,
    });
    if (res.stop_reason === 'refusal') break;
    const call = res.content.find(b => b.type === 'tool_use' && b.name === 'record_composition');
    if (call) return call.input.found ? { ...call.input, via: 'AI web search' } : null;
    if (res.stop_reason !== 'pause_turn') break;
    messages.push({ role: 'assistant', content: res.content });
  }
  return null;
}

// Free public fallback. It lists US products, so many UAE brands are missing.
async function askOpenFda(name) {
  const clean = name.replace(/[^\p{L}\p{N} -]/gu, ' ').replace(/\s*\d.*$/, '').trim();
  if (!clean) return null;
  const url = `https://api.fda.gov/drug/ndc.json?search=brand_name:"${encodeURIComponent(clean)}"&limit=1`;
  const res = await fetch(url, { signal: AbortSignal.timeout(10_000) });
  if (!res.ok) return null;
  const hit = (await res.json()).results?.[0];
  if (!hit?.active_ingredients) return null;
  return {
    composition: hit.active_ingredients.map(i => `${i.name} ${i.strength}`).join(' + '),
    strength: '', form: (hit.dosage_form ?? '').toLowerCase(), manufacturer: hit.labeler_name ?? '',
    sources: [url], via: 'openFDA (US listing, check it matches your product)',
  };
}

export async function lookup(name) {
  if (process.env.ANTHROPIC_API_KEY) {
    try {
      const found = await askClaude(name);
      if (found) return found;
    } catch (e) {
      console.error('AI lookup failed:', e.message);
    }
  }
  try {
    return await askOpenFda(name);
  } catch (e) {
    console.error('openFDA lookup failed:', e.message);
    return null;
  }
}
