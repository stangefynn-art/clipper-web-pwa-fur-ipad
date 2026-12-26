/** Reine Signalverarbeitung auf Float32Array – läuft in Workern und in Node-Tests. */
export type Stereo = Float32Array[]; // 1 oder 2 Kanäle, gleiche Länge

const gcd = (a: number, b: number): number => b ? gcd(b, a % b) : a;
const filterCache = new Map<string, { L: number; M: number; phases: Float32Array[]; half: number }>();
/** Abtastrate umrechnen (gefenstertes Sinc-Filter, kein Aliasing). */
export function resample(x: Float32Array, from: number, to: number): Float32Array {
  if (from === to) return x;
  const g = gcd(from, to), L = to / g, M = from / g, key = `${L}/${M}`;
  let f = filterCache.get(key);
  if (!f) {
    const cutoff = Math.min(1, L / M) * 0.94, zero = 14, half = Math.ceil(zero / Math.min(1, L / M));
    const phases: Float32Array[] = [];
    for (let p = 0; p < L; p++) {
      const h = new Float32Array(2 * half); let sum = 0;
      for (let k = 0; k < 2 * half; k++) {
        const d = k - half + 1 - p / L, a = Math.PI * d * cutoff;
        const sinc = Math.abs(a) < 1e-9 ? 1 : Math.sin(a) / a, w = Math.abs(d) >= half ? 0 : 0.5 + 0.5 * Math.cos(Math.PI * d / half);
        h[k] = sinc * w * cutoff; sum += h[k]!;
      }
      for (let k = 0; k < h.length; k++) h[k]! /= sum;
      phases.push(h);
    }
    f = { L, M, phases, half }; filterCache.set(key, f);
  }
  const n = Math.floor(x.length * L / M), y = new Float32Array(n), { phases, half } = f;
  for (let i = 0; i < n; i++) {
    const pos = i * M, base = Math.floor(pos / L), h = phases[pos % L]!, st = base - half + 1; let s = 0;
    const k0 = Math.max(0, -st), k1 = Math.min(2 * half, x.length - st);
    for (let k = k0; k < k1; k++) s += h[k]! * x[st + k]!;
    y[i] = s;
  }
  return y;
}
export function toMono(ch: Stereo): Float32Array {
  if (ch.length === 1) return ch[0]!;
  const n = ch[0]!.length, o = new Float32Array(n);
  for (const c of ch) for (let i = 0; i < n; i++) o[i]! += c[i]! / ch.length;
  return o;
}
export const db = (p: number) => 10 * Math.log10(p + 1e-12);
export const lin = (d: number) => 10 ** (d / 20);

