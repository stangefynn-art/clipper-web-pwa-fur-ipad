import type { ClipEffects, Rect, TemplateId, Variant } from './types';
import type { Ctx2D } from './captions';
import { clamp } from './time';
export interface Panel { src: Rect; dst: { x: number; y: number; w: number; h: number }; radius?: number; track?: boolean }
export interface Spec { W: number; H: number; bg: 'unscharf' | 'schwarz'; panels: Panel[] }
export const TEMPLATES: { id: TemplateId; label: string; hint: string }[] = [
  { id: 'gameplay_mitte_unscharf', label: 'Ganzes Bild, Rand unscharf', hint: 'Nichts wird abgeschnitten' },
  { id: 'facecam_oben_gameplay_unten', label: 'Kamera oben, Spiel unten', hint: 'Für Streams mit Kamerabild' },
  { id: 'vollbild_zentriert', label: 'Vollbild, folgt dem Gesicht', hint: 'Für Kamera-Aufnahmen' },
  { id: 'original_16_9_mit_balken', label: 'Original mit schwarzen Balken', hint: 'Schlicht' },
  { id: 'meme_1x1', label: 'Meme-Format (quadratisch)', hint: 'Text oben, Reaktion und Spiel' },
];
export const DEFAULT_REGIONS = { facecam: { x: 0.0, y: 0.62, w: 0.28, h: 0.38 }, gameplay: { x: 0.2, y: 0, w: 0.6, h: 1 } };
export const outSize = (v: Variant) => v === 'meme' ? { W: 1080, H: 1080 } : { W: 1080, H: 1920 };
/** Größter Ausschnitt mit Seitenverhältnis `ar` (Breite/Höhe in Pixeln) innerhalb von r, um (cx,cy) zentriert. */
export function cropTo(r: Rect, sw: number, sh: number, ar: number, cx = r.x + r.w / 2, cy = r.y + r.h / 2): Rect {
  let w = r.w * sw, h = r.h * sh; if (w / h > ar) w = h * ar; else h = w / ar;
  const fw = w / sw, fh = h / sh;
  return { x: clamp(cx - fw / 2, r.x, r.x + r.w - fw), y: clamp(cy - fh / 2, r.y, r.y + r.h - fh), w: fw, h: fh };
}
export function buildSpec(tpl: TemplateId, v: Variant, sw: number, sh: number, reg: { facecam: Rect; gameplay: Rect }, layout: 'A' | 'B' = 'A'): Spec {
  const { W, H } = outSize(v), full: Rect = { x: 0, y: 0, w: 1, h: 1 }, ar = sw / sh;
  const fit = (y0: number, h: number) => { let w = W, hh = W / ar; if (hh > h) { hh = h; w = h * ar; } return { x: (W - w) / 2, y: y0 + (h - hh) / 2, w, h: hh }; };
  if (v === 'meme' || tpl === 'meme_1x1') {
    const top = Math.round(H * 0.17), h = H - top;
    if (layout === 'A') return { W, H, bg: 'schwarz', panels: [{ src: cropTo(reg.facecam, sw, sh, W / h), dst: { x: 0, y: top, w: W, h } }] };
    const cw = Math.round(W * 0.32), ch = Math.round(cw * 0.75);
    return { W, H, bg: 'schwarz', panels: [{ src: cropTo(reg.gameplay, sw, sh, W / h), dst: { x: 0, y: top, w: W, h } }, { src: cropTo(reg.facecam, sw, sh, cw / ch), dst: { x: 24, y: top + 24, w: cw, h: ch }, radius: 20 }] };
  }
  switch (tpl) {
    case 'facecam_oben_gameplay_unten': { const h = Math.round(H * 0.36); return { W, H, bg: 'schwarz', panels: [{ src: cropTo(reg.facecam, sw, sh, W / h), dst: { x: 0, y: 0, w: W, h } }, { src: cropTo(reg.gameplay, sw, sh, W / (H - h)), dst: { x: 0, y: h, w: W, h: H - h } }] }; }
    case 'vollbild_zentriert': return { W, H, bg: 'schwarz', panels: [{ src: cropTo(full, sw, sh, W / H), dst: { x: 0, y: 0, w: W, h: H }, track: true }] };
    case 'original_16_9_mit_balken': return { W, H, bg: 'schwarz', panels: [{ src: full, dst: fit(0, H) }] };
    default: { // Spiel etwas größer als das reine Einpassen (Seiten leicht beschnitten), oberhalb der Mitte
      const h = Math.min(H, Math.round(W / ar * 1.25)), y = Math.round((H - h) * 0.42);
      return { W, H, bg: 'unscharf', panels: [{ src: cropTo(full, sw, sh, W / h), dst: { x: 0, y, w: W, h } }] };
    }
  }
}
export interface TrackPoint { t: number; x: number }
/** Ruhige Kamera: Gesicht darf sich in einer Zone bewegen, erst danach wird weich nachgeführt. */
export function smoothTrack(pts: TrackPoint[], dead = 0.05): TrackPoint[] {
  if (!pts.length) return []; const med = pts.map((p, i) => { const w = pts.slice(Math.max(0, i - 2), i + 3).map(q => q.x).sort((a, b) => a - b); return w[w.length >> 1]!; });
  let c = med[0]!, target = c; return pts.map((p, i) => { if (Math.abs(med[i]! - target) > dead) target = med[i]!; const dt = i ? p.t - pts[i - 1]!.t : 0; c += (target - c) * (1 - Math.exp(-dt / 0.6)); return { t: p.t, x: c }; });
}
export function trackAt(p: TrackPoint[], t: number): number | null {
  if (!p.length) return null; if (t <= p[0]!.t) return p[0]!.x;
  for (let i = 1; i < p.length; i++) if (t <= p[i]!.t) { const a = p[i - 1]!, b = p[i]!; return a.x + (b.x - a.x) * (t - a.t) / (b.t - a.t || 1); } return p.at(-1)!.x;
}
/** Punch-in: springt auf 1.18-fach und gleitet zurück. */
export function zoomAt(at: number[], t: number, dur = 1.1, amt = 0.18): number { let z = 1; for (const a of at) { const d = t - a; if (d >= 0 && d < dur) { const up = Math.min(1, d / 0.08), dn = Math.min(1, (dur - d) / 0.35); z = Math.max(z, 1 + amt * Math.min(up, dn)); } } return z; }
export const layoutAt = (sw: ClipEffects['layout_switches'], t: number): 'A' | 'B' => { let l: 'A' | 'B' = 'A'; for (const s of [...sw].sort((a, b) => a.t - b.t)) if (t >= s.t) l = s.layout; return l; };

