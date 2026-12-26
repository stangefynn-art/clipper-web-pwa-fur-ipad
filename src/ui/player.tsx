import { useEffect, useRef, useState } from 'preact/hooks';
import type { Part } from '../core/types';
import { openIds, reopen, urlOf } from '../media/source';
/** Spielt nur die Teile des Clips direkt aus der Originaldatei ab, ohne sie neu zu schreiben. */
export function usePlayer(videoId: string, parts: Part[]) {
  const ref = useRef<HTMLVideoElement>(null), [playing, setP] = useState(false), [time, setT] = useState(parts[0]?.s ?? 0), ps = useRef(parts); ps.current = parts; const url = openIds.value.has(videoId) ? urlOf(videoId) : null;
  useEffect(() => { void reopen(videoId); }, [videoId]);
  useEffect(() => { const v = ref.current; if (v && url) { const f = () => { v.currentTime = ps.current[0]?.s ?? 0; }; if (v.readyState) f(); else v.addEventListener('loadedmetadata', f, { once: true }); } }, [url, videoId]);
  useEffect(() => {
    const v = ref.current; if (!v) return; let raf = 0;
    const tick = () => { const t = v.currentTime, P = ps.current; setT(t); if (!v.paused && !v.seeking && P.length) { const i = P.findIndex(p => t >= p.s - 0.15 && t < p.e); if (i < 0) { const n = P.find(p => p.s > t); if (n) v.currentTime = n.s; else { v.pause(); v.currentTime = P[0]!.s; } } } raf = requestAnimationFrame(tick); };
    const on = () => { setP(true); cancelAnimationFrame(raf); tick(); }, off = () => { setP(false); cancelAnimationFrame(raf); setT(v.currentTime); }, sk = () => { if (v.paused) setT(v.currentTime); };
    v.addEventListener('play', on); v.addEventListener('pause', off); v.addEventListener('seeked', sk); return () => { cancelAnimationFrame(raf); v.pause(); v.removeEventListener('play', on); v.removeEventListener('pause', off); v.removeEventListener('seeked', sk); };
  }, [url]);
  const seek = (t: number) => { if (ref.current) ref.current.currentTime = t; setT(t); }, play = () => { const v = ref.current; if (!v) return; if (v.paused) { const P = ps.current; if (P.length && !P.some(p => v.currentTime >= p.s - 0.1 && v.currentTime < p.e - 0.05)) v.currentTime = P[0]!.s; void v.play().catch(() => {}); } else v.pause(); };
  return { ref, url, playing, time, seek, play };
}
