"""Écrit saison-3/episode-01/s3-episode-01-prompts-images.md. Usage : python3 saison-3/tools/prompts_s3e01.py"""
import re, unicodedata
M, E, D = 'ref-planche-maitres.jpg', 'ref-planche-equipe.jpg', 's3e01-ref-decors.jpg'
C = dict(
 REN="REN : 31 ans, cheveux courts en pointes BLEU NUIT, yeux bleus, blazer BLEU MARINE ouvert et à sa taille, chemise GRISE à col, pantalon marine. PAS de cravate, pas de badge, pas de t-shirt.",
 SOFIA="SOFIA : cheveux bruns en queue de cheval, gilet BEIGE à manches longues, chemise BLANCHE à col, pantalon sombre (jamais de jupe).",
 OKABE="OKABE : vieux maître japonais, cheveux BLANCS longs en queue de cheval basse, barbe et moustache blanches courtes, veste large INDIGO sur un kimono GRIS. Jamais de lunettes.",
 AWA="AWA : Sénégalaise de 45 ans, solide, visage MÛR aux traits marqués (jamais une jeune femme), peau brun foncé, petites boucles d'oreilles claires, FOULARD JAUNE noué sur la tête, tunique d'infirmière BLEU CANARD à manches courtes, pantalon assorti, baskets blanches, petite montre ronde épinglée sur la poitrine.",
 KENJI="KENJI : 61 ans, TRÈS grand et maigre, un peu voûté, taches de rousseur, cheveux GRIS ras, sans barbe, tenue d'atelier et casquette GRIS-BLEU, serviette blanche autour du cou.",
 INGRID="INGRID : 55 ans, trapue et vive, cheveux BLANCS très courts en bataille, joues roses, gros pull de laine ROUGE VIF, pantalon en velours brun, BOTTES DE PLUIE JAUNES, crayon sur l'oreille.",
 TIAGO="TIAGO : 29 ans, boucles BRUNES, courte barbe brune, surchemise ORANGE TERRACOTTA ouverte sur un t-shirt BLANC, pantalon beige, post-it dans la poche.",
 CLARA="CLARA : 42 ans, grande, cheveux BLONDS en chignon bas, tailleur-PANTALON IVOIRE, foulard DORÉ noué au cou, boucles en perle, stylo DORÉ. Chaleureuse et sincère, jamais méchante.",
 LEO="LÉO : 26 ans, cheveux ROUX ondulés, visage rond, blazer MARINE nettement TROP GRAND (épaules qui tombent, manches jusqu'au milieu des mains), chemise GRISE fermée jusqu'au cou, badge rond DORÉ uni au revers, LIVRE BLANC à tranche dorée. Son visage ne ressemble PAS à celui de Ren.",
 YUKI="YUKI : carré NOIR à frange, sweat à capuche VERT, casque audio autour du cou, JEAN foncé (jamais de jupe).",
 JO="JO : cheveux noirs en bataille, barbe de quelques jours, cernes, sweat à capuche NOIR, jean foncé.",
 KEVIN="KEVIN : cheveux châtains, lunettes RONDES, chemise BLEU CIEL à col, pantalon sombre, badge vierge au bout d'un cordon.",
 NADIA="NADIA : 20 ans, peau brune, cheveux bouclés en chignon avec un CRAYON planté dedans, sweat MOUTARDE, jean, carnet à spirale.",
 MARCO="MARCO : la cinquantaine, cheveux ARGENTÉS, barbe grise, gilet NOIR sur une chemise BLEU CLAIR. JAMAIS de lunettes, pas de cravate.",
 HELENE="HÉLÈNE : carré AUBURN, tailleur-pantalon MARINE, chemisier bleu clair.",
 DAICHI="DAICHI (sur la planche des décors) : longs cheveux NOIRS en queue de cheval basse, costume ANTHRACITE, col roulé noir, sans épinglette.",
 HARUTO="HARUTO (pas sur la planche) : Japonais de 24 ans, grand et frêle, cheveux NOIRS plats avec une frange droite, yeux bruns CERNÉS, même blazer marine et chemise grise que son équipe. Il ne ressemble PAS à Ren.",
 CHEF="LE CHEF D'ÉQUIPE (pas sur la planche) : Japonais de 45 ans, visage carré, cheveux noirs gominés en arrière avec des tempes GRISES, fine moustache, blazer marine, chemise grise, badge rond DORÉ uni.",
 HAYASHI="MADAME HAYASHI (pas sur la planche) : fleuriste japonaise de 62 ans, petite, cheveux GRIS en chignon, tablier BORDEAUX sur une chemise crème à manches retroussées, doigts tachés d'encre.",
 VOYAGEUSE="LA VOYAGEUSE (pas sur la planche) : Japonaise de 30 ans, cheveux noirs aux épaules, manteau VERT SAPIN, badge rond DORÉ uni, un carnet à la main.",
 RECEP="LA RÉCEPTIONNISTE (pas sur la planche) : femme de 35 ans, cheveux châtains courts, chemisier blanc, gilet gris.",
 ASSIST="L'ASSISTANT (pas sur la planche) : homme de 28 ans, cheveux blonds foncés bien peignés, gilet IVOIRE sur une chemise blanche, pantalon gris.")
LUM = dict(
 froid="Lumière de néon froide et trop blanche, couleurs pâles.", or_="Lumière dorée éblouissante, ombres bleues.", aube="Aube orange et rose, ombres longues.",
 fleur="Soleil de fin de matinée, couleurs de fleurs, chaleur.", jardin="Automne japonais : érable ROUGE, bois chaud, lumière douce de l'après-midi.", lyon="Souvenir : soir doré et chaud, léger flou sur les bords.",
 tour="Lumière d'automne claire par les grandes vitres.", nuit="Nuit bleue, lanternes orange, lune.", pluie="Jour de pluie gris-bleu, lampe de bureau chaude.", lumen="Nuit bleue derrière les vitres, lampe dorée à l'intérieur.", ecran="Soir, pièce sombre, lumière de l'écran.")
I = []
def im(n, nom, scene, pers, lum, fin, refs, modele=()):
    I.append(dict(n=n, nom=nom, scene=scene, pers=pers, lum=LUM[lum], fin=fin, refs=refs, modele=modele))