let tiny: OffscreenCanvas | HTMLCanvasElement | null = null;
/** Zeichnet ein Bild nach Vorlage. `img` hat die Größe iw×ih. */
export function drawSpec(ctx: Ctx2D, img: CanvasImageSource, iw: number, ih: number, spec: Spec, zoom = 1, trackX: number | null = null): void {
  const { W, H } = spec; ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
  if (spec.bg === 'schwarz') { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); }
  else { // Unschärfe ohne ctx.filter (in Safari nicht überall da): winzig zeichnen, weich vergrößern
    const tw = 36, th = 64; tiny ??= typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(tw, th) : Object.assign(document.createElement('canvas'), { width: tw, height: th });
    const c = tiny.getContext('2d') as Ctx2D, r = cropTo({ x: 0, y: 0, w: 1, h: 1 }, iw, ih, W / H);
    c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high'; c.drawImage(img, r.x * iw, r.y * ih, r.w * iw, r.h * ih, 0, 0, tw, th);
    ctx.drawImage(tiny, 0, 0, tw, th, 0, 0, W, H); ctx.fillStyle = 'rgba(0,0,0,.35)'; ctx.fillRect(0, 0, W, H);
  }
  for (const p of spec.panels) {
    let s = p.src; if (p.track && trackX != null) s = { ...s, x: clamp(trackX - s.w / 2, 0, 1 - s.w) };
    if (zoom > 1) { const w = s.w / zoom, h = s.h / zoom; s = { x: s.x + (s.w - w) / 2, y: s.y + (s.h - h) / 2, w, h }; }
    const d = p.dst;
    if (p.radius) { ctx.save(); ctx.beginPath(); ctx.roundRect(d.x, d.y, d.w, d.h, p.radius); ctx.clip(); }
    ctx.drawImage(img, s.x * iw, s.y * ih, s.w * iw, s.h * ih, d.x, d.y, d.w, d.h);
    if (p.radius) { ctx.restore(); ctx.strokeStyle = 'rgba(255,255,255,.9)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.roundRect(d.x, d.y, d.w, d.h, p.radius); ctx.stroke(); }
  }
}
