import type { Campaign, Clip, Performance, Platform, Posted, QcItem } from './types';
import { emptyCampaign } from './defaults';
import { extractJson } from '../brain/parse';
import { round } from './time';

const num = (v: any): number | null => { if (v == null || v === '') return null; if (typeof v === 'number') return isFinite(v) ? v : null; const m = String(v).replace(/[^\d.,]/g, ''); if (!m) return null; const n = parseFloat(/,\d{1,2}$/.test(m) ? m.replace(/\./g, '').replace(',', '.') : m.replace(/,/g, '')); return isFinite(n) ? n : null; };
const list = (v: any): string[] => (Array.isArray(v) ? v : v ? [v] : []).map(x => String(x).trim()).filter(Boolean);
const plats = (v: any): Platform[] => { const t = list(v).join(' ').toLowerCase(), r: Platform[] = []; if (/tik/.test(t)) r.push('tiktok'); if (/you|short/.test(t)) r.push('youtube'); return r.length ? r : ['tiktok', 'youtube']; };
const date = (v: any): string | null => { if (!v) return null; const s = String(v), d = s.match(/(\d{4})-(\d{2})-(\d{2})/); if (d) return d[0]; const g = s.match(/(\d{1,2})\.(\d{1,2})\.(\d{4})/); return g ? `${g[3]}-${g[2]!.padStart(2, '0')}-${g[1]!.padStart(2, '0')}` : null; };
export function campaignFromJson(o: any, id: string, raw = ''): Campaign {
  const c = emptyCampaign(id), s = (v: any) => v == null ? '' : String(v).trim();
  return { ...c, name: s(o.name) || s(o.creator) || 'Neue Kampagne', platform: s(o.platform), creator: s(o.creator), pay_per_1000: num(o.pay_per_1000), currency: s(o.currency) || 'USD', budget: num(o.budget), budget_left: num(o.budget_left), limits: s(o.limits), rules: list(o.rules), required_tags: list(o.required_tags), min_length: num(o.min_length), max_length: num(o.max_length), allowed_platforms: plats(o.allowed_platforms), source_links: list(o.source_links), deadline: date(o.deadline), payout_proof: s(o.payout_proof), voice_effects: /verbot/i.test(s(o.voice_effects)) ? 'verboten' : 'erlaubt', music: /^erlaubt/i.test(s(o.music)) ? 'erlaubt' : 'verboten', prepayment: o.prepayment === true, asks_credentials: o.asks_credentials === true, unclear: list(o.unclear), notes: s(o.notes), raw };
}
export const parseCampaign = (answer: string, id: string, raw: string) => campaignFromJson(extractJson(answer), id, raw);
/** Ohne Gehirn: zieht die wichtigsten Angaben mit einfachen Mustern heraus. */
export function campaignFromText(text: string, id: string): Campaign {
  const lines = text.split('\n').map(l => l.trim()).filter(Boolean), g = (r: RegExp) => text.match(r);
  const pay = g(/([$€])\s?(\d+(?:[.,]\d+)?)\s*(?:\/|per|pro|je)\s*(?:1[.,]?000|1k|tausend|cpm)/i) ?? g(/(?:cpm|rpm)\D{0,6}([$€])\s?(\d+(?:[.,]\d+)?)/i);
  const bud = g(/budget\D{0,12}([$€]?\s?\d[\d.,]*\s?k?)/i), k = (s?: string) => { const n = num(s); return n != null && /k\s*$/i.test(s!.trim()) ? n * 1000 : n; };
  const len = g(/(\d{1,3})\s*(?:-|–|bis|to)\s*(\d{1,3})\s*(?:s\b|sek|sec)/i), dl = g(/(?:deadline|bis zum|ends?|endet)\D{0,12}(\d{4}-\d{2}-\d{2}|\d{1,2}\.\d{1,2}\.\d{4})/i);
  return campaignFromJson({ name: lines[0]?.slice(0, 80), pay_per_1000: pay?.[2], currency: pay?.[1] === '€' ? 'EUR' : 'USD', budget: k(bud?.[1]), required_tags: [...new Set(text.match(/(?<![\w/])[#@][\p{L}\p{N}_.]+/gu) ?? [])], min_length: len?.[1], max_length: len?.[2], source_links: text.match(/https?:\/\/[^\s)>"]+/g) ?? [], deadline: dl?.[1], allowed_platforms: text,
    rules: lines.filter(l => /^[-*•\d]/.test(l) || /\b(must|no |nicht|kein|muss|only|nur)\b/i.test(l)).map(l => l.replace(/^[-*•\d.)\s]+/, '')).slice(0, 20), prepayment: /(vorkasse|vorab(zahlung)?|deposit|upfront fee|sign-?up fee)/i.test(text), asks_credentials: /(passwort|password|zugangsdaten|login (details|data)|credentials)/i.test(text), unclear: ['Automatisch ohne KI erkannt – bitte alles prüfen'] }, id, text);
}
/** Prüft einen Clip gegen die Kampagnenregeln. */
export function regelcheck(c: Campaign, clip: Pick<Clip, 'title' | 'description' | 'tags' | 'effects' | 'risks'>, dur: number, platform?: Platform, now = new Date()): QcItem[] {
  const r: QcItem[] = [], add = (key: string, label: string, level: QcItem['level'], text: string) => r.push({ key, label, level, text }), txt = [clip.title, clip.description, ...clip.tags].join(' ').toLowerCase();
  if (c.min_length || c.max_length) { const lo = c.min_length ?? 0, hi = c.max_length ?? Infinity, ok = dur >= lo && dur <= hi + 0.5; add('laenge', 'Länge', ok ? 'gut' : 'fehler', ok ? `${Math.round(dur)} Sek. passt` : `${Math.round(dur)} Sek., erlaubt sind ${lo || 0}–${isFinite(hi) ? hi : '∞'}`); }
  const miss = c.required_tags.filter(t => !txt.includes(t.toLowerCase())); if (c.required_tags.length) add('tags', 'Pflicht-Tags', miss.length ? 'fehler' : 'gut', miss.length ? `Es fehlt: ${miss.join(' ')}` : 'alle da');
  if (platform) add('plattform', 'Plattform', c.allowed_platforms.includes(platform) ? 'gut' : 'fehler', c.allowed_platforms.includes(platform) ? 'erlaubt' : 'Diese Plattform ist in der Kampagne nicht erlaubt');
  if (clip.effects.voice.on) add('stimme', 'Stimm-Effekt', c.voice_effects === 'erlaubt' ? 'gut' : 'fehler', c.voice_effects === 'erlaubt' ? 'erlaubt' : 'Die Kampagne verbietet Stimm-Effekte');
  if (clip.effects.music_id) add('musik', 'Musik', c.music === 'erlaubt' ? 'gut' : 'fehler', c.music === 'erlaubt' ? 'erlaubt' : 'Die Kampagne erlaubt keine Musik');
  if (c.deadline && new Date(c.deadline + 'T23:59:59') < now) add('frist', 'Frist', 'fehler', 'Die Kampagne ist abgelaufen');
  if (clip.risks.length && c.rules.length) add('risiko', 'Hinweise', 'warnung', clip.risks.join('; '));
  for (const [i, rule] of c.rules.entries()) add('regel' + i, 'Regel', c.checked_rules[rule] ? 'gut' : 'warnung', rule + (c.checked_rules[rule] ? '' : ' – bitte selbst prüfen und abhaken')); return r;
}
export interface RankInfo { per_hour: number | null; views: number; own_data: boolean; reasons: string[]; warnings: string[] }
const median = (a: number[]) => { const s = [...a].sort((x, y) => x - y); return s.length ? s.length % 2 ? s[s.length >> 1]! : (s[s.length / 2 - 1]! + s[s.length / 2]!) / 2 : 0; };
export const DEFAULT_VIEWS = 1000; // bewusst vorsichtig: die meisten neuen Konten liegen in diesem Bereich
/** Erwartete Auszahlung pro Arbeitsstunde mit Begründung. Nur ein Hinweis, keine Vorhersage. */
export function rankCampaign(c: Campaign, perf: Performance[], posted: Posted[], minutesPerClip: number, now = new Date()): RankInfo {
  const own = perf.filter(p => p.views > 0), mine = own.filter(p => posted.find(x => x.id === p.posted_id)?.campaign_id === c.id), use = mine.length >= 3 ? mine : own, od = use.length >= 3, reasons: string[] = [], warnings: string[] = [];
  const views = od ? median(use.map(p => p.views)) : DEFAULT_VIEWS, mins = use.filter(p => p.minutes_spent > 0).length >= 3 ? median(use.filter(p => p.minutes_spent > 0).map(p => p.minutes_spent)) : minutesPerClip;
  reasons.push(od ? `Deine Clips haben meist ${Math.round(views)} Aufrufe` : `Noch keine eigenen Zahlen, vorsichtig mit ${DEFAULT_VIEWS} Aufrufen gerechnet`); let f = 1;
  if (c.rules.length > 8) { f *= 0.75; reasons.push('viele Regeln'); } if (c.unclear.length) { f *= 0.9; reasons.push('unklare Regeln'); }
  const left = c.budget_left ?? c.budget; if (left != null && c.budget && c.budget_left != null && left / c.budget < 0.2) { f *= 0.5; reasons.push('Budget fast leer'); }
  if (c.deadline) { const d = (new Date(c.deadline + 'T23:59:59').getTime() - now.getTime()) / 864e5; if (d < 0) { f = 0; warnings.push('Frist ist abgelaufen'); } else if (d < 3) { f *= 0.6; reasons.push('Frist endet bald'); } }
  let per: number | null = null; if (c.pay_per_1000 != null) { let pay = views / 1000 * c.pay_per_1000 * f; if (left != null) pay = Math.min(pay, left); per = round(pay / (mins / 60), 2); reasons.push(`etwa ${Math.round(mins)} Min. Arbeit pro Clip`); } else reasons.push('Vergütung fehlt');
  if (c.budget == null) warnings.push('Budget ist nicht nachweisbar'); if (!c.payout_proof.trim()) warnings.push('Kein Nachweis über Auszahlungen'); if (c.prepayment) warnings.push('Verlangt Geld im Voraus'); if (c.asks_credentials) warnings.push('Verlangt Zugangsdaten – niemals weitergeben'); return { per_hour: per, views, own_data: od, reasons, warnings };
}
export function earnings(perf: Performance[]): { payout: number; minutes: number; per_hour: number | null } { const payout = perf.reduce((a, p) => a + p.payout, 0), minutes = perf.reduce((a, p) => a + p.minutes_spent, 0); return { payout: round(payout), minutes, per_hour: minutes ? round(payout / (minutes / 60)) : null }; }
