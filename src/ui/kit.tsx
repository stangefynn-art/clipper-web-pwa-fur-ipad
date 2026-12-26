import { signal } from '@preact/signals';
import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import type { QcItem } from '../core/types';

export const route = signal(location.hash.slice(1) || '/');
addEventListener('hashchange', () => { route.value = location.hash.slice(1) || '/'; scrollTo(0, 0); });
export const go = (p: string) => { location.hash = p; };

const toastS = signal<string | null>(null); let tt = 0;
export function toast(t: string) { toastS.value = t; clearTimeout(tt); tt = window.setTimeout(() => { toastS.value = null; }, Math.max(3500, t.length * 65)); }
interface Dlg { title: string; body: ComponentChildren; ok: string; cancel: string | null; danger?: boolean; done: (v: boolean) => void }
const dlg = signal<Dlg | null>(null);
/** Nachfrage in der App (statt confirm(), das in installierten Apps unschön ist). */
export const ask = (title: string, body: ComponentChildren, ok = 'Ja', o: { cancel?: string | null; danger?: boolean } = {}) => new Promise<boolean>(done => { dlg.value = { title, body, ok, cancel: o.cancel === undefined ? 'Abbrechen' : o.cancel, danger: o.danger, done }; });
export const info = (title: string, body: ComponentChildren) => ask(title, body, 'Verstanden', { cancel: null });
export const fail = (e: any) => { if (e?.name === 'AbortError') return; console.error(e); void info('Das hat nicht geklappt', String(e?.message ?? e)); };
/** Führt etwas aus und zeigt Fehler verständlich an. */
export const act = (f: () => any) => async (ev?: Event) => { ev?.stopPropagation?.(); try { await f(); } catch (e) { fail(e); } };
export function Overlays() {
  const d = dlg.value, close = (v: boolean) => { dlg.value = null; d?.done(v); };
  return <>
    {d && <Modal onClose={() => close(false)} label={d.title}><div class="col" style="gap:16px"><h2>{d.title}</h2><div class="pre">{d.body}</div><div class="row" style="justify-content:flex-end">{d.cancel && <button onClick={() => close(false)}>{d.cancel}</button>}<button class={'primary' + (d.danger ? ' danger' : '')} style={d.danger ? 'background:var(--bad);color:var(--card)' : ''} onClick={() => close(true)}>{d.ok}</button></div></div></Modal>}
    <div role="status" aria-live="polite">{toastS.value && <div class="toast">{toastS.value}</div>}</div>
  </>;
}
export function Modal({ children, onClose, label }: { children: ComponentChildren; onClose: () => void; label: string }) {
  const r = useRef<HTMLDialogElement>(null); useEffect(() => { const d = r.current!; if (!d.open) d.showModal(); return () => d.close(); }, []);
  return <dialog ref={r} aria-label={label} onCancel={e => { e.preventDefault(); onClose(); }} onClick={e => { if (e.target === r.current) onClose(); }}>{children}</dialog>;
}
export function Page({ title, back = '/', right, children }: { title: string; back?: string | null; right?: ComponentChildren; children: ComponentChildren }) {
  useEffect(() => { document.title = title === 'Clipper' ? 'Clipper' : `${title} – Clipper`; }, [title]);
  return <><header class="top">{back != null && <a class="btn ghost icon" href={'#' + back} aria-label="Zurück">‹</a>}<h1>{title}</h1>{right}</header><main>{children}</main></>;
}
export const Bar = ({ p, label }: { p: number; label?: string }) => <div class="bar" role="progressbar" aria-label={label ?? 'Fortschritt'} aria-valuenow={Math.round(p * 100)} aria-valuemin={0} aria-valuemax={100}><i style={{ width: `${Math.max(1, Math.min(100, p * 100))}%` }} /></div>;
export const Note = ({ level, children }: { level?: QcItem['level']; children: ComponentChildren }) => <div class={'note ' + (level ?? '')} role={level === 'fehler' ? 'alert' : undefined}>{children}</div>;
export const DOT = { gut: '✓', warnung: '!', fehler: '✕' } as const, LVL = { gut: 'In Ordnung', warnung: 'Achtung', fehler: 'Problem' } as const;
export const Pill = ({ level, children }: { level: QcItem['level']; children?: ComponentChildren }) => <span class={'pill ' + level}><span aria-hidden="true">{DOT[level]}</span>{children ?? LVL[level]}</span>;
export function Switch({ on, set, children, hint, disabled }: { on: boolean; set: (v: boolean) => void; children: ComponentChildren; hint?: string; disabled?: boolean }) { const r = useRef<HTMLInputElement>(null); useLayoutEffect(() => { if (r.current) r.current.checked = on; }); return <label class="sw"><input ref={r} type="checkbox" role="switch" checked={on} disabled={disabled} onChange={e => set(e.currentTarget.checked)} /><span class="grow">{children}{hint && <><br /><span class="mute small">{hint}</span></>}</span></label>; }
type FP = { label: string; hint?: string; value: any; set: (v: any) => void; type?: string; area?: boolean; options?: [string, string][]; placeholder?: string; step?: number; min?: number; max?: number; rows?: number };
// Geht die App in den Hintergrund, während jemand tippt: Feld verlassen, damit es speichert.
addEventListener('visibilitychange', () => { const a = document.activeElement; if (document.hidden && (a instanceof HTMLInputElement || a instanceof HTMLTextAreaElement)) a.blur(); }, true);
/** Feld, das beim Verlassen speichert (Zahlen werden geprüft). Immer den Feldinhalt nehmen: der Zustand hinkt bei schnellem Verlassen hinterher. */
export function Field({ label, hint, value, set, type = 'text', area, options, placeholder, step, min, max, rows }: FP) {
  const [v, sv] = useState<string>(value == null ? '' : String(value)), dirty = useRef(false), typed = (x: string) => { dirty.current = true; sv(x); }; useEffect(() => { if (!dirty.current) sv(value == null ? '' : String(value)); }, [value]); // nie überschreiben, was gerade getippt wird
  const save = (x: string) => { if (!dirty.current) return; dirty.current = false; if (type === 'number') { const n = x.trim() === '' ? null : Number(x.replace(',', '.')); if (n != null && !isFinite(n)) return sv(value == null ? '' : String(value)); const k = n == null ? null : Math.min(max ?? Infinity, Math.max(min ?? -Infinity, n)); if (k !== value) set(k); sv(k == null ? '' : String(k)); } else if (x !== (value ?? '')) set(x); };
  return <label class="f"><span>{label}{hint && <> <span class="mute small">{hint}</span></>}</span>{options ? <select value={v} onChange={e => { sv(e.currentTarget.value); set(e.currentTarget.value); }}>{options.map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select> : area ? <textarea rows={rows} value={v} placeholder={placeholder} onInput={e => typed(e.currentTarget.value)} onBlur={e => save(e.currentTarget.value)} /> : <input type={(type === 'number' ? 'text' : type) as any} inputMode={type === 'number' ? 'decimal' : undefined} step={step} value={v} placeholder={placeholder} onInput={e => typed(e.currentTarget.value)} onChange={e => { if (type !== 'text' && type !== 'number') { dirty.current = true; save(e.currentTarget.value); } }} onBlur={e => save(e.currentTarget.value)} />}</label>;
}
export function FileButton({ children, accept, multiple, onFiles, class: c = '' }: { children: ComponentChildren; accept?: string; multiple?: boolean; onFiles: (f: File[]) => void; class?: string }) { return <label class={'btn filebtn ' + c}>{children}<input type="file" accept={accept} multiple={multiple} onChange={(e: { currentTarget: HTMLInputElement }) => { const f = [...(e.currentTarget.files ?? [])]; e.currentTarget.value = ''; if (f.length) onFiles(f); }} /></label>; }
export const copy = async (t: string, msg = 'Kopiert'): Promise<boolean> => { try { await navigator.clipboard.writeText(t); } catch { const a = document.createElement('textarea'); a.value = t; a.style.cssText = 'position:fixed;top:0;opacity:0'; document.body.append(a); a.select(); a.setSelectionRange(0, t.length); const ok = document.execCommand('copy'); a.remove(); if (!ok) { void info('Bitte von Hand kopieren', <textarea readOnly rows={10} value={t} onFocus={e => e.currentTarget.select()} />); return false; } } toast(msg); return true; };
/** Tastatur-Kürzel, nur außerhalb von Eingabefeldern. */
export function useKeys(f: (e: KeyboardEvent) => boolean | void) { const r = useRef(f); r.current = f; useEffect(() => { const h = (e: KeyboardEvent) => { const t = e.target as HTMLElement; if (e.metaKey || e.ctrlKey || e.altKey || t.closest?.('input,textarea,select,dialog')) return; if (r.current(e)) e.preventDefault(); }; addEventListener('keydown', h); return () => removeEventListener('keydown', h); }, []); }
/** Verarbeitet Ziehen mit Finger, Stift oder Maus. */
export function drag(e: PointerEvent, move: (dx: number, dy: number, ev: PointerEvent) => void, end?: (dx: number, dy: number) => void) {
  const x = e.clientX, y = e.clientY, el = e.currentTarget as HTMLElement; el.setPointerCapture(e.pointerId); const m = (v: PointerEvent) => { if (v.pointerId === e.pointerId) move(v.clientX - x, v.clientY - y, v); }, u = (v: PointerEvent) => { if (v.pointerId !== e.pointerId) return; el.removeEventListener('pointermove', m); el.removeEventListener('pointerup', u); el.removeEventListener('pointercancel', u); end?.(v.type === 'pointercancel' ? 0 : v.clientX - x, v.type === 'pointercancel' ? 0 : v.clientY - y); };
  el.addEventListener('pointermove', m); el.addEventListener('pointerup', u); el.addEventListener('pointercancel', u);
}
export function useAsync<T>(f: () => Promise<T>, deps: any[]): T | undefined { const [v, s] = useState<T>(); useEffect(() => { let on = true; f().then(x => { if (on) s(() => x); }, e => { if (on) fail(e); }); return () => { on = false; }; }, deps); return v; }
