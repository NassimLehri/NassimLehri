"""S2E02 : planche unique (personnages et décors) et prompts courts ; les images déjà installées disparaissent de la liste."""
import os, glob
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(H,'..','..','references')+'/'; E=os.path.join(H,'..','episode-02')+'/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',36)
def planche(C,out,n,w=1000,h=563,b=54):
    r=-(-len(C)//n); s=Image.new('RGB',(n*(w+10)+10,r*(h+b+10)+10),'white'); d=ImageDraw.Draw(s)
    for i,(l,im) in enumerate(C):
        im=im.convert('RGB'); k=min(w/im.width,h/im.height); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
        x=10+i%n*(w+10); y=10+i//n*(h+b+10); s.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2)); d.text((x+(w-d.textlength(l,font=F))/2,y+h+5),l,fill='black',font=F)
    s.save(out,quality=88)
PL=Image.open(R+'ref-planche-personnages.jpg')
v=lambda i:PL.crop((10+i%4*1010,10+i//4*627,1010+i%4*1010,573+i//4*627))
C=[(l,v(i)) for i,l in [(0,'REN'),(1,'SOFIA'),(2,'YUKI'),(3,'JO'),(4,'KEVIN'),(6,'MARCO'),(10,'DAICHI')]]
C+=[('GÉRARD',Image.open(R+'ref-fiche-00_REF_GERARD_HEGEMON.png')),('LES DEUX DÉVELOPPEURS',v(15))]
C+=[('DÉCOR : '+l,Image.open(R+f'ref-decor-{f}.png')) for l,f in [('OPEN SPACE','17_Open_space_regarde_ecran'),('DAILY','02a_Daily'),('TOIT','07c_Toit_equipe_inquiete'),('BUREAU DE REN','07_Bureau_Ren'),('SALLE DE RÉTRO','17b_Retrospective'),('SALLE SERVEURS','10_Jo_terminal_nuit'),('BUREAU DE GÉRARD','16c_Gerard_seul_bureau'),('ÉCRAN DE CLASSEMENT','09_Classement_ecran')]]
# Planche finale : seulement ce qui sert aux dernières images, avec la salle de revue (image 45)
C=[(l,i) for l,i in C if l in ('REN','SOFIA','YUKI','JO','KEVIN','MARCO','DAICHI','DÉCOR : OPEN SPACE','DÉCOR : ÉCRAN DE CLASSEMENT')]
C+=[('DÉCOR : SALLE DE REVUE',Image.open(E+'references/s2e02-ref-image-45.png'))]
C=C[:7]+[C[9],C[8],C[7]]
PP='s2e02-ref-planche-finale.jpg'; planche(C,E+'references/'+PP,3)
P={
'REN':"cheveux bleu nuit en bataille, blazer bleu marine ouvert, chemise grise boutonnée à col, pantalon marine. Pas de t-shirt, pas de cravate.",
'SOFIA':"cheveux bruns en queue de cheval, cardigan beige, chemise blanche à col, pantalon sombre. Pas de t-shirt.",
'YUKI':"carré noir raide à frange, sweat à capuche vert (jamais noir), casque audio autour du cou, jean sombre. Pas de jupe.",
'JO':"cheveux noirs en bataille, barbe de trois jours, sweat à capuche noir, jean sombre.",
'KEVIN':"cheveux châtain clair, lunettes rondes, yeux bruns, chemise bleu clair, pantalon sombre.",
'MARCO':"cheveux argentés, barbe grise complète, gilet noir sur chemise bleu clair à col ouvert, pantalon sombre. Pas de lunettes, pas de cravate.",
'DAICHI':"longs cheveux noirs attachés en queue de cheval basse, costume anthracite, col roulé noir, petite épinglette hexagonale argentée au revers. Pas de cravate.",
'GÉRARD':"cheveux gris coiffés en arrière, lunettes, rasé de près, costume noir, chemise noire, cravate bordeaux.",
'DÉVELOPPEUR':"cheveux noirs courts, chemise bleue rayée.",
'DÉVELOPPEUSE':"cheveux bruns courts en petite queue de cheval, pull rouge.",
}
O="dans l'open space (vignette OPEN SPACE de la planche : grands bureaux sans cloisons, écrans plats), de jour"
TO="sur le toit de la tour (même muret que sur la vignette TOIT de la planche), à midi, ciel gris-bleu"
BR="dans le bureau de Ren (vignette BUREAU DE REN de la planche), en fin de journée"
RT="dans la salle de réunion vitrée (vignette SALLE DE RÉTRO de la planche), en plein jour, ciel clair derrière les fenêtres"
RV="dans la salle de la vignette SALLE DE REVUE de la planche : une grande salle de conférence claire et comble, murs crème, grandes fenêtres à gauche, chaises grises en rangées, petite estrade en bois"
VT="dans une petite salle de réunion aux murs de verre"
TA="une vieille tasse à thé japonaise en céramique brune, sans anse, un peu ébréchée"
FV="Tous les figurants ont un vrai visage dessiné et ne ressemblent à aucun personnage de la planche."
S2="Seulement deux personnes."; SIX=['REN','SOFIA','YUKI','JO','KEVIN','MARCO']; CINQ=SIX[1:]
seul=lambda n:f"{n} est la seule personne de l'image."
# image : (fichier, scène, personnages, planche ?, image déjà faite à joindre, précisions)
M={
'01':('01_Open_space_matin.png',f"{O}, le matin. Un écran de classement géant, suspendu au-dessus des bureaux, brille d'une lumière froide. Des dizaines d'employés assis lèvent tous la tête vers lui au lieu de travailler. Plan large en légère contre-plongée, ambiance oppressante.",[],1,0,"L'écran ne montre que des barres de couleur. "+FV),
'03':('03_Daily_tendu.png',"dans l'open space clair (vignette DAILY de la planche), l'équipe est debout en demi-cercle devant son tableau de post-it. Kevin regarde un chronomètre dans sa main. Sofia parle, Marco approuve, Yuki regarde ailleurs, tendue. Plan moyen large.",SIX,1,0,"Exactement six personnes au premier plan. Les post-it sont vierges."),
'04':('04_Ren_main_tableau.png',"devant le tableau de post-it (vignette DAILY de la planche), Ren, à gauche, pose la main à plat sur le tableau et parle avec douceur. Yuki, à droite, détourne la tête, amère. Plan rapproché.",['REN','YUKI'],1,0,S2+" Les post-it sont vierges."),
'05':('05_Deux_devs_tape_main.png',f"{O}, deux développeurs debout se tapent dans la main avec un grand sourire complice. Derrière eux, l'écran de classement est flou. Plan moyen.",['DÉVELOPPEUR','DÉVELOPPEUSE'],1,0,"Ces deux personnes sont celles de la vignette LES DEUX DÉVELOPPEURS. Une seule main levée chacun."),
'06':('06_Gerard_tablette_equipe.png',f"{O}, Gérard, à gauche, est arrêté debout, une tablette à la main, l'air froid et fatigué. En face, à droite, Ren, calme, avec Sofia et Yuki juste derrière lui. Plan moyen.",['GÉRARD','REN','SOFIA','YUKI'],1,0,"Exactement quatre personnes au premier plan. Personne ne porte de gants."),
'07':('07_Capteur_plafond.png',"très gros plan en contre-plongée d'un plafond de bureau blanc : un petit capteur noir rond, avec une minuscule lumière verte allumée. Ambiance froide et inquiétante, lumière tamisée.",[],0,0,"Personne sur l'image. Un seul capteur."),
'09':('09_Daichi_video_ecrans.png',f"{O}, plusieurs grands écrans suspendus montrent le même gros plan de Daichi, souriant et rassurant, qui parle à la caméra. Dessous, des employés vus de dos lèvent la tête. Plan large en contre-plongée, lumière bleue.",['DAICHI'],1,0,"Daichi n'apparaît que sur les écrans. "+FV),
'10':('10_Open_space_fige.png',f"{O}, tout le monde s'est figé. Les employés à l'arrière-plan tournent la tête vers cinq collègues debout ensemble au centre : Sofia, Yuki, Marco, Jo et Kevin, mal à l'aise. Plan large, silence lourd.",CINQ,1,0,"Les cinq membres de l'équipe sont bien visibles au centre, côte à côte. "+FV),
'12':('12_Toit_midi_sandwichs.png',f"{TO}. L'équipe déjeune sur le muret, de gauche à droite : Jo, Kevin, Yuki, Sofia, Marco. Ils sont assis, les sandwichs à peine entamés dans les mains, les visages inquiets. Plan moyen large.",['JO','KEVIN','YUKI','SOFIA','MARCO'],1,0,"Exactement cinq personnes."),
'13':('13_Ren_dos_a_la_ville.png',f"{TO}. Ren est debout, dos à la ville, face à nous, déterminé et calme, le vent dans les cheveux. Plan moyen en légère contre-plongée.",['REN'],1,0,seul('Ren')),
'14':('14_Yuki_fixe_sandwich.png',f"{TO}. Gros plan de Yuki assise, qui fixe le sandwich intact dans ses mains, le regard sombre et perdu.",['YUKI'],1,0,seul('Yuki')),
'15':('15_Daichi_deux_cafes.png',f"{BR}. Daichi, à gauche, entre par la porte avec deux gobelets de café et un sourire. Ren, à droite, assis à son bureau, lève les yeux, sur ses gardes. Sur le bureau, {TA}. Plan moyen large.",['DAICHI','REN'],1,0,S2+" Exactement deux gobelets."),
'16':('16_Daichi_regarde_tasse.png',f"{BR}. Daichi, à gauche, assis sur le coin du bureau, regarde avec nostalgie {TA}, posée devant lui. Ren, à droite, assis, l'observe. Plan rapproché.",['DAICHI','REN'],1,'15',S2+" Une seule tasse."),
'18':('18_Daichi_porte_sourire.png',f"{BR}. Daichi est à la porte ouverte, une main sur la poignée. Il se retourne vers nous avec un sourire triste. Plan moyen, la moitié de son visage dans l'ombre.",['DAICHI'],1,'15',seul('Daichi')),
'19':('19_Ren_serre_tasse.png',f"{BR}, dans la pénombre. Ren est assis seul, les yeux baissés, une main serrée autour de sa tasse, {TA}. Une seule lampe allumée. Plan rapproché.",['REN'],1,'15',seul('Ren')+" Une seule tasse."),
'20':('20_Gerard_telephone_soir.png',"le soir, dans son bureau vitré (vignette BUREAU DE GÉRARD de la planche), Gérard est debout près de la vitre, un téléphone à l'oreille, l'air soumis et honteux. Les lumières de la ville derrière lui. Plan moyen.",['GÉRARD'],1,0,seul('Gérard')+" Mains nues, sans gants."),
'21':('21_Yuki_seule_nuit.png',"la nuit, dans l'open space vide (vignette OPEN SPACE de la planche), Yuki est seule à son bureau, éclairée par son écran. Toutes les autres chaises sont vides. Plan large, solitude.",['YUKI'],1,0,seul('Yuki')),
'22':('22_Ecran_de_Yuki.png',"gros plan d'un écran d'ordinateur dans le noir : une liste de lignes grises vides, avec une case vide au bout de chaque ligne. En bas, deux mains fines sur le clavier, manches de sweat vert. Lumière bleutée.",[],0,0,"Aucun visage. Exactement deux mains. Aucun chiffre sur l'écran."),
'23':('23_Jo_journaux_sondes.png',"dans la salle serveurs sombre (vignette SALLE SERVEURS de la planche), Jo, penché vers son écran, fronce les sourcils, inquiet de ce qu'il découvre. Reflet vert sur son visage. Plan rapproché.",['JO'],1,0,seul('Jo')),
'25':('25_Yuki_sourire_force.png',f"{O}. Yuki, à gauche, fait un sourire forcé et se gratte la nuque. Sofia, à droite, la regarde en plissant les yeux, pleine de doutes. Plan rapproché.",['YUKI','SOFIA'],1,0,"Seulement deux personnes au premier plan. "+FV),
'26':('26_Sofia_historique.png',f"{O}. Sofia, assise à son bureau, fixe son ordinateur portable, une main devant la bouche, choquée. La lumière de l'écran éclaire son visage. Plan rapproché, de trois quarts.",['SOFIA'],1,0,"Sofia est seule au premier plan. On voit l'ordinateur de dos, sans logo."),
'27':('27_Sofia_face_a_Yuki.png',f"{VT}, Sofia (à gauche) et Yuki (à droite) sont debout face à face, de chaque côté d'une table où est posé un ordinateur portable ouvert. Sofia est en colère, Yuki sur la défensive. Plan moyen.",['SOFIA','YUKI'],1,0,S2+" Aucun logo sur l'ordinateur."),
'28':('28_Sofia_blessee.png',f"{VT}, gros plan de Sofia, blessée et déçue, les yeux brillants, la mâchoire serrée.",['SOFIA'],1,'27',seul('Sofia')),
'29':('29_Yuki_crie_larmes.png',f"{VT}, gros plan de Yuki, qui crie, les larmes aux yeux, les poings serrés.",['YUKI'],1,'27',seul('Yuki')),
'30':('30_Ren_ouvre_porte.png',f"{VT}, Ren ouvre la porte vitrée et entre, grave. Derrière la vitre, dans le couloir, Marco regarde, inquiet. Plan moyen vu depuis l'intérieur.",['REN','MARCO'],1,'27',S2),
'31':('31_Sofia_passe_devant_Ren.png',"dans un couloir de bureau, devant une salle vitrée, Sofia, à gauche au premier plan, s'éloigne sans regarder Ren, le visage fermé. Ren, à droite, près de la porte, la suit des yeux avec regret. Plan moyen.",['SOFIA','REN'],1,'27',S2),
'32':('32_Retro_thermometre.png',f"{RT}. L'équipe est assise autour d'une table complètement vide, tendue, personne ne se regarde. Ren, debout à droite, montre un petit thermomètre médical blanc. Plan moyen large.",SIX,1,0,"Exactement six personnes : cinq assises, Ren debout. Table vide, tableau blanc vide."),
'33':('33_Ren_frotte_thermometre.png',"très gros plan de deux mains d'homme qui frottent entre leurs paumes un petit thermomètre médical blanc à écran vide. Manches de blazer bleu marine, poignets de chemise grise. Fond flou, lumière chaude.",[],0,0,"Aucun visage. Exactement deux mains, un seul thermomètre. Aucun chiffre sur l'écran."),
'34':('34_Kevin_hesitant.png',f"{RT}, gros plan de Kevin assis, hésitant, qui lève un doigt pour répondre, un sourcil levé.",['KEVIN'],1,0,seul('Kevin')),
'35':('35_Ren_calme_aura.png',f"{RT}. Ren, debout, calme et sûr de lui, tient un petit thermomètre blanc entre deux doigts. Une légère aura bleue l'entoure. Plan rapproché.",['REN'],1,0,seul('Ren')+" L'écran du thermomètre est vide."),
'36':('36_Ren_classement_vitre.png',f"{RT}. Ren, debout à droite, montre du pouce, derrière lui à travers la vitre, l'écran de classement rouge de l'open space. L'équipe assise, vue de dos au premier plan, l'écoute. Plan moyen large.",SIX,1,0,"Exactement six personnes : Ren de face, les cinq autres de dos ou de trois quarts dos. L'écran ne montre que des barres rouges."),
'37':('37_Yuki_tete_baissee.png',f"{RT}, gros plan de Yuki assise, la tête baissée, honteuse, les mains cachées dans ses manches vertes.",['YUKI'],1,0,seul('Yuki')),
'38':('38_Marco_epaule_Yuki.png',f"{RT}. Marco, assis à gauche, pose une main sur l'épaule de Yuki, à droite, avec un regard de grand-père. Elle lève les yeux vers lui. Plan rapproché.",['MARCO','YUKI'],1,0,S2+" Une seule main sur l'épaule."),
'39':('39_Sofia_se_radoucit.png',f"{RT}. Sofia, à droite, les bras croisés, se radoucit et regarde Yuki avec tendresse. Yuki, à gauche, assise, a les larmes aux yeux. Plan rapproché.",['SOFIA','YUKI'],1,0,S2),
'40':('40_Jo_adosse_mur.png',f"{RT}. Jo est debout, adossé au mur, les bras croisés, le regard sérieux vers nous. Plan moyen.",['JO'],1,0,seul('Jo')),
'41':('41_Equipe_penchee_table.png',f"{RT}. L'équipe, réunie autour de la table, se penche vers le centre comme pour préparer un plan, les visages décidés. Plan moyen large, légère plongée.",SIX,1,0,"Exactement six personnes. Table vide."),
'43':('43_Ren_sourit_equipe.png',f"{O}. Ren, à droite, debout, sourit avec assurance. L'équipe, à gauche, se tourne vers lui, surprise. Plan moyen large.",SIX,1,0,"Exactement six personnes au premier plan."),
'43b':('43b_Jo_colonnes_Kanban.png',f"dans l'open space clair, Jo, un feutre à la main, trace des colonnes verticales sur un grand tableau blanc. Quelques post-it de couleur sont bien rangés dans les colonnes. À droite, Marco le regarde faire, les bras croisés, amusé. Plan moyen.",['JO','MARCO'],1,0,S2+" Tableau et post-it vierges."),
'45':('45_Salle_revue_comble.png',f"{RV}. Au premier rang, Daichi, jambes croisées, sourit, et Gérard, raide, est assis à côté de lui. Derrière eux, des dizaines d'employés. Plan large vu depuis l'estrade.",['DAICHI','GÉRARD'],1,0,"Daichi et Gérard sont les seuls personnages connus. Personne ne porte de gants. "+FV),
'46':('46_Sofia_presente.png',f"{RV}. Sofia, debout à droite sur l'estrade, présente avec assurance devant un grand écran clair et vide, qui occupe toute la gauche de l'image. Plan moyen.",['SOFIA'],1,0,"Sofia est le seul personnage connu. Le grand écran est vide."),
'47':('47_Yuki_avoue_Sofia.png',f"{RV}. Sur l'estrade, Yuki parle au public, les mains serrées l'une contre l'autre, courageuse malgré la peur. Sofia est debout juste à côté d'elle, une main dans son dos. Plan moyen de face.",['YUKI','SOFIA'],1,0,S2),
'48':('48_Deux_devs_transpirent.png',f"{RV}. Assis dans le public, les deux développeurs transpirent à grosses gouttes et se regardent, paniqués. Plan rapproché, touche comique.",['DÉVELOPPEUR','DÉVELOPPEUSE'],1,0,"Ces deux personnes sont celles de la vignette LES DEUX DÉVELOPPEURS. "+FV),
'49':('49_Ren_se_leve_fond.png',f"{RV}. Au dernier rang, Ren vient de se lever, calme et droit, tous les autres sont assis et se retournent vers lui. Plan moyen large.",['REN'],1,0,"Ren est le seul debout et le seul personnage connu. "+FV),
'50':('50_Gerard_se_penche_Daichi.png',f"{RV}. Au premier rang, Gérard, à gauche, nerveux, se penche pour chuchoter vers Daichi, à droite, qui garde les yeux fixés devant lui, impassible. Plan rapproché.",['GÉRARD','DAICHI'],1,0,"Personne ne porte de gants. "+FV),
'51':('51_Daichi_applaudit_seul.png',f"{RV}. Daichi, seul debout au premier rang, applaudit lentement, avec un sourire froid. Autour de lui, tout le monde est assis et immobile. Plan moyen.",['DAICHI'],1,0,"Daichi est le seul personnage connu. Ses deux mains sont nues et jointes. "+FV),
'52':('52_Daichi_regard_froid.png',"gros plan du visage de Daichi, le regard froid, le sourire disparu, une ombre sur les yeux. Derrière lui, le mur crème de la SALLE DE REVUE de la planche, très flou.",['DAICHI'],1,0,seul('Daichi')),
'53':('53_Equipe_figee_ecran.png',f"dans la salle de la vignette SALLE DE REVUE de la planche, maintenant vide (murs crème, chaises grises en rangées). L'équipe est debout, figée, devant l'écran de classement (vignette ÉCRAN DE CLASSEMENT de la planche), éclairée en rouge. Plan large, de trois quarts.",SIX,1,0,"Exactement six personnes. L'écran ne montre que des barres."),
'54':('54_Marco_telephone_soir.png',"le soir, dans l'open space désert et sombre, Marco est assis seul à son bureau. Il regarde son téléphone allumé, bouleversé, le visage éclairé par l'écran. Plan rapproché.",['MARCO'],1,0,seul('Marco')+" On voit le téléphone de dos, sans logo."),
}
UN="Yuki n'apparaît qu'une seule fois : une seule personne en sweat vert."
for k in M:
    if M[k][2] is SIX: M[k]=M[k][:5]+(M[k][5]+" "+UN,)
M['49']=('49_Ren_se_leve_fond.png',"dans la salle de conférence de la vignette SALLE DE REVUE de la planche (mêmes murs crème, mêmes fenêtres, mêmes chaises), vue depuis l'estrade : tout le public est assis face à nous. Tout au fond, au dernier rang, REN est debout, seul, droit et calme, face à nous. Devant lui, les gens assis tournent la tête en arrière pour le regarder. La caméra est assez proche : Ren est bien visible, au centre droit de l'image. Derrière lui, seulement le mur crème et une porte. Pas d'estrade ni de pupitre dans l'image.",['REN'],1,0,"Tous les sièges sont tournés dans le même sens, vers nous. Ren est la seule personne debout. Les autres sont des employés ordinaires, tous avec un visage dessiné.")
# Retouches : image à corriger jointe avec la planche
M['32']=('32_Retro_thermometre.png',"corrige l'image 32 jointe. Garde exactement le même cadrage, la même pièce, la même lumière et les mêmes personnes, sauf une : tout à gauche, remplace la jeune femme en sweat vert par KEVIN, assis au même endroit, les yeux baissés vers la table, l'air inquiet. Les autres ne changent pas : Sofia, Yuki, Jo, Marco assis, Ren debout avec le thermomètre.",['KEVIN'],1,'32_a_retoucher',"Exactement six personnes, de gauche à droite : Kevin, Sofia, Yuki, Jo, Marco, Ren. "+UN)
M['36']=('36_Ren_classement_vitre.png',"corrige l'image 36 jointe. Garde exactement le même cadrage, la même pièce, la même lumière et les mêmes personnes, avec trois corrections. 1) Enlève la jeune femme en sweat vert vue de face, avec un casque gris, assise entre Sofia et Yuki : à sa place, on voit la vitre et le bureau derrière. 2) Sofia, à gauche en cardigan beige, porte un pantalon noir long, pas de jupe. 3) L'écran rouge ne montre que des barres, sans aucun texte ni chiffre.",['SOFIA'],1,'36_a_retoucher',"Exactement six personnes : Sofia, Yuki de dos, Jo, Kevin, Marco et Ren debout. "+UN)
RESTE=[k for k in M if not glob.glob(E+f'images/{k}_*')]
t=f"""# S2E02 « L'indice » : les {len(RESTE)} images restantes (prompts courts)

1. Ouvre une **nouvelle conversation** pour chaque image.
2. Joins le même fichier unique pour les quatre images.
3. Colle un seul bloc.

Fichier de référence : `{PP}` (personnages et décors réunis).

"""
for k in RESTE:
    f,sc,ps,dec,img,x=M[k]; j=([f'`{PP}`'] if dec else [])+([f'{('`s2e02-ref-image-'+img+'.png`') if os.path.exists(E+'references/s2e02-ref-image-'+img+'.png') else 'ton image '+img} {' (la même pièce)' if 'retoucher' not in img else ' (image à corriger)'}'] if img else [])
    b="Génère UNE SEULE image, puis arrête-toi. N'invente pas de suite, pas d'histoire, pas de carton de titre.\n\nScène : "+sc+"\n\n"
    if img and 'retoucher' not in img: b+=f"Garde la même pièce, les mêmes objets et la même lumière que sur l'image {img} jointe.\n\n"
    if ps: b+="Personnages (vignettes de la planche) :\n"+''.join(f"- {q} : {P[q]}\n" for q in ps)+"\n"
    b+=x+" Mains naturelles à cinq doigts. Aucun texte dans l'image."+(" Ne recopie pas la planche, sa grille ni ses légendes : dessine une seule scène." if dec else "")+"\nStyle anime shonen japonais des années 1990, traits d'encre nets, aplats de couleur, lumière cinématographique. Format paysage 16:9."
    t+=f"## Image {k}\n**S2E02 · image {k} · fichier `{f}` · à joindre : {' + '.join(j) or 'rien'}**\n```\n{b}\n```\n\n"
open(E+'s2-episode-02-prompts-1-fichier.md','w').write(t); print(len(M),len(RESTE))