# --- PROLOGUE
im('01', 'Tokyo_a_l_aube', "TOKYO à l'aube vue du ciel : des milliers d'immeubles, une baie, des parcs d'ÉRABLES ROUGES. Un avion de ligne blanc, sans marque, descend vers la piste, traînée rose dans le ciel. Plan très large.", '', 'aube', "Aucun personnage.", [M])
im('02', 'Ne_te_retourne_pas', "le grand HALL DES ARRIVÉES d'un aéroport. Ren et Sofia, de face, tirent leurs valises. Sofia s'est FIGÉE, les yeux levés vers quelque chose derrière Ren, la main sur son bras ; Ren la regarde sans comprendre. Derrière eux, très flou, un immense écran rayonne d'une lumière DORÉE. Plan moyen.", 'REN SOFIA', 'or_', "Voyageurs flous au fond, visages dessinés. On ne voit pas encore ce que montre l'écran. Soigne le hall : il resservira.", [M])
im('03', 'L_homme_de_l_affiche', "même hall, forte CONTRE-PLONGÉE. Sur un écran géant, un REN DE LÉGENDE, plus grand que nature : bras croisés, regard fier et froid, blazer parfait, aura DORÉE flamboyante. Tout en bas, minuscule et de dos, le VRAI Ren, valise à la main, lève la tête. Plan large vertigineux.", 'REN', 'or_', "Le Ren de l'écran et le vrai ont le même visage, mais l'un est une légende et l'autre un homme fatigué. Laisse le haut et le bas de l'écran vides : j'ajoute les textes. Soigne le Ren de l'écran : il resservira.", [M], ['02'])
im('04', 'Juste_Ren', "même hall. La voyageuse s'INCLINE très bas devant Ren, et derrière elle une dizaine de voyageurs font pareil, comme une vague. Ren, très gêné, lève les deux mains ouvertes. Sofia, à côté, se retient de rire. Plan moyen large.", 'REN SOFIA VOYAGEUSE', 'or_', "Tous les voyageurs s'inclinent vers Ren, dans le même sens. Visages dessinés.", [M], ['02'])
# --- ACTE 1
im('06', 'Huit_blazers_marine', "une salle de réunion moderne à TOKYO, blanche et parfaitement rangée. HUIT employés japonais, hommes et femmes, debout en cercle, portent tous le MÊME blazer MARINE et la MÊME chemise GRISE. Le chef d'équipe s'incline devant Ren et Sofia, qui viennent d'entrer, stupéfaits. Plan large.", 'REN SOFIA CHEF HARUTO', 'froid', "Visages tous différents et bien dessinés. Haruto est au fond du cercle. Soigne la salle et ces huit personnes : elles resserviront.", [M])
im('07', 'Dix_secondes', "même salle. Les huit employés en blazer marine, debout en cercle, ont tous les YEUX FERMÉS, immobiles, le menton levé. Au premier plan, Ren et Sofia se jettent un regard en coin, très mal à l'aise. Scène comique. Plan moyen.", 'REN SOFIA CHEF', 'froid', "Seuls Ren et Sofia ont les yeux ouverts.", [M], ['06'])
im('08', 'Le_verre_d_eau', "même salle. Les huit employés lèvent chacun un VERRE D'EAU exactement au même moment et à la même hauteur, le petit doigt pareil. Ren, au premier plan de trois quarts dos, les regarde, bouche entrouverte. Plan moyen large.", 'REN CHEF HARUTO', 'froid', "Les huit gestes sont identiques. Haruto boit comme les autres, le regard vide.", [M], ['06'])
im('09', 'Page_quarante', "gros plan : deux mains (manches marine, poignets de chemise gris) tiennent ouvert un beau LIVRE BLANC à tranche DORÉE. Sur la page de droite, un seul dessin au trait doré : un VERRE D'EAU sur une table. La page de gauche est blanche.", '', 'froid', "Aucun visage. Aucune ligne d'écriture sur les pages. Soigne le livre : il resservira souvent. Sa couverture blanche porte un simple cercle doré.", [M])
im('11', 'Haruto_leve_la_main', "même salle. Haruto, au fond du cercle, lève la main À MOITIÉ, à hauteur de la poitrine, puis hésite : sourire FIGÉ, yeux cernés, une goutte de sueur. Ses voisins, flous, regardent droit devant eux. Plan rapproché.", 'HARUTO', 'froid', "Haruto est seul net. Soigne Haruto : il resservira.", [M], ['06'])
im('12', 'Zero_probleme', "même salle. Le chef d'équipe, rayonnant de fierté, montre de la main ouverte un grand TABLEAU BLANC où des cartes identiques sont alignées au millimètre. Sofia s'en approche, les sourcils froncés, méfiante. Plan moyen.", 'SOFIA CHEF', 'froid', "Cartes vierges, toutes de la même couleur. Laisse le haut du tableau vide.", [M], ['06'])
im('13', 'Dans_le_couloir', "un COULOIR de bureaux blanc et désert. Haruto, essoufflé d'avoir couru, un dossier serré contre la poitrine, baisse les yeux devant Ren et Sofia, qui se sont retournés. Plan moyen.", 'REN SOFIA HARUTO', 'froid', "Exactement trois personnes.", [M], ['11'])
im('14', 'La_cliente', "une minuscule BOUTIQUE DE FLEURS débordante de couleurs. Derrière le comptoir, Madame Hayashi, devant un mur couvert de dizaines de PETITS PAPIERS punaisés, regarde avec étonnement Haruto, Ren et Sofia, sur le seuil, la porte encore ouverte. Plan moyen large.", 'REN SOFIA HARUTO HAYASHI', 'fleur', "Les papiers portent seulement des gribouillis illisibles. Soigne la boutique et Madame Hayashi : elles resserviront.", [M], ['11'])
im('15', 'Trois_cent_quarante_bouquets', "même boutique. Madame Hayashi appuie sur le vieil ORDINATEUR du comptoir et montre de l'autre main le mur de papiers à Haruto, penché, qui découvre le problème. Sofia, à côté, observe les DOIGTS TACHÉS D'ENCRE de la fleuriste. Plan rapproché.", 'SOFIA HARUTO HAYASHI', 'fleur', "Écran d'ordinateur sans texte. Exactement trois personnes.", [M], ['14'])
im('16', 'Une_heure_peut_etre_deux', "même boutique. Haruto, À GENOUX devant l'ordinateur du comptoir, les mains sur le clavier, vient de comprendre : yeux grands ouverts, sourire incrédule, pour la première fois VIVANT. Derrière lui, Madame Hayashi, une main sur la bouche. Plan rapproché.", 'HARUTO HAYASHI', 'fleur', "Exactement deux personnes. Écran sans texte.", [M], ['14'])
im('17', 'C_est_a_quelle_page', "dans la RUE, devant la vitrine fleurie. Haruto s'incline un peu devant Ren, une fleur ORANGE à la main, et le regarde avec une vraie question dans les yeux. Ren, troublé, pose la main sur son épaule. Sofia est un peu en retrait. Plan moyen.", 'REN SOFIA HARUTO', 'fleur', "Exactement trois personnes. Enseigne sans texte. Soigne la vitrine : elle resservira.", [M], ['14'])
im('18', 'Son_reflet_dore', "gros plan sur Ren devant la vitrine, saisi, le regard baissé. Dans la VITRE derrière lui, son REFLET n'est pas lui : c'est le Ren de légende, bras croisés, fier, entouré d'une lueur DORÉE. Plan rapproché.", 'REN', 'fleur', "Ren et son reflet ont des expressions opposées. Aucune autre personne.", [M], ['17', '03'])
# --- ACTE 2
im('19', 'Le_portail', "une RUELLE calme bordée de murs en bois. Ren et Sofia, avec leurs valises, s'arrêtent devant le petit PORTAIL en bois du jardin d'Okabe. Des feuilles d'érable ROUGES passent par-dessus le mur. Ren sourit un peu. Plan moyen large.", 'REN SOFIA', 'jardin', "Le portail est celui de la planche des décors, mais par beau temps, sans pluie. Exactement deux personnes.", [M, D])
im('20', 'Tu_es_en_retard', "le portail coulisse : Okabe, une vieille THÉIÈRE à la main, regarde Ren avec un faux air de reproche. Ren et Sofia, de trois quarts dos au premier plan. Derrière Okabe, le jardin d'automne. Plan moyen.", 'REN SOFIA OKABE', 'jardin', "Exactement trois personnes.", [M, D], ['19'])
im('21', 'C_est_vous_le_maitre', "à l'entrée du jardin, Okabe, la théière à la main, se penche vers Sofia, les yeux MALICIEUX et ravis. Sofia sourit, surprise et flattée. Plan rapproché à deux.", 'SOFIA OKABE', 'jardin', "Exactement deux personnes.", [M, D], ['20'])
im('22', 'Tu_croyais_etre_le_seul', "le JARDIN D'OKABE en automne, un grand ÉRABLE ROUGE, des feuilles qui tombent. Autour d'une TABLE BASSE en bois posée sur la terrasse, Awa, Kenji, Ingrid et Tiago, assis par terre avec des tasses, tournent la tête vers nous. Un COUSSIN VIDE les attend au premier plan. Okabe, debout à gauche, les présente d'une main. Plan large.", 'OKABE AWA KENJI INGRID TIAGO', 'jardin', "Exactement cinq personnes, toutes autour de la table ou à côté. De gauche à droite autour de la table : Awa, Kenji, Ingrid, Tiago. C'est l'image la plus importante de l'épisode : soigne le jardin, la table et les quatre maîtres.", [M, D])
im('23', 'Awa', "même terrasse. Awa, assise très droite, pose sa tasse déjà VIDE sur la table et regarde droit vers nous, franche et directe. Plan rapproché, angle héroïque.", 'AWA', 'jardin', "Awa est seule nette. Laisse de la place vide à droite : j'ajoute son nom.", [M], ['22'])
im('24', 'Kenji', "même terrasse. Kenji SOULÈVE sa casquette d'une main pour saluer, l'œil malicieux, le sourire en coin. Plan rapproché, angle héroïque.", 'KENJI', 'jardin', "Kenji est seul net. Laisse de la place vide à gauche.", [M], ['22'])
im('25', 'Ingrid', "même terrasse. Ingrid, assise en tailleur, ses BOTTES JAUNES bien visibles, rit en levant les deux mains comme pour raconter une histoire. Plan moyen rapproché.", 'INGRID', 'jardin', "Ingrid est seule nette. Laisse de la place vide à droite.", [M], ['22'])
im('26', 'Tiago', "même terrasse. Tiago, appuyé sur un coude, détendu, lève sa tasse vers nous avec un grand sourire. Plan rapproché.", 'TIAGO', 'jardin', "Tiago est seul net. Laisse de la place vide à gauche.", [M], ['22'])
im('27', 'Qui_est_cet_homme', "même terrasse. Okabe pose le LIVRE BLANC à tranche dorée au milieu de la table ; les tasses tremblent, des feuilles rouges se soulèvent. Ren, assis très droit sur le coussin, fixe le livre. Plan moyen, le livre au centre.", 'REN OKABE', 'jardin', "On devine les autres aux bords du cadre, flous. Couverture avec un simple cercle doré, sans texte.", [M], ['22', '09'])
im('28', 'C_est_moi', "même terrasse. Ren, de face, penaud, devant le livre fermé d'où sort une légère lueur DORÉE. De chaque côté, de profil et flous au premier plan, les quatre maîtres l'observent. Plan rapproché sur Ren.", 'REN AWA KENJI INGRID TIAGO', 'jardin', "Ren est seul net. Exactement cinq personnes.", [M], ['22', '27'])
im('30', 'Quatre_livres', "la table basse vue de haut, en plongée : autour, Awa, Ingrid, Tiago et Kenji posent chacun leur exemplaire du MÊME livre blanc et or, tous abîmés autrement : un taché de café, un couvert de gribouillis d'enfants et de MOUSTACHES dessinées, un hérissé de post-it, un aux coins usés par l'eau. Ren les regarde, entre honte et envie de rire. Plan large en plongée.", 'REN AWA KENJI INGRID TIAGO', 'jardin', "Exactement cinq personnes et quatre livres. Aucun texte sur les couvertures.", [M], ['22', '23', '27'])
im('31', 'Il_n_y_a_personne', "même terrasse. Sofia, le livre blanc ouvert dans les mains, a cessé de tourner les pages : elle lève vers Ren un regard BLESSÉ. Ren, au second plan, baisse la tête. Plan rapproché.", 'REN SOFIA', 'jardin', "Exactement deux personnes nettes. Pages du livre sans texte.", [M], ['22', '27'])
im('32a', 'VS_Ren_fond_vert', "Ren, en pied jusqu'aux genoux, tourné de trois quarts vers la DROITE, fatigué mais debout, poings à demi fermés, mèches sur le front, le regard inquiet.", 'REN', 'froid', "FOND VERT UNI #00FF00, sans dégradé ni ombre : le personnage sera découpé. Aucun vert sur lui.", [M])
im('32b', 'VS_Takeda_fond_vert', "le REN DE LÉGENDE de l'affiche, jusqu'aux genoux, tourné de trois quarts vers la GAUCHE, bras CROISÉS, menton levé, sourire froid et parfait, blazer impeccable, reflets DORÉS sur les contours.", 'REN', 'or_', "FOND VERT UNI #00FF00, sans dégradé, sans ombre et sans halo autour de lui : le personnage sera découpé.", [M], ['03'])
im('33', 'Qui_l_a_arrose', "même terrasse. Gros plan sur Okabe qui verse le THÉ dans une tasse brune, les yeux baissés vers le filet de thé, calme. Il ne regarde personne. Le livre blanc est posé à côté.", 'OKABE', 'jardin', "Okabe est seul.", [M, D], ['22'])
# --- ACTE 3
im('34', 'Lyon_le_soir', "à LYON, le soir, un grand BUREAU VITRÉ élégant au dernier étage : boiseries claires, étagères de livres, la ville et ses deux fleuves dorés au loin. Clara accueille Ren, la main tendue vers un fauteuil, chaleureuse. Ren, son sac à l'épaule, un vieux CARNET brun sous le bras, sourit poliment. Plan moyen large.", 'REN CLARA', 'lyon', "Exactement deux personnes. Soigne le bureau, Clara et le carnet brun usé : ils resserviront.", [M])
im('35', 'L_ascenseur', "même bureau. Clara, debout devant la baie vitrée, la ville derrière elle, touche son stylo doré sans y penser, le regard PERDU. Dans la vitre, son REFLET est plus jeune et épuisé. Plan rapproché.", 'CLARA', 'lyon', "Clara est seule avec son reflet.", [M], ['34'])
im('36', 'Trois_vies', "même bureau. Gros plan sur Ren, TOUCHÉ, les yeux brillants, qui regarde la ville. La nuit tombe ; des centaines de fenêtres allumées se reflètent sur son visage. Gros plan.", 'REN', 'lyon', "Ren est seul. Laisse la moitié droite sombre et vide : j'ajoute une carte lumineuse.", [M], ['34'])
im('37', 'Pretez_moi_vos_notes', "même bureau. Clara tend une main ouverte vers le vieux CARNET brun que Ren tient contre lui. Elle est sincère et pleine d'espoir ; il hésite. Plan rapproché, le carnet au centre.", 'REN CLARA', 'lyon', "Exactement deux personnes. Distance de travail entre eux.", [M], ['34'])
im('39', 'Le_carnet_change_de_mains', "même bureau, le soir. TRÈS GROS PLAN sur le vieux CARNET brun, au centre : à gauche, DEUX mains d'homme (manches de blazer MARINE, poignets de chemise GRIS) le tendent ; à droite, DEUX mains de femme (manches IVOIRE) le reçoivent. Une lampe dorée éclaire le cuir usé. Derrière, seulement le bureau en bois et la fenêtre, très flous.", '', 'lyon', "AUCUN visage, AUCUN corps, aucune silhouette à l'arrière-plan : seulement quatre mains et quatre avant-bras, qui entrent par la gauche et par la droite. Le carnet est celui de l'image 37.", ['ref-planche-maitres.jpg'], ['37'])
im('40', 'Page_quatorze', "très gros plan : la main de Ren (manche marine, poignet gris) SIGNE au bas d'une feuille avec un stylo DORÉ. La pile de feuilles est épaisse et la toute dernière page est encore CORNÉE, jamais ouverte. Une petite valise prête, floue, au fond.", '', 'lyon', "Aucun visage. Feuilles avec seulement de fines lignes grises illisibles.", [M], ['34'])
im('41', 'Tu_ne_l_as_pas_lue', "retour sur la terrasse d'Okabe. Sofia, assise, le livre blanc FERMÉ sur les genoux, une feuille d'érable rouge posée dessus, fixe Ren avec gravité. Ren, à côté d'elle, détourne les yeux. Plan moyen rapproché.", 'REN SOFIA', 'jardin', "Exactement deux personnes.", [M], ['22', '31'])
im('42', 'Daichi_au_telephone', "le petit BUREAU DES COACHS, un jour de PLUIE. Daichi, seul, le téléphone à l'oreille, regarde par la fenêtre, lucide et un peu triste. Sur son bureau, le livre blanc et or est posé À L'ENVERS sous une tasse, comme un dessous de verre. Plan moyen.", 'DAICHI', 'pluie', "Daichi est seul. Gouttes sur la vitre. Papiers et post-it sans texte.", [D], ['09'])
# --- ACTE 4
im('43', 'Deja_rentre', "le grand HALL DE MARBRE de la Tour. Un homme de DOS, blazer MARINE, avance vers l'accueil, à contre-jour : ses cheveux sont noyés dans la lumière, on dirait Ren. La réceptionniste se lève de son comptoir, étonnée. Plan large.", 'RECEP', 'tour', "L'homme est de dos, en silhouette, la couleur de ses cheveux ne se voit pas. Exactement deux personnes.", [D])
im('44', 'Niveau_trois', "même hall. L'homme s'est retourné : c'est LÉO, très raide, menton levé, le livre blanc sous le bras, ses manches trop longues sur les mains. Scène comique. Plan moyen, de face.", 'LEO', 'tour', "Léo est seul net. Soigne Léo : il resservira souvent.", [M, D], ['43'])
im('45', 'Le_plus_gros_client', "l'OPEN SPACE de la Tour. Hélène, debout, une LETTRE à la main, l'air las, fait face à Jo, Yuki, Marco, Kevin et Nadia. Plan moyen large.", 'HELENE JO YUKI MARCO KEVIN NADIA', 'tour', "Exactement six personnes, les cinq autres tournées vers Hélène. Lettre sans texte lisible.", [E, D])
im('46', 'Un_tiers', "même open space. Yuki, Marco, Jo, Kevin, Nadia et Hélène, debout en CERCLE, regardent la LETTRE posée au centre sur un tabouret. Yuki est inquiète, Marco croise les bras, Jo se gratte la nuque. Légère plongée.", 'YUKI MARCO JO KEVIN NADIA HELENE', 'tour', "Exactement six personnes, toutes tournées vers le centre.", [E], ['45'])
im('47', 'On_se_montre_comme_on_est', "même open space. Kevin se DÉCIDE : il remonte ses lunettes, calme, un petit sourire inquiet. Nadia, à côté de lui, le regarde. Plan rapproché à deux.", 'KEVIN NADIA', 'tour', "Exactement deux personnes nettes.", [E], ['45'])
im('48', 'Il_fait_Ren', "même open space. Au milieu des bureaux, Léo, seul, debout, BRAS CROISÉS et YEUX FERMÉS, le front crispé d'effort, un verre d'eau posé à côté de lui. Au premier plan, cachés derrière une plante, Nadia et Kevin l'observent. Scène comique. Plan moyen large.", 'LEO NADIA KEVIN', 'tour', "Exactement trois personnes.", [M, E], ['44', '45'])
im('49', 'Page_trois', "même open space. Léo lit son livre à voix haute, un doigt en l'air. Nadia, le carnet ouvert, le crayon prêt, lui pose une question très sérieuse. Derrière elle, Marco, amusé, porte un plateau de cafés. Plan moyen.", 'LEO NADIA MARCO', 'tour', "Exactement trois personnes. Livre sans texte.", [M, E], ['44', '45'])
im('50', 'On_a_le_droit', "même open space, devant le TABLEAU KANBAN blanc : CINQ colonnes, des post-it de couleur. Yuki, tranquille et fière, le montre ; Léo, un doigt levé pour compter les colonnes, s'est arrêté, sincèrement ÉMERVEILLÉ. Plan moyen.", 'LEO YUKI', 'tour', "Exactement deux personnes et cinq colonnes. Post-it vierges, aucun titre.", [M, E, D], ['44'])
im('51', 'Cent_douze_defauts', "Marco, à son bureau, STYLO ROUGE en main, le livre blanc ouvert devant lui couvert de marques rouges, éclate d'indignation, hilare et scandalisé. Plan rapproché.", 'MARCO', 'tour', "Marco est seul net. Marques rouges abstraites : des traits et des croix, aucune lettre.", [E], ['45', '09'])
im('52', 'Ca_rit', "même open space. Le point du matin : Kevin, Yuki, Jo, Marco et Nadia, debout en demi-cercle devant le tableau, ÉCLATENT DE RIRE. À l'écart à droite, Léo, le livre sous le bras, prend des notes, et il a l'air d'avoir ENVIE de rire aussi. Plan large.", 'KEVIN YUKI JO MARCO NADIA LEO', 'tour', "Exactement six personnes.", [M, E], ['44', '45'])
im('53', 'Reste_calme', "un COULOIR vide de la Tour. Léo, seul, le FRONT contre le mur, les yeux serrés, ses manches trop longues froissées dans ses POINGS. Le livre est tombé à ses pieds. Plan moyen rapproché, de profil.", 'LEO', 'tour', "Léo est seul. Émotion sincère, pas comique.", [M], ['44'])
# --- ACTE 5
im('54', 'Une_semaine', "la NUIT, le jardin d'Okabe, des lanternes allumées. Ren, debout, agité, le téléphone à la main, parle vite. Okabe, assis sur la terrasse, l'écoute sans bouger. Plan moyen large.", 'REN OKABE', 'nuit', "Exactement deux personnes. Écran du téléphone sans texte. Soigne le jardin de nuit : il resservira.", [M, D], ['22'])
im('55', 'Ce_qui_est_casse', "même nuit. Gros plan sur Okabe, grave et tendre, éclairé par une LANTERNE posée entre lui et Ren. Au premier plan, flou, le profil de Ren, qui s'est tu.", 'REN OKABE', 'nuit', "Okabe est seul net.", [M], ['54'])
im('56', 'Tu_regardes', "même nuit. Okabe, debout, désigne d'un geste ample Awa, Kenji, Ingrid et Tiago, debout sous l'ÉRABLE ROUGE éclairé par les lanternes. Ren, de dos au premier plan, les regarde. Plan large, épique.", 'REN OKABE AWA KENJI INGRID TIAGO', 'nuit', "Exactement six personnes. Les quatre maîtres sont côte à côte, tournés vers Ren.", [M], ['54', '22', '23'])
im('57', 'Laisse_ton_feutre', "même nuit. Awa met un gros SAC de voyage sur son épaule et passe devant Ren sans s'arrêter, un sourire en coin. Ren, pris de court, tient un FEUTRE à la main. Plan moyen.", 'REN AWA', 'nuit', "Exactement deux personnes.", [M], ['54', '23'])
im('58', 'Vous_n_avez_rien_vu', "même nuit, la terrasse. La main d'Okabe TREMBLE sur l'anse de la théière. Sofia, seule à côté de lui, pose doucement sa main sur la théière pour la lui prendre, le regard inquiet. Okabe lui sourit. Plan rapproché.", 'SOFIA OKABE', 'nuit', "Exactement deux personnes. Mains très soignées. Du thé renversé sur le bois.", [M, D], ['54'])
im('59', 'C_est_un_debut', "même nuit, la terrasse sous la LUNE. Ren, assis en tailleur, ouvre un CARNET NEUF à la première page toute BLANCHE, le crayon suspendu. Il sourit un peu. Plan rapproché, de trois quarts.", 'REN', 'nuit', "Ren est seul. La page est entièrement blanche.", [M], ['54'])
# --- ÉPILOGUE
im('60', 'J_ai_compte_les_sourires', "la Tour, le SOIR. Devant un grand écran mural ÉTEINT, Léo, malheureux, le doigt sur le bouton d'une télécommande, se tourne vers l'équipe qui attend : Kevin, Nadia, Yuki, Jo et Marco. Plan moyen large.", 'LEO KEVIN NADIA YUKI JO MARCO', 'ecran', "Exactement six personnes. Écran noir et vide. Soigne l'écran : il resservira.", [M, E, D], ['44', '45'])
im('61', 'Quarante_et_un', "même salle. L'équipe de DOS, en rang, face au grand écran qui vient de s'allumer, entièrement ROUGE et vide. Leurs silhouettes se découpent sur la lumière rouge. Plan large.", 'KEVIN NADIA YUKI JO MARCO', 'ecran', "Exactement cinq personnes, toutes de dos. L'écran est un aplat rouge sans rien dessus : j'ajoute le chiffre.", [E], ['60'])
im('62', 'On_vous_a_rate', "même salle. Au premier plan, Kevin, le téléphone à l'oreille, pince-sans-rire. Au fond, Léo s'est assis PAR TERRE, seul, sous l'écran rouge, la tête basse, le livre à côté de lui. Plan moyen, grande profondeur.", 'KEVIN LEO', 'ecran', "Exactement deux personnes.", [M, E], ['61', '44'])
im('64', 'Le_kit_de_Dakar', "l'INSTITUT LUMEN, la nuit : le bureau vitré de Clara, un mur entier couvert de LETTRES et de cartes de remerciement. Clara les regarde, sincèrement émue. Son assistant entre, un gros CARTON dans les bras. Plan moyen large.", 'CLARA ASSIST', 'lumen', "Exactement deux personnes. Lettres et carton sans texte.", [M], ['34'])

