export interface IcsEvent { uid: string; start: string; minutes?: number; allDay?: boolean; title: string; text?: string; alarmMin?: number }
const esc = (s: string) => s.replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');
/** Zeilen dürfen höchstens 75 Bytes lang sein (RFC 5545). */
function fold(l: string): string { const enc = new TextEncoder(); let out = '', cur = '', n = 0; for (const c of l) { const b = enc.encode(c).length; if (n + b > (out ? 74 : 75)) { out += cur + '\r\n '; cur = ''; n = 0; } cur += c; n += b; } return out + cur; }
export function buildIcs(ev: IcsEvent[], now = new Date()): string {
  const st = now.toISOString().replace(/[-:]|\.\d{3}/g, ''), L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Clipper Web//DE', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH'];
  for (const e of ev) { const d = e.start.replace(/[-:]/g, ''); L.push('BEGIN:VEVENT', `UID:${e.uid}@clipper-web`, `DTSTAMP:${st}`);
    if (e.allDay) L.push(`DTSTART;VALUE=DATE:${d.slice(0, 8)}`); else L.push(`DTSTART:${d.slice(0, 13)}00`, `DURATION:PT${e.minutes ?? 10}M`); // ohne Zeitzone = Ortszeit des Geräts
    L.push(`SUMMARY:${esc(e.title)}`); if (e.text) L.push(`DESCRIPTION:${esc(e.text)}`); L.push('BEGIN:VALARM', 'ACTION:DISPLAY', `DESCRIPTION:${esc(e.title)}`, e.allDay ? 'TRIGGER:-PT15H' : `TRIGGER:-PT${e.alarmMin ?? 5}M`, 'END:VALARM', 'END:VEVENT'); }
  L.push('END:VCALENDAR'); return L.map(fold).join('\r\n') + '\r\n';
}