class Biquad {
  z1 = 0; z2 = 0;
  constructor(public b0: number, public b1: number, public b2: number, public a1: number, public a2: number) {}
  run(x: Float32Array): Float32Array {
    const y = new Float32Array(x.length); let { z1, z2 } = this;
    for (let i = 0; i < x.length; i++) { const v = x[i]!, o = this.b0 * v + z1; z1 = this.b1 * v - this.a1 * o + z2; z2 = this.b2 * v - this.a2 * o; y[i] = o; }
    this.z1 = z1; this.z2 = z2; return y;
  }
}
export function lowpass(x: Float32Array, rate: number, fc: number): Float32Array {
  let y = x;
  for (const q of [0.5412, 1.3066]) {
    const w = 2 * Math.PI * Math.min(fc, rate * 0.49) / rate, al = Math.sin(w) / (2 * q), c = Math.cos(w), a0 = 1 + al;
    y = new Biquad((1 - c) / 2 / a0, (1 - c) / a0, (1 - c) / 2 / a0, -2 * c / a0, (1 - al) / a0).run(y);
  }
  return y;
}
/** K-Bewertung nach ITU-R BS.1770 für beliebige Abtastraten. */
function kFilters(fs: number): [Biquad, Biquad] {
  const G = 3.999843853973347, Q1 = 0.7071752369554196, f1 = 1681.974450955533;
  let K = Math.tan(Math.PI * f1 / fs); const Vh = 10 ** (G / 20), Vb = Vh ** 0.4996667741545416; let a0 = 1 + K / Q1 + K * K;
  const s1 = new Biquad((Vh + Vb * K / Q1 + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q1 + K * K) / a0, 2 * (K * K - 1) / a0, (1 - K / Q1 + K * K) / a0);
  const f2 = 38.13547087602444, Q2 = 0.5003270373238773; K = Math.tan(Math.PI * f2 / fs); a0 = 1 + K / Q2 + K * K;
  return [s1, new Biquad(1, -2, 1, 2 * (K * K - 1) / a0, (1 - K / Q2 + K * K) / a0)];
}
/** Integrierte Lautheit in LUFS (mit absolutem und relativem Gate). -Infinity bei Stille. */
export function loudness(ch: Stereo, rate: number): number {
  const block = Math.round(rate * 0.4), hop = Math.round(rate * 0.1), n = ch[0]!.length;
  if (n < block) return -Infinity;
  const pre = ch.map(c => { const [a, b] = kFilters(rate); const y = b.run(a.run(c)); const p = new Float64Array(n + 1); for (let i = 0; i < n; i++) p[i + 1] = p[i]! + y[i]! * y[i]!; return p; });
  const e: number[] = [];
  for (let s = 0; s + block <= n; s += hop) e.push(pre.reduce((a, p) => a + (p[s + block]! - p[s]!) / block, 0));
  const L = (p: number) => -0.691 + 10 * Math.log10(p), avg = (a: number[]) => a.reduce((x, y) => x + y, 0) / a.length;
  const g1 = e.filter(p => p > 0 && L(p) > -70); if (!g1.length) return -Infinity;
  const th = L(avg(g1)) - 10, g2 = g1.filter(p => L(p) > th);
  return L(avg(g2.length ? g2 : g1));
}
/** Begrenzer mit Vorschau, damit nichts übersteuert. */
export function limit(ch: Stereo, rate: number, ceiling = lin(-1.2)): void {
  const n = ch[0]!.length, look = Math.round(rate * 0.004), rel = Math.exp(-1 / (rate * 0.08));
  const need = new Float32Array(n);
  for (let i = 0; i < n; i++) { let p = 0; for (const c of ch) p = Math.max(p, Math.abs(c[i]!)); need[i] = p > ceiling ? ceiling / p : 1; }
  // gleitendes Minimum über das Vorschaufenster (monotone Warteschlange)
  const q = new Int32Array(n); let h = 0, t = 0, g = 1;
  const at = 1 - Math.exp(-1 / (look / 4));
  for (let i = 0, j = 0; i < n; i++) {
    for (; j < Math.min(n, i + look); j++) { while (t > h && need[q[t - 1]!]! >= need[j]!) t--; q[t++] = j; }
    while (h < t && q[h]! < i) h++;
    const m = h < t ? need[q[h]!]! : 1;
    g = m < g ? g + (m - g) * at : 1 - (1 - g) * rel; if (g > m && m >= 1) g = Math.min(g, 1);
    const k = Math.min(g, need[i]!);
    for (const c of ch) c[i]! *= k;
  }
}
/** Bringt den Ton auf die Ziel-Lautheit; wiederholt, weil der Begrenzer leiser macht. */
export function normalize(ch: Stereo, rate: number, target: number): { before: number; after: number } {
  const before = loudness(ch, rate);
  if (!isFinite(before)) return { before, after: before };
  let after = before;
  for (let i = 0; i < 3 && Math.abs(after - target) > 0.3; i++) {
    const g = lin(Math.min(i ? 6 : 30, target - after)); for (const c of ch) for (let k = 0; k < c.length; k++) c[k]! *= g;
    limit(ch, rate); after = loudness(ch, rate);
  }
  return { before, after };
}
export function fade(ch: Stereo, rate: number, inS: number, outS: number): void {
  const n = ch[0]!.length, a = Math.min(n, Math.round(inS * rate)), b = Math.min(n, Math.round(outS * rate));
  for (const c of ch) { for (let i = 0; i < a; i++) c[i]! *= Math.sin(Math.PI / 2 * i / a); for (let i = 0; i < b; i++) c[n - 1 - i]! *= Math.sin(Math.PI / 2 * i / b); }
}
/** Hüllkurve mit weichen Übergängen: true-Bereiche → `low`, sonst 1. */
export function duckCurve(n: number, rate: number, ranges: { s: number; e: number }[], low: number, ramp = 0.15): Float32Array {
  const g = new Float32Array(n).fill(1), r = Math.round(ramp * rate);
  for (const { s, e } of ranges) {
    const a = Math.round(s * rate), b = Math.round(e * rate);
    for (let i = Math.max(0, a - r); i < Math.min(n, b + r); i++) { const k = i < a ? (a - i) / r : i > b ? (i - b) / r : 0; g[i] = Math.min(g[i]!, low + (1 - low) * k); }
  }
  return g;
}

