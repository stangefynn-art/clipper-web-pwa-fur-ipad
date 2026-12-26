import type { Account, Campaign, Clip, Platform, Posted, QueueItem } from './types';
import { uid } from './defaults';
export interface Conflict { kind: 'gepostet' | 'geplant' | 'kampagne' | 'plattform'; text: string }
/** Duplikat-Schutz: je Plattform nur einmal, nur in einer Kampagne. */
export function conflicts(clipId: string, acc: Account, campaignId: string | null, q: QueueItem[], posted: Posted[], accs: Account[], camps: Campaign[] = [], ignore?: string): Conflict[] {
  const out: Conflict[] = [], pn = acc.platform === 'tiktok' ? 'TikTok' : 'YouTube';
  const p = posted.find(x => x.clip_id === clipId && x.platform === acc.platform); if (p) out.push({ kind: 'gepostet', text: `Dieser Clip wurde schon auf ${pn} gepostet (${p.account}, ${new Date(p.date).toLocaleDateString('de-DE')}).` });
  const o = q.find(x => x.id !== ignore && x.clip_id === clipId && accs.find(a => a.id === x.account_id)?.platform === acc.platform); if (o) out.push({ kind: 'geplant', text: `Dieser Clip ist schon für ${accs.find(a => a.id === o.account_id)!.name} auf ${pn} geplant.` });
  const cs = new Set([...q.filter(x => x.id !== ignore && x.clip_id === clipId).map(x => x.campaign_id), ...posted.filter(x => x.clip_id === clipId).map(x => x.campaign_id)].filter(Boolean)); if (campaignId && [...cs].some(x => x !== campaignId)) out.push({ kind: 'kampagne', text: 'Dieser Clip gehört schon zu einer anderen Kampagne.' });
  const c = camps.find(x => x.id === campaignId); if (c && !c.allowed_platforms.includes(acc.platform)) out.push({ kind: 'plattform', text: `Die Kampagne „${c.name}“ erlaubt ${pn} nicht.` }); return out;
}
/** Verteilt noch nicht zugewiesene Clips reihum, ohne Konflikte. */
export function suggest(clips: Pick<Clip, 'id' | 'campaign_id'>[], accs: Account[], q: QueueItem[], posted: Posted[], camps: Campaign[]): QueueItem[] {
  const add: QueueItem[] = [];
  for (const pf of ['tiktok', 'youtube'] as Platform[]) { const as = accs.filter(a => a.platform === pf); if (!as.length) continue;
    for (const c of clips) { const all = [...q, ...add], load = (a: Account) => all.filter(x => x.account_id === a.id).length, a = [...as].sort((x, y) => load(x) - load(y) || x.order - y.order)[0]!; if (conflicts(c.id, a, c.campaign_id, all, posted, accs, camps).length) continue; add.push({ id: uid('q'), account_id: a.id, clip_id: c.id, when: null, text_variant: 0, campaign_id: c.campaign_id, order: load(a) }); } }
  return add;
}
/** Legt freie Zeiten fest: pro Konto höchstens `perDay` am Tag, zu den gewünschten Uhrzeiten, je Konto leicht versetzt. */
export function plan(q: QueueItem[], accs: Account[], times: string[], perDay: number, from = new Date()): QueueItem[] {
  const tt = [...times].filter(t => /^\d{1,2}:\d{2}$/.test(t)).sort().slice(0, Math.max(1, perDay)); if (!tt.length) return q; const res = q.map(x => ({ ...x }));
  accs.forEach((a, ai) => { const mine = res.filter(x => x.account_id === a.id).sort((x, y) => x.order - y.order), used = new Set(mine.filter(x => x.when).map(x => x.when!)); let d = 0, k = 0;
    const next = () => { for (;;) { if (k >= tt.length) { k = 0; d++; } const [h, m] = tt[k++]!.split(':').map(Number) as [number, number], t = new Date(from.getFullYear(), from.getMonth(), from.getDate() + d, h, m + ai * 20), s = localIso(t); if (t > from && !used.has(s) && mine.filter(x => x.when?.slice(0, 10) === s.slice(0, 10)).length < perDay) { used.add(s); return s; } } };
    for (const x of mine) if (!x.when) x.when = next(); }); return res;
}
export const localIso = (t: Date) => `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, '0')}-${String(t.getDate()).padStart(2, '0')}T${String(t.getHours()).padStart(2, '0')}:${String(t.getMinutes()).padStart(2, '0')}`;
/** Fertige Texte passend zur Plattform. Variante 0–2 nutzt die drei Titelvorschläge. */
export function postText(c: Pick<Clip, 'title' | 'titles' | 'description' | 'tags'>, platform: Platform, variant: number, required: string[] = []): { title: string; body: string } {
  const title = (variant ? c.titles[variant] ?? c.title : c.title).trim(), have = c.tags.join(' ').toLowerCase(), tags = [...c.tags, ...required.filter(r => !have.includes(r.toLowerCase()) && !c.description.toLowerCase().includes(r.toLowerCase()))].join(' ');
  if (platform === 'youtube') return { title: cut(title, 100), body: [c.description, tags].filter(Boolean).join('\n\n') };
  return { title: '', body: [title, c.description !== title ? c.description : '', tags].filter(Boolean).join('\n') };
}
const cut = (s: string, n: number) => [...s].length <= n ? s : [...s].slice(0, n - 1).join('').trimEnd() + '…';
