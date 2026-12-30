import sys,time,torch,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4);t=time.time();m=Qwen3TTSModel.from_pretrained('qwm',device_map='cpu',dtype=torch.float32,attn_implementation='sdpa');print('geladen',round(time.time()-t),flush=True)
T='Rüdiger muss die Mülltonne an die Straße stellen. Er hat zwei Minuten. Leider klemmt ein Rad. Er schiebt ein bisschen zu fest. Jetzt muss er die Tonne wieder einholen.'
V={'A_sachlich':'Männlicher deutscher Erzähler, etwa 40 Jahre, neutrale, klare Stimme wie in einer Fernsehdokumentation. Ruhig, sachlich, flüssig, zügiges Tempo, akzentfreies Hochdeutsch, natürliche Satzmelodie, Studioqualität.',
'B_trocken':'Männlicher deutscher Erzähler, etwa 50 Jahre, tiefe, warme, trockene Stimme. Erzählt vollkommen unbeeindruckt und lakonisch, flüssig, zügiges Tempo, akzentfreies Hochdeutsch, Studioqualität.',
'C_jung':'Junger deutscher Erzähler, etwa 28 Jahre, klare, neutrale Stimme wie in erfolgreichen Kurzvideos. Flott, deutlich, natürlich, leicht belustigt aber sachlich, akzentfreies Hochdeutsch, Studioqualität.'}
for n,i in V.items():
    if len(sys.argv)>1 and n[0] not in sys.argv[1]: continue
    torch.manual_seed(5);t=time.time();w,sr=m.generate_voice_design(text=T,language='German',instruct=i);sf.write(f'erz/{n}.wav',w[0],sr);print(n,round(len(w[0])/sr,1),'s Audio in',round(time.time()-t),'s',flush=True)
