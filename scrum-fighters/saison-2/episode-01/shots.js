// SCRUM FIGHTERS — Saison 2, épisode 1 « Le rachat » — découpage plan par plan
// img : numéro de l'illustration (images/NN_xxx.png). R01 = Tour sous l'orage (carton titre, comme en saison 1).
// 12a / 12b / 31a / 31b = fonds verts (écrans VS). Répliques S2E01-001 à 057, dans l'ordre de voix-episode-01.csv.
// Le récitatif du narrateur est doublé (voix Charon). « COACH » = Daichi avant d'être nommé (voix de Daichi).
// Jauge de Ren (mode sérénité) : elle apparaît à 100 % au plan 24, puis tremble au plan 29 (le doute commence).
window.EP_TITLE = 'Le rachat';
window.SEASON_TITLE = 'L’EMPIRE HEGEMON';
const G = { x: 380, y: 640 };
const REN = { col: '#4ab0ff', label: 'MODE SÉRÉNITÉ' };

window.SHOTS = [
  // ---------------- PRÉ-GÉNÉRIQUE : UN AN PLUS TARD ----------------
  { img: '01', desc: 'La Tour Monolithe en été, ciel bleu, sans bannière', cam: 'up', mood: 'hope', min: 9, fx: {
    sunbeams: { u: .75, v: .05, ang: .6, col: '255,235,190', a: .45 }, labels: [{ t: .6, x: .06, y: .1, text: 'UN AN PLUS TARD' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Un an. Un an que la Tour Monolithe livre toutes les deux semaines.', at: 1.6 },
    { k: 'narr', who: 'NARRATEUR', text: 'Un an sans Gantt sur les murs.' }] },
  { img: '02', desc: 'L’open space lumineux, l’équipe autour d’un gâteau', cam: 'panR', mood: 'comedy', min: 9, fx: { sfx: [{ t: .3, type: 'murmur', amp: .4 }] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Vingt-six sprints ! Vingt-six démos ! Et zéro nuit blanche !', at: .8, em: 'joyeuse' },
    { k: 'say', who: 'JO', side: 'l', text: 'Et une plante. Regardez. Elle est vivante. Comme moi.', em: 'il désigne un pot, pince-sans-rire' },
    { k: 'say', who: 'MARCO', side: 'r', text: 'Elle a l’air plus en forme que toi, Jo.', em: 'taquin' }] },
  { img: '03', desc: 'Gros plan : Ren sourit, un peu en retrait, un café à la main', cam: 'push', mood: 'soft', min: 9, lines: [
    { k: 'think', who: 'REN', text: 'Ils n’ont plus besoin de moi pour avancer. C’est exactement ce que je voulais.', at: 1.0, em: 'apaisé, un sourire' },
    { k: 'think', who: 'REN', text: 'Alors pourquoi j’ai l’impression que quelque chose approche ?', em: 'une inquiétude sourde' }] },
  { img: '04', desc: 'Kevin tend une tablette à Ren', cam: 'push', mood: 'tension', min: 7, fx: { sfx: [{ t: .3, type: 'beep', amp: .6 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Monsieur Takeda… Il y a un mail d’Hélène. À toute l’entreprise. Objet : « Une nouvelle étape ».', at: .8, em: 'inquiet' }] },
  { img: 'R01', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'SAISON 2 — ÉPISODE 1 — LE RACHAT' } } },

  // ---------------- ACTE 1 : LE RACHAT ----------------
  { img: '05', desc: 'Salle du Codir (lumière du jour) : Hélène debout, la voix blanche', cam: 'pull', mood: 'drama', min: 11, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'r', text: 'Ce matin, notre actionnaire principal a vendu ses parts.', at: 1.0, em: 'la voix blanche' },
    { k: 'say', who: 'HÉLÈNE', side: 'r', text: 'Monolithe appartient désormais au groupe Hegemon.', at: 4.6, em: 'après un temps, la voix blanche' },
    { k: 'whisper', who: 'SOFIA', pos: [.06, .1], text: 'Hegemon… Ce n’est pas eux qui ont racheté la moitié de l’Europe en deux ans ?', em: 'inquiète' }] },
  { img: '06', desc: 'Écran géant : le logo Hegemon, un hexagone noir', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .5, y1: .5 }, mood: 'villain', min: 8, fx: {
    glow: { u: .5, v: .5, r: .25, col: '210,230,255', pulse: .8, a: .35 }, sfx: [{ t: .4, type: 'sting', amp: .8 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Hegemon. Quatre cents entreprises. Une seule promesse.', at: 1.2 },
    { k: 'narr', who: 'NARRATEUR', text: '« Rien ne changera. Nous croyons en votre culture. »', em: 'voix de communiqué, lisse' }] },
  { img: '07', desc: 'Marco, bras croisés', cam: 'push', mood: 'doubt', min: 6, lines: [
    { k: 'say', who: 'MARCO', side: 'r', text: 'En trente ans, j’ai lu ce communiqué six fois. Ça finit toujours pareil.', at: .8, em: 'bras croisés, amer' }] },
  { img: '08', desc: 'Lundi matin : des techniciens fixent des écrans géants', cam: 'panR', mood: 'tension', min: 8, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'LUNDI — 6H00' }], sfx: [{ t: 1.0, type: 'clunk', amp: .5 }, { t: 3.2, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Lundi. Les techniciens arrivent à six heures.', at: 1.0 },
    { k: 'narr', who: 'NARRATEUR', text: 'À neuf heures, les écrans s’allument.' }] },
  { img: '09', desc: 'Écran de classement : toutes les équipes classées', cam: 'push', mood: 'drama', min: 9, fx: {
    glow: { u: .5, v: .5, r: .45, col: '140,200,255', flick: .2, a: .25 }, sfx: [{ t: .3, type: 'beep' }, { t: 1.6, type: 'alarm', amp: .4 }],
    posterLabels: [['INDICE DE VÉLOCITÉ HEGEMON', .3, .2], ['1. ÉQUIPE PHÉNIX — 142', .36, .31], ['23. ÉQUIPE PILOTE — 61', .36, .78]] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Vingt-troisième ? Sur vingt-trois ?', at: 2.4, em: 'choquée' },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Les points de complexité, ça ne se compare pas d’une équipe à l’autre ! Ils le savent, non ?', em: 'indignée' }] },
  { img: '10', desc: 'Jo devant son terminal, de nuit, il plisse les yeux', cam: 'push', mood: 'night', min: 8, fx: {
    glow: { u: .4, v: .45, r: .35, col: '120,255,170', flick: .3, a: .35 },
    labels: [{ t: .6, x: .05, y: .08, text: 'scan --reseau --tous-les-etages' }, { t: 2.2, x: .05, y: .17, text: 'SONDES INCONNUES : 214' }], sfx: [{ t: 2.2, type: 'beep' }] }, lines: [
    { k: 'say', who: 'JO', side: 'r', text: 'Ils n’ont pas seulement installé des écrans. Il y a des sondes sur le réseau. Partout.', at: 2.8, em: 'à voix basse, inquiet' }] },
  { img: '11', desc: 'Les portes de l’ascenseur s’ouvrent : silhouette en costume neuf, badge Hegemon', cam: 'push', mood: 'villain', min: 6, fx: {
    doors: true, glint: [{ t: 2.2, x: .5, y: .27 }], labels: [{ t: .4, x: .06, y: .08, text: '10H00' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Et à dix heures…', at: 1.0, em: 'suspense' }] },
  { type: 'vs', left: '12a', right: '12b', labelL: 'REN TAKEDA', labelR: 'GÉRARD BASTION', top: 'LE RETOUR', mood: 'epic', min: 6.5 },
  { img: '13', desc: 'Gérard, sourire crispé, costume neuf, badge noir', cam: 'pull', mood: 'pompous', min: 9, fx: {
    namecard: { t: .5, title: 'GÉRARD BASTION', sub: 'DIRECTEUR DE LA TRANSFORMATION', col: '#ff6b6b', out: 5 } }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Mesdames, messieurs ! Gérard Bastion. Directeur de la transformation, groupe Hegemon.', at: 1.0, em: 'trop fort, sourire crispé' },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Je sais. Vous ne vous attendiez pas à me revoir.', em: 'faussement jovial' }] },
  { img: '14', desc: 'L’équipe pilote, figée ; Marco serre les poings', cam: 'push', mood: 'tension', min: 9, fx: { speed: .25 }, lines: [
    { k: 'whisper', who: 'MARCO', pos: [.06, .1], text: 'Dites-moi que c’est une blague.', at: .8, em: 'les poings serrés' },
    { k: 'whisper', who: 'SOFIA', pos: [.06, .1], text: 'Hélène l’a suspendu. Comment il peut revenir ?', em: 'incrédule' },
    { k: 'whisper', who: 'JO', pos: [.55, .1], text: 'Il n’est pas revenu chez nous. Il est revenu chez eux.', em: 'sombre' }] },
  { img: '15', desc: 'Très gros plan : les yeux de Gérard évitent ceux de Ren', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .5, y1: .5 }, mood: 'doubt', min: 8, fx: { heartbeat: [.3, 6] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Il ne regarde pas Ren. Pas une seule fois.', at: 1.0 },
    { k: 'think', who: 'REN', text: 'Ce n’est pas de la haine, dans ses yeux. C’est… de la peur.', em: 'surpris, lucide' }] },
  { img: '16', desc: 'Hélène et Ren dans son bureau, porte fermée', cam: 'push', mood: 'soft', min: 10, fx: { sunbeams: { u: .85, v: .1, ang: .9, col: '255,210,160', a: .35 } }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Je n’ai rien pu faire. Hegemon a exigé son retour. « Sa connaissance du terrain. »', at: 1.0, em: 'épuisée' },
    { k: 'say', who: 'REN', side: 'r', text: 'Vous êtes toujours CEO ?', em: 'doucement' },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Sur le papier.', em: 'un sourire amer' }] },

  // ---------------- ACTE 2 : LE CLASSEMENT ----------------
  { img: '17', desc: 'Open space : les équipes regardent l’écran de classement', cam: 'panR', mood: 'tension', min: 8, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'TROIS JOURS PLUS TARD' }], glow: { u: .36, v: .2, r: .2, col: '255,120,120', flick: .2, a: .3 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'En trois jours, les conversations changent.', at: 1.0 },
    { k: 'narr', who: 'NARRATEUR', text: 'On ne parle plus de clients. On parle de rang.' }] },
  { img: '18', desc: 'Deux développeurs d’une autre équipe chuchotent devant leur tableau', cam: 'push', mood: 'comedy', min: 7, lines: [
    { k: 'whisper', who: 'DÉV 1', pos: [.5, .08], text: 'Cette histoire vaut trois points. On met huit ?', at: .8, em: 'complice' },
    { k: 'whisper', who: 'DÉV 2', pos: [.5, .08], text: 'Mets treize. L’équipe Phénix met treize partout.', em: 'blasé' }] },
  { img: '19', desc: 'Yuki, seule le soir devant son écran, hésite au-dessus de son clavier', cam: 'push', mood: 'doubt', min: 9, fx: {
    glow: { u: .9, v: .25, r: .15, col: '255,90,90', flick: .2, a: .35 }, heartbeat: [3.5, 8] }, lines: [
    { k: 'think', who: 'YUKI', text: 'Si on reste derniers, ils vont nous séparer.', at: 1.2, em: 'angoissée' },
    { k: 'think', who: 'YUKI', text: 'Juste un peu plus. Personne ne verra la différence.', em: 'hésitante, tentée' }] },
  { img: '20', desc: 'Invitation sur l’écran de Ren', cam: 'push', mood: 'tension', min: 8, fx: { sfx: [{ t: .4, type: 'beep', amp: .7 }],
    board: { t: 1.0, u0: .55, v0: .42, u1: .84, v1: .7, size: 17, text: 'CONFÉRENCE OBLIGATOIRE : L’AGILITÉ À L’ÉCHELLE HEGEMON — Auditorium — Jeudi 14 h' } }, lines: [
    { k: 'say', who: 'KEVIN', side: 'r', text: 'Obligatoire… pour une conférence sur l’auto-organisation ?', at: 3.4, em: 'perplexe' },
    { k: 'say', who: 'REN', side: 'l', text: 'On va y aller. Je veux savoir à qui on parle.', em: 'calme' }] },

  // ---------------- ACTE 3 : LA CONFÉRENCE ----------------
  { img: '21', desc: 'L’auditorium (le même qu’à l’épisode 4), salle comble', cam: 'pull', mood: 'tension', min: 8, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'JEUDI — 14H00' }], sfx: [{ t: .3, type: 'murmur', amp: .6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le même auditorium. Les mêmes projecteurs.', at: 1.0 },
    { k: 'whisper', who: 'MARCO', pos: [.06, .1], text: 'Je n’aime pas cette salle.', em: 'méfiant' }] },
  { img: '22', desc: 'Sur scène, un homme de dos, en costume sombre, en contre-jour', cam: 'push', mood: 'villain', min: 9, fx: { glint: [{ t: .6, x: .25, y: .3 }] }, lines: [
    { k: 'say', who: 'COACH', voice: 'DAICHI', side: 'r', text: 'L’agilité, ce n’est pas un processus. C’est la confiance.', at: 1.2, em: 'sur scène, voix chaleureuse et assurée' },
    { k: 'say', who: 'COACH', voice: 'DAICHI', side: 'r', text: 'Un bon Scrum Master réussit quand on n’a plus besoin de lui.', em: 'sur scène, charismatique' }] },
  { img: '23', desc: 'Dans le public, Sofia se tourne vers Ren, stupéfaite', cam: 'push', mood: 'tension', min: 6, lines: [
    { k: 'whisper', who: 'SOFIA', pos: [.06, .1], text: 'Ren… C’est ta phrase. Mot pour mot.', at: .8, em: 'stupéfaite' }] },
  { img: '24', desc: 'Gros plan : Ren, le visage fermé ; sa jauge apparaît (100 %)', cam: 'push', mood: 'drama', min: 10, fx: {
    tunnel: { t: .4, end: 9, max: .35 }, gauge: { t: 1.0, from: 1, to: 1, ...G, ...REN, label: 'MODE SÉRÉNITÉ — 100 %' } }, lines: [
    { k: 'think', who: 'REN', text: 'Mes mots. Ma façon de les dire. Ma façon de faire les pauses.', at: 1.4, em: 'le visage fermé, tendu' },
    { k: 'think', who: 'REN', text: 'Il n’y a qu’une personne au monde qui parle comme ça.', em: 'il comprend, glacé' }] },
  { img: '25', desc: 'Le coach face au public, dans la lumière : le premier plan de Daichi', cam: 'push', mood: 'villain', min: 9, fx: {
    glow: { u: .5, v: .5, r: .18, col: '255,60,60', pulse: 1.2, a: .3 } }, lines: [
    { k: 'say', who: 'COACH', voice: 'DAICHI', side: 'r', text: 'Et chez Hegemon, la confiance… se mesure. Chaque jour. Pour chacun d’entre vous.', at: .8, em: 'sur scène, chaleureux mais froid' }] },
  { img: '26', desc: 'Jo, sourcils froncés, dans le public', cam: 'push', mood: 'tension', min: 6, fx: { sfx: [{ t: .1, type: 'applause', amp: .8 }] }, lines: [
    { k: 'whisper', who: 'JO', pos: [.06, .1], text: '« La confiance se mesure. » Voilà à quoi servent les sondes.', at: 1.6, em: 'sourcils froncés' }] },
  { img: '27', desc: 'Fin de la conférence : le coach descend de scène et traverse la foule', cam: 'pull', mood: 'villain', min: 9, fx: { sfx: [{ t: .3, type: 'murmur', amp: .6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Il traverse la salle. Il ne serre aucune main.', at: 1.0 },
    { k: 'narr', who: 'NARRATEUR', text: 'Il s’arrête devant une seule personne.' }] },
  { img: '28', desc: 'Daichi tend la main à Ren, sourire chaleureux, regard froid', cam: 'push', mood: 'sting', min: 7, fx: {
    namecard: { t: 2.6, title: 'DAICHI MORI', sub: 'AGILE COACH GLOBAL — HEGEMON', col: '#ff5a5a' } }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Ça fait longtemps, Ren.', at: 1.0, em: 'doucement, sourire chaleureux, regard froid' }] },
  { img: '29', desc: 'Très gros plan : les yeux de Ren qui tremblent', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .5, y1: .45 }, mood: 'sting', min: 5, fx: {
    heartbeat: [.2, 4.6], gauge: { t: 1.6, from: 1, to: .92, ...G, ...REN, label: 'MODE SÉRÉNITÉ' } }, lines: [
    { k: 'whisper', who: 'REN', pos: [.06, .1], text: 'Daichi…', at: .8, em: 'sous le choc' }] },
  { img: '30', desc: 'Flash noir et blanc : deux jeunes Scrum Masters rient devant un tableau blanc', cam: 'still', mood: 'soft', min: 2.2, lead: 0, tail: .2, fx: {
    film: true, sfx: [{ t: .1, type: 'glint', amp: .9 }] } },
  { type: 'vs', left: '31a', right: '31b', labelL: 'REN TAKEDA', labelR: 'DAICHI MORI', top: 'L’ANCIEN AMI', mood: 'epic', min: 7, lines: [
    { k: 'off', who: 'DAICHI', text: 'Tu as bien travaillé ici. Vraiment.', at: 2.2, y: 545, em: 'chaleureux, un peu condescendant' },
    { k: 'off', who: 'DAICHI', text: 'Maintenant, on va le faire à grande échelle. À ma façon.', y: 545, em: 'calme, menaçant' }] },
  { type: 'black', mood: 'silence', min: 6, fx: { nextEp: { t: .6, title: 'L’INDICE' } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Prochain épisode : « L’indice ».', at: 2.4 }] },

  // ---------------- SCÈNE POST-GÉNÉRIQUE ----------------
  { img: '33', desc: 'Siège Hegemon : Monsieur H., sans visage, devant un mur d’écrans', cam: 'push', mood: 'teaser', min: 12, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'SIÈGE DE HEGEMON — AU MÊME MOMENT' }], glint: [{ t: 1.4, x: .58, y: .3 }], sfx: [{ t: .8, type: 'sting', amp: .7 }], logo2: 10.0, fadeOut: 1.6 }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'r', text: 'Alors, monsieur Mori ? Il vous a reconnu ?', at: 2.0, em: 'voix grave, très calme' },
    { k: 'off', who: 'DAICHI', text: 'Il m’a reconnu.', em: 'au téléphone, posé' },
    { k: 'say', who: 'MONSIEUR H.', side: 'r', text: 'Bien. Les gens résistent aux étrangers. Jamais à leurs amis.', em: 'très calme, satisfait' }] },
];
