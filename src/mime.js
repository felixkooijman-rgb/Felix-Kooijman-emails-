'use strict';
// Parsing of Gmail API message payloads and building of RFC 2822 messages.

function b64urlDecode(s) {
  return Buffer.from(String(s).replace(/-/g, '+').replace(/_/g, '/'), 'base64').toString('utf8');
}

function header(payload, name) {
  const h = (payload?.headers || []).find((x) => x.name.toLowerCase() === name.toLowerCase());
  return h ? h.value : '';
}

function parseAddress(value) {
  const v = String(value || '').trim();
  const m = v.match(/^\s*"?([^"<]*?)"?\s*<([^>]+)>/);
  if (m) return { name: m[1].trim(), email: m[2].trim().toLowerCase() };
  const e = v.match(/[^\s<>,;"]+@[^\s<>,;"]+/);
  return { name: '', email: e ? e[0].toLowerCase() : v.toLowerCase() };
}

function parseAddressList(value) {
  if (!value) return [];
  // Split on commas that are not inside quotes.
  return String(value).split(/,(?=(?:[^"]*"[^"]*")*[^"]*$)/).map(parseAddress).filter((a) => a.email.includes('@'));
}

const ENTITIES = { nbsp: ' ', amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", euro: '€', hellip: '…', ndash: '–', mdash: '—' };

function htmlToText(html) {
  return String(html)
    .replace(/<(style|script|head)[\s\S]*?<\/\1>/gi, '')
    .replace(/<br\s*\/?>/gi, '\n')
    .replace(/<\/(p|div|tr|li|h[1-6]|table)>/gi, '\n')
    .replace(/<li[^>]*>/gi, '• ')
    .replace(/<[^>]+>/g, '')
    .replace(/&(#\d+|#x[0-9a-f]+|[a-z]+);/gi, (m, e) => {
      if (e[0] === '#') {
        const code = e[1].toLowerCase() === 'x' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
        return Number.isFinite(code) ? String.fromCodePoint(code) : m;
      }
      return ENTITIES[e.toLowerCase()] ?? m;
    })
    .replace(/[ \t]+\n/g, '\n')
    .replace(/\n{3,}/g, '\n\n')
    .trim();
}

/** Removes quoted history ("> ..." lines and "On ... wrote:" blocks) – earlier messages are passed separately. */
function stripQuoted(text) {
  const lines = String(text).split(/\r?\n/);
  const out = [];
  for (const line of lines) {
    if (/^\s*(On|Op|Am|Le)\s.+\b(wrote|schreef|schrieb|a écrit)\b.*:\s*$/i.test(line)) break;
    if (/^-{2,}\s*(Original Message|Oorspronkelijk bericht|Forwarded message|Doorgestuurd bericht)/i.test(line) && out.length > 3) break;
    if (/^\s*>/.test(line)) continue;
    out.push(line);
  }
  return out.join('\n').trim();
}

function walkParts(part, acc) {
  if (!part) return;
  const mt = (part.mimeType || '').toLowerCase();
  if (part.filename) {
    acc.attachments.push({ filename: part.filename, mimeType: part.mimeType || '', size: part.body?.size || 0 });
  } else if (mt === 'text/plain' && part.body?.data) {
    acc.plain.push(b64urlDecode(part.body.data));
  } else if (mt === 'text/html' && part.body?.data) {
    acc.html.push(b64urlDecode(part.body.data));
  }
  for (const p of part.parts || []) walkParts(p, acc);
}

/** Converts a Gmail API message (format=full) to a compact object. */
function parseMessage(msg) {
  const p = msg.payload || {};
  const acc = { plain: [], html: [], attachments: [] };
  walkParts(p, acc);
  const body = acc.plain.length ? acc.plain.join('\n') : htmlToText(acc.html.join('\n'));
  return {
    id: msg.id,
    threadId: msg.threadId,
    labelIds: msg.labelIds || [],
    internalDate: Number(msg.internalDate || 0),
    snippet: msg.snippet || '',
    from: parseAddress(header(p, 'From')),
    replyTo: parseAddressList(header(p, 'Reply-To')),
    to: parseAddressList(header(p, 'To')),
    cc: parseAddressList(header(p, 'Cc')),
    subject: header(p, 'Subject'),
    date: header(p, 'Date'),
    messageIdHeader: header(p, 'Message-ID') || header(p, 'Message-Id'),
    references: header(p, 'References'),
    listUnsubscribe: Boolean(header(p, 'List-Unsubscribe')),
    authResults: header(p, 'Authentication-Results'),
    body: stripQuoted(body),
    attachments: acc.attachments,
  };
}

function encodeHeader(value) {
  const v = String(value ?? '');
  // eslint-disable-next-line no-control-regex
  return /[^\x20-\x7e]/.test(v) ? `=?UTF-8?B?${Buffer.from(v, 'utf8').toString('base64')}?=` : v;
}

function formatAddress(a) {
  if (typeof a === 'string') return a;
  return a.name ? `${encodeHeader(a.name)} <${a.email}>` : a.email;
}

function wrap76(b64) {
  return b64.replace(/.{1,76}/g, '$&\r\n').trimEnd();
}

/**
 * Builds a raw RFC 2822 message. Returns the base64url string the Gmail API expects.
 * attachments: [{ filename, mimeType, content (string|Buffer) }]
 */
function buildRaw({ from, to = [], cc = [], subject, text, html, inReplyTo, references, attachments = [] }) {
  const boundaryAlt = `alt_${Math.random().toString(36).slice(2)}`;
  const boundaryMix = `mix_${Math.random().toString(36).slice(2)}`;
  const headers = ['MIME-Version: 1.0'];
  if (from) headers.push(`From: ${formatAddress(from)}`);
  if (to.length) headers.push(`To: ${to.map(formatAddress).join(', ')}`);
  if (cc.length) headers.push(`Cc: ${cc.map(formatAddress).join(', ')}`);
  headers.push(`Subject: ${encodeHeader(subject || '')}`);
  if (inReplyTo) headers.push(`In-Reply-To: ${inReplyTo}`);
  if (references) headers.push(`References: ${references}`);

  const textPart = ['Content-Type: text/plain; charset="UTF-8"', 'Content-Transfer-Encoding: base64', '', wrap76(Buffer.from(text || '', 'utf8').toString('base64'))].join('\r\n');
  let bodyPart;
  if (html) {
    const htmlPart = ['Content-Type: text/html; charset="UTF-8"', 'Content-Transfer-Encoding: base64', '', wrap76(Buffer.from(html, 'utf8').toString('base64'))].join('\r\n');
    bodyPart = [`Content-Type: multipart/alternative; boundary="${boundaryAlt}"`, '', `--${boundaryAlt}`, textPart, `--${boundaryAlt}`, htmlPart, `--${boundaryAlt}--`].join('\r\n');
  } else {
    bodyPart = textPart;
  }

  let raw;
  if (attachments.length) {
    const parts = [`--${boundaryMix}`, bodyPart];
    for (const a of attachments) {
      parts.push(`--${boundaryMix}`, [
        `Content-Type: ${a.mimeType || 'application/octet-stream'}; name="${a.filename}"`,
        `Content-Disposition: attachment; filename="${a.filename}"`,
        'Content-Transfer-Encoding: base64', '',
        wrap76(Buffer.from(a.content).toString('base64')),
      ].join('\r\n'));
    }
    parts.push(`--${boundaryMix}--`);
    raw = [...headers, `Content-Type: multipart/mixed; boundary="${boundaryMix}"`, '', ...parts].join('\r\n');
  } else {
    raw = [...headers, bodyPart].join('\r\n');
  }
  return Buffer.from(raw, 'utf8').toString('base64url');
}

module.exports = { b64urlDecode, header, parseAddress, parseAddressList, htmlToText, stripQuoted, parseMessage, buildRaw, encodeHeader };
