"""Installe des images reçues : installer.py uuid:NN …  (nom de fichier lu dans les prompts)."""
import sys,re
from PIL import Image
t=open('hs-03-prompts-images.md').read(); U='/root/.claude/uploads/f48ef4aa-5a36-549b-9b5a-63e4799d05b0/'
for a in sys.argv[1:]:
    u,n=a.split(':'); f=re.search(rf'image {n} · fichier `(.*?)`',t)[1]
    Image.open(U+u+'-image.jpg').convert('RGB').resize((1344,756),3).save('images/'+f); print(f)
