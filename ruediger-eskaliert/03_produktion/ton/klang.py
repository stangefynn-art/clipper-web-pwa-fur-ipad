"""Geräusche, vollständig berechnet, keine fremden Aufnahmen."""
import numpy as np
R = 44100; rng = np.random.default_rng(3)
z = lambda s: np.arange(int(s*R))/R
def rausch(s, lo, hi): x = np.fft.rfft(rng.normal(size=int(s*R))); f = np.fft.rfftfreq(int(s*R), 1/R); x *= ((f > lo) & (f < hi)); y = np.fft.irfft(x, int(s*R)); return y/np.abs(y).max()
def hk(x, an=.005, ab=8): t = np.arange(len(x))/R; return x*np.minimum(1, t/an)*np.exp(-t*ab)
def sweep(s, f0, f1): t = z(s); return np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/2/s))
def wusch(s, lo=300, hi=5000): x = rausch(s, lo, hi); return x*np.sin(np.pi*np.linspace(0,1,len(x)))**2
def plus(a, b):
    n = max(len(a), len(b)); return np.pad(a, (0,n-len(a)))+np.pad(b, (0,n-len(b)))
def knall(g=1): return plus(hk(rausch(.9, 20, 900), .002, 6)*.9, hk(sweep(.7, 130, 32), .002, 5))
plopp = lambda: plus(hk(sweep(.16, 190, 900), .002, 20)*.9, hk(sweep(.30, 95, 45), .002, 11)*.8)
def holz(): return plus(hk(rausch(.25, 300, 3800), .001, 20), hk(sweep(.12, 420, 190), .001, 26))
def klack(f=1500): return plus(hk(sweep(.05, f, f*.7), .0005, 75), .6*hk(rausch(.03, 2000, 9000), .0005, 120))
def glocke(f=523, s=1.6): t = z(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*d) for k,a,d in ((1,1,2.2),(2.01,.6,3),(2.76,.45,4),(5.4,.2,7)))
def vogel(): return np.concatenate([hk(sweep(.07, a, b), .008, 14) if i%2==0 else np.zeros(int(.05*R)) for i,(a,b) in enumerate(((3200,4300),(0,0),(4200,3300),(0,0),(3300,4600)))])
def feuer(s): g = np.arange(0, s+.06, .03); x = rausch(s, 60, 1600)*(1+.5*np.interp(z(s), g, rng.random(len(g)))); return x*np.minimum(1, z(s)/.05)*np.minimum(1, (s-z(s))/.15)
stempel = lambda: hk(rausch(.12, 80, 2500), .001, 32)+hk(sweep(.12, 160, 70), .001, 24)
def quietsch(s, f=1100): t = z(s); return np.sin(2*np.pi*(f*t+40*np.sin(2*np.pi*13*t)/13))*np.sin(np.pi*t/s)

def wasser(s, lo=1200, hi=8000): x = rausch(s, lo, hi); return x*(.7+.3*np.sin(np.linspace(0, 40*s, len(x))))*np.minimum(1, z(s)/.1)*np.minimum(1, (s-z(s))/.2)
def summen(s, f=95): t = z(s); return (np.sign(np.sin(2*np.pi*f*t))*.4+np.sin(2*np.pi*f*2.01*t)*.4+rausch(s, 100, 900)*.3)*np.minimum(1, t/.08)*np.minimum(1, (s-t)/.1)
def horn(s=1.4, f=110): t = z(s); return sum(np.sin(2*np.pi*f*k*t)/k for k in (1,1.5,2,3,4))*np.minimum(1, t/.08)*np.minimum(1, (s-t)/.2)*.5
def blitzknall(): return plus(hk(rausch(.35, 1500, 12000), .001, 16), hk(rausch(.5, 60, 500), .002, 9))
def jubel(s): x = rausch(s, 350, 3000); return x*(.55+.45*np.interp(z(s), np.arange(0, s+.2, .1), rng.random(int((s+.2)/.1)+1)[:len(np.arange(0, s+.2, .1))]))*np.minimum(1, z(s)/.3)*np.minimum(1, (s-z(s))/.3)
def maeh(): t = z(.5); f = 420+60*np.sin(2*np.pi*9*t); return np.sign(np.sin(2*np.pi*np.cumsum(f)/R))*.4*np.sin(np.pi*t/.5)
def grille(s): t = z(s); return np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*14*t) > .3)*(np.sin(2*np.pi*1.1*t) > -.2)