# --- NOUVEAU FORMAT (images 45 et suivantes) : la scène dès la première ligne, le lieu, la place de chacun, les absents.
TOUR = "Ce n'est PAS le Japon : aucun jardin, aucun érable, aucune maison en bois."
OPEN = "l'OPEN SPACE de la Tour, comme sur ton image 45 : grandes vitres, bureaux, tableau blanc avec des post-it. Lumière d'automne claire. " + TOUR
NUIT = "la terrasse en bois et le JARDIN JAPONAIS d'Okabe, LA NUIT, comme sur ton image 54 : lanternes orange, érable rouge, lune, ciel bleu nuit."
ECRAN = "une salle de la Tour, LE SOIR, comme sur ton image 60 : pièce sombre, grand ÉCRAN au mur, ville de nuit derrière les vitres. " + TOUR
AT, AN = "Ren, Sofia, Daichi et Okabe ne sont PAS dans cette image.", "Léo, Clara et l'équipe de la Tour ne sont PAS dans cette image."
N = {}
def nv(n, une, lieu, places, absents, fin, refs, modele=()): N[n] = dict(une=une, lieu=lieu, places=places, absents=absents, fin=fin, refs=refs, modele=modele)
nv('45', "dans un bureau moderne, une femme aux cheveux auburn tient une LETTRE et parle à cinq collègues debout face à elle.",
   "l'OPEN SPACE de la planche des décors (case « L'OPEN SPACE ») : grandes vitres, bureaux, tableau blanc avec des post-it. Lumière d'automne claire. " + TOUR,
   [("À gauche, debout, l'air lasse, la lettre à la main", 'HELENE'), ("À droite, debout, tous tournés vers Hélène, inquiets", 'JO YUKI MARCO KEVIN NADIA')],
   AT, "Exactement six personnes. Plan moyen large. Aucune écriture lisible sur la lettre.", [E, D])
