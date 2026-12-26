import type { Word } from './types';
import type { Region } from './signals';
import { fillWords, missedRegions } from './transcript';
/** Hört ein Stück vollständig ab. Whisper bricht öfter nach einem Satz ab: dann geht es ab dort weiter,
    danach werden übersprungene Sätze in der Mitte einzeln nachgeholt. Alle Zeiten in derselben Zeitachse. */
export async function listen(r: Region, speech: Region[], hear: (s: number, e: number) => Promise<Word[]>): Promise<Word[]> {
  const mine = speech.filter(q => q.e > r.s && q.s < r.e).map(q => ({ s: Math.max(q.s, r.s), e: Math.min(q.e, r.e) })); let ws: Word[] = [], pos = r.s;
  for (let i = 0; i < 10; i++) {
    const got = (await hear(pos, r.e)).filter(w => w.e > pos + 0.01); if (!got.length) break; ws = [...ws, ...got];
    const end = got.at(-1)!.e, rest = mine.filter(q => q.e > end + 0.3).map(q => ({ s: Math.max(q.s, end), e: q.e })); if (rest.reduce((a, q) => a + q.e - q.s, 0) < 1.2) break;
    const next = Math.max(rest[0]!.s - 0.05, end); if (next <= pos + 0.3) break; pos = next;
  }
  for (const g of missedRegions(ws, mine)) if (mine.length > 1 || !ws.length) ws = fillWords(ws, await hear(g.s, g.e));
  return ws;
}
