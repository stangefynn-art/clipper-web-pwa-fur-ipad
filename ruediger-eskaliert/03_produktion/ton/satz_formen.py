"""Formt den Signature-Satz "Das ham wa gleich." aus zwei Aufnahmen (a6, b2): Tonhöhe, Dauer und Lautstärke von Hand gesetzt.
Erwartet die Aufnahmen im Ordner satz/. Stimme: Erzähler aus Folge 1, Vorlage Thorsten Müller (CC0), siehe quellen.md."""
import numpy as np,soundfile as sf,parselmouth as pm
from parselmouth.praat import call
def form(q,aus,ton,dauer,laut,ab=0):
    a,sr=sf.read(f'satz/{q}.wav');a=a[int(ab*sr):];S=pm.Sound(a,sr);M=call(S,'To Manipulation',.01,65,320)
    if ton:
        P=call(M,'Extract pitch tier');n=call(P,'Get number of points');T=[(call(P,'Get time from index',i),call(P,'Get value at index',i)) for i in range(1,n+1)];call(P,'Remove points between',0,S.duration);x,y=zip(*ton)
        for t,f in T:
            z=np.exp(np.interp(t+ab,x,np.log(y)));f=f if 60<f<200 else z;call(P,'Add point',t,float(z*(f/z)**.12))
        call([P,M],'Replace pitch tier')
    D=call('Create DurationTier','d',0,S.duration)
    for t,v in dauer: call(D,'Add point',max(0,t-ab),v)
    call([D,M],'Replace duration tier');Y=call(M,'Get resynthesis (overlap-add)').values[0];x=np.array([0]+list(np.linspace(.01,S.duration,200)));z=np.array([call(D,'Get target duration',0,float(t)) if t else 0 for t in x]);t=np.interp(np.arange(len(Y))/sr,z,x)+ab
    g=np.interp(t,*zip(*laut));Y=Y*10**(g/20);k=int(.02*sr);Y[:k]*=np.linspace(0,1,k);Y[-k:]*=np.linspace(1,0,k);sf.write(f'satz/{aus}.wav',Y/abs(Y).max()*.9,sr)
form('a6','v1_gleich',[(.1,101),(.26,103),(.40,113),(.52,108),(.62,103),(.80,128),(.87,143),(.94,108),(1.02,80),(1.1,76)],[(0,1.05),(.30,1.05),(.36,1.12),(.66,1.12),(.80,1.15),(.84,1.75),(.95,1.75),(.99,1.1),(1.1,1)],[(0,0),(.7,0),(.82,2.5),(.95,2.5),(1.1,1)])
form('b2','v2_locker',None,[(0,1),(.6,1.05),(1.02,1.12),(1.18,1.12),(1.21,1.6),(1.33,1.6),(1.37,1.05),(1.6,1)],[(0,0),(1.1,0),(1.2,2.5),(1.35,2.5),(1.5,0)],ab=.545)
form('a6','v3_ham',[(.1,98),(.28,104),(.38,138),(.46,150),(.56,124),(.64,110),(.80,104),(.88,106),(.96,88),(1.02,77),(1.1,74)],[(0,1.05),(.30,1.05),(.35,1.45),(.50,1.45),(.56,1.1),(.80,1.1),(.84,1.5),(.95,1.5),(.99,1.1),(1.1,1)],[(0,0),(.30,0),(.36,2.5),(.52,2.5),(.6,0),(1.1,1)])