nv('46', "six collègues debout en CERCLE dans un bureau regardent une LETTRE posée sur un tabouret, au centre.", OPEN,
   [("En cercle autour du tabouret, tous tournés vers la lettre. Yuki est inquiète, Marco croise les bras, Jo se gratte la nuque", 'YUKI MARCO JO KEVIN NADIA HELENE')],
   AT, "Exactement six personnes. Vue légèrement de haut. La lettre est seule sur le tabouret, sans écriture lisible.", [E], ['45'])
nv('47', "gros plan sur un jeune homme à lunettes RONDES qui vient de prendre une décision, et une jeune femme à côté de lui qui le regarde.", OPEN,
   [("Au centre, de face, calme, il remonte ses lunettes d'un doigt, petit sourire inquiet", 'KEVIN'), ("À droite, tournée vers lui, attentive", 'NADIA')],
   AT, "Exactement deux personnes. Plan rapproché, le bureau est flou derrière eux.", [E], ['45'])
nv('48', "scène COMIQUE : un jeune homme ROUX, seul au milieu d'un bureau, BRAS CROISÉS et YEUX FERMÉS, essaie d'avoir l'air d'un sage ; deux collègues l'espionnent derrière une plante verte.", OPEN,
   [("Au centre, debout, le front crispé d'effort, un verre d'eau posé sur un bureau à côté de lui", 'LEO'), ("Au premier plan à gauche, accroupis derrière la plante, perplexes", 'NADIA KEVIN')],
   AT, "Exactement trois personnes. Plan moyen large.", [M, E], ['44', '45'])
