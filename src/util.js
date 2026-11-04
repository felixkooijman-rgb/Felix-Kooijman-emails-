'use strict';

const DAY_MS = 24 * 60 * 60 * 1000;

function datePartsInTz(date, tz) {
  const parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
  }).formatToParts(date);
  const get = (t) => parts.find((p) => p.type === t).value;
  return { iso: `${get('year')}-${get('month')}-${get('day')}`, hour: Number(get('hour')), minute: Number(get('minute')) };
}

const todayISO = (tz, now = new Date()) => datePartsInTz(now, tz).iso;
const localHour = (tz, now = new Date()) => datePartsInTz(now, tz).hour;

function isISODate(s) {
  return typeof s === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(s) && !Number.isNaN(Date.parse(`${s}T00:00:00Z`));
}

/** Whole days from today (in tz) to an ISO date. Negative = in the past. */
function daysUntil(iso, tz, now = new Date()) {
  if (!isISODate(iso)) return null;
  const a = Date.parse(`${todayISO(tz, now)}T00:00:00Z`);
  const b = Date.parse(`${iso}T00:00:00Z`);
  return Math.round((b - a) / DAY_MS);
}

function formatDateNL(iso, tz) {
  if (!isISODate(iso)) return iso || '';
  return new Intl.DateTimeFormat('nl-NL', { timeZone: 'UTC', weekday: 'short', day: 'numeric', month: 'short' })
    .format(new Date(`${iso}T12:00:00Z`));
}

function longDateNL(date, tz) {
  return new Intl.DateTimeFormat('nl-NL', { timeZone: tz, weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(date);
}

function relDays(n) {
  if (n === null || n === undefined) return '';
  if (n === 0) return 'vandaag';
  if (n === 1) return 'morgen';
  if (n === -1) return 'gisteren';
  if (n < 0) return `${-n} dagen geleden`;
  return `over ${n} dagen`;
}

function hash(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
  return (h >>> 0).toString(36);
}

function escapeHtml(s) {
  return String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function truncate(s, n) {
  s = String(s ?? '');
  return s.length > n ? `${s.slice(0, n)}\n[… ingekort]` : s;
}

function log(...args) {
  // Only counts and status lines are logged: the repository may be public, so email content never goes to the log.
  console.log(`[${new Date().toISOString()}]`, ...args);
}

module.exports = { DAY_MS, todayISO, localHour, isISODate, daysUntil, formatDateNL, longDateNL, relDays, hash, escapeHtml, truncate, log };
