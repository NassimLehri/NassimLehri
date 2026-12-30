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
        im=(p if isinstance(p,Image.Image) else Image.open(p)).convert('RGB'); k=min(w/im.width,h/im.height); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
        x=10+i%n*(w+10); y=10+i//n*(h+b+10); s.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2)); d.text((x+(w-d.textlength(l,font=F))/2,y+h+5),l,fill='black',font=F)
    s.save(out,quality=88)
os.makedirs(E+'references',exist_ok=True); planche(D,E+'references/s2e07-ref-planche-decors.jpg',4)
# Planche unique (personnages et décors encore utiles aux images restantes) : un seul fichier à joindre.
def vignettes(f,garde,pre=''):
    im=Image.open(f); return [(pre+l,im.crop((10+i%4*1010,10+i//4*627,1010+i%4*1010,573+i//4*627))) for i,l in garde]
UNI=vignettes(R+'ref-planche-personnages.jpg',[(0,'REN'),(1,'SOFIA'),(2,'YUKI'),(3,'JO'),(4,'KEVIN'),(5,'NADIA'),(6,'MARCO'),(7,'HÉLÈNE'),(8,'LINA CHENG'),(9,'GÉRARD DÉCHU'),(10,'DAICHI'),(13,'MONSIEUR H. (VISAGE)'),(14,'OKABE')])
UNI+=vignettes(E+'references/s2e07-ref-planche-decors.jpg',[(1,'SALLE BLANCHE'),(3,'LA TOUR'),(4,'SALLE DE REVUE'),(6,'OPEN SPACE'),(7,'TABLEAU KANBAN'),(8,'TOIT À L’AUBE'),(9,'GESTE D’OKABE')],'DÉCOR : ')
planche(UNI,E+'references/s2e07-ref-planche-unique.jpg',4)
PP=PD='s2e07-ref-planche-unique.jpg'
B='SALLE BLANCHE'; V='MONSIEUR H. (VISAGE)'; T='TOIT À L’AUBE'
NG='Nobody wears gloves.'; GN='He wears his two black leather gloves.'
BD='Bare hands, no gloves.'
# image : (personnages, décor de la planche, image déjà générée, précision)
# Prompts courts (format validé sur l'image 27) : une seule scène, puis stop.
P={
'REN':"cheveux bleu nuit en bataille, blazer bleu marine ouvert, chemise grise boutonnée à col, pantalon marine. Pas de t-shirt, pas de cravate.",
'SOFIA':"cheveux bruns en queue de cheval, cardigan beige, chemise blanche à col, pantalon sombre. Pas de t-shirt.",
'YUKI':"carré noir raide à frange, sweat à capuche vert (jamais noir), casque audio autour du cou, jean sombre. Pas de jupe.",
'JO':"cheveux noirs en bataille, barbe de trois jours, sweat à capuche noir, jean sombre.",
'KEVIN':"cheveux châtain clair, lunettes rondes, yeux bruns, chemise bleu clair, pantalon sombre.",
'NADIA':"peau brune, chignon bouclé avec un crayon planté dedans, sweat à capuche jaune moutarde, jean.",
'MARCO':"cheveux argentés, barbe grise complète, gilet noir sur chemise bleu clair à col ouvert, pantalon sombre. Pas de lunettes, pas de cravate.",
'HÉLÈNE':"carré auburn, tailleur-pantalon bleu marine, chemisier bleu clair. Pas de jupe.",
'LINA CHENG':"carré noir court avec une mèche blanche, blazer blanc, col roulé gris, pantalon gris clair. Pas de lunettes.",
'DAICHI':"longs cheveux noirs attachés en queue de cheval basse, costume anthracite, col roulé noir. Pas de cravate.",
'MONSIEUR H. (VISAGE)':"environ 70 ans, cheveux plaqués gris foncé uniformes, fine moustache blanche et sourcils blancs, lunettes rondes, costume trois-pièces noir, chemise blanche, cravate noire.",
'OKABE':"très âgé, cheveux blancs attachés, barbiche blanche, veste japonaise bleu nuit sur kimono gris.",
}
B="dans l'immense salle blanche et vide, grandes baies vitrées sur une ville grise (vignette SALLE BLANCHE de la planche)"
T="sur le toit, au lever du soleil, ciel doré (vignette TOIT À L'AUBE de la planche)"
NG="Personne ne porte de gants."; FV="Tous les figurants ont un vrai visage dessiné."
# image : (scène, personnages, décors joints ?, image à joindre, précisions[, tenues remplacées])
M={
'27':(f"{B}, Ren pose un simple verre d'eau sur une petite table blanche, devant Monsieur H. assis. Plan moyen large, ambiance calme et tendre.",['REN','MONSIEUR H. (VISAGE)'],1,0,"Seul Monsieur H. porte des gants (noirs)."),
'28':("très gros plan de la main nue et ridée d'un vieil homme, qui tremble en prenant le verre d'eau. À côté, posé à plat sur la table blanche, son gant de cuir noir, vide et intact. L'eau ondule. Lumière blanche et douce.",[],0,"27 (la même table, le même verre)","On ne voit que la main nue, la manche noire, le verre et le gant posé. Aucun visage."),
'29':(f"{B}, Daichi marche vers le centre de la pièce, la tête haute, le regard décidé. Face à lui, projetés sur un mur, les membres d'un conseil dans des fenêtres de visioconférence. Plan moyen large.",['DAICHI'],1,0,"Daichi porte une petite épinglette hexagonale argentée au revers. Il est seul dans la salle. Aucun nom ni bouton sur les fenêtres vidéo. "+NG),
'30':("très gros plan de la main nue d'un homme, manche de costume anthracite, qui dépose une petite épinglette hexagonale argentée sur la table blanche, à côté du verre d'eau et du gant noir. Lumière blanche.",[],0,"28 (la même table, le même verre, le même gant)","Une seule main, jeune et nue. Aucun visage."),
'30b':(f"{B}, Monsieur H., assis, tient le verre d'eau dans sa main nue et lève les yeux vers quelqu'un hors champ, surpris et blessé. Plan moyen.",['MONSIEUR H. (VISAGE)'],1,0,"Il est seul. Ses deux mains sont nues, sans gants."),
'31':(f"{B}, Daichi (à gauche) et Ren (à droite) se font face, debout. Le visage de Daichi est ouvert et humble, le regard de Ren est chaleureux. Plan moyen, de profil.",['DAICHI','REN'],1,0,"Seulement deux personnes. Rien au revers de Daichi. "+NG),
'32':(f"{B}, Ren serre la main de Daichi, qui sourit vraiment pour la première fois. Lumière douce entre eux. Plan rapproché.",['REN','DAICHI'],1,0,"Seulement deux personnes. Une poignée de main naturelle : exactement deux mains jointes. Rien au revers de Daichi. "+NG),
'33':(f"{B}, Daichi (à gauche) et Ren (à droite) se serrent la main au centre. L'aura de flammes rouge de Daichi et l'aura de flammes bleue de Ren montent au-dessus d'eux et s'enroulent en une seule spirale lumineuse, avec des étincelles. En petit au fond, six personnes regardent, émerveillées. Plan large épique.",['REN','DAICHI','SOFIA','YUKI','MARCO','JO','KEVIN','NADIA'],1,0,"Exactement huit personnes. Une seule poignée de main naturelle. "+NG+" "+FV),
'34':("la même femme du conseil, dans la même fenêtre de visioconférence projetée : cheveux gris, collier de perles. Elle s'est adossée, l'air grave et décidé. Autour d'elle, les autres membres acquiescent dans leurs fenêtres. Plan rapproché.",[],0,"20 (la même femme)","Aucun nom ni bouton sur les fenêtres vidéo."),
'35':(f"{B}, Hélène se tient droite, avec un sourire fier et radieux, les yeux brillants. Gros plan, lumière blanche.",['HÉLÈNE'],1,0,"Hélène est seule."),
'36':(f"{B}, l'équipe éclate de joie : Yuki saute dans les bras de Marco, Jo soulève Kevin du sol, Nadia serre Sofia dans ses bras, Lina rit, la main devant la bouche. Lumière chaude, plan large.",['YUKI','MARCO','JO','KEVIN','NADIA','SOFIA','LINA CHENG'],1,0,"Exactement sept personnes. "+NG),
'36b':(f"{B}, Ren et Monsieur H. sont debout côte à côte devant la baie vitrée et regardent la ville. Le vieil homme tient le verre d'eau. Conversation calme, plan moyen, trois quarts face.",['REN','MONSIEUR H. (VISAGE)'],1,0,"Seulement deux personnes. Les deux mains de Monsieur H. sont nues, sans gants."),
'37':("la même tour de verre qu'à la vignette LA TOUR de la planche, au printemps : beaucoup de fenêtres ouvertes, cerisiers en fleur au pied, des gens discutent sur la place. Grand ciel bleu, plan large en contre-plongée.",[],1,0,"Aucun logo ni enseigne sur la tour. "+FV),
'38':("dans une salle de réunion claire (vignette SALLE DE REVUE de la planche), Sofia présente devant un écran. Au premier rang, plusieurs clients assis, dont une femme d'une cinquantaine d'années aux cheveux gris courts, avec des lunettes, qui prend des notes. Ambiance détendue, plan moyen large.",['SOFIA'],1,0,"Sofia est le seul personnage connu. L'écran ne montre que des formes simples. "+FV),
'40':("dans une pièce claire, Lina est assise dans un petit cercle de chaises avec cinq employés. Elle les écoute, le visage ouvert. Au mur derrière eux, un petit boîtier noir éteint, orné d'un hexagone, son câble débranché qui pend. Lumière du jour, plan moyen.",['LINA CHENG'],0,0,"Lina est le seul personnage connu, bien visible au centre. "+FV),
'41':("dans un bureau lumineux, Marco, debout, montre un seul post-it jaune à un groupe de jeunes développeurs assis sur les tables. Il sourit comme un grand-père, les jeunes rient. Plan moyen.",['MARCO'],0,0,"Marco est le seul personnage connu. Le post-it est vierge. "+NG+" "+FV),
'41b':("devant un tableau Kanban couvert de post-it (vignette TABLEAU KANBAN de la planche), Yuki explique avec assurance, un feutre à la main, à trois nouveaux jeunes développeurs qui l'écoutent. Lumière vive, plan moyen.",['YUKI'],1,0,"Yuki est le seul personnage connu. Les post-it et le tableau sont vierges. "+FV),
'41c':("dans un grand auditorium rempli d'employés de tous les âges, une forêt de mains levées. À une tribune toute simple, Hélène sourit à la salle. Lumière chaude, plan large.",['HÉLÈNE'],0,0,"Hélène est le seul personnage connu, à la tribune, bien visible. "+FV),
'42':("dans une salle de classe, Gérard, debout devant un tableau noir où un graphique en barres est barré à la craie, se tourne vers ses jeunes étudiants avec un sourire doux et moqueur envers lui-même. Lumière d'après-midi, plan moyen large.",['GÉRARD DÉCHU'],0,0,"Gérard est le seul personnage connu. "+NG+" "+FV,{'GÉRARD DÉCHU':"même visage, mêmes cheveux gris et mêmes lunettes que sur la vignette, mais rasé de près et reposé. Il porte un cardigan gris sur une chemise blanche, sans veste ni cravate."}),
'43':("un petit bureau modeste, deux tables face à face, des post-it partout aux murs. Daichi, un téléphone à la main, rit. Ren, adossé à sa chaise, sourit. Sur la table, un verre d'eau et une vieille tasse à thé en céramique. Lumière chaude, plan moyen.",['DAICHI','REN'],0,0,"Seulement deux personnes. Les post-it sont vierges. "+NG,{'DAICHI':"longs cheveux noirs en queue de cheval basse, chemise blanche à col ouvert, manches retroussées. Pas de veste.",'REN':"cheveux bleu nuit en bataille, chemise grise boutonnée à col, manches retroussées. Pas de t-shirt, pas de cravate, blazer marine posé sur le dossier de sa chaise."}),
'44':("dans le bureau (vignette OPEN SPACE de la planche, mais de jour et ensoleillé), Jo est debout, fier, à côté d'une plante verte devenue immense : elle touche le plafond, dans un tout petit pot. Il tient un arrosoir et sourit, ce qui est rare. Plan moyen.",['JO'],1,0,"Jo est le seul personnage connu. Aucun texte sur les écrans. "+FV),
'45':("reprends l'image 45 jointe, vue de dos, au lever du soleil sur le toit. Élargis un peu le cadre et place exactement SEPT personnes côte à côte devant le muret, de gauche à droite : Marco, Yuki, Sofia, Ren, Kevin, Nadia, Jo. Enlève la femme rousse en tailleur à droite. Ajoute Kevin et Nadia entre Ren et Jo. Marco, Yuki, Sofia, Ren et Jo restent comme sur l'image.",['KEVIN','NADIA'],0,"45_a_retoucher (l'image à corriger)","Exactement sept personnes, toutes de dos : compte-les avant de finir."),
'45b':(f"{T}, Kevin, assis sur le muret à gauche, se tourne vers Ren avec un grand sourire fier. Ren, à droite, hausse les sourcils, amusé et fier de lui. Plan moyen.",['KEVIN','REN'],1,0,"Seulement deux personnes."),
'46':(f"{T}, Sofia (à gauche) et Ren (à droite) sont debout, vus de face, le soleil levant derrière eux. Sofia rit, Ren la regarde avec tendresse. Plan moyen, contour doré.",['SOFIA','REN'],1,0,"Seulement deux personnes."),
'47':(f"{T}, gros plan de Ren face au soleil : yeux mi-clos, sourire profond et paisible, lumière dorée sur le visage, vent dans les cheveux.",['REN'],1,0,"Ren est seul. On voit le col de sa chemise grise et son blazer marine."),
'49':("à l'aube, dans un petit jardin japonais (pierres moussues, érable, brume dorée), Okabe est à genoux sur une véranda en bois. Il verse de l'eau d'une petite bouilloire en fonte dans l'une des deux tasses simples en céramique posées devant lui. Le geste est celui de la vignette GESTE D'OKABE de la planche, mais l'image est en couleurs douces. Plan moyen.",['OKABE'],1,0,"Okabe est seul. Exactement deux tasses. Pas de noir et blanc."),
'50':("gros plan de deux tasses en céramique fumantes sur une table basse en bois, sur la même véranda japonaise à l'aube. L'une est posée devant un coussin vide. Brume du matin dans le jardin, attente silencieuse.",[],0,"49 (la même véranda, les mêmes tasses)","Personne sur l'image. Exactement deux tasses."),
}
o=open(E+'s2-episode-07-prompts-images.md').read()
NOM=dict(re.findall(r'^▶ S2E07 · image (\S+) · fichier (\S+)',o,re.M))
RESTE=[k for k in M if not glob.glob(E+f'images/{k}_*')]
t=f"""# S2E07 « Le visage » : les {len(RESTE)} images restantes (prompts courts)

1. Ouvre une **nouvelle conversation** pour chaque image.
2. Joins les fichiers indiqués (un seul par image, deux pour la 45).
3. Colle un seul bloc.

Fichier de référence : `{PP}` (personnages et décors réunis). Quelques images demandent une image déjà faite.

"""
for k in RESTE:
    sc,ps,dec,img,x,*alt=M[k]; alt=alt[0] if alt else {}
    assert k in NOM and all(q in P or q in alt for q in ps),k
    j=([PP] if ps or dec else [])+([f"s2e07-ref-image-{img.split(' ')[0]}.png" if os.path.exists(E+f"references/s2e07-ref-image-{img.split(' ')[0]}.png") else f'ton image {img}'] if img else []); assert 0<len(j)<3
    b="Génère UNE SEULE image, puis arrête-toi. N'invente pas de suite, pas d'histoire, pas de carton de titre.\n\nScène : "+sc+"\n\n"
    if img: b+=f"Garde le même décor, les mêmes objets, le même style et la même lumière que sur l'image {img.split(' ')[0].split('_')[0]} jointe.\n\n"
    if ps: b+="Personnages (vignettes de la planche) :\n"+''.join(f"- {q} : {alt.get(q) or P[q]}\n" for q in ps)+"\n"
    b+=x+" Mains naturelles à cinq doigts. Aucun texte dans l'image."+(" Ne recopie pas la planche, sa grille ni ses légendes : dessine une seule scène." if ps or dec else "")+"\nStyle anime shonen japonais des années 1990, traits d'encre nets, aplats de couleur, lumière cinématographique. Format paysage 16:9."
    t+=f"## Image {k}\n**S2E07 · image {k} · fichier `{NOM[k]}` · à joindre : {' + '.join(j)}**\n```\n{b}\n```\n\n"
open(E+'s2-episode-07-prompts-1-fichier.md','w').write(t); print(len(M),len(RESTE))