/**
 * Tonhöhe ändern ohne Tempoänderung (WSOLA-Körner, je Korn umgerechnet).
 * semis(t) liefert Halbtöne an Zeit t (Sekunden) – dadurch sind weiche Rampen möglich, die Länge bleibt exakt gleich.
 */
export function pitchShift(ch: Stereo, rate: number, semis: (t: number) => number): Stereo {
  const n = ch[0]!.length, N = Math.round(rate * 0.046) & ~1, H = N >> 1, search = Math.round(rate * 0.012);
  const levels = [1, 1.5, 2, 3, 4].map(r => ({ r, ch: r === 1 ? ch : ch.map(c => lowpass(c, rate, rate / 2 / r * 0.9)) }));
  const mono = toMono(ch), out = ch.map(() => new Float32Array(n + N)), win = new Float32Array(N);
  for (let i = 0; i < N; i++) win[i] = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / N);
  const at = (c: Float32Array, p: number) => { const i = Math.floor(p), f = p - i; return (c[i] ?? 0) * (1 - f) + (c[i + 1] ?? 0) * f; };
  const tail = new Float32Array(H); let have = false; // zweite Hälfte des letzten Korns ohne Fenster
  for (let k = -H; k < n; k += H) {
    const r = 2 ** (semis(Math.max(0, k + H) / rate) / 12);
    const centre = k + H, base = centre - H * r; // Korn bleibt um seine Mitte ausgerichtet → kein Versatz zum Bild
    let best = 0;
    if (have && Math.abs(r - 1) > 1e-4) {
      let bs = -Infinity; const st = 6, step = Math.max(4, Math.round(rate / 6000));
      const score = (d: number) => { let xy = 0, yy = 1e-9; for (let i = 0; i < H; i += st) { const v = at(mono, base + d + i * r); xy += v * tail[i]!; yy += v * v; } return xy / Math.sqrt(yy); };
      for (let d = -search; d <= search; d += step) { const s = score(d); if (s > bs) { bs = s; best = d; } }
      const c = best; for (let d = c - step + 1; d < c + step; d++) { const s = score(d); if (s > bs) { bs = s; best = d; } }
    }
    const lv = levels.reduce((a, b) => Math.abs(b.r - Math.max(1, r)) < Math.abs(a.r - Math.max(1, r)) ? b : a).ch;
    for (let c = 0; c < ch.length; c++) { const src = lv[c]!, o = out[c]!; for (let i = 0; i < N; i++) { const j = k + i; if (j >= 0 && j < n) o[j]! += win[i]! * at(src, base + best + i * r); } }
    for (let i = 0; i < H; i++) tail[i] = at(mono, base + best + (H + i) * r);
    have = true;
  }
  return out.map(o => o.subarray(0, n).slice());
}
export type VoicePreset = 'chipmunk' | 'tief' | 'hoch_dann_normal' | 'hoch_dann_tief';
export function voicePreset(p: string, dur: number, strength = 12): { t: number; semitones: number }[] {
  const mid = dur * 0.6, r = 0.4;
  switch (p) {
    case 'tief': return [{ t: 0, semitones: -5 }, { t: dur, semitones: -5 }];
    case 'hoch_dann_normal': return [{ t: 0, semitones: strength }, { t: mid, semitones: strength }, { t: mid + r, semitones: 0 }, { t: dur, semitones: 0 }];
    case 'hoch_dann_tief': return [{ t: 0, semitones: strength }, { t: mid, semitones: strength }, { t: mid + r, semitones: -5 }, { t: dur, semitones: -5 }];
    default: return [{ t: 0, semitones: strength }, { t: dur, semitones: strength }];
  }
}
export function interpPoints(pts: { t: number; semitones: number }[], t: number): number {
  if (!pts.length) return 0;
  if (t <= pts[0]!.t) return pts[0]!.semitones;
  for (let i = 1; i < pts.length; i++) { const a = pts[i - 1]!, b = pts[i]!; if (t <= b.t) { const k = b.t > a.t ? (t - a.t) / (b.t - a.t) : 1; const s = k * k * (3 - 2 * k); return a.semitones + (b.semitones - a.semitones) * s; } }
  return pts.at(-1)!.semitones;
}
/** Beat-Erkennung: Energie-Anstiege → Tempo → regelmäßige Schläge. */
export function detectBeats(x: Float32Array, rate: number): { bpm: number | null; beats: number[] } {
  const hop = Math.round(rate / 100), n = Math.floor(x.length / hop); if (n < 400) return { bpm: null, beats: [] };
  const low = lowpass(x, rate, 200), env = new Float32Array(n);
  for (let i = 0; i < n; i++) { let a = 0, b = 0; for (let k = 0; k < hop; k++) { a += low[i * hop + k]! ** 2; b += x[i * hop + k]! ** 2; } env[i] = Math.log(1e-6 + a + 0.3 * b); }
  const on = new Float32Array(n); for (let i = 2; i < n; i++) on[i] = Math.max(0, env[i]! - env[i - 2]!);
  const mean = on.reduce((a, b) => a + b, 0) / n; for (let i = 0; i < n; i++) on[i]! -= mean;
  let best = 0, bl = 0; const ac = (l: number) => { let s = 0; for (let i = l; i < n; i++) s += on[i]! * on[i - l]!; return s / (n - l); };
  for (let l = 33; l <= 100; l++) { const bpm = 6000 / l, w = Math.exp(-0.5 * (Math.log2(bpm / 120) / 0.8) ** 2), s = (ac(l) + 0.5 * ac(2 * l)) * w; if (s > best) { best = s; bl = l; } }
  if (!bl) return { bpm: null, beats: [] };
  // Feinabstimmung über mehrere Schläge hinweg
  let P = bl, bv = -Infinity, off = 0;
  for (let p = bl - 0.8; p <= bl + 0.8; p += 0.02) for (let o = 0; o < p; o += 1) { let s = 0, c = 0; for (let t = o; t < Math.min(n - 1, 3000); t += p) { s += on[Math.round(t)]!; c++; } s /= c; if (s > bv) { bv = s; P = p; off = o; } }
  const beats: number[] = []; for (let t = off; t < n; t += P) beats.push(Math.round(t * 10) / 1000);
  return { bpm: Math.round(6000 / P * 10) / 10, beats };
}
/** Wellenform: Spitzenwerte pro Kästchen, 0..1 */
export function peaks(x: Float32Array, n: number): number[] {
  const st = x.length / n, o: number[] = [];
  for (let i = 0; i < n; i++) { let m = 0; for (let k = Math.floor(i * st); k < Math.floor((i + 1) * st); k++) m = Math.max(m, Math.abs(x[k]!)); o.push(Math.round(Math.min(1, m) * 1000) / 1000); }
  return o;
}
