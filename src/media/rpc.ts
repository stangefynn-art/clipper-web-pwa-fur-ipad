/** Winziger Fernaufruf Hauptseite ↔ Worker. Fortschritt über `onProgress`, Abbruch über AbortSignal. */
export type Handler = (arg: any, ctx: { progress: (p: any) => void; signal: AbortSignal }) => Promise<any> | any;
export class Transfer { constructor(public value: any, public list: Transferable[]) {} }
export function serve(h: Record<string, Handler>): void {
  const run = new Map<number, AbortController>(), S = self as unknown as DedicatedWorkerGlobalScope;
  S.addEventListener('message', async (e: MessageEvent) => {
    const { rpc, id, fn, arg } = e.data ?? {}; if (!rpc) return;
    if (fn === '__abort') { run.get(id)?.abort(); return; }
    const c = new AbortController(); run.set(id, c);
    try { const r = await h[fn]!(arg, { progress: p => S.postMessage({ rpc: 1, id, progress: p }), signal: c.signal }); if (r instanceof Transfer) S.postMessage({ rpc: 1, id, ok: r.value }, r.list); else S.postMessage({ rpc: 1, id, ok: r }); }
    catch (err: any) { S.postMessage({ rpc: 1, id, err: { name: err?.name ?? 'Error', message: String(err?.message ?? err) } }); }
    finally { run.delete(id); }
  });
}
export class Remote {
  private w: Worker | null = null; private n = 0; private open = new Map<number, { res: (v: any) => void; rej: (e: any) => void; prog?: (p: any) => void }>();
  constructor(private make: () => Worker) {}
  private worker(): Worker {
    if (this.w) return this.w; const w = this.make(); this.w = w;
    w.onmessage = e => { const { id, ok, err, progress, rpc } = e.data ?? {}; if (!rpc) return; const o = this.open.get(id); if (!o) return; if (progress !== undefined) { o.prog?.(progress); return; } this.open.delete(id); if (err) o.rej(Object.assign(new Error(err.message), { name: err.name })); else o.res(ok); };
    w.onerror = e => { e.preventDefault?.(); this.stop(new Error('Ein Hintergrund-Teil der App ist abgestürzt' + (e.message ? ` (${e.message})` : '') + '. Meist war zu wenig Speicher frei. Bitte andere Tabs schließen und erneut starten – der Fortschritt ist gespeichert.')); };
    return w;
  }
  call<T = any>(fn: string, arg?: any, o: { transfer?: Transferable[]; onProgress?: (p: any) => void; signal?: AbortSignal } = {}): Promise<T> {
    if (o.signal?.aborted) return Promise.reject(new DOMException('Abgebrochen', 'AbortError'));
    const id = ++this.n;
    return new Promise<T>((res, rej) => {
      const stop = () => { this.w?.postMessage({ rpc: 1, id, fn: '__abort' }); if (this.open.delete(id)) rej(new DOMException('Abgebrochen', 'AbortError')); };
      const end = (f: (v: any) => void) => (v: any) => { o.signal?.removeEventListener('abort', stop); f(v); };
      this.open.set(id, { res: end(res), rej: end(rej), prog: o.onProgress }); o.signal?.addEventListener('abort', stop, { once: true });
      this.worker().postMessage({ rpc: 1, id, fn, arg }, o.transfer ?? []);
    });
  }
  /** Worker beenden und Speicher freigeben. */
  stop(err: Error = new DOMException('Beendet', 'AbortError')): void { this.w?.terminate(); this.w = null; const o = [...this.open.values()]; this.open.clear(); for (const x of o) x.rej(err); }
}
