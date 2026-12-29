// SCRUM FIGHTERS — Saison 2, épisode 1 « Le rachat » — découpage plan par plan
// img : numéro de l'illustration (images/NN_xxx.png). R01 = Tour sous l'orage (carton titre, comme en saison 1).
// 12a / 12b / 31a / 31b = fonds verts (écrans VS). Répliques S2E01-001 à 057, dans l'ordre de voix-episode-01.csv.
// Le récitatif du narrateur est doublé (voix Charon). « COACH » = Daichi avant d'être nommé (voix de Daichi).
// Jauge de Ren (mode sérénité) : elle apparaît à 100 % au plan 24, puis tremble au plan 29 (le doute commence).
window.EP_TITLE = 'Le rachat';
window.SEASON_TITLE = 'L’EMPIRE HEGEMON';
window.HOLD = { calme: 2.0, dialogue: .8 };  // respiration en fin de plan, comme aux épisodes 2 à 4 (cible : environ 11 min)
const G = { x: 380, y: 640 };
const REN = { col: '#4ab0ff', label: 'MODE SÉRÉNITÉ' };

window.SHOTS = [
  // ---------------- PROLOGUE : la tour Hegemon (image 72 de l'épisode 7, réutilisée) ----------------
  { img: '00', desc: 'Prologue : la tour noire de Hegemon, la nuit, dans une autre ville', cam: 'up', mood: 'villain', min: 10, fx: {
    glint: [{ t: 1.0, x: .5, y: .2 }], labels: [{ t: .5, x: .06, y: .08, text: 'IL Y A UN AN — SIÈGE DE HEGEMON' }], sfx: [{ t: .4, type: 'sting', amp: .6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Il y a un an, dans une autre ville, un homme sans visage a ouvert sa porte à Gérard Bastion.', at: 1.4 },
    { k: 'narr', who: 'NARRATEUR', text: 'Depuis, Hegemon a acheté quarante entreprises. La quarante et unième ne le sait pas encore.' }] },
  // ---------------- PRÉ-GÉNÉRIQUE : UN AN PLUS TARD ----------------
  { img: '01', desc: 'La Tour Monolithe en été, ciel bleu, sans bannière', cam: 'up', mood: 'hope', min: 9, fx: {
    sunbeams: { u: .75, v: .05, ang: .6, col: '255,235,190', a: .45 }, labels: [{ t: .6, x: .06, y: .1, text: 'UN AN PLUS TARD' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Un an. Un an que la Tour Monolithe livre toutes les deux semaines.', at: 1.6 },
    { k: 'narr', who: 'NARRATEUR', text: 'Un an sans Gantt sur les murs.' }] },
  { img: '02a', desc: 'Le daily : l’équipe debout devant son tableau, Kevin chronomètre', cam: 'panR', mood: 'comedy', min: 8, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'DAILY — 9H30' }], sfx: [{ t: 7.6, type: 'beep', amp: .8 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le daily dure quinze minutes. Pas une de plus.', at: 1.0 },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Objectif du sprint : le paiement en un clic. On y est presque.', em: 'confiante' },
    { k: 'say', who: 'YUKI', side: 'l', text: 'J’ai fini l’API hier soir. À dix-huit heures. Une heure normale !', em: 'fière, amusée' },
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Quatorze minutes trente. Nouveau record !', em: 'il brandit son chronomètre, ravi' }] },
  { img: '02', desc: 'L’open space lumineux, l’équipe autour d’un gâteau', cam: 'panR', mood: 'comedy', min: 9, fx: { sfx: [{ t: .3, type: 'murmur', amp: .4 }] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Vingt-six sprints ! Vingt-six démos ! Et zéro nuit blanche !', at: .8, em: 'joyeuse' },
    { k: 'say', who: 'JO', side: 'l', text: 'Et une plante. Regardez. Elle est vivante. Comme moi.', em: 'il désigne un pot, pince-sans-rire' },
    { k: 'say', who: 'MARCO', side: 'r', text: 'Elle a l’air plus en forme que toi, Jo.', em: 'taquin' }] },
  { img: '03b', desc: 'Sofia rejoint Ren près du pilier, une part de gâteau à la main', cam: 'push', mood: 'soft', min: 8, fx: {
    sunbeams: { u: .85, v: .05, ang: .8, col: '255,230,180', a: .35 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Tu ne viens pas fêter ça ?', at: .8, em: 'chaleureuse, elle lui tend une part de gâteau' },
    { k: 'say', who: 'REN', side: 'r', text: 'Je profite de la vue.', em: 'doux' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Un an sans incendie… Tu vas finir par t’ennuyer, Ren.', em: 'taquine' },
    { k: 'say', who: 'REN', side: 'r', text: 'J’espère bien.', em: 'un sourire' }] },
  { img: '03', desc: 'Gros plan : Ren sourit, un peu en retrait, un café à la main', cam: 'push', mood: 'soft', min: 9, fx: { glow: { u: .5, v: .4, r: .35, col: '255,230,190', pulse: .3, a: .25 } }, lines: [
    { k: 'think', who: 'REN', text: 'Ils n’ont plus besoin de moi pour avancer. C’est exactement ce que je voulais.', at: 1.0, em: 'apaisé, un sourire' },
    { k: 'think', who: 'REN', text: 'Alors pourquoi j’ai l’impression que quelque chose approche ?', em: 'une inquiétude sourde' }] },
  { img: '04', desc: 'Kevin tend une tablette à Ren', cam: 'push', mood: 'tension', min: 7, fx: { sfx: [{ t: .3, type: 'beep', amp: .6 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Monsieur Takeda… Il y a un mail d’Hélène. À toute l’entreprise. Objet : « Une nouvelle étape ».', at: .8, em: 'inquiet' }] },
  { img: 'R01', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'SAISON 2 — ÉPISODE 1 — LE RACHAT' } } },

  // ---------------- ACTE 1 : LE RACHAT ----------------
  { img: '05', desc: 'Salle du Codir (lumière du jour) : Hélène debout, la voix blanche', cam: 'pull', mood: 'drama', min: 11, fx: { heartbeat: [.3, 4], sfx: [{ t: .4, type: 'murmur', amp: .3 }] }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'r', text: 'Ce matin, notre actionnaire principal a vendu ses parts.', at: 1.0, em: 'la voix blanche' },
    { k: 'say', who: 'HÉLÈNE', side: 'r', text: 'Monolithe appartient désormais au groupe Hegemon.', at: 4.6, em: 'après un temps, la voix blanche' },
    { k: 'whisper', who: 'SOFIA', pos: [.06, .1], text: 'Hegemon… Ce n’est pas eux qui ont racheté la moitié de l’Europe en deux ans ?', em: 'inquiète' }] },
  { img: '06', desc: 'Écran géant : le logo Hegemon, un hexagone noir', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .5, y1: .5 }, mood: 'villain', min: 8, fx: {
    glow: { u: .5, v: .5, r: .25, col: '210,230,255', pulse: .8, a: .35 }, sfx: [{ t: .4, type: 'sting', amp: .8 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Hegemon. Quatre cents entreprises. Une seule promesse.', at: 1.2 },
    { k: 'narr', who: 'NARRATEUR', text: '« Rien ne changera. Nous croyons en votre culture. »', em: 'voix de communiqué, lisse' }] },
  { img: '07', desc: 'Marco, bras croisés', cam: 'push', mood: 'doubt', min: 6, fx: { sfx: [{ t: 1.0, type: 'sting', amp: .4 }] }, lines: [
    { k: 'say', who: 'MARCO', side: 'r', text: 'En trente ans, j’ai lu ce communiqué six fois. Ça finit toujours pareil.', at: .8, em: 'bras croisés, amer' }] },
  { img: '05', desc: 'Salle du Codir : Hélène reprend, Jo au fond', cam: { z0: 1.35, x0: .62, y0: .45, z1: 1.25, x1: .55, y1: .45 }, mood: 'drama', min: 7, fx: { heartbeat: [.4, 3.5] }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'r', text: 'Une équipe Hegemon arrive lundi. Ils veulent « comprendre notre succès ».', at: .8, em: 'lasse, elle cite le communiqué' },
    { k: 'whisper', who: 'JO', pos: [.06, .1], text: 'Comprendre… ou copier ?', em: 'méfiant' }] },
  { img: '07c', desc: 'Le toit au coucher du soleil : l’équipe inquiète, assise sur le muret', cam: 'panL', mood: 'doubt', min: 10, fx: {
    sunbeams: { u: .2, v: .1, ang: .4, col: '255,170,110', a: .4 }, labels: [{ t: .4, x: .06, y: .08, text: 'LE SOIR — SUR LE TOIT' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le soir, l’équipe monte sur le toit. Comme toujours quand ça va mal.', at: 1.0 },
    { k: 'say', who: 'YUKI', side: 'l', text: 'Ils vont nous imposer leurs outils, leurs process… On va redevenir une usine ?', em: 'inquiète' },
    { k: 'say', who: 'MARCO', side: 'r', text: 'J’ai connu trois rachats. Le premier mois, on vous sourit. Le deuxième, on vous compte.', em: 'amer, posé' },
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Ils ne peuvent pas racheter le coucher de soleil, au moins.', em: 'naïf, pour détendre' },
    { k: 'say', who: 'JO', side: 'r', text: 'Laisse-leur une semaine.', em: 'pince-sans-rire' }] },
  { img: '07d', desc: 'Ren debout face au soleil couchant, sûr de lui', cam: 'up', mood: 'hope', min: 9, fx: {
    sunbeams: { u: .3, v: .15, ang: .5, col: '255,190,120', a: .45 }, sfx: [{ t: 9.5, type: 'sting', amp: .6 }] }, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'On a survécu à Gérard. Aux Gantt, aux nuits blanches, au craquage.', at: .8, em: 'calme, sûr de lui' },
    { k: 'say', who: 'REN', side: 'r', text: 'Ce qu’on a construit, ce n’est pas un process. Personne ne peut l’acheter.', em: 'confiant, un sourire' },
    { k: 'narr', who: 'NARRATEUR', text: 'Ce soir-là, Ren est sûr de lui. C’est sa première erreur.', em: 'grave' }] },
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
  { img: '10b', desc: 'Salle serveurs, la nuit : Ren penché derrière Jo, devant l’écran', cam: 'push', mood: 'night', min: 8, fx: {
    glow: { u: .45, v: .45, r: .35, col: '120,255,170', flick: .3, a: .3 }, heartbeat: [5.5, 9] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Qui les a installées ?', at: .8, em: 'à voix basse' },
    { k: 'say', who: 'JO', side: 'r', text: 'Personne. Aucun ticket, aucune trace. Comme si elles avaient toujours été là.', em: 'inquiet' },
    { k: 'say', who: 'REN', side: 'l', text: 'Garde ça pour toi. Pour l’instant. On ne se bat pas sans preuves.', em: 'posé, ferme' }] },
  { img: '11', desc: 'Les portes de l’ascenseur s’ouvrent : silhouette en costume neuf, badge Hegemon', cam: 'push', mood: 'villain', min: 6, fx: {
    doors: true, glint: [{ t: 2.2, x: .5, y: .27 }], labels: [{ t: .4, x: .06, y: .08, text: '10H00' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Et à dix heures…', at: 1.0, em: 'suspense' }] },
  { type: 'vs', left: '12a', right: '12b', labelL: 'REN TAKEDA', labelR: 'GÉRARD BASTION', top: 'LE RETOUR', mood: 'epic', min: 6.5 },
  { img: '13', desc: 'Gérard, sourire crispé, costume neuf, badge noir', cam: 'pull', mood: 'pompous', min: 9, fx: {
    namecard: { t: .5, title: 'GÉRARD BASTION', sub: 'DIRECTEUR DE LA TRANSFORMATION', col: '#ff6b6b', out: 5 } }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Mesdames, messieurs ! Gérard Bastion. Directeur de la transformation, groupe Hegemon.', at: 1.0, em: 'trop fort, sourire crispé' },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Je sais. Vous ne vous attendiez pas à me revoir.', em: 'faussement jovial' },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Hegemon aime ce que vous faites. Nous allons le mesurer… pour le reproduire partout.', em: 'récité, trop enthousiaste' }] },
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
  { img: '16b', desc: 'Gros plan sur le bureau : Hélène fait glisser un dossier noir à l’hexagone vers Ren', cam: 'push', mood: 'tension', min: 9, fx: {
    posterLabels: [['PLAN DE TRANSFORMATION — 100 JOURS', .5, .3]], glint: [{ t: .9, x: .5, y: .55 }] }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Ils m’ont donné ça. Cent jours pour « aligner » la Tour sur le modèle Hegemon.', at: 1.6, em: 'amère' },
    { k: 'say', who: 'REN', side: 'r', text: 'Cent jours… Il nous en a fallu trois cents pour apprendre à nous faire confiance.', em: 'calme' },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Promettez-moi une chose, Ren. Ne les laissez pas casser l’équipe.', em: 'grave, sincère' },
    { k: 'say', who: 'REN', side: 'r', text: 'Ils ne la casseront pas.', em: 'sûr de lui, trop sûr' }] },
  { img: '16c', desc: 'Le soir, Gérard seul dans son nouveau bureau vitré, son téléphone s’allume', cam: 'push', mood: 'villain', min: 9, fx: {
    rain: .2, glow: { u: .6, v: .62, r: .12, col: '200,220,255', flick: .2, a: .4 }, sfx: [{ t: 3.2, type: 'beep', amp: .7 }], heartbeat: [3.6, 9],
    labels: [{ t: 3.2, x: .5, y: .84, text: 'H. : « Souriez davantage, monsieur Bastion. »' }] }, lines: [
    { k: 'think', who: 'GÉRARD', text: 'Directeur de la transformation… Le plus beau titre de ma carrière.', at: .8, em: 'il desserre sa cravate, fatigué' },
    { k: 'whisper', who: 'GÉRARD', pos: [.06, .1], text: '…Il voit tout.', at: 4.4, em: 'les mains qui tremblent' }] },
  { img: '17', desc: 'Open space : les équipes regardent l’écran de classement', cam: 'panR', mood: 'tension', min: 8, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'TROIS JOURS PLUS TARD' }], glow: { u: .36, v: .2, r: .2, col: '255,120,120', flick: .2, a: .3 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'En trois jours, les conversations changent.', at: 1.0 },
    { k: 'narr', who: 'NARRATEUR', text: 'On ne parle plus de clients. On parle de rang.' }] },
  { img: '17b', desc: 'Rétrospective : l’équipe autour des post-its, l’écran de classement visible derrière la vitre', cam: 'pull', mood: 'doubt', min: 10, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'VENDREDI — RÉTROSPECTIVE' }], glow: { u: .85, v: .25, r: .18, col: '255,90,90', flick: .2, a: .3 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Vendredi, rétrospective. Pour la première fois en un an, personne ne parle de ce qui s’est bien passé.', at: 1.0 },
    { k: 'say', who: 'YUKI', side: 'l', text: 'On est derniers. Les autres nous regardent dans les couloirs.', em: 'blessée' },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Les autres équipes ne comptent pas comme nous, c’est tout.', em: 'agacée' },
    { k: 'say', who: 'MARCO', side: 'r', text: 'En trente ans, je n’ai jamais vu un chiffre rendre une équipe meilleure. Seulement plus nerveuse.', em: 'posé' },
    { k: 'say', who: 'REN', side: 'l', text: 'On ne travaille pas pour un écran. On travaille pour les gens qui utilisent ce qu’on livre.', em: 'calme, ferme' }] },
  { img: '17c', desc: 'Kevin pose la question ; Yuki détourne le regard vers l’écran rouge', cam: 'push', mood: 'doubt', min: 7, fx: { heartbeat: [3.6, 7] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'r', text: 'Mais… si c’est l’écran qui décide qui reste ?', at: .8, em: 'timide, naïf' },
    { k: 'say', who: 'REN', side: 'l', text: 'Alors on lui montrera qu’il se trompe.', at: 4.2, em: 'après un silence, calme' }] },
  { img: '18', desc: 'Deux développeurs d’une autre équipe chuchotent devant leur tableau', cam: 'push', mood: 'comedy', min: 7, fx: { sfx: [{ t: .5, type: 'murmur', amp: .4 }] }, lines: [
    { k: 'whisper', who: 'DÉV 1', pos: [.5, .08], text: 'Cette histoire vaut trois points. On met huit ?', at: .8, em: 'complice' },
    { k: 'whisper', who: 'DÉV 2', pos: [.5, .08], text: 'Mets treize. L’équipe Phénix met treize partout.', em: 'blasé' }] },
  { img: '18b', desc: 'Gérard félicite bruyamment l’équipe Phénix, l’équipe pilote au fond', cam: 'panL', mood: 'pompous', min: 7, fx: { sfx: [{ t: .3, type: 'murmur', amp: .4 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Bravo, l’équipe Phénix ! Cent quarante-deux ! Voilà l’esprit Hegemon !', at: .8, em: 'trop fort, il applaudit' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Et courage aux derniers, hein…', em: 'en passant, sans regarder personne' }] },
  { img: '19', desc: 'Yuki, seule le soir devant son écran, hésite au-dessus de son clavier', cam: 'push', mood: 'doubt', min: 9, fx: {
    glow: { u: .9, v: .25, r: .15, col: '255,90,90', flick: .2, a: .35 }, heartbeat: [3.5, 8] }, lines: [
    { k: 'think', who: 'YUKI', text: 'Si on reste derniers, ils vont nous séparer.', at: 1.2, em: 'angoissée' },
    { k: 'think', who: 'YUKI', text: 'Juste un peu plus. Personne ne verra la différence.', em: 'hésitante, tentée' }] },
  { img: '19b', desc: 'Sofia passe derrière Yuki, qui referme vite sa fenêtre', cam: 'push', mood: 'tension', min: 7, fx: { sfx: [{ t: 1.0, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Tu es encore là ? Il est vingt-deux heures.', at: 1.0, em: 'surprise, douce' },
    { k: 'say', who: 'YUKI', side: 'l', text: 'Je… je vérifiais un truc. J’y vais.', em: 'trop vite, gênée' }] },
  { img: '20', desc: 'Invitation sur l’écran de Ren', cam: 'push', mood: 'tension', min: 8, fx: { sfx: [{ t: .4, type: 'beep', amp: .7 }],
    board: { t: 1.0, u0: .55, v0: .42, u1: .84, v1: .7, size: 17, text: 'CONFÉRENCE OBLIGATOIRE : L’AGILITÉ À L’ÉCHELLE HEGEMON — Auditorium — Jeudi 14 h' } }, lines: [
    { k: 'say', who: 'KEVIN', side: 'r', text: 'Obligatoire… pour une conférence sur l’auto-organisation ?', at: 3.4, em: 'perplexe' },
    { k: 'say', who: 'REN', side: 'l', text: 'On va y aller. Je veux savoir à qui on parle.', em: 'calme' }] },

  // ---------------- ACTE 3 : LA CONFÉRENCE ----------------
  { img: '20b', desc: 'Le couloir vers l’auditorium : la foule, Marco et Jo dans le flot', cam: 'panR', mood: 'tension', min: 7, fx: { sfx: [{ t: .2, type: 'murmur', amp: .6 }] }, lines: [
    { k: 'say', who: 'MARCO', side: 'l', text: 'Obligatoire. Le mot préféré des gens qui n’ont rien à dire.', at: .8, em: 'grinçant' },
    { k: 'say', who: 'JO', side: 'r', text: 'Ou de ceux qui veulent compter qui vient.', em: 'il désigne une caméra au plafond' }] },
  { img: '21', desc: 'L’auditorium (le même qu’à l’épisode 4), salle comble', cam: 'pull', mood: 'tension', min: 8, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'JEUDI — 14H00' }], sfx: [{ t: .3, type: 'murmur', amp: .6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le même auditorium. Les mêmes projecteurs.', at: 1.0 },
    { k: 'whisper', who: 'MARCO', pos: [.06, .1], text: 'Je n’aime pas cette salle.', em: 'méfiant' }] },
  { img: '21b', desc: 'Gérard au micro sur scène, en sueur, présente le coach', cam: 'push', mood: 'pompous', min: 7, fx: {
    glint: [{ t: .5, x: .5, y: .3 }], sfx: [{ t: 5.6, type: 'applause', amp: .7 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Pour vous parler de l’agilité à l’échelle… le meilleur coach du groupe Hegemon !', at: .8, em: 'au micro, emphatique, en sueur' }] },
  { img: '22', desc: 'Sur scène, un homme de dos, en costume sombre, en contre-jour', cam: 'push', mood: 'villain', min: 9, fx: { glint: [{ t: .6, x: .25, y: .3 }] }, lines: [
    { k: 'say', who: 'COACH', voice: 'DAICHI', side: 'r', text: 'L’agilité, ce n’est pas un processus. C’est la confiance.', at: 1.2, em: 'sur scène, voix chaleureuse et assurée' },
    { k: 'say', who: 'COACH', voice: 'DAICHI', side: 'r', text: 'Un bon Scrum Master réussit quand on n’a plus besoin de lui.', em: 'sur scène, charismatique' }] },
  { img: '22b', desc: 'Le coach de profil sous le projecteur, visage encore dans l’ombre', cam: 'push', mood: 'villain', min: 8, fx: {
    sunbeams: { u: .5, v: 0, ang: 1.57, col: '255,250,235', a: .35 } }, lines: [
    { k: 'say', who: 'COACH', voice: 'DAICHI', side: 'r', text: 'On m’a appris qu’un Scrum Master protège son équipe. C’est vrai.', at: .8, em: 'sur scène, posé' },
    { k: 'say', who: 'COACH', voice: 'DAICHI', side: 'r', text: 'Mais une équipe qu’on ne voit pas… on ne peut pas l’aider.', em: 'sur scène, doux, insidieux' }] },
  { img: '23', desc: 'Dans le public, Sofia se tourne vers Ren, stupéfaite', cam: 'push', mood: 'tension', min: 6, fx: { heartbeat: [.3, 3], sfx: [{ t: .4, type: 'sting', amp: .5 }] }, lines: [
    { k: 'whisper', who: 'SOFIA', pos: [.06, .1], text: 'Ren… C’est ta phrase. Mot pour mot.', at: .8, em: 'stupéfaite' }] },
  { img: '23b', desc: 'Kevin prend des notes avec enthousiasme, Marco lui donne un coup de coude', cam: 'push', mood: 'comedy', min: 6, fx: { sfx: [{ t: 1.4, type: 'whoosh', amp: .4 }] }, lines: [
    { k: 'whisper', who: 'KEVIN', pos: [.06, .1], text: 'Il est génial… Il parle exactement comme vous, monsieur Takeda !', at: .8, em: 'admiratif, sans comprendre' },
    { k: 'whisper', who: 'MARCO', pos: [.55, .1], text: 'Chut, Kevin.', em: 'il lui donne un coup de coude' }] },
  { img: '24', desc: 'Gros plan : Ren, le visage fermé ; sa jauge apparaît (100 %)', cam: 'push', mood: 'drama', min: 10, fx: {
    tunnel: { t: .4, end: 9, max: .35 }, gauge: { t: 1.0, from: 1, to: 1, ...G, ...REN, label: 'MODE SÉRÉNITÉ — 100 %' } }, lines: [
    { k: 'think', who: 'REN', text: 'Mes mots. Ma façon de les dire. Ma façon de faire les pauses.', at: 1.4, em: 'le visage fermé, tendu' },
    { k: 'think', who: 'REN', text: 'Il n’y a qu’une personne au monde qui parle comme ça.', em: 'il comprend, glacé' }] },
  { img: '25', desc: 'Le coach face au public, dans la lumière : le premier plan de Daichi', cam: 'push', mood: 'villain', min: 9, fx: {
    glow: { u: .5, v: .5, r: .18, col: '255,60,60', pulse: 1.2, a: .3 } }, lines: [
    { k: 'say', who: 'COACH', voice: 'DAICHI', side: 'r', text: 'Et chez Hegemon, la confiance… se mesure. Chaque jour. Pour chacun d’entre vous.', at: .8, em: 'sur scène, chaleureux mais froid' },
    { k: 'say', who: 'COACH', voice: 'DAICHI', side: 'r', text: 'Ce que l’on mesure, on peut le protéger.', em: 'sur scène, un sourire' }] },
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
  { img: '30', desc: 'Flash noir et blanc : deux jeunes Scrum Masters rient devant un tableau blanc', cam: 'still', mood: 'soft', min: 2.2, lead: 0, tail: .2, hold: 0, fx: {
    film: true, sfx: [{ t: .1, type: 'glint', amp: .9 }] } },
  { img: '28b', desc: 'Ren et Daichi face à face, la poignée de main, l’équipe figée derrière Ren', cam: { z0: 1.05, x0: .5, y0: .5, z1: 1.2, x1: .5, y1: .48 }, mood: 'tension', min: 9, fx: {
    tunnel: { t: .3, end: 9, max: .25 }, heartbeat: [.3, 3] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Qu’est-ce que tu fais ici, Daichi ?', at: .8, em: 'la voix serrée' },
    { k: 'say', who: 'DAICHI', side: 'r', text: 'Mon travail. Le même que le tien. Juste… en plus grand.', em: 'doux, souriant' },
    { k: 'say', who: 'DAICHI', side: 'r', text: 'Tu n’as pas changé. Toujours debout au fond de la salle.', em: 'affectueux, un peu condescendant' }] },
  { type: 'vs', left: '31a', right: '31b', labelL: 'REN TAKEDA', labelR: 'DAICHI MORI', top: 'L’ANCIEN AMI', mood: 'epic', min: 7, lines: [
    { k: 'off', who: 'DAICHI', text: 'Tu as bien travaillé ici. Vraiment.', at: 2.2, y: 545, em: 'chaleureux, un peu condescendant' },
    { k: 'off', who: 'DAICHI', text: 'Maintenant, on va le faire à grande échelle. À ma façon.', y: 545, em: 'calme, menaçant' }] },
{ img: '31c', desc: 'L’auditorium se vide ; l’équipe autour de Ren, Daichi s’éloigne au loin', cam: 'pull', mood: 'doubt', min: 9, fx: { glow: [{ u: .5, v: .45, r: .3, col: '120,190,255', pulse: .4, a: .25 }, { u: .85, v: .4, r: .2, col: '255,60,60', pulse: .8, a: .2 }], sfx: [{ t: .4, type: 'murmur', amp: .4 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Ren… Tu le connais ?', at: .8, em: 'inquiète, doucement' },
    { k: 'say', who: 'REN', side: 'l', text: 'C’était mon meilleur ami.', em: 'le regard lointain' },
    { k: 'say', who: 'JO', side: 'r', text: '« C’était » ?', em: 'sourcil levé' },
    { k: 'say', who: 'REN', side: 'l', text: '…Je ne sais plus.', at: 7.0, em: 'après un long silence' }] },
  { img: '31d', desc: 'La nuit, Ren seul sur le toit, de dos, devant les lumières de la ville', cam: 'pull', mood: 'night', min: 10, fx: {
    gauge: { t: 1.0, from: .92, to: .88, ...G, ...REN, label: 'MODE SÉRÉNITÉ' }, heartbeat: [6, 9] }, lines: [
    { k: 'think', who: 'REN', text: 'Un an que je n’avais plus peur.', at: 1.6, em: 'intime' },
    { k: 'think', who: 'REN', text: 'Et il a suffi d’une poignée de main.', em: 'troublé' },
    { k: 'narr', who: 'NARRATEUR', text: 'Sur l’écran du hall, l’équipe pilote est toujours vingt-troisième. Mais ce soir, ce n’est pas le classement qui inquiète Ren.', em: 'grave' }] },
    { type: 'black', mood: 'silence', min: 6, fx: { nextEp: { t: .6, title: 'L’INDICE' } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Prochain épisode : « L’indice ».', at: 2.4 }] },

  // ---------------- SCÈNE POST-GÉNÉRIQUE ----------------
  { img: '33', desc: 'Siège Hegemon : Monsieur H., sans visage, devant un mur d’écrans', cam: 'push', mood: 'teaser', min: 12, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'SIÈGE DE HEGEMON — AU MÊME MOMENT' }], glint: [{ t: 1.4, x: .58, y: .3 }], sfx: [{ t: .8, type: 'sting', amp: .7 }], logo2: 10.0, fadeOut: 1.6 }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'r', text: 'Alors, monsieur Mori ? Il vous a reconnu ?', at: 2.0, em: 'voix grave, très calme' },
    { k: 'off', who: 'DAICHI', text: 'Il m’a reconnu.', em: 'au téléphone, posé' },
    { k: 'say', who: 'MONSIEUR H.', side: 'r', text: 'Bien. Les gens résistent aux étrangers. Jamais à leurs amis.', em: 'très calme, satisfait' }] },
];
