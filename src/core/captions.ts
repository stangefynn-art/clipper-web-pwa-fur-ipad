import type { Word } from './types';
export type Ctx2D = CanvasRenderingContext2D | OffscreenCanvasRenderingContext2D;
export interface CaptionPage { s: number; e: number; words: Word[] }
export interface CaptionStyle { size: number; highlight: string; uppercase: boolean; position: number }
export interface Safe { top: number; bottom: number; left: number; right: number }
export const FONT = '-apple-system, "SF Pro Display", "Helvetica Neue", "Segoe UI", Roboto, Arial, "Apple Color Emoji", "Noto Color Emoji", sans-serif';

/** Teilt Wörter in kurze Tafeln: Satzende, Pause oder zu viele Zeichen beginnen eine neue. */
export function buildPages(words: Word[], maxChars = 34, maxWords = 7, maxPause = 0.6): CaptionPage[] {
  const out: CaptionPage[] = []; let cur: Word[] = [], len = 0;
  const flush = () => { if (cur.length) out.push({ s: cur[0]!.s, e: cur.at(-1)!.e, words: cur }); cur = []; len = 0; };
  for (const w of words) {
    const p = cur.at(-1);
    if (p && (w.s - p.e > maxPause || len + w.w.length > maxChars || cur.length >= maxWords || w.s < p.s)) flush();
    cur.push(w); len += w.w.length + 1;
    if (/[.!?…]$/.test(w.w)) flush();
  }
  flush();
  // Tafel bleibt stehen, bis die nächste kommt (höchstens 0,5 s), damit nichts flackert
  for (let i = 0; i < out.length; i++) { const n = out[i + 1]; const lim = out[i]!.e + 0.5; out[i]!.e = n && n.s >= out[i]!.s ? Math.min(lim, n.s) : lim; }
  return out;
}
const norm = (s: string) => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
export const isProfane = (w: string, list: string[]) => { const n = norm(w); return !!n && list.some(p => { const q = norm(p); return q.length > 3 ? n.includes(q) : n === q; }); };
export const censor = (w: string) => { const L = [...w]; let k = 0; return L.map(c => /\p{L}/u.test(c) ? (k++ === 0 ? c : '*') : c).join(''); };

