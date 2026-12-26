import type { QcItem, Variant } from './types';
import type { Box, Safe } from './captions';
import { outSize } from './layout';
export interface QcInput {
  variant: Variant; width: number; height: number; duration: number; expected: number; has_audio: boolean; lufs: number; target_lufs: number;
  silent_start: number; silent_end: number; dark_start: boolean; dark_end: boolean; caption_box: Box | null; safe: Safe; max_length: number; codec: string; captions_expected: boolean;
}
export function qcReport(q: QcInput): QcItem[] {
  const { W, H } = outSize(q.variant), r: QcItem[] = [], add = (key: string, label: string, level: QcItem['level'], text: string) => r.push({ key, label, level, text });
  add('groesse', 'Bildgröße', q.width === W && q.height === H ? 'gut' : 'fehler', `${q.width}×${q.height}${q.width === W && q.height === H ? '' : `, erwartet ${W}×${H}`}`);
  const off = Math.abs(q.duration - q.expected);
  add('laenge', 'Länge', off > 1 ? 'fehler' : q.duration > q.max_length + 0.5 ? 'warnung' : q.duration < 8 ? 'warnung' : 'gut', `${q.duration.toFixed(1).replace('.', ',')} Sek.` + (off > 1 ? ' – Video ist unvollständig' : q.duration > q.max_length + 0.5 ? ` – länger als deine Grenze (${q.max_length})` : q.duration < 8 ? ' – sehr kurz' : ''));
  add('ton', 'Ton', q.has_audio ? 'gut' : 'fehler', q.has_audio ? 'vorhanden' : 'Es ist kein Ton im Video');
  if (q.has_audio) {
    const ok = isFinite(q.lufs), d = Math.abs(q.lufs - q.target_lufs);
    add('lautheit', 'Lautstärke', !ok ? 'fehler' : d <= 1.5 ? 'gut' : 'warnung', ok ? `${q.lufs.toFixed(1).replace('.', ',')} LUFS (Ziel ${q.target_lufs})` : 'Video ist stumm');
    add('stille', 'Stille am Rand', q.silent_start > 0.8 || q.silent_end > 1.5 ? 'warnung' : 'gut', q.silent_start > 0.8 ? `Am Anfang ${q.silent_start.toFixed(1).replace('.', ',')} Sek. still` : q.silent_end > 1.5 ? `Am Ende ${q.silent_end.toFixed(1).replace('.', ',')} Sek. still` : 'keine');
  }
  add('schwarz', 'Schwarzes Bild', q.dark_start || q.dark_end ? 'warnung' : 'gut', q.dark_start ? 'Das erste Bild ist schwarz' : q.dark_end ? 'Das letzte Bild ist schwarz' : 'keins');
  if (q.captions_expected) {
    const b = q.caption_box, s = q.safe, inside = !!b && b.x >= s.left - 1 && b.y >= s.top - 1 && b.x + b.w <= W - s.right + 1 && b.y + b.h <= H - s.bottom + 1;
    add('untertitel', 'Untertitel', !b ? 'warnung' : inside ? 'gut' : 'warnung', !b ? 'Es wurden keine Untertitel gezeichnet' : inside ? 'im sichtbaren Bereich' : 'können von Knöpfen der App verdeckt werden');
  }
  add('format', 'Dateiformat', /avc|h264/i.test(q.codec) ? 'gut' : 'warnung', /avc|h264/i.test(q.codec) ? 'MP4 mit H.264' : `${q.codec} – TikTok und YouTube wandeln es um, H.264 wäre sicherer`);
  return r;
}
export const qcLevel = (i: QcItem[]): QcItem['level'] => i.some(x => x.level === 'fehler') ? 'fehler' : i.some(x => x.level === 'warnung') ? 'warnung' : 'gut';
/** Stille am Anfang/Ende in Sekunden (unter −50 dBFS). */
export function edgeSilence(x: Float32Array, rate: number, thr = 0.00316): { start: number; end: number } {
  const w = Math.round(rate * 0.02), n = Math.floor(x.length / w), loud = (i: number) => { let e = 0; for (let k = 0; k < w; k++) e += x[i * w + k]! ** 2; return Math.sqrt(e / w) > thr; };
  let a = 0; while (a < n && !loud(a)) a++; let b = 0; while (b < n - a && !loud(n - 1 - b)) b++; return { start: a * 0.02, end: b * 0.02 };
}
/** true, wenn das Bild (RGBA) praktisch schwarz ist */
export function isDark(px: Uint8ClampedArray): boolean { let bright = 0, n = 0; for (let i = 0; i < px.length; i += 16) { n++; if (0.3 * px[i]! + 0.6 * px[i + 1]! + 0.1 * px[i + 2]! > 28) bright++; } return bright / n < 0.02; }
