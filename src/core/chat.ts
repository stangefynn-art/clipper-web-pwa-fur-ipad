/** Liest Twitch-Chat (TwitchDownloaderCLI-JSON oder einfache Liste) und zählt Nachrichten je Sekunde. */
export function parseChat(json: any): number[] {
  const list = Array.isArray(json) ? json : json?.comments;
  if (!Array.isArray(list)) throw new Error('In der Chat-Datei wurden keine Nachrichten gefunden. Erwartet wird die JSON-Datei aus TwitchDownloader.');
  const t = list.map((c: any) => Number(c.content_offset_seconds ?? c.offset ?? c.time ?? c.t)).filter((v: number) => isFinite(v) && v >= 0);
  if (!t.length) throw new Error('Die Chat-Datei enthält keine Zeitangaben.');
  return t;
}
/** Nachrichten pro Sekunde, geglättet und um die übliche Reaktionszeit (4 s) nach vorn gezogen. */
export function chatSignal(times: number[], start: number, n: number, delay = 4): number[] {
  const c = Array(n).fill(0) as number[];
  for (const t of times) { const i = Math.floor(t - delay - start); if (i >= 0 && i < n) c[i]!++; }
  return c.map((_, i) => { let s = 0, k = 0; for (let j = Math.max(0, i - 2); j <= Math.min(n - 1, i + 2); j++) { s += c[j]!; k++; } return Math.round(s / k * 100) / 100; });
}
