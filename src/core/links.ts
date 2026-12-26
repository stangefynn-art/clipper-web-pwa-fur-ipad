import { fmt } from './time';
export type LinkInfo = { kind: 'youtube' | 'twitch_vod' | 'twitch_clip' | 'datei' | 'ungueltig'; url: string; id?: string; note?: string; direct?: string };
/** Erkennt, was für ein Link eingefügt wurde. */
export function classifyLink(raw: string): LinkInfo {
  const m = raw.trim().match(/https?:\/\/\S+/) ?? (/^[\w-]+(\.[\w-]+)+\/\S*/.test(raw.trim()) ? ['https://' + raw.trim()] : null);
  if (!m) return { kind: 'ungueltig', url: raw.trim() };
  let u: URL; try { u = new URL(m[0]); } catch { return { kind: 'ungueltig', url: raw.trim() }; }
  const h = u.hostname.replace(/^(www|m|music)\./, '');
  if (h === 'youtu.be') return { kind: 'youtube', url: u.href, id: u.pathname.slice(1).split('/')[0] };
  if (h === 'youtube.com' || h === 'youtube-nocookie.com') return { kind: 'youtube', url: u.href, id: u.searchParams.get('v') ?? u.pathname.match(/\/(?:shorts|live|embed)\/([\w-]+)/)?.[1] };
  if (h === 'clips.twitch.tv') return { kind: 'twitch_clip', url: u.href, id: u.pathname.slice(1).split('/')[0] };
  if (h === 'twitch.tv') { const v = u.pathname.match(/\/videos\/(\d+)/), c = u.pathname.match(/\/clip\/([\w-]+)/); return { kind: c ? 'twitch_clip' : 'twitch_vod', url: u.href, id: v?.[1] ?? c?.[1] }; }
  // Dropbox bietet offiziell einen Direktlink an (dl=1).
  if (h === 'dropbox.com') { const d = new URL(u.href); d.searchParams.set('dl', '1'); return { kind: 'datei', url: u.href, direct: d.href }; }
  return { kind: 'datei', url: u.href, direct: u.href };
}
// Nur Zeichen, die in jeder Kommandozeile ungefährlich sind.
const q = (s: string) => `"${s.replace(/["`$\\\s!]/g, c => encodeURIComponent(c))}"`;
/** Fertiger Befehl für ein Programm auf einem Computer. */
export function computerCommand(l: LinkInfo, start: number | null, end: number | null): string {
  const span = start != null && end != null && end > start;
  if (l.kind === 'youtube') return `yt-dlp -f "bv*[height<=1080]+ba/b" --merge-output-format mp4 ${span ? `--download-sections "*${fmt(start!)}-${fmt(end!)}" ` : ''}${q(l.url)}`;
  if (l.kind === 'twitch_vod') {
    if (!l.id) return `yt-dlp ${q(l.url)}`;
    const s = span ? ` -b ${Math.floor(start!)}s -e ${Math.ceil(end!)}s` : '';
    return `TwitchDownloaderCLI videodownload --id ${l.id}${s} -q 1080p60 -o video_${l.id}.mp4\nTwitchDownloaderCLI chatdownload --id ${l.id}${s} -o chat_${l.id}.json`;
  }
  if (l.kind === 'twitch_clip') return `TwitchDownloaderCLI clipdownload --id ${l.id} -o clip_${l.id}.mp4`;
  return '';
}