nv('49', "un jeune homme ROUX lit à voix haute un LIVRE BLANC, un doigt en l'air, devant une jeune femme qui prend des notes.", OPEN,
   [("À gauche, très sérieux, le livre ouvert dans une main, l'index levé", 'LEO'), ("Au milieu, face à lui, le carnet ouvert et le crayon prêt, elle lui pose une question", 'NADIA'), ("À droite, derrière Nadia, amusé, il porte un PLATEAU avec des gobelets de café", 'MARCO')],
   AT, "Exactement trois personnes. Plan moyen. Aucune écriture lisible dans le livre.", [M, E], ['44', '45'])
nv('50', "une jeune femme en sweat VERT montre un TABLEAU BLANC à cinq colonnes à un jeune homme ROUX émerveillé.",
   "devant le TABLEAU KANBAN de la planche des décors : CINQ colonnes et des post-it de couleur, tous vierges. Bureau clair, grandes vitres. " + TOUR,
   [("À gauche du tableau, tranquille et fière, la main ouverte vers les colonnes", 'YUKI'), ("À droite, un doigt levé pour compter les colonnes, il s'est arrêté, les yeux grands ouverts d'admiration", 'LEO')],
   AT, "Exactement deux personnes. Exactement cinq colonnes, sans aucun titre. Plan moyen.", [M, E, D], ['44'])
