import type { Rect, TemplateId, Variant } from './types';
import { buildSpec, drawSpec, layoutAt, trackAt, zoomAt, type Spec, type TrackPoint } from './layout';
import { drawCaption, drawTitle, type Box, type CaptionPage, type CaptionStyle, type Ctx2D, type Safe } from './captions';
import { outToSrc, type Edl } from './edl';
/** Alles, was zum Zeichnen eines Clips nötig ist. Reine Daten: geht an Worker, Vorschau und Notweg gleichermaßen. */
export interface Plan {
  variant: Variant; W: number; H: number; fps: number; bitrate: number; edl: Edl; src_w: number; src_h: number; template: TemplateId; regions: { facecam: Rect; gameplay: Rect };
  pages: CaptionPage[]; safe: Safe; style: CaptionStyle; hook: string | null; meme: string | null; switches: { t: number; layout: 'A' | 'B' }[]; zooms: number[]; freeze: number | null; track: TrackPoint[];
}
const FREEZE = 0.7, HOOK = 3;
export const srcTimeAt = (p: Plan, t: number) => outToSrc(p.edl, p.freeze != null && t >= p.freeze && t < p.freeze + FREEZE ? p.freeze : t);
const specs = new WeakMap<Plan, Map<string, Spec>>();
export function specAt(p: Plan, t: number): Spec { const l = p.variant === 'meme' ? layoutAt(p.switches, t) : 'A'; let m = specs.get(p); if (!m) specs.set(p, m = new Map()); let s = m.get(l); if (!s) m.set(l, s = buildSpec(p.template, p.variant, p.src_w, p.src_h, p.regions, l)); return s; }
export const pageAt = (p: Plan, t: number) => p.pages.find(x => t >= x.s && t < x.e) ?? null;
/** Zeichnet nur Texte (für den Notweg als durchsichtiges Bild). */
export function drawText(ctx: Ctx2D, p: Plan, t: number): Box | null {
  if (p.meme) drawTitle(ctx, p.meme, p.W, 18, p.W - 80, 72, 2);
  if (p.hook && t < HOOK) drawTitle(ctx, p.hook, p.W, p.safe.top + 10, p.W - p.safe.left - p.safe.right, 76, 3, p.safe.left + (p.W - p.safe.left - p.safe.right) / 2);
  const g = pageAt(p, t); return g ? drawCaption(ctx, g, t, p.W, p.H, p.safe, p.style) : null;
}
export function compose(ctx: Ctx2D, img: CanvasImageSource, iw: number, ih: number, p: Plan, t: number): Box | null {
  drawSpec(ctx, img, iw, ih, specAt(p, t), zoomAt(p.zooms, t), trackAt(p.track, srcTimeAt(p, t))); return drawText(ctx, p, t);
}
export const union = (a: Box | null, b: Box | null): Box | null => !a ? b : !b ? a : { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), w: Math.max(a.x + a.w, b.x + b.w) - Math.min(a.x, b.x), h: Math.max(a.y + a.h, b.y + b.h) - Math.min(a.y, b.y) };
