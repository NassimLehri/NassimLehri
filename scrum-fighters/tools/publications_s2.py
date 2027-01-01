"""Textes de publication YouTube de la saison 2 (épisodes 1 à 7).
Les chapitres et la durée sont calculés sur le montage (numéro de plan -> temps) : relancer quand les voix changent.
Usage : python3 tools/publications_s2.py [numéros d'épisodes]"""
import csv, glob, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/saison-2/'
PL = '« Scrum Fighters – Saison 2 »'
# nom, accroche miniature (conseillée, autre), titre, description, chapitres (plan, texte), question, commentaire, suite, tags, hashtags, shorts
E = {
1: dict(nom='Le rachat', mini=('IL EST REVENU', 'SON MEILLEUR AMI'), titre='Son ancien bourreau travaille pour le nouveau patron',
 desc="""Un an sans nuit blanche. Un an sans Gantt sur les murs. L'équipe de Ren livre toutes les deux semaines et rentre chez elle à dix-huit heures.

Puis un mail arrive : l'entreprise vient d'être vendue au groupe Hegemon. Quatre cents entreprises, une seule promesse : « Rien ne changera. » Lundi, des écrans classent déjà toutes les équipes. Et l'homme qui sort de l'ascenseur, Ren le connaît trop bien.""",
 ch=[(1, 'Un an plus tôt, un homme sans visage'), (3, 'Vingt-six sprints, zéro nuit blanche'), (7, 'Le mail d’Hélène'), (10, '« Rien ne changera »'), (13, 'Le toit, comme quand ça va mal'), (15, 'Lundi, six heures'), (19, 'L’ascenseur s’ouvre'), (24, 'Cent jours pour s’aligner'), (28, 'Vingt-troisièmes sur vingt-trois'), (32, 'Yuki, seule devant son écran'), (36, 'Le meilleur coach du groupe'), (46, 'Une poignée de main'), (51, '« Tu le connais ? »'), (54, 'Post-générique')],
 q='Ton entreprise vient d’être rachetée et on t’annonce que « rien ne changera ». Tu y crois, toi ?',
 com='Un rachat, tu en as déjà vécu un ? Combien de temps a tenu le « rien ne changera » ?',
 tags='rachat d’entreprise, fusion acquisition, classement des équipes, story points, vélocité, open space', h='#rachat #management',
 sh=[('le-retour', 'Vous ne vous attendiez pas à me revoir.', 'VOUS NE VOUS ATTENDIEZ / PAS À ME REVOIR', 19, 22, 'Il avait été suspendu. Il revient par la grande porte, avec un nouveau badge.'),
     ('meilleur-ami', 'C’était mon meilleur ami.', 'C’ÉTAIT MON / MEILLEUR AMI', 49, 51, 'Le nouveau coach lui tend la main devant tout le monde. Ren sait déjà qui il est.')]),
2: dict(nom='L’indice', mini=('ELLE A TRICHÉ', '23E SUR 23'), titre='Notée toutes les heures, son équipe est menacée',
 desc="""Toutes les heures, un écran géant classe les vingt-trois équipes de la Tour. Celle de Ren est dernière. Les trois dernières du trimestre seront « réorganisées ». Tout le monde sait ce que le mot veut dire.

Les autres équipes ont compris l'astuce : il suffit de gonfler les chiffres. Un matin, l'équipe pilote remonte au classement. Elle a pourtant livré exactement la même chose que la semaine d'avant.""",
 ch=[(1, 'Le classement, toutes les heures'), (5, 'Treize points pour une connexion'), (9, 'Les trois dernières équipes'), (12, 'Six semaines'), (15, 'Café noir, sans sucre'), (21, 'Yuki reste tard'), (24, '« On remonte ! »'), (27, 'Sofia et Yuki'), (32, 'Le thermomètre'), (41, 'Compter ce qu’on termine'), (48, 'La revue de sprint'), (54, 'Un seul applaudissement'), (57, 'Le message de Marco'), (59, 'Post-générique')],
 q='Gonfler un peu les chiffres pour sauver son équipe : tu comprends, ou tu refuses ?',
 com='Quel est l’indicateur le plus absurde qu’on t’ait demandé de faire monter au travail ?',
 tags='loi de goodhart, story points, vélocité, indicateurs, kpi, no estimate, limite de travail en cours, kanban', h='#KPI #loideGoodhart',
 sh=[('si-on-coupe', 'Si on coupe, c’est moi qu’on coupe.', 'SI ON COUPE, / C’EST MOI QU’ON COUPE', 27, 29, 'Elle a doublé tous les chiffres, sans rien dire à personne. Pour sauver son équipe.'),
     ('le-thermometre', 'Vous avez juste chauffé le thermomètre.', 'VOUS AVEZ JUSTE CHAUFFÉ / LE THERMOMÈTRE', 33, 36, 'La loi de Goodhart, expliquée avec un thermomètre et deux mains.')]),
3: dict(nom='Le coach', mini=('IL A SIGNÉ', 'ACHETÉ'), titre='20 ans qu’il attend ce poste. L’ennemi le lui offre.',
 desc="""Douze ans plus tôt, Daichi a porté Ren sur son dos jusqu'à une ambulance. Aujourd'hui, il fait passer un examen d'agilité à toute la Tour et affiche les scores au mur.

Kevin est étiqueté « à accompagner ». Ren l'emmène voir le vrai travail, là où les questionnaires ne vont jamais. Pendant ce temps, Marco ne dit rien. Il a reçu une offre : le poste qu'il attend depuis vingt ans. Chez Hegemon.""",
 ch=[(1, 'Il y a douze ans'), (7, 'Prendre le volant du système'), (11, 'Quarante questions, trente minutes'), (15, '« À accompagner »'), (20, 'Aller voir le vrai travail'), (25, 'Quel problème on résout ?'), (29, 'Dix minutes pour écouter'), (31, 'Marco ne dit rien'), (37, 'Deux auras sur le toit'), (44, 'Une place vide au daily'), (46, 'Le stylo'), (51, 'Ce qu’il a laissé'), (57, 'Post-générique')],
 q='On t’offre enfin le poste que tu attends depuis vingt ans, mais chez ceux qui menacent ton équipe. Tu signes ?',
 com='Tu en veux à Marco, ou tu aurais fait pareil ?',
 tags='gemba, lean, double diamant, discovery produit, entretien utilisateur, certification agile, promotion, démission', h='#gemba #productdiscovery',
 sh=[('le-poste', 'Le poste que vous méritez depuis vingt ans.', 'LE POSTE QUE VOUS / MÉRITEZ DEPUIS 20 ANS', 46, 49, 'Vingt ans à entendre « l’année prochaine ». Ce matin-là, on lui tend un stylo.'),
     ('l-obeissance', 'Ton QCM ne mesure pas l’agilité, Daichi. Il mesure l’obéissance.', 'TON QCM MESURE / L’OBÉISSANCE', 39, 41, 'Deux amis, le même vocabulaire, deux idées opposées du travail.')]),
4: dict(nom='ARGUS', mini=('QUI VIRER ?', 'ILS VOIENT TOUT'), titre='Cette IA devait les protéger du burn-out',
 desc="""ARGUS mesure tout : le rythme de frappe, les heures de connexion, le ton des messages, même les pauses café. Sa créatrice a passé dix ans à soigner des burn-out. Pour elle, c'est un bouclier.

Nadia, stagiaire depuis trois jours, a une idée plus simple : demander aux gens comment ils vont. Et une nuit, dans la salle serveurs, Jo découvre à quoi servent vraiment les données.""",
 ch=[(1, 'Ce que les sondes mesurent'), (4, 'Nadia, premier jour'), (7, 'Un bouclier anti-burn-out'), (14, 'Les premières alertes'), (19, 'Deux jours de travail, dix-neuf d’attente'), (24, '« On leur demande »'), (30, 'Le fichier'), (35, 'Marco, à Francfort'), (38, 'Gérard cherche son nom'), (43, 'Une question naïve'), (49, 'Cinq entretiens de plus'), (51, 'La clé USB'), (56, 'Post-générique')],
 q='Une IA qui détecte ton stress avant toi : protection ou surveillance ?',
 com='Tu accepterais qu’une IA mesure ta fatigue au travail ? Même « pour ton bien » ?',
 tags='ia au travail, surveillance au travail, burn-out, intelligence artificielle, chaîne de valeur, value stream mapping, lean, entretien utilisateur, ressources humaines', h='#burnout #IA',
 sh=[('une-liste', 'Ce n’est pas un bouclier. C’est une liste.', 'CE N’EST PAS UN BOUCLIER. / C’EST UNE LISTE', 30, 32, 'Une nuit, dans la salle serveurs, Jo ouvre le mauvais fichier.'),
     ('question-naive', 'Excusez-moi, je suis stagiaire. J’ai une question naïve.', 'J’AI UNE / QUESTION NAÏVE', 43, 45, 'Une salle comble, et personne n’ose parler. Sauf la stagiaire.')]),
5: dict(nom='Le gardien du Gantt', mini=('L’AIDER ?', 'ELLE DIT NON'), titre='L’homme qui l’a détruit est seul sous la pluie',
 desc="""Gérard a humilié Ren, truqué des vidéos, fait pleurer des stagiaires. Ce lundi, c'est lui qu'on humilie, devant tout le comité. Le soir, il est assis sur le toit, sous la pluie, avec un carton.

Ren pourrait se venger. Il pourrait aussi se servir de lui. Pendant ce temps, Sofia doit livrer un tableau de bord en 3D que personne n'a demandé. Elle ouvre trois cents tickets du support pour vérifier, puis elle va voir Daichi.""",
 ch=[(1, 'Un Gantt de trop'), (6, 'Le badge'), (10, 'Un tableau de bord en 3D'), (12, 'Trois cents tickets, une nuit'), (16, 'Sofia entre dans le bureau'), (20, 'Un carton'), (24, 'Le toit, sous la pluie'), (30, 'Le dossier noir'), (35, 'Le tableau qui dit la vérité'), (38, '« L’aider ? »'), (45, 'L’export en un clic'), (48, 'Aux archives'), (51, 'Marco ouvre un fichier'), (54, 'Post-générique')],
 q='L’homme qui t’a fait craquer est seul sous la pluie. Tu lui tends un verre d’eau, ou tu passes ton chemin ?',
 com='Sofia refuse de pardonner à Gérard, Ren veut l’aider. Tu es de quel côté ?',
 tags='gantt, product owner, dire non, arbre d’opportunités, voix du client, support client, pardon, manager toxique, kanban', h='#ProductOwner #managementtoxique',
 sh=[('votre-salaire', 'Hegemon paie votre salaire, Sofia.', 'HEGEMON PAIE / VOTRE SALAIRE', 16, 18, 'Elle vient de dire non. Il lui rappelle qui la paie. Sa réponse tient en une phrase.'),
     ('le-verre-d-eau', 'Vous me rendez mon verre d’eau.', 'VOUS ME RENDEZ / MON VERRE D’EAU', 25, 28, 'Il l’avait humilié devant toute l’entreprise. Ce soir, c’est lui qui est seul sous la pluie.')]),
6: dict(nom='L’alliance', mini=('VENEZ SEUL', 'TOUT S’EFFONDRE'), titre='140 employés se retrouvent sur le toit, la nuit',
 desc="""Dans soixante jours, la Tour sera vendue par lots. L'équipe a des preuves, mais une équipe seule ne pèse rien contre quatre cents entreprises.

Alors Ren pose une affiche dans l'ascenseur : un forum ouvert, sur le toit, sans chef et sans ordre du jour. Il attend vingt personnes. Et c'est Kevin, l'« à accompagner », qui va l'animer.""",
 ch=[(1, 'Une valise dans le hall'), (5, 'Soixante jours'), (7, '« Tu ne m’en veux pas ? »'), (10, 'Un forum ouvert'), (14, 'La carte d’accès de Lina'), (18, 'Douze pages à la main'), (22, 'Vingt-deux heures, sur le toit'), (26, 'L’équipe Phénix parle'), (28, 'La corde'), (32, 'Prévoir sans estimer'), (34, 'Du papier et des ciseaux'), (37, 'Trois, deux, un'), (41, 'Daichi perd son calme'), (48, 'La convocation'), (54, 'Post-générique')],
 q='Tout le monde publie ses vrais chiffres, le même jour, à la même heure. Ton équipe aurait osé ?',
 com='Dans ton entreprise, qui serait venu sur le toit ? Et qui aurait tenu le micro ?',
 tags='forum ouvert, open space technology, andon, toyota, lean, no estimate, prévision par le débit, prototype papier, test utilisateur, intelligence collective', h='#intelligencecollective #lean',
 sh=[('qui-te-portera', 'Le jour où tu tomberas, qui te portera ?', 'LE JOUR OÙ TU TOMBERAS, / QUI TE PORTERA ?', 43, 45, 'Il a la tour, les chiffres et le pouvoir. Une seule question suffit à le faire taire.'),
     ('pas-vingt-trois', 'Ils peuvent réorganiser trois équipes. Pas vingt-trois.', 'TROIS ÉQUIPES. / PAS VINGT-TROIS', 28, 30, 'Cent quarante personnes sur un toit, et une idée que personne n’avait osée.')]),
7: dict(nom='Le visage', final=True, mini=('QUI EST-IL ?', 'TOUT SE VEND'), titre='Il possède 400 entreprises. Personne n’a vu son visage.',
 desc="""« Venez seul, monsieur Takeda. » Ils viennent à dix.

Au dernier étage de la tour noire, une salle blanche, vide, et un homme de dos. Il ne menace pas : il fait une offre. Le nom de Ren sur chaque bureau, dans quatre cents entreprises. La Tour peut encore être sauvée, ou vendue par lots. Et pour la première fois, l'homme sans visage va devoir se retourner.""",
 ch=[(1, 'Ils sont dix'), (5, 'Un homme de dos'), (10, 'L’offre'), (14, '« Tout se vend »'), (17, 'Les preuves'), (21, 'Gérard s’avance'), (24, 'Il se retourne'), (27, 'Il y a trente ans'), (33, 'Un verre d’eau'), (35, 'Daichi quitte le mur'), (38, 'Face à face'), (41, 'Le conseil a délibéré'), (45, 'Six mois plus tard'), (54, 'Leçon numéro un'), (58, 'Sur le toit, au lever du soleil'), (64, 'Post-générique : Tokyo')],
 q='On te propose une fortune pour vendre ta façon de travailler. Tu réponds quoi ?',
 com='Fin de la saison 2 ! Quel personnage a le plus changé, d’après toi ?',
 tags='coopérative, scop, gouvernance, kaizen, confiance, peur au travail, conseil d’administration, lanceur d’alerte, fin de saison', h='#cooperative #management',
 sh=[('tout-se-vend', 'Tout se vend, monsieur Takeda.', 'TOUT SE VEND, / MONSIEUR TAKEDA', 10, 13, 'Quatre cents entreprises, une fortune, son nom partout. Il ne reste qu’à dire oui.'),
     ('je-suis-tombe', 'Je suis tombé, Ren.', 'JE SUIS / TOMBÉ, REN', 38, 40, 'À publier en dernier : il montre une partie du dénouement. || Douze ans après, c’est à lui qu’on tend la main.')]),
}
def plans(n):
    d = f'{R}episode-0{n}'
    out = subprocess.run(['node', 'tools/render_long.js', '.', '--snap', tempfile.mkdtemp(), '1'], cwd=d, env={**os.environ, 'SCHED': '1'}, capture_output=True, text=True).stdout
    t = {int(a): float(b) for a, b in re.findall(r'^(\d+) (\d+\.\d) ', out, re.M)}
    m, s = re.search(r'durée : (\d+):(\d+)', out).groups()
    t[len(t) + 1] = int(m) * 60 + int(s)
    return t
