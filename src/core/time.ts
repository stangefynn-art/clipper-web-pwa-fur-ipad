/** Sekunden → "1:02:03" / "2:03" (mit Zehnteln, wenn gewünscht). */
export function fmt(sec: number, tenths = false): string {
  if (!isFinite(sec)) return '–';
  const neg = sec < 0; let t = tenths ? Math.round(Math.abs(sec) * 10) / 10 : Math.floor(Math.abs(sec) + 1e-6);
  const h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60), s = t - h * 3600 - m * 60;
  const ss = tenths ? s.toFixed(1).padStart(4, '0') : String(Math.floor(s)).padStart(2, '0');
  return (neg ? '-' : '') + (h ? `${h}:${String(m).padStart(2, '0')}:${ss}` : `${m}:${ss}`);
}
/** "1:02:03,5" / "62" / "1h2m3s" → Sekunden, sonst null. */
export function parseTime(v: string | number): number | null {
  if (typeof v === 'number') return isFinite(v) ? v : null;
  const t = v.trim().replace(',', '.');
  if (/^\d+(\.\d+)?s?$/.test(t)) return parseFloat(t);
  const h = t.match(/^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+(?:\.\d+)?)s)?$/);
  if (h && t) return (+(h[1] ?? 0)) * 3600 + (+(h[2] ?? 0)) * 60 + +(h[3] ?? 0);
  if (!/^\d+(:\d{1,2}){1,2}(\.\d+)?$/.test(t)) return null;
  return t.split(':').reduce((a, p) => a * 60 + parseFloat(p), 0);
}
export function fmtDuration(sec: number): string {
  if (!isFinite(sec) || sec < 0) return '–';
  if (sec < 60) return `${Math.max(1, Math.round(sec))} Sek.`;
  if (sec < 3600) return `${Math.round(sec / 60)} Min.`;
  const h = Math.floor(sec / 3600), m = Math.round((sec % 3600) / 60);
  return m === 60 ? `${h + 1} Std.` : `${h} Std. ${m} Min.`;
}
export function fmtBytes(b: number): string {
  if (b < 1e6) return `${Math.round(b / 1e3)} KB`;
  if (b < 1e9) return `${(b / 1e6).toFixed(b < 1e7 ? 1 : 0).replace('.', ',')} MB`;
  return `${(b / 1e9).toFixed(1).replace('.', ',')} GB`;
}
export const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
export const round = (v: number, d = 2) => Math.round(v * 10 ** d) / 10 ** d;
