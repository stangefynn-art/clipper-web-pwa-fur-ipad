"""Überträgt Melodie, Längen und Lautstärke einer vorgesprochenen Aufnahme auf eine andere Stimme, die denselben Satz spricht.
Aufruf: python betonung_uebertragen.py <vorbild.wav> <von> <bis> <aus.wav> <zielstimme1.wav> [weitere ...]   (nimmt die ähnlichste Zielaufnahme)"""
import sys, numpy as np, soundfile as sf, parselmouth as pm
from parselmouth.praat import call
def lade(p, b=None, e=None):
    a, sr = sf.read(p); a = a[int((b or 0)*sr):int(e*sr) if e else None]; r = np.array([np.sqrt((a[i:i+int(.01*sr)]**2).mean()) for i in range(0, len(a)-int(.01*sr), int(.01*sr))]); k = np.where(r > r.max()*.03)[0]; return a[max(0, int((k[0]*.01-.02)*sr)):int((k[-1]*.01+.04)*sr)], sr
def merk(a, sr):
    S = pm.Sound(a, sr).resample(16000); C = S.to_mfcc(12, .02, .005); X = np.array([[C.get_value_in_frame(i+1, j) if hasattr(C, 'get_value_in_frame') else 0 for j in range(1, 13)] for i in range(C.nt)]) if False else C.to_array()[1:13].T; X = (X-X.mean(0))/(X.std(0)+1e-6); return C.xs(), X
def dtw(A, B):
    D = np.sqrt(((A[:, None]-B[None])**2).sum(2)); n, m = D.shape; K = np.full((n+1, m+1), np.inf); K[0, 0] = 0
    for i in range(n):
        for j in range(m): K[i+1, j+1] = D[i, j]+min(K[i, j], K[i, j+1]+1.0, K[i+1, j]+1.0)
    i, j, W = n, m, []
    while i and j: W.append((i-1, j-1)); q = int(np.argmin([K[i-1, j-1], K[i-1, j], K[i, j-1]])); i, j = (i-1, j-1) if q == 0 else (i-1, j) if q == 1 else (i, j-1)
    return K[n, m]/(n+m), W[::-1]
def huelle(a, sr, t, w=.02): return np.array([20*np.log10(np.sqrt((a[max(0, int((x-w)*sr)):int((x+w)*sr)+1]**2).mean())+1e-5) for x in t])
if __name__ == '__main__':
    V, sv = lade(sys.argv[1], float(sys.argv[2]), float(sys.argv[3])); tv, Xv = merk(V, sv); best = None
    for p in sys.argv[5:]:
        Z, sz = lade(p); tz, Xz = merk(Z, sz); c, W = dtw(Xz, Xv); print(p, 'Abstand', round(c, 2))
        if best is None or c < best[0]: best = (c, p, Z, sz, tz, W)
    c, p, Z, sz, tz, W = best; W = np.array(W); x = tz[W[:, 0]]; y = tv[W[:, 1]]; g = np.linspace(0, len(Z)/sz, 23); u = np.unique(x); yy = np.array([y[x == q].mean() for q in u]); Y = np.interp(g, np.r_[0, u, len(Z)/sz], np.r_[0, yy, len(V)/sv]); Y = np.maximum.accumulate(np.convolve(np.pad(Y, 1, 'edge'), [.2, .6, .2], 'valid')); Y[0], Y[-1] = 0, len(V)/sv; f = np.clip(np.diff(Y)/np.diff(g), .4, 2.6)
    S = pm.Sound(Z, sz); M = call(S, 'To Manipulation', .01, 65, 320); D = call('Create DurationTier', 'd', 0, S.duration); [call(D, 'Add point', float((a+b)/2), float(q)) for a, b, q in zip(g[:-1], g[1:], f)]; ziel = np.r_[0, np.cumsum(f*np.diff(g))]; auf = lambda t: np.interp(t, ziel, Y) # Zeit im Ergebnis -> Vorbild
    PV = pm.Sound(V, sv).to_pitch(.005, 70, 350); fv = PV.selected_array['frequency']; q = (fv > 70) & (fv < 240); tt = PV.xs()[q]; lf = np.log(fv[q]); med = np.median(lf); lf = np.array([np.median(lf[max(0, i-3):i+4]) for i in range(len(lf))]); PZ = S.to_pitch(.01, 65, 320).selected_array['frequency']; mz = np.log(np.median(PZ[PZ > 0]))
    P = call('Create PitchTier', 'p', 0, S.duration)
    for t in np.arange(0, S.duration, .01): call(P, 'Add point', float(t), float(np.exp(mz+np.interp(np.interp(t, g, Y), tt, lf)-med)))
    call([P, M], 'Replace pitch tier'); call([D, M], 'Replace duration tier'); O = call(M, 'Get resynthesis (overlap-add)').values[0]; t = np.arange(0, len(O)/sz, .01); d = huelle(V, sv, auf(t))-huelle(O, sz, t); d = np.clip(d-np.median(d), -7, 7)*.7; d = np.convolve(np.pad(d, 3, 'edge'), np.ones(7)/7, 'valid'); O = O*10**(np.interp(np.arange(len(O))/sz, t, d)/20); k = int(.015*sz); O[:k] *= np.linspace(0, 1, k); O[-k:] *= np.linspace(1, 0, k); sf.write(sys.argv[4], O/abs(O).max()*.9, sz); print('genommen', p, 'Länge', round(len(O)/sz, 2), 'Vorbild', round(len(V)/sv, 2), 'Dehnung', np.round(f, 1))
