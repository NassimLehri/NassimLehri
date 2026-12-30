"""S2E07 : planche de décors unique et prompts à 2 fichiers au plus (la planche des personnages est commune à la saison)."""
import re, os, glob
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(H,'..','..','references')+'/'; E=os.path.join(H,'..','episode-07')+'/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',36)
de=lambda n:R+f'ref-decor-{n}.png'
D=[('SIÈGE DE HEGEMON',de('00_Siege_Hegemon_nuit')),('SALLE BLANCHE',os.path.join(H,'..','episode-06','images','45_Monsieur_H_retire_gant.png')),('FACE-À-FACE',de('28_Daichi_tend_la_main')),('LA TOUR',de('01_La_Tour_en_ete_ciel')),('SALLE DE REVUE',de('22_Salle_de_revue')),('SALLE DE RÉTRO',de('17b_Retrospective')),('OPEN SPACE',de('17_Open_space_regarde_ecran')),('TABLEAU KANBAN',de('40_Tableau_Kanban')),('TOIT À L’AUBE',E+'images/46b_Sofia_Ren_main_dans_la_main.png'),('GESTE D’OKABE',de('34_Flashback_N_B_Okabe_verse'))]
def planche(C,out,n,w=1000,h=563,b=54):
    r=-(-len(C)//n); s=Image.new('RGB',(n*(w+10)+10,r*(h+b+10)+10),'white'); d=ImageDraw.Draw(s)
    for i,(l,p) in enumerate(C):
        im=Image.open(p).convert('RGB'); k=min(w/im.width,h/im.height); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
        x=10+i%n*(w+10); y=10+i//n*(h+b+10); s.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2)); d.text((x+(w-d.textlength(l,font=F))/2,y+h+5),l,fill='black',font=F)
    s.save(out,quality=88)
os.makedirs(E+'references',exist_ok=True); planche(D,E+'references/s2e07-ref-planche-decors.jpg',4)
PP='ref-planche-personnages.jpg'; PD='s2e07-ref-planche-decors.jpg'
B='SALLE BLANCHE'; V='MONSIEUR H. (VISAGE)'; T='TOIT À L’AUBE'
NG='Nobody wears gloves.'; GN='He wears his two black leather gloves.'
BD='Bare hands, no gloves.'
# image : (personnages, décor de la planche, image déjà générée, précision)
M={
'02':('REN, SOFIA, YUKI, MARCO, JO, KEVIN, NADIA, HÉLÈNE, LINA CHENG et GÉRARD DÉCHU','SIÈGE DE HEGEMON',0,'Dawn light, not night. Exactly ten people, all ten faces visible. '+NG),
'03':('NADIA, KEVIN, GÉRARD DÉCHU, JO, MARCO et YUKI',0,0,'Exactly six people in the picture. Only Gérard and Kevin wear glasses. '+NG),
'03b':('HÉLÈNE et REN',0,0,NG),
'04':('MONSIEUR H.',B,0,'Monsieur H. is alone, seen from behind. '+GN),
'06':('REN, SOFIA, JO, YUKI et MONSIEUR H.',B,0,'Only Monsieur H. wears black gloves.'),
'07':('DAICHI',B,0,'Daichi is alone. '+BD),
'08':('MONSIEUR H.',B,0,'He is alone. '+GN),'09':('MONSIEUR H.',B,0,'He is alone. '+GN),
'10':('YUKI, KEVIN et SOFIA',B,0,'Exactly three people in the picture. '+NG),
'11':('REN',B,0,'Ren is alone. '+BD),
'12':('MONSIEUR H.',B,0,'He is alone. '+GN),'12b':('MONSIEUR H.',B,0,'He is alone. '+GN),
'13':('SOFIA et REN',B,0,'Only Sofia and Ren are in the picture. '+NG),
'14':('HÉLÈNE',B,0,'Hélène is alone. '+BD),
'15':('JO et KEVIN',B,0,'Only Jo and Kevin are in the room. No name or button on the video windows.'),
'16':('LINA CHENG',B,0,'Lina is alone. The documents show only grey lines and shapes.'),
'17':('KEVIN',B,0,'Kevin is alone. The boxes of the diagram are empty.'),
'18':('GÉRARD DÉCHU',B,0,'Gérard is alone. The handwriting on the pages is not readable. '+BD),
'19':(0,0,0,'Only one hand and its light-blue rolled sleeve are visible, bare hand, no glove.'),
'20':(0,0,0,'No name or button on the video window.'),
'21':('MONSIEUR H.',B,0,'He is alone. '+GN),
'22':(V,0,0,'His hands are not visible.'),
'23':('NADIA et JO',B,0,'Only Nadia and Jo are in the picture. '+NG),
'24':(V,B,0,'He is alone. '+GN),
'25':(V,B,0,'He is alone. '+GN),
'25b':('GÉRARD DÉCHU',B,0,'Gérard is the only one in focus, no other main character. '+BD),
'26':('REN',0,0,'Ren is alone.'),
'27':('REN et '+V+', et en petit au fond SOFIA, YUKI, MARCO et HÉLÈNE',B,0,'Monsieur H. still wears his two black gloves, nobody else wears gloves.'),
'28':(0,0,'27 (la même table, le même verre)','Only the hand, the glass and the glove are visible, no face.'),
'29':('DAICHI',B,0,'Daichi is the only main character. No name or button on the video windows. '+BD),
'30':(0,0,'28 (la même table, le même verre, le même gant)','Only this bare hand and the objects are visible, no face, nobody wears a glove.'),
'30b':(V,B,0,'He is alone. Both hands are bare, his gloves are off.'),
'31':('REN et DAICHI','FACE-À-FACE',0,'Keep only the composition and the positions of the vignette (Daichi on the left, Ren on the right); the setting is now an empty bright white room with a tall window over a grey city, no audience, no red seats. '+NG),
'32':('REN et DAICHI',B,0,'Only Ren and Daichi are in the picture. One natural handshake, exactly two joined hands. '+NG),
'33':('REN et DAICHI, et en petit au fond SOFIA, YUKI, MARCO, JO, KEVIN et NADIA',B,0,'One natural handshake, exactly two joined hands. '+NG),
'34':(0,0,'20 (la même femme)','No name or button on the video windows.'),
'35':('HÉLÈNE',B,0,'Hélène is alone.'),
'36':('YUKI, MARCO, JO, KEVIN, NADIA, SOFIA et LINA CHENG',B,0,'Exactly seven people in the picture. '+NG),
'36b':('REN et '+V,B,0,'Only Ren and Monsieur H. are in focus. Both hands of Monsieur H. are bare, his gloves are off, nobody wears gloves.'),
'37':(0,'LA TOUR',0,'No logo and no sign on the building.'),
'38':('SOFIA','SALLE DE REVUE',0,'Sofia is the only main character. The screen shows only simple shapes.'),
'39':('KEVIN et NADIA','SALLE DE RÉTRO',0,'Kevin and Nadia are the only main characters. The wall screen is off. The sticky notes are blank.'),
'40':('LINA CHENG',0,0,'Lina is the only main character. Lina does not wear glasses.'),
'41':('MARCO',0,0,'Marco is the only main character. The sticky note is blank. '+BD),
'41b':('YUKI','TABLEAU KANBAN',0,'Yuki is the only main character. The sticky notes and the board are blank.'),
'41c':('HÉLÈNE',0,0,'Hélène is the only main character.'),
'42':('GÉRARD DÉCHU (seulement pour son visage)',0,0,'Gérard is the only main character. '+BD),
'43':('REN et DAICHI (visages et coiffures seulement)',0,0,'Only Ren and Daichi are in the picture. The sticky notes are blank. '+NG),
'44':('JO','OPEN SPACE',0,'Jo is the only main character. Daytime, warm sunlight.'),
'45':('REN, SOFIA, YUKI, MARCO, JO, KEVIN et NADIA',T,0,'Exactly seven people, seen from behind, each one recognizable by hair and clothes.'),
'45b':('KEVIN et REN',T,0,'Only Kevin and Ren are in the picture.'),
'46':('SOFIA et REN',T,0,'Only Sofia and Ren are in the picture, seen from the front.'),
'47':('REN',T,0,'Ren is alone.'),
'49':('OKABE','GESTE D’OKABE',0,'Keep only the pouring gesture of the vignette, in full color. Okabe is alone.'),
'50':(0,0,'49 (la même véranda, les mêmes tasses)','Nobody in the picture.')}
o=open(E+'s2-episode-07-prompts-images.md').read()
REF={r'face now fully visible: about 70':'face now fully visible: about 70, slicked-back hair in one uniform dark grey, temples included, no white in the hair',
 r'the floor numbers glowing above':'a plain glowing light strip above the doors',
 r'(Marco \(see reference, [^)]*full grey beard)':r'\1, never glasses', r' as the attached image, but this time':' as in the vignette, but this time',
 r' \(see attached rooftop\)':'', r'the same glass skyscraper as the attached image':'the same glass skyscraper (see reference)', r'the same gesture as the attached image but in soft color':'the same gesture as in the vignette but in soft color',
 r' \(a monolithic matte-black glass tower with a pale hexagon logo near its top, its peak lost in low clouds\)':' (see reference, its peak lost in low clouds)',
 r', black three-piece suit, black leather gloves\)':', dark grey slicked-back hair, black three-piece suit, black leather gloves)',
 r' The character sheets come as a labeled sheet:.*':''}
S={}
for m in re.finditer(r'^▶ S2E07 · image (\S+) · fichier (\S+) · .*\n(.+)',o,re.M): S[m[1]]=(m[2],m[3])
assert set(S)==set(M),set(M)^set(S)
FAIT=[k for k in M if glob.glob(E+f'images/{k}_*')]; RESTE=[k for k in M if k not in FAIT]
avant=''.join(f"- la **{v[2].split(' ')[0]}** avant la {k} ;\n" for k,v in M.items() if v[2] and k not in FAIT)
t=f'''# S2E07 « Le visage » : prompts, 2 fichiers au plus

**Seulement 2 fichiers de référence pour tout l'épisode :**
- `{PP}` : tous les personnages ;
- `{PD}` : tous les décors.

Chaque prompt dit lesquels joindre (ChatGPT accepte 3 fichiers, Gemini 10). Quatre gros plans demandent aussi une image que tu as déjà générée : jamais plus de 2 fichiers en tout.

**Ordre à respecter**
{avant}
Une nouvelle conversation par image. Aucun texte dans les images : je l'ajoute au montage. Les plans 01, 05 et 48 n'ont pas besoin d'image.
Si l'image à dix personnages (02) en oublie un, garde la meilleure version et envoie-la-moi quand même.

✅ **Déjà installées ({len(FAIT)+1})** : {', '.join(FAIT+['46b'])}. **Restent {len(RESTE)} images**, ci-dessous.

'''
for k in RESTE:
    f,p=S[k]; pers,dec,img,x=M[k]; p=p.split(' --ar 16:9')[0]
    for a,b in REF.items(): p=re.sub(a,b,p)
    if k in('31','32','33'):
        assert ', small hexagon pin)' in p; p=p.replace(', small hexagon pin)',', no pin on his lapel anymore)')
    assert 'attached' not in p,(k,p)
    j=[];i=[]
    if pers: j.append(PP); i.append(f"Personnages : sur {PP}, utilise uniquement {'les vignettes' if ' et ' in pers else 'la vignette'} {pers}.")
    if dec: j.append(PD); i.append(f"Décor : sur {PD}, utilise uniquement la vignette {dec} ; "+("sers-t'en seulement pour la composition." if k in('31','49') else "garde ce lieu, mais pas les personnages qui s'y trouvent."))
    if img: n=img.split(' ')[0]; j.append(f'ton image {img}'); i.append(f"Garde exactement les mêmes éléments et la même lumière que sur l'image {n} jointe.")
    if pers or dec: i.append("Les planches ne servent que de modèle : dessine une seule image, pas une grille, et ne recopie aucune légende.")
    assert len(j)<=2
    t+=f"▶ S2E07 · image {k} · fichier {f} · à joindre : {' + '.join(j) or 'rien'}\n"+(' '.join(i)+' ' if i else '')+p.rstrip('.')+'.'+(' '+x if x else '')+" Mains naturelles à cinq doigts. Aucun texte dans l'image. Image au format paysage 16:9.\n\n"
open(E+'s2-episode-07-prompts-2-fichiers.md','w').write(t); print(len(M),len(RESTE))
