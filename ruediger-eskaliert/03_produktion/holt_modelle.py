"""Lädt die freien 3D-Automodelle nach modelle/ (nicht im Repository). Quellen und Lizenz: quellen.md"""
import urllib.request,pathlib
Z = pathlib.Path(__file__).parent/'modelle'; Z.mkdir(exist_ok=True)
M = {'m4.glb':'https://huggingface.co/datasets/allenai/objaverse/resolve/main/glbs/000-037/1b9a4e0b06b546449a32c0b33d52b4ff.glb'}
for n,u in M.items():
    if not (Z/n).exists(): print('lade',n); urllib.request.urlretrieve(u,Z/n)