/** Umbruch in höchstens 2 Zeilen; verkleinert die Schrift, bis es passt. */
export function layoutPage(measure: (t: string, size: number) => number, words: string[], width: number, size: number, maxLines = 2): { size: number; lines: number[][] } {
  for (let s = size; ; s = Math.floor(s * 0.92)) {
    const sp = measure(' ', s), ws = words.map(w => measure(w, s)), lines: number[][] = [[]]; let x = 0, ok = true;
    ws.forEach((w, i) => { if (w > width) ok = false; if (x && x + sp + w > width) { lines.push([i]); x = w; } else { lines.at(-1)!.push(i); x += (x ? sp : 0) + w; } });
    if ((ok && lines.length <= maxLines) || s < 20) return { size: s, lines };
  }
}
export interface Box { x: number; y: number; w: number; h: number }
/** Zeichnet die aktive Tafel. Gibt den belegten Bereich zurück (für die Prüfung der Safe-Zone). */
export function drawCaption(ctx: Ctx2D, page: CaptionPage, t: number, W: number, H: number, safe: Safe, st: CaptionStyle): Box {
  const texts = page.words.map(w => st.uppercase ? w.w.toLocaleUpperCase('de') : w.w), avail = W - safe.left - safe.right - 24;
  const font = (s: number) => `800 ${s}px ${FONT}`;
  const { size, lines } = layoutPage((tx, s) => { ctx.font = font(s); return ctx.measureText(tx).width; }, texts, avail, st.size);
  ctx.font = font(size); ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left'; ctx.lineJoin = 'round';
  const lh = size * 1.22, h = lines.length * lh, top = safe.top, bot = H - safe.bottom, y0 = Math.max(top, Math.min(bot - h, top + (bot - top) * st.position - h));
  const cx = safe.left + (W - safe.left - safe.right) / 2, sp = ctx.measureText(' ').width; let mw = 0, act = -1;
  page.words.forEach((w, i) => { if (t >= w.s - 0.02) act = i; });
  lines.forEach((ln, li) => {
    const ws = ln.map(i => ctx.measureText(texts[i]!).width), tw = ws.reduce((a, b) => a + b, 0) + sp * (ln.length - 1); mw = Math.max(mw, tw);
    let x = cx - tw / 2; const y = y0 + li * lh + size;
    ln.forEach((i, k) => { ctx.strokeStyle = 'rgba(0,0,0,.92)'; ctx.lineWidth = size * 0.2; ctx.strokeText(texts[i]!, x, y); ctx.fillStyle = i === act ? st.highlight : '#fff'; ctx.fillText(texts[i]!, x, y); x += ws[k]! + sp; });
  });
  const pad = size * 0.1; return { x: cx - mw / 2 - pad, y: y0 - pad, w: mw + 2 * pad, h: h + 2 * pad };
}
/** Fester Text (Hook oder Meme-Zeile) mit Kontur, zentriert, max. `maxLines` Zeilen. */
export function drawTitle(ctx: Ctx2D, text: string, W: number, y: number, width: number, size: number, maxLines = 3, cx = W / 2): Box {
  const words = text.split(/\s+/).filter(Boolean), font = (s: number) => `900 ${s}px ${FONT}`;
  const r = layoutPage((tx, s) => { ctx.font = font(s); return ctx.measureText(tx).width; }, words, width, size, maxLines);
  ctx.font = font(r.size); ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic'; ctx.lineJoin = 'round'; let mw = 0;
  r.lines.forEach((ln, i) => { const s = ln.map(k => words[k]).join(' '), yy = y + r.size * (1 + i * 1.18); ctx.strokeStyle = 'rgba(0,0,0,.95)'; ctx.lineWidth = r.size * 0.22; ctx.strokeText(s, cx, yy); ctx.fillStyle = '#fff'; ctx.fillText(s, cx, yy); mw = Math.max(mw, ctx.measureText(s).width); });
  ctx.textAlign = 'left'; return { x: cx - mw / 2, y, w: mw, h: r.lines.length * r.size * 1.18 };
}
/** Übernimmt einen bearbeiteten Text auf die alten Zeiten. Unveränderte Wörter behalten ihre Zeit. */
export function retimeWords(old: Word[], text: string): Word[] {
  const nw = text.trim().split(/\s+/).filter(Boolean); if (!nw.length) return []; if (!old.length) return [];
  const a = old.map(w => norm(w.w)), b = nw.map(norm), n = a.length, m = b.length;
  const L = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i]![j] = a[i] === b[j] ? L[i + 1]![j + 1]! + 1 : Math.max(L[i + 1]![j]!, L[i]![j + 1]!);
  const map = Array<number>(m).fill(-1); for (let i = 0, j = 0; i < n && j < m;) if (a[i] === b[j]) map[j++] = i++; else if (L[i + 1]![j]! >= L[i]![j + 1]!) i++; else j++;
  const out: Word[] = [];
  for (let j = 0; j < m;) {
    if (map[j]! >= 0) { const o = old[map[j]!]!; out.push({ w: nw[j]!, s: o.s, e: o.e }); j++; continue; }
    let k = j; while (k < m && map[k]! < 0) k++;
    const i0 = j ? map[j - 1]! + 1 : 0, i1 = k < m ? map[k]! : n;
    const s = i0 < i1 ? old[i0]!.s : j ? old[i0 - 1]!.e : old[0]!.s, e = i0 < i1 ? old[i1 - 1]!.e : k < m ? old[i1]!.s : old[n - 1]!.e;
    const span = Math.max(e - s, 0.08 * (k - j)), tot = nw.slice(j, k).reduce((x, w) => x + w.length, 0); let t = s;
    for (; j < k; j++) { const d = span * nw[j]!.length / tot; out.push({ w: nw[j]!, s: Math.round(t * 1000) / 1000, e: Math.round((t + d) * 1000) / 1000 }); t += d; }
  }
  return out;
}