nv('51', "un homme à barbe grise, un STYLO ROUGE à la main, corrige avec indignation un LIVRE BLANC déjà couvert de marques rouges.", OPEN,
   [("Assis à son bureau, de face, hilare et scandalisé, la bouche ouverte, le livre ouvert devant lui", 'MARCO')],
   AT, "Marco est SEUL. Plan rapproché. Le livre a une tranche DORÉE. Les marques rouges sont des traits, des croix et des cercles, aucune lettre.", [E], ['45'])
nv('52', "cinq collègues debout devant un tableau ÉCLATENT DE RIRE ; à l'écart, un jeune homme ROUX prend des notes et a très envie de rire aussi.", OPEN,
   [("À gauche et au centre, en demi-cercle devant le tableau, tous en train de rire", 'KEVIN YUKI JO MARCO NADIA'), ("À droite, à trois pas du groupe, le livre sous le bras, il écrit dans un petit carnet et retient un sourire", 'LEO')],
   AT, "Exactement six personnes. Plan large.", [M, E], ['44', '45'])
nv('53', "un jeune homme ROUX, seul dans un couloir vide, appuie son FRONT contre le mur et serre les poings.",
   "un COULOIR de bureau vide et gris, portes fermées, lumière froide au plafond. " + TOUR,
   [("De profil, les yeux serrés, ses manches trop longues froissées dans ses poings ; son livre blanc est tombé à ses pieds", 'LEO')],
   AT, "Léo est SEUL. Émotion sincère et triste, pas comique. Plan moyen rapproché.", [M], ['44'])