mmss = lambda s: f'{int(s) // 60}:{int(s) % 60:02d}'
norme = lambda s: re.sub(r'\s+', ' ', s.replace("'", '’').replace('\u202f', ' ').replace('\xa0', ' ')).lower()
def texte(n):
    e, t = E[n], plans(n); fin = len(t); p = f's2-episode-0{n}'; d = f'{R}episode-0{n}/'
    rep = norme(' '.join(r['réplique'] for r in csv.DictReader(open(f'{d}voix-episode-0{n}.csv', encoding='utf-8-sig'), delimiter=';')))
    titre = f"{e['titre']} | Scrum Fighters S2 ép. {n}" + (' (final)' if e.get('final') else '')
    assert len(titre) <= 100, titre
    for a, b in zip(e['ch'], e['ch'][1:]): assert t[b[0]] - t[a[0]] >= 10, (n, a, b)
    prec = (f"▶️ Épisode précédent « {E[n-1]['nom']} » : [colle ici le lien de l'épisode {n-1}]\n" if n > 1 else '')
    suite = f"la suite : épisode {n+1}, « {E[n+1]['nom']} »" if n < 7 else 'la saison 3 : « Les Maîtres »'
    vis = 'Shorts : ' + ' et '.join(f'`shorts/{p}-short-0{i+1}-{s[0]}.mp4`' for i, s in enumerate(e['sh']))
    o = f"""# Saison 2, épisode {n} « {e['nom']} » : publication YouTube{' (final de la saison 2)' if e.get('final') else ''}

Fichiers :
- Vidéo : `scrum-fighters-{p}-1080p.mp4` (environ {mmss(t[fin])}). À rendre quand toutes les répliques seront en voix Gemini ou AI Studio.
- Miniature : `{p}-miniature.jpg` (1280x720, « {e['mini'][0]} »). Autre version pour un test A/B : `miniatures-ab/{p}-miniature-b.jpg` (« {e['mini'][1]} »)
- {vis} (à rendre après la vidéo, avec leurs couvertures)

## Titre (à copier)

{titre}

## Description (à copier en entier)

{e['desc']}

SCRUM FIGHTERS est une série animée originale, style anime des années 90, sur le monde du travail, l'agilité et les jeux de pouvoir en entreprise.

{prec}▶️ Toute la saison 2 : [colle ici le lien de la playlist]
▶️ Tu découvres la série ? Commence par la saison 1 : [colle ici le lien de la playlist]

⏱️ Chapitres (provisoires, à recaler sur la vidéo finale)
{chr(10).join(f'{mmss(t[a])} {b}' for a, b in e['ch'])}

🔔 Abonne-toi pour {suite}.
💬 {e['q']}

Histoire, personnages et entreprises fictifs. Toute ressemblance avec ton open space serait purement fortuite.
Images générées avec l'aide de l'IA, voix de synthèse.

#ScrumFighters #anime #Scrum #Agile {e['h']}

## Commentaire épinglé (à publier et épingler juste après la mise en ligne)

{e['com']}
▶️ Toute la saison dans l'ordre : playlist {PL}. 🔔 Abonne-toi pour {suite}.

## Tags (séparés par des virgules)

scrum fighters, scrum, agile, agilité, scrum master, {e['tags']}, anime, anime français, série animée, monde du travail, entreprise

## Réglages dans YouTube Studio

- Miniature : `{p}-miniature.jpg` (« {e['mini'][0]} »)
- Playlist : {PL}, en position {n}
- Public : « Non, cette vidéo n'est pas conçue pour les enfants »
- Contenu modifié ou synthétique : « Oui »
- Catégorie : Divertissement · Langue : français
- Écran de fin (20 dernières secondes) : « S'abonner » + playlist {PL}

## Les Shorts (proposition)
"""
    for i, (nom, acc, img, a, b, ds) in enumerate(e['sh']):
        assert norme(acc) in rep, (n, acc)
        note, ds = ds.split(' || ') if ' || ' in ds else ('', ds)
        o += f"""
### Short {i+1} : `{p}-short-0{i+1}-{nom}.mp4`, plans {a} à {b}, environ {round(t[b+1] - t[a])} s + l'accroche
{f'- {note}' + chr(10) if note else ''}- Ouverture : la réplique « {acc} », puis la scène
- Texte à l'image : {img}
- Bandeau de fin : ÉPISODE {n} COMPLET SUR LA CHAÎNE
- Titre YouTube : « {acc} » #Shorts
- Description : {ds} L'épisode complet est sur la chaîne. #ScrumFighters #anime
- Vidéo associée : saison 2, épisode {n}
"""
    assert len(('x' + e['tags'])) < 400
    open(f'{d}{p}-publication.md', 'w').write(o); return n, titre, [round(t[s[4]+1] - t[s[3]]) for s in e['sh']]
if __name__ == '__main__':
    with ThreadPoolExecutor(7) as x:
        for r in x.map(texte, [int(a) for a in sys.argv[1:]] or E): print(r)
