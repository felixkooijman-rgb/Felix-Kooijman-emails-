'use strict';
const Anthropic = require('@anthropic-ai/sdk');

let client;
let fallbacksSupported = true;

function getClient() {
  if (!client) client = new Anthropic();
  return client;
}

/**
 * One Messages API call that returns JSON validated against `schema` (structured outputs).
 * Server-side refusal fallbacks are enabled; if the account or API version rejects them,
 * the call is repeated once without and fallbacks stay off for the rest of the run.
 */
async function structured({ model, effort, system, user, schema, maxTokens = 16000 }) {
  const params = {
    model,
    max_tokens: maxTokens,
    system,
    messages: [{ role: 'user', content: user }],
    output_config: { effort, format: { type: 'json_schema', schema } },
  };

  let resp;
  if (fallbacksSupported) {
    try {
      resp = await getClient().beta.messages.create({ ...params, betas: ['server-side-fallback-2026-07-01'], fallbacks: 'default' });
    } catch (err) {
      if (!(err instanceof Anthropic.BadRequestError)) throw err;
      fallbacksSupported = false;
    }
  }
  if (!resp) resp = await getClient().messages.create(params);

  if (resp.stop_reason === 'refusal') throw new Error('Claude weigerde deze e-mail te analyseren (refusal).');
  if (resp.stop_reason === 'max_tokens') throw new Error('Antwoord van Claude afgebroken (max_tokens).');
  const text = resp.content.filter((b) => b.type === 'text').map((b) => b.text).join('');
  return JSON.parse(text);
}

module.exports = { structured };