nv('54', "la NUIT, dans un jardin japonais, un homme en blazer marine, debout et agité, un téléphone à la main, parle à un vieux maître assis et calme.",
   "la terrasse en bois et le JARDIN d'Okabe, comme sur ton image 22, mais LA NUIT : lanternes orange allumées, érable rouge, lune, ciel bleu nuit.",
   [("À droite, debout sur la terrasse, tendu, une main ouverte, le téléphone dans l'autre", 'REN'), ("À gauche, assis en tailleur sur un coussin, immobile, il l'écoute", 'OKABE')],
   "Sofia et les quatre maîtres ne sont PAS dans cette image.", "Exactement deux personnes. Plan moyen large. Écran du téléphone noir. Soigne ce jardin de nuit : il servira de modèle aux images suivantes.", [M], ['22'])
nv('55', "gros plan, la NUIT, sur le visage grave et tendre d'un vieux maître japonais éclairé par une LANTERNE.", NUIT,
   [("Au centre, de face, éclairé par la lanterne posée devant lui", 'OKABE'), ("Au premier plan à droite, flou, de profil, silencieux, la tête un peu baissée", 'REN')],
   AN, "Exactement deux personnes. Gros plan. Seul Okabe est net.", [M], ['54'])
nv('56', "la NUIT, un vieux maître japonais présente d'un grand geste quatre personnes debout côte à côte sous un ÉRABLE ROUGE, éclairées par des lanternes.", NUIT,
   [("À gauche, debout, le bras tendu vers les quatre maîtres", 'OKABE'), ("Au fond, sous l'érable, de gauche à droite, debout, tournés vers Ren", 'AWA KENJI INGRID TIAGO'), ("Au premier plan, au centre, de DOS, il les regarde", 'REN')],
   "Sofia, Léo et Clara ne sont PAS dans cette image.", "Exactement six personnes. Plan large, épique.", [M], ['54', '22', '23'])
nv('57', "la NUIT, une infirmière au FOULARD JAUNE, un gros SAC de voyage sur l'épaule, passe devant un homme surpris qui tient un FEUTRE.", NUIT,
   [("À gauche, en marche, sans s'arrêter, un sourire en coin, le sac sur l'épaule", 'AWA'), ("À droite, immobile, pris de court, un gros feutre noir à la main", 'REN')],
   AN, "Exactement deux personnes. Plan moyen.", [M], ['54', '23'])
nv('58', "la NUIT, la main d'un vieux maître TREMBLE sur une théière ; une femme pose doucement sa main sur la théière pour la lui prendre.", NUIT,
   [("À gauche, assis devant la table basse, la main sur l'anse de la théière en fonte ; il sourit à Sofia pour la rassurer", 'OKABE'), ("À droite, agenouillée près de lui, le regard inquiet, une main sur la théière", 'SOFIA')],
   "Ren, Léo et Clara ne sont PAS dans cette image.", "Exactement deux personnes et une seule théière. Plan rapproché. Un peu de thé renversé sur le bois. Mains très soignées.", [M], ['54'])
nv('59', "la NUIT, sous la lune, un homme assis sur une terrasse en bois ouvre un CARNET NEUF à la première page toute BLANCHE.", NUIT,
   [("Assis en tailleur, de trois quarts, le crayon suspendu au-dessus de la page, un petit sourire", 'REN')],
   AN, "Ren est SEUL. Plan rapproché. La page est entièrement blanche.", [M], ['54'])
nv('60', "le SOIR, un jeune homme ROUX, malheureux, une télécommande à la main, se tourne vers cinq collègues devant un grand ÉCRAN ÉTEINT.",
   "l'open space de la planche des décors (case « LE GRAND ÉCRAN »), LE SOIR : pièce sombre, un très grand écran NOIR et vide au mur, ville de nuit derrière les vitres. " + TOUR,
   [("À gauche, à côté de l'écran, le doigt sur le bouton, l'air désolé", 'LEO'), ("À droite, debout, ils attendent, tendus", 'KEVIN NADIA YUKI JO MARCO')],
   AT, "Exactement six personnes. Plan moyen large. Soigne l'écran : il servira de modèle.", [M, E, D], ['44'])
nv('61', "cinq personnes vues de DOS, en rang, face à un immense écran entièrement ROUGE qui éclaire la pièce.", ECRAN,
   [("De gauche à droite, tous de dos, silhouettes découpées par la lumière rouge", 'KEVIN NADIA YUKI JO MARCO')],
   "Léo, Ren et Sofia ne sont PAS dans cette image.", "Exactement cinq personnes, aucun visage visible. Plan large. L'écran est un aplat ROUGE uni, sans rien dessus : j'ajoute le chiffre.", [E], ['60'])
nv('62', "au premier plan, un jeune homme à lunettes RONDES téléphone ; loin derrière lui, un jeune homme ROUX est assis PAR TERRE, seul, sous un écran rouge.", ECRAN + " L'écran est un aplat ROUGE uni, vide.",
   [("Au premier plan à gauche, le téléphone à l'oreille, pince-sans-rire", 'KEVIN'), ("Au fond à droite, assis par terre contre le mur, la tête basse, le livre à côté de lui", 'LEO')],
   AT, "Exactement deux personnes. Plan moyen, grande profondeur.", [M, E], ['60', '44'])
nv('64', "la NUIT, une femme blonde en tailleur IVOIRE regarde avec émotion un mur entier de LETTRES de remerciement ; un assistant entre, un CARTON dans les bras.",
   "le grand bureau vitré de Clara à Lyon, comme sur ton image 34, mais LA NUIT : ville allumée derrière les vitres, lampe dorée, un mur couvert de lettres et de cartes.",
   [("Au centre, de trois quarts, une main posée près des lettres, sincèrement émue", 'CLARA'), ("À droite, sur le seuil, un gros carton fermé dans les bras", 'ASSIST')],
   "Ren, Sofia et Léo ne sont PAS dans cette image.", "Exactement deux personnes. Plan moyen large. Lettres et carton sans écriture lisible.", [M], ['34'])

