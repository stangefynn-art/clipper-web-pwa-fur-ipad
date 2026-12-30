"""Verstärkt die Satzmelodie einer Sprachaufnahme.
Aufruf: python betonung.py ein.wav aus.wav <Faktor Tonumfang, z.B. 1.5> <Tonhöhe in Halbtönen, z.B. -1>
Braucht: pyworld, setuptools<81, numpy"""
import pyworld as pw,numpy as np,wave,sys
def proc(i,o,span,semi):
    w=wave.open(i);r=w.getframerate();x=np.frombuffer(w.readframes(-1),np.int16)/32768.0
    f,t=pw.harvest(x,r,f0_floor=60,f0_ceil=350);s=pw.cheaptrick(x,f,t,r);a=pw.d4c(x,f,t,r)
    v=f>0;m=np.log(f[v]).mean();print(o,'Tonumfang Halbtöne vorher',round(12/np.log(2)*np.log(f[v]).std(),2),end=' ')
    g=f.copy();g[v]=np.clip(np.exp(m+(np.log(f[v])-m)*span+semi*np.log(2)/12),55,330);print('nachher',round(12/np.log(2)*np.log(g[v]).std(),2))
    y=pw.synthesize(g,s,a,r);y=y/abs(y).max()*.9;q=wave.open(o,'wb');q.setnchannels(1);q.setsampwidth(2);q.setframerate(r);q.writeframes((y*32767).astype(np.int16).tobytes());q.close()
proc(sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]))
