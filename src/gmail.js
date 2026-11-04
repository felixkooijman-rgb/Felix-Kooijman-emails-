'use strict';
// Minimal Gmail REST client with the safety rules built in:
//  - there is NO method to delete, trash, archive, or remove labels from mail;
//  - labels are only ever ADDED (category labels, star);
//  - replies are only created as DRAFTS;
//  - the only thing that is ever sent is a message to the owner's own address (report / alert).
const { buildRaw } = require('./mime');

const API = 'https://gmail.googleapis.com/gmail/v1/users/me';
const TOKEN_URL = 'https://oauth2.googleapis.com/token';

class Gmail {
  constructor({ clientId, clientSecret, refreshToken }) {
    this.clientId = clientId;
    this.clientSecret = clientSecret;
    this.refreshToken = refreshToken;
    this.accessToken = null;
    this.expiresAt = 0;
    this.labelCache = null;
    this.me = null;
  }

  async token() {
    if (this.accessToken && Date.now() < this.expiresAt - 60_000) return this.accessToken;
    const res = await fetch(TOKEN_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({
        client_id: this.clientId, client_secret: this.clientSecret, refresh_token: this.refreshToken, grant_type: 'refresh_token',
      }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const hint = data.error === 'invalid_grant'
        ? ' (refresh token verlopen of ingetrokken: voer `npm run auth` opnieuw uit; zet je OAuth-app op "In production" zodat het token niet na 7 dagen verloopt)'
        : '';
      throw new Error(`Gmail-authenticatie mislukt: ${data.error || res.status}${hint}`);
    }
    this.accessToken = data.access_token;
    this.expiresAt = Date.now() + (data.expires_in || 3600) * 1000;
    return this.accessToken;
  }

  async req(method, path, { query, body } = {}, attempt = 0) {
    const url = new URL(API + path);
    for (const [k, v] of Object.entries(query || {})) {
      if (v === undefined || v === null) continue;
      if (Array.isArray(v)) v.forEach((x) => url.searchParams.append(k, x));
      else url.searchParams.set(k, String(v));
    }
    const res = await fetch(url, {
      method,
      headers: { Authorization: `Bearer ${await this.token()}`, ...(body ? { 'Content-Type': 'application/json' } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
    if ((res.status === 429 || res.status >= 500) && attempt < 4) {
      await new Promise((r) => setTimeout(r, 1000 * 2 ** attempt));
      return this.req(method, path, { query, body }, attempt + 1);
    }
    if (res.status === 404) return null;
    const data = res.status === 204 ? {} : await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(`Gmail API ${method} ${path.split('/')[1]}: ${res.status} ${data.error?.message || ''}`);
    return data;
  }

  async profile() {
    if (!this.me) this.me = await this.req('GET', '/profile');
    return this.me;
  }

  async listMessageIds(q, max = 200) {
    const ids = [];
    let pageToken;
    do {
      const data = await this.req('GET', '/messages', { query: { q, maxResults: Math.min(100, max - ids.length), pageToken } });
      for (const m of data?.messages || []) ids.push(m);
      pageToken = data?.nextPageToken;
    } while (pageToken && ids.length < max);
    return ids;
  }

  getThread(id, format = 'full') {
    const query = { format };
    if (format === 'metadata') query.metadataHeaders = ['From', 'To', 'Subject', 'Date'];
    return this.req('GET', `/threads/${id}`, { query });
  }

  async labels() {
    if (!this.labelCache) {
      const data = await this.req('GET', '/labels');
      this.labelCache = new Map((data?.labels || []).map((l) => [l.name, l.id]));
    }
    return this.labelCache;
  }

  async ensureLabel(name) {
    const map = await this.labels();
    if (map.has(name)) return map.get(name);
    const created = await this.req('POST', '/labels', { body: { name, labelListVisibility: 'labelShow', messageListVisibility: 'show' } });
    map.set(name, created.id);
    return created.id;
  }

  async labelId(name) {
    return (await this.labels()).get(name) || null;
  }

  /** Adds labels to a thread. Removing labels is deliberately not supported. */
  addThreadLabels(threadId, labelIds) {
    if (!labelIds.length) return null;
    return this.req('POST', `/threads/${threadId}/modify`, { body: { addLabelIds: labelIds } });
  }

  addMessageLabels(messageId, labelIds) {
    if (!labelIds.length) return null;
    return this.req('POST', `/messages/${messageId}/modify`, { body: { addLabelIds: labelIds } });
  }

  /** Map threadId -> draftId of all existing drafts. */
  async draftsByThread() {
    const map = new Map();
    let pageToken;
    do {
      const data = await this.req('GET', '/drafts', { query: { maxResults: 100, pageToken } });
      for (const d of data?.drafts || []) if (d.message?.threadId) map.set(d.message.threadId, d.id);
      pageToken = data?.nextPageToken;
    } while (pageToken);
    return map;
  }

  findDrafts(q) {
    return this.req('GET', '/drafts', { query: { q, maxResults: 10 } }).then((d) => d?.drafts || []);
  }

  getDraft(id) {
    return this.req('GET', `/drafts/${id}`, { query: { format: 'full' } });
  }

  createDraft(raw, threadId) {
    return this.req('POST', '/drafts', { body: { message: threadId ? { raw, threadId } : { raw } } });
  }

  updateDraft(id, raw) {
    return this.req('PUT', `/drafts/${id}`, { body: { id, message: { raw } } });
  }

  /**
   * The ONLY send path: a message to the owner's own address. The recipient is not a parameter,
   * so this cannot be used to mail anyone else.
   */
  async sendToSelf({ subject, text, html, attachments }) {
    const me = (await this.profile()).emailAddress;
    const raw = buildRaw({ from: me, to: [me], subject, text, html, attachments });
    return this.req('POST', '/messages/send', { body: { raw } });
  }
}

module.exports = { Gmail };