def nouveau(d):
    b = f"Dessine UNE SEULE image : {d['une']}\n\nLieu : {d['lieu']}\n"
    for place, ps in d['places']: b += f"\n{place} :\n" + "\n".join("- " + C[q] for q in ps.split()) + "\n"
    pl = "de la planche jointe ; ne recopie ni sa grille" if len(d['refs']) == 1 else "des planches jointes ; ne recopie ni leur grille"
    b += f"\n{d['fin']} {d['absents']} Les visages et les vêtements viennent {pl} ni les légendes."
    if d['modele']: b += (" L'image" if len(d['modele']) == 1 else " Les images") + " " + ", ".join(d["modele"]) + (" sert" if len(d['modele']) == 1 else " servent") + " seulement de modèle pour le lieu et les visages : dessine une NOUVELLE scène."
    b = b.replace("ton image", "l'image jointe")
    return b + "\n\nMains nues et naturelles à cinq doigts. Aucun texte lisible, chiffre ni logo.\nStyle anime shonen japonais des années 1990, traits d'encre nets, aplats de couleur, lumière cinématographique. Format paysage 16:9."
for d in I:
    if d['n'] in N: d.update(refs=N[d['n']]['refs'], modele=N[d['n']]['modele'], neuf=nouveau(N[d['n']]))

out = [f"""# S3E01 « La Méthode Takeda » : prompts des {len(I)} images

1. Ouvre une **nouvelle conversation** pour chaque image et colle un seul bloc.
2. Joins les fichiers indiqués sur la ligne « à joindre ». Trois planches suffisent pour tout l'épisode :
   - **`{M}`** : Ren, Sofia, Okabe, Awa, Kenji, Ingrid, Tiago, Clara, Léo (servira toute la saison) ;
   - **`{E}`** : Yuki, Jo, Kevin, Nadia, Marco, Hélène (déjà connue) ;
   - **`{D}`** : le jardin, le portail, la tasse, le hall, l'open space, le tableau, l'écran, Daichi.
3. Quand c'est indiqué, joins aussi **une ou deux images que tu as déjà générées**. Jamais plus de 5 fichiers.
4. **Suis l'ordre des numéros** : chaque image réutilisée vient toujours avant.

Neuf images servent de modèle à beaucoup d'autres, soigne-les : **02** (l'aéroport), **03** (l'homme de l'affiche), **06** (la salle de Tokyo), **14** (la boutique de fleurs), **22** (le jardin et les quatre maîtres, la plus importante), **34** (le bureau de Lyon), **44** (Léo), **45** (l'open space) et **54** (le jardin la nuit).

**Léo** : son blazer trop grand doit se voir à chaque image : épaules qui tombent, manches jusqu'au milieu des mains.

**Les auras, les jauges, les noms et les compteurs** sont ajoutés au montage. Seuls l'homme de l'affiche (03, 18, 32b) et le livre (28) ont une lueur dorée dessinée.

Les numéros sont ceux des plans. Rien à générer pour : 5 et 63 (fond noir), 10 et 38 (images de la saison 2, épisode 7), 29 (reprend 24, 25 et 26, en coupes rapides). Le plan 32 demande deux images sur fond vert (32a et 32b).
"""]
vus = set()
for d in I:
    for m in d['modele']: assert m in vus, (d['n'], m)
    vus.add(d['n'])
    j = d['refs'] + [f"ton image {m}" for m in d['modele']]; assert len(j) <= 5
    fich = f"{d['n']}_{d['nom']}.png"
    t = f"Génère UNE SEULE image, puis arrête-toi. N'invente pas de suite, pas d'histoire, pas de carton de titre.\n\nScène : {d['scene']}\n"
    pl = 'La planche jointe donne' if len(d['refs']) == 1 else 'Les planches jointes donnent'
    t += f"\n{pl} les personnages, leurs vêtements et les décors de la série."
    if d['modele']: t += (" L'autre image jointe sert" if len(d['modele']) == 1 else " Les autres images jointes servent") + " de modèle pour garder les mêmes visages, le même lieu et les mêmes objets. Ne recopie pas leur composition, dessine la nouvelle scène."
    if d['pers']: t += "\n\nPersonnages :\n" + "\n".join("- " + C[p] for p in d['pers'].split())
    t += f"\n\n{d['fin']} Mains nues et naturelles à cinq doigts. Aucun texte, chiffre ni logo dans l'image. Ne recopie pas les planches, leur grille ni leurs légendes : dessine une seule scène.\nStyle anime shonen japonais des années 1990, traits d'encre nets, aplats de couleur, lumière cinématographique. {d['lum']} Format paysage 16:9."
    t = d.get('neuf', t)
    out.append(f"## Image {d['n']}\n**S3E01 · image {d['n']} · fichier `{fich}` · à joindre : {' + '.join(j)}**\n```\n{t}\n```\n")
open('saison-3/episode-01/s3-episode-01-prompts-images.md', 'w').write('\n'.join(out))
print(len(I), 'images ; fichiers max', max(len(d['refs']) + len(d['modele']) for d in I))
S = open('saison-3/episode-01/s3-episode-01-script.md').read(); pl = {f'{int(x):02d}' for x in re.findall(r'^### Plan (\d+)', S, re.M)}
print('plans sans image :', sorted(pl - {d['n'][:2] for d in I}))

deb = """# S3E01 : les 19 prompts restants (45 à 64), nouveau format

1. Une **nouvelle discussion** dans Gemini pour CHAQUE image (c'est ce qui l'empêche d'inventer une suite).
2. Joins exactement les fichiers de la ligne « à joindre », puis colle le bloc entier.
3. Commence par la **45** : elle sert de modèle à l'open space. Ensuite, soigne la **54** (le jardin la nuit) et la **60** (le grand écran).
4. « Ton image 44 » est la version corrigée, au marbre gris.

Le plan 63 est un fond noir : rien à générer.
"""
R = [o for o in out[1:] if int(re.match(r'## Image (\d+)', o).group(1)) >= 45]
open('saison-3/episode-01/s3-episode-01-prompts-restants.md', 'w').write('\n'.join([deb] + R)); print(len(R), 'restants')
