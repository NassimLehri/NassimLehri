"""Planches de référence uniques (personnages communs, décors par épisode) et prompts à 2 fichiers au plus (S2E06)."""
import re, os
from PIL import Image, ImageDraw, ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','references')+'/'
E=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','episode-06')+'/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',36)
fi=lambda n:R+f'ref-fiche-00_REF_{n}.png'; de=lambda n:R+f'ref-decor-{n}.png'
P=[('REN',fi('Ren_Takeda')),('SOFIA',fi('Sofia')),('YUKI',fi('Yuki')),('JO',fi('Jo')),('KEVIN',fi('KEVIN_CDI')),('NADIA',fi('NADIA')),('MARCO',fi('MARCO_S2')),('HÉLÈNE',fi('Helene_Vasseur')),('LINA CHENG',fi('LINA_CHENG')),('GÉRARD DÉCHU',fi('GERARD_DECHU')),('DAICHI',fi('DAICHI')),('REN ET DAICHI JEUNES',fi('REN_DAICHI_JEUNES')),('MONSIEUR H.',fi('MONSIEUR_H')),('MONSIEUR H. (VISAGE)',fi('MONSIEUR_H_VISAGE')),('OKABE',fi('OKABE')),('LES DEUX DÉVELOPPEURS',de('18_Deux_devs_chuchotent'))]
D=[('HALL',de('18_Hall_marbre_badge_Ren')),('TABLEAU KANBAN',de('40_Tableau_Kanban')),('MACHINE À CAFÉ',de('08_Machine_a_cafe_Gerard_chuchote')),('CLASSEMENT',de('09_Classement_ecran')),('OPEN SPACE',de('17_Open_space_regarde_ecran')),('BUREAU DE REN',de('07_Bureau_Ren')),('ASCENSEUR',de('14_Ascenseur_Ren_Gerard')),('SALLE SERVEURS',de('10_Jo_terminal_nuit')),('BUREAU D’HÉLÈNE',de('16_Bureau_Helene_Ren')),('TOIT LA NUIT',de('31d_Ren_toit_nuit')),('ARCHIVES',de('42_Archives_sous_sol'))]
def planche(C,out,n,w=1000,h=563,b=54):
    r=-(-len(C)//n); s=Image.new('RGB',(n*(w+10)+10,r*(h+b+10)+10),'white'); d=ImageDraw.Draw(s)
    for i,(l,p) in enumerate(C):
        im=Image.open(p).convert('RGB'); k=min(w/im.width,h/im.height); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
        x=10+i%n*(w+10); y=10+i//n*(h+b+10); s.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2)); d.text((x+(w-d.textlength(l,font=F))/2,y+h+5),l,fill='black',font=F)
    s.save(out,quality=88)
planche(P,R+'ref-planche-personnages.jpg',4); planche(D,E+'references/s2e06-ref-planche-decors.jpg',4)
PP='ref-planche-personnages.jpg'; PD='s2e06-ref-planche-decors.jpg'
# image : (personnages, décor de la planche, image déjà générée, précision)
T='REN, SOFIA, YUKI, JO, KEVIN et NADIA'; T8='REN, SOFIA, YUKI, MARCO, JO, KEVIN, NADIA, LINA CHENG et GÉRARD DÉCHU'
M={
'01':('MARCO','HALL',0,''),'02':(T,'TABLEAU KANBAN',0,'Exactly six people in the picture.'),'03':('MARCO',0,0,''),'04':('YUKI, MARCO et SOFIA',0,0,''),
'05':('MARCO',0,0,'Only his hands and light-blue sleeves are visible, bare hands.'),'06':('REN, MARCO, JO, SOFIA, YUKI, KEVIN et NADIA',0,0,'Exactly seven people in the picture.'),
'06b':('MARCO et REN','MACHINE À CAFÉ',0,'Only Marco and Ren are in the picture, no smoke.'),'07':('REN','CLASSEMENT',0,''),
'09':('REN et KEVIN','BUREAU DE REN',0,'Only Ren and Kevin are in the picture. Daytime light.'),'10':('KEVIN',0,0,''),
'11':('KEVIN et NADIA','ASCENSEUR',0,'The scene is in the corridor, in front of the closed metal elevator doors. Only Kevin and Nadia are in the picture.'),
'11b':('DAICHI','ASCENSEUR',0,'Daichi is alone. Bare hands, no gloves.'),'12':('LINA CHENG et JO','SALLE SERVEURS',0,''),'13':('LINA CHENG',0,0,''),'14':('JO','SALLE SERVEURS',0,'Jo is alone.'),
'14b':('NADIA et LINA CHENG','MACHINE À CAFÉ',0,'Only Nadia and Lina are in the picture, no smoke.'),
'15':('GÉRARD DÉCHU','ARCHIVES',0,'Gérard is alone. Bare hands, no gloves.'),'16':(0,0,0,''),'17':('GÉRARD DÉCHU et SOFIA',0,0,'Bare hands, no gloves.'),'17b':('SOFIA et REN',0,0,''),
'18':(0,'TOIT LA NUIT',0,'No main character in the picture.'),'19':('KEVIN',0,'18',''),'20':(0,0,0,''),'20b':('LINA CHENG et JO',0,'18',''),
'21':(0,0,'18','Only this standing man stands out, no other main character.'),'22':('LES DEUX DÉVELOPPEURS',0,'18','Keep their exact faces, hair and clothes: he wears a blue striped shirt, she wears a red sweater.'),'23':('MARCO',0,'18','Bare hand, no gloves.'),'24':('SOFIA et MARCO',0,'18',''),
'25':(0,0,'18',''),'25b':('HÉLÈNE et REN',0,'18',''),'26':('KEVIN et MARCO',0,'21 (même toit, et le chef Phénix à redessiner à l’identique)',''),'27':(0,0,0,''),'28':('SOFIA, YUKI et NADIA',0,'18','Exactly three people around the cardboard.'),
'29':('NADIA',0,0,''),'30':('SOFIA et YUKI',0,'29 (la même terrasse)','Only Sofia and Yuki are in the picture.'),'31':('KEVIN','OPEN SPACE',0,'Daytime, bright morning light.'),
'33':('LES DEUX DÉVELOPPEURS, JO, YUKI, SOFIA et MARCO','OPEN SPACE',0,'Daytime. The two developers keep their clothes: blue striped shirt for him, red sweater for her.'),
'33b':('GÉRARD DÉCHU','ARCHIVES',0,'Gérard is alone. No glove.'),'34':('DAICHI et REN',0,'09 (le même bureau)','Only Daichi and Ren are in the picture.'),'35':('DAICHI',0,0,''),'37':('REN',0,0,''),'38':('DAICHI',0,0,''),
'39':('REN',0,'09 (le même bureau)','Ren is alone.'),'39b':('DAICHI et REN ET DAICHI JEUNES (seulement le jeune Daichi, en gilet gris)','ASCENSEUR',0,'Daichi is alone in the elevator.'),
'40':('HÉLÈNE et REN','BUREAU D’HÉLÈNE',0,'Bare hands, no gloves.'),'41':('MONSIEUR H.',0,0,'No name or button text on the video call.'),'42':('REN',0,0,''),
'43':(T8,'BUREAU D’HÉLÈNE',0,'Exactly nine people: Ren inside the office, eight people behind the glass. Hélène is not in the picture. Black hands gloves for nobody.'.replace('Black hands gloves for nobody','Nobody wears gloves')),
'43b':(T8,'TOIT LA NUIT',0,'Exactly nine people in the picture, nobody wears gloves.'),'45':('MONSIEUR H.',0,0,'One hand is still gloved, the other one is an old bare hand.')}
o=open(E+'s2-episode-06-prompts-images.md').read()
t='''# S2E06 « L'alliance » : 50 prompts, 2 fichiers au plus

**Seulement 2 fichiers de référence pour tout l'épisode :**
- `ref-planche-personnages.jpg` : tous les personnages ;
- `s2e06-ref-planche-decors.jpg` : tous les décors.

Chaque prompt dit lesquels joindre (ChatGPT accepte 3 fichiers, Gemini 10). Quelques prompts demandent aussi une image que tu as déjà générée, pour garder le même lieu : jamais plus de 2 fichiers en tout.

**Images à générer avant les autres**
- **09** (bureau de Ren) avant les 34 et 39 ;
- **18** (le forum sur le toit) avant les 19 à 28, et la **21** avant la 26 ;
- **29** (terrasse) avant la 30.

Une nouvelle conversation par image. Aucun texte dans les images : je l'ajoute au montage. Les plans 08, 32, 36 et 44 n'ont pas besoin d'image.

'''
import glob
seen=[]; FAIT=[k for k in M if glob.glob(E+f'images/{k}_*')]
t+=f"✅ **Déjà installées ({len(FAIT)})** : {', '.join(FAIT) or 'aucune'}. **Restent {len(M)-len(FAIT)} images**, ci-dessous.\n\n"
for m in re.finditer(r'^▶ S2E06 · image (\S+) · fichier (\S+) · .*\n(.+)',o,re.M):
    k,f,p=m.groups(); pers,dec,img,x=M[k]; seen.append(k)
    if k in FAIT: continue
    p=p.split(' --ar 16:9')[0]
    p=re.sub(r' \(see attached \w+\)','',p).replace('from the attached image','(see reference)')
    j=[];i=[]
    if pers:
        j.append(PP); i.append(f"Personnages : sur `{PP}`, utilise uniquement {'les vignettes' if (' et ' in pers) else 'la vignette'} {pers}.")
    if dec:
        j.append(PD); i.append(f"Décor : sur `{PD}`, utilise uniquement la vignette {dec} ; garde ce lieu, mais pas les personnages qui s'y trouvent.")
    if img:
        n=img.split(' ')[0]; j.append(f"ton image {img}"); i.append(f"Décor : garde exactement le même lieu et la même lumière que sur l'image {n} jointe"+(", et redessine à l'identique le chef Phénix qui y est debout" if k=='26' else "")+".")
    if pers or dec: i.append("Les planches ne servent que de modèle : dessine une seule image, pas une grille, et ne recopie aucune légende.")
    assert len(j)<=2
    t+=f"▶ S2E06 · image {k} · fichier {f} · à joindre : {' + '.join(j) or 'rien'}\n"+(' '.join(i)+' ' if i else '')+p.rstrip('.')+'.'+(' '+x if x else '')+" Mains naturelles à cinq doigts. Aucun texte dans l'image. Image au format paysage 16:9.\n\n"
assert set(seen)==set(M),set(M)^set(seen)
open(E+'s2-episode-06-prompts-2-fichiers.md','w').write(t.replace("`"+PP+"`, utilise",PP+", utilise").replace("`"+PD+"`, utilise",PD+", utilise"))
print(len(seen))
