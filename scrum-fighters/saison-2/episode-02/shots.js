// SCRUM FIGHTERS — Saison 2, épisode 2 « L’indice » — découpage plan par plan (script : script-episode-02.md)
// img : numéro de l'illustration (images/NN_xxx.png). Réutilisées de l'épisode 1 : 02 (écran de classement vierge, aussi aux plans 24 et 42),
// 08 (la Tour, carton titre), 11 (bureau d'Hélène), 17a / 17b (écran VS Ren / Daichi, fonds verts), 56 (Monsieur H.).
// Répliques S2E02-001 à 117, dans l'ordre de voix-episode-02.csv. Le narrateur est doublé (voix Charon).
// Jauge de Ren (mode sérénité) : 88 % (fin de l'épisode 1) → 84 % (plan 19) → 78 % (plan 53).
// Jauge « confiance de l'équipe » (première apparition) : 100 → 70 (plan 26) → 55 (31) → 80 (39) → 95 (43).
// Pratiques mises en scène : loi de Goodhart, no estimate, Kanban (limites de travail en cours), délai client (lean),
// recherche utilisateurs et voix du client (discovery produit).
window.EP_TITLE = 'L’indice';
window.SEASON_TITLE = 'L’EMPIRE HEGEMON';
window.HOLD = { calme: 2.0, dialogue: .8 };  // respiration en fin de plan, comme à l'épisode 1 (cible : environ 11 min)
const G = { x: 380, y: 640 };
const REN = { col: '#4ab0ff', label: 'MODE SÉRÉNITÉ' };
const TEAM = { col: '#ffc83a', label: 'CONFIANCE DE L’ÉQUIPE' };
const RANK = (n, s) => [['INDICE DE VÉLOCITÉ HEGEMON', .64, .15], ['1. ÉQUIPE PHÉNIX — 168', .36, .31], [`${n}. ÉQUIPE PILOTE — ${s}`, .36, .78]];

window.SHOTS = [
  // ---------------- ACTE 1 : LE CLASSEMENT ----------------
  { img: '01', desc: 'L’open space le matin, l’écran de classement géant domine la salle', cam: { z0: 1.45, x0: .49, y0: .05, z1: 1.0, x1: .5, y1: .5 }, mood: 'tension', min: 10, fx: {
    glow: { u: .5, v: .22, r: .3, col: '200,225,255', flick: .15, a: .3 }, scan: { a: .15 },
    sfx: [{ t: .3, type: 'murmur', amp: .35 }, { t: 5.0, type: 'beep', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .86], text: 'Deux semaines après l’arrivée de Daichi Mori.', at: 1.4 },
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .86], text: 'Le classement se met à jour toutes les heures. Plus personne ne lève les yeux de l’écran.' }] },
  { img: '02', desc: 'Gros plan sur l’écran de classement', cam: 'push', mood: 'drama', min: 9, fx: {
    glow: { u: .5, v: .5, r: .45, col: '140,200,255', flick: .2, a: .25 }, sfx: [{ t: .3, type: 'beep' }, { t: 1.4, type: 'alarm', amp: .3 }],
    posterLabels: RANK(23, 58) }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Cinquante-huit. On a encore perdu trois points.', at: 2.0, em: 'abattue' },
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Phénix a gagné vingt-six points en une semaine. Ils ont livré quoi ?', em: 'incrédule' },
    { k: 'say', who: 'JO', side: 'r', text: 'Rien. J’ai regardé les mises en production. Zéro.', em: 'pince-sans-rire' }] },
  { img: '03', desc: 'Le daily de l’équipe pilote, Kevin chronomètre', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .5, y1: .35 }, mood: 'calm', min: 9, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'DAILY — 9H30' }], sunbeams: { u: .4, v: 0, ang: .5, col: '255,245,215', a: .25 }, glint: [{ t: .7, x: .25, y: .62 }], sfx: [{ t: .6, type: 'beep', amp: .5 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .8], text: 'Hier, on a livré le paiement en trois fois. Douze clients nous l’avaient demandé en entretien.', at: .8, em: 'fière' },
    { k: 'say', who: 'MARCO', side: 'l', pos: [.2, .8], text: 'Et zéro bug en recette. Je l’ai cassé dans tous les sens.', em: 'satisfait' },
    { k: 'say', who: 'YUKI', side: 'r', pos: [.54, .8], text: 'Et ça ne compte pour rien.', em: 'les yeux sur l’écran, amère' }] },
  { img: '04', desc: 'Ren pose la main sur le tableau, Yuki détourne la tête', cam: 'push', mood: 'doubt', min: 7, fx: { sunbeams: { u: .6, v: 0, ang: .4, col: '255,245,215', a: .2 }, heartbeat: [.4, 3] }, lines: [
    { k: 'say', who: 'REN', side: 'l', pos: [.02, .8], text: 'Ça compte pour les clients, Yuki. C’est eux qu’on sert.', at: .8, em: 'doux' },
    { k: 'say', who: 'YUKI', side: 'r', pos: [.54, .8], text: 'Les clients ne décident pas qui reste dans la Tour.', em: 'tendue, elle détourne la tête' }] },
  { img: '05', desc: 'Deux développeurs se tapent dans la main devant l’écran', cam: { z0: 1.12, x0: .5, y0: .3, z1: 1.0, x1: .5, y1: .5 }, mood: 'comedy', min: 7, fx: { glint: [{ t: .6, x: .5, y: .28 }], speed: .15,
    impact: [{ t: .6, end: 2.4, text: 'CLAP !', x: .5, y: .12, size: 90, rot: -.08, sfx: 'bam', shake: 6 }] }, lines: [
    { k: 'say', who: 'DÉV 1', side: 'l', pos: [.02, .8], text: 'Huitièmes ! Pour une histoire de connexion à treize points !', at: 1.0, em: 'surexcité' },
    { k: 'say', who: 'DÉV 2', side: 'r', pos: [.54, .8], text: 'Personne ne vérifie. Phénix fait pareil.', em: 'rigolard' }] },
  { img: '06', desc: 'Gérard s’arrête devant l’équipe, tablette à la main', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .5, y1: .3 }, mood: 'villain', min: 11, fx: {
    heartbeat: [7.5, 11], glint: [{ t: .6, x: .28, y: .245 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', pos: [.02, .8], text: 'Équipe pilote. Vingt-troisième. Encore.', at: .8, em: 'sec, faussement triomphant' },
    { k: 'say', who: 'GÉRARD', side: 'l', pos: [.02, .8], text: 'Vous qui aimez tant la transparence, Takeda… La voilà, votre transparence.', em: 'grinçant' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Ce chiffre ne dit pas ce que vous croyez, Gérard.', em: 'calme' },
    { k: 'say', who: 'GÉRARD', side: 'l', pos: [.02, .8], text: 'Ce que je crois n’a plus aucune importance.', em: 'à voix basse, un œil vers le plafond' }] },
  { img: '07', desc: 'Gros plan au plafond : un petit capteur noir à lumière verte', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.5, x1: .47, y1: .45 }, mood: 'villain', min: 6, fx: {
    glow: { u: .466, v: .458, r: .06, col: '90,255,140', pulse: 1.5, a: .6 }, sfx: [{ t: .5, type: 'beep', amp: .5 }, { t: 2.5, type: 'beep', amp: .4 }, { t: 4.5, type: 'beep', amp: .3 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .86], text: 'Au plafond, une petite lumière verte clignote. Elle ne s’éteint jamais.', at: 1.2, em: 'inquiétant' }] },
  { img: '08', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'SAISON 2 — ÉPISODE 2 — L’INDICE' } } },

  // ---------------- ACTE 2 : LA MENACE ----------------
  { img: '09', desc: 'Les écrans de l’open space affichent Daichi en vidéo', cam: { z0: 1.7, x0: .5, y0: .1, z1: 1.0, x1: .5, y1: .5 }, mood: 'villain', min: 10, fx: {
    scan: { a: .3 }, glow: { u: .5, v: .24, r: .35, col: '170,210,255', flick: .4, a: .25 }, sfx: [{ t: .3, type: 'beep', amp: .6 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'r', pos: [.54, .8], text: 'Bonjour à tous. Hegemon croit en vous. Et pour que chacun puisse grandir…', at: 1.0, em: 'voix chaleureuse, en vidéo' },
    { k: 'say', who: 'DAICHI', side: 'r', pos: [.54, .8], text: '…les trois dernières équipes du trimestre seront réorganisées.', em: 'toujours souriant, glaçant' }] },
  { img: '10', desc: 'L’open space figé, les têtes se tournent vers l’équipe pilote', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.3, x1: .52, y1: .5 }, mood: 'drama', min: 9, fx: {
    speed: .2, heartbeat: [.3, 5], sfx: [{ t: .2, type: 'sting', amp: .6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .012], text: 'Réorganisées. Le mot est doux. Tout le monde sait ce qu’il veut dire.', at: 1.0 },
    { k: 'whisper', who: 'MARCO', pos: [.28, .02], text: 'En trente ans, « réorganisé », ça a toujours voulu dire la même chose. Des cartons.', em: 'amer' }] },
  { img: '11', desc: 'Le bureau d’Hélène, Ren debout devant elle', cam: { z0: 1.2, x0: .45, y0: .45, z1: 1.1, x1: .5, y1: .45 }, mood: 'doubt', min: 9, fx: { sunbeams: { u: .9, v: .12, ang: 2.5, col: '255,230,180', a: .5 } }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'J’ai demandé les critères de réorganisation. On m’a répondu : « confidentiel ».', at: .8, em: 'lasse' },
    { k: 'say', who: 'REN', side: 'r', text: 'Même pour la CEO ?', em: 'surpris' },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Surtout pour la CEO.', em: 'amère' }] },
  { img: '12', desc: 'Le toit à midi, l’équipe sur le muret, les sandwichs à peine entamés', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .5, y1: .3 }, mood: 'doubt', min: 10, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'MIDI — SUR LE TOIT' }], sunbeams: { u: .5, v: 0, ang: .2, col: '255,250,230', a: .25 } }, lines: [
    { k: 'say', who: 'JO', side: 'l', pos: [.02, .8], text: 'Il reste six semaines dans le trimestre. Trois sprints.', at: .8, em: 'il compte sur ses doigts' },
    { k: 'say', who: 'KEVIN', side: 'l', pos: [.02, .8], text: 'Si on reste derniers, ils séparent l’équipe ?', em: 'inquiet' },
    { k: 'say', who: 'SOFIA', side: 'r', pos: [.54, .8], text: 'Ils ne peuvent pas faire ça. Pas après tout ce qu’on a livré.', em: 'indignée' },
    { k: 'say', who: 'MARCO', side: 'r', pos: [.54, .8], text: 'Ils peuvent tout faire, Sofia. Ils ont acheté la Tour.', em: 'sombre' }] },
  { img: '13', desc: 'Ren debout, dos à la ville, face à l’équipe', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .5, y1: .15 }, mood: 'hero', min: 9, fx: { sunbeams: { u: .2, v: 0, ang: .4, col: '225,240,255', a: .25 }, sfx: [{ t: .2, type: 'whoosh', amp: .3 }],
    glow: { u: .5, v: .35, r: .3, col: '90,170,255', pulse: .6, a: .2 } }, lines: [
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .77], text: 'On ne jouera pas à leur jeu. Si on gonfle nos chiffres, on perd la seule chose qu’ils ne peuvent pas acheter.', at: .8, em: 'déterminé, calme' },
    { k: 'say', who: 'YUKI', side: 'l', pos: [.02, .8], text: 'Et c’est quoi ?', em: 'à voix basse' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'La vérité sur ce qu’on livre.', em: 'simple, sûr de lui' }] },
  { img: '14', desc: 'Gros plan Yuki, qui fixe son sandwich sans le manger', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .5, y1: .3 }, mood: 'doubt', min: 8, fx: { darken: .15, heartbeat: [3.5, 8] }, lines: [
    { k: 'think', who: 'YUKI', pos: [.02, .8], text: 'La vérité ne paiera le loyer de personne.', at: 1.0, em: 'amère' },
    { k: 'think', who: 'YUKI', pos: [.02, .8], text: 'Si l’équipe explose, ce sera parce qu’on a été trop fiers.', em: 'une décision qui se forme' }] },

  // ---------------- ACTE 3 : LE VIEIL AMI ----------------
  { img: '15', desc: 'Le petit bureau de Ren ; Daichi entre avec deux cafés', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .55, y1: .45 }, mood: 'tension', min: 8, fx: { sunbeams: { u: .85, v: .1, ang: 2.5, col: '255,225,170', a: .35 }, glint: [{ t: 9, x: .492, y: .76 }],
    sfx: [{ t: .3, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.02, .8], text: 'Café noir, sans sucre. Certaines choses ne changent pas.', at: 1.0, em: 'chaleureux, complice' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Qu’est-ce que tu fais ici, Daichi ?', em: 'sur ses gardes' }] },
  { img: '16', desc: 'Daichi sur le coin du bureau regarde la tasse d’Okabe', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.15, x1: .47, y1: .5 }, mood: 'soft', min: 10, fx: {
    glint: [{ t: 1.0, x: .47, y: .75 }], sunbeams: { u: .1, v: .1, ang: .6, col: '255,215,160', a: .3 } }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.02, .8], text: 'Tu as gardé la tasse d’Okabe.', at: 1.6, em: 'nostalgique' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Elle me rappelle d’où je viens.', em: 'posé' },
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.02, .8], text: 'Moi aussi, je me souviens d’où on vient. C’est pour ça que je fais ce que je fais.', em: 'doucement, une ombre dans la voix' }] },
  { type: 'vs', left: '17a', right: '17b', labelL: 'REN TAKEDA', labelR: 'DAICHI MORI', top: 'LE MIROIR', mood: 'epic', min: 8, lines: [
    { k: 'off', who: 'REN', text: 'Ton indice pousse les équipes à mentir.', at: 2.2, y: 545, em: 'ferme' },
    { k: 'off', who: 'DAICHI', text: 'Mon indice montre qui joue le jeu. Les équipes mentent toutes seules, Ren.', y: 545, em: 'calme, souriant' },
    { k: 'off', who: 'DAICHI', text: 'Je ne fais que leur tendre un miroir.', y: 545, em: 'doux, implacable' }] },
  { img: '18', desc: 'Daichi à la porte, il se retourne, sourire', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.25, x1: .56, y1: .15 }, mood: 'villain', min: 9, fx: { sfx: [{ t: .2, type: 'clunk', amp: .4 }],
    glow: { u: .56, v: .35, r: .3, col: '255,70,70', pulse: .7, a: .22 } }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.02, .8], text: 'Tu es dernier. Je ne peux pas te protéger si tu restes dernier.', at: .8, em: 'faussement bienveillant' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Je ne t’ai jamais demandé de me protéger.', em: 'sec' },
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.02, .8], text: 'Non. La dernière fois non plus.', em: 'très doucement, ça frappe juste' }] },
  { img: '19', desc: 'Ren seul, la main serrée sur la tasse d’Okabe', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .5, y1: .5 }, mood: 'doubt', min: 8, fx: { glow: { u: .3, v: .47, r: .25, col: '255,215,140', flick: .1, a: .3 },
    heartbeat: [.3, 5], gauge: { t: 1.0, from: .88, to: .84, ...G, x: 40, y: 70, ...REN } }, lines: [
    { k: 'think', who: 'REN', pos: [.54, .82], text: 'Il sait exactement où appuyer. Il l’a toujours su.', at: 2.6, em: 'troublé' }] },
  { img: '20', desc: 'Le soir, Gérard au téléphone dans son bureau vitré', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .5, y1: .2 }, mood: 'night', min: 10, fx: { glint: [{ t: 1.0, x: .5, y: .3 }],
    rain: .15, labels: [{ t: .4, x: .06, y: .08, text: 'LE SOIR' }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', pos: [.54, .8], text: 'Oui, monsieur Mori. L’équipe pilote est toujours dernière.', at: 1.0, em: 'obéissant, tendu' },
    { k: 'say', who: 'GÉRARD', side: 'r', pos: [.54, .8], text: 'Takeda ? Non. Il ne se doute de rien.', em: 'empressé' },
    { k: 'think', who: 'GÉRARD', pos: [.54, .8], text: 'Il y a un an, c’est moi qui donnais les ordres au téléphone.', em: 'il raccroche, le regard vide' }] },

  // ---------------- ACTE 4 : LA TRICHE ----------------
  { img: '21', desc: 'La nuit, l’open space vide, Yuki seule devant son écran', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.35, x1: .62, y1: .7 }, mood: 'night', min: 9, fx: {
    glow: { u: .655, v: .65, r: .15, col: '160,200,255', flick: .2, a: .35 }, labels: [{ t: .4, x: .06, y: .08, text: '22H14' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .86], text: 'Ce soir-là, Yuki reste tard. Encore.', at: 1.2 },
    { k: 'think', who: 'YUKI', pos: [.02, .8], text: 'Trois points… cinq. Cinq… huit.', em: 'hésitante, puis décidée' }] },
  { img: '22', desc: 'Gros plan sur l’écran de Yuki : les estimations changent', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.15, x1: .52, y1: .2 }, mood: 'tension', min: 8, fx: { glow: { u: .5, v: .36, r: .35, col: '170,215,255', flick: .15, a: .25 },
    heartbeat: [.5, 8], sfx: [{ t: 1.2, type: 'beep', amp: .4 }, { t: 2.4, type: 'beep', amp: .4 }, { t: 3.6, type: 'beep', amp: .4 }],
    labels: [{ t: 1.2, x: .56, y: .19, text: '3 → 5' }, { t: 2.4, x: .56, y: .31, text: '5 → 8' }, { t: 3.6, x: .56, y: .43, text: '8 → 13' }] }, lines: [
    { k: 'whisper', who: 'YUKI', pos: [.02, .06], text: 'Ce n’est pas mentir. C’est… de la marge.', at: 4.4, em: 'elle se convainc' }] },
  { img: '23', desc: 'La salle serveurs, Jo devant les journaux des sondes', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .52, y1: .35 }, mood: 'night', min: 7, fx: { sfx: [{ t: .8, type: 'beep', amp: .35 }],
    scan: { a: .35 }, glow: { u: .33, v: .5, r: .35, col: '120,255,170', flick: .3, a: .3 } }, lines: [
    { k: 'think', who: 'JO', pos: [.54, .82], text: 'Les sondes enregistrent chaque clic. Même à vingt-deux heures.', at: 1.0, em: 'méfiant' }] },
  { img: '02', desc: 'Le lendemain : l’équipe pilote remonte au classement', cam: 'pull', mood: 'comedy', min: 8, fx: {
    glow: { u: .5, v: .5, r: .45, col: '140,255,180', flick: .2, a: .2 }, sfx: [{ t: .3, type: 'fanfare', amp: .4 }],
    labels: [{ t: .2, x: .06, y: .08, text: 'LE LENDEMAIN MATIN' }], posterLabels: RANK(19, 81) }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'On remonte ! Dix-neuvièmes ! Comment c’est possible ?', at: 1.4, em: 'ravi' },
    { k: 'say', who: 'MARCO', side: 'r', text: 'On a livré la même chose que la semaine dernière. Exactement la même.', em: 'sourcils froncés' }] },
  { img: '25', desc: 'Yuki, sourire forcé ; Sofia la regarde en plissant les yeux', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .55, y1: .3 }, mood: 'tension', min: 8, fx: { sunbeams: { u: .2, v: 0, ang: .5, col: '255,245,215', a: .22 }, glint: [{ t: 1.2, x: .34, y: .44 }], sfx: [{ t: 1.2, type: 'sting', amp: .4 }] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', pos: [.02, .8], text: 'On a peut-être… mieux estimé, cette fois.', at: .8, em: 'sourire forcé, gênée' },
    { k: 'think', who: 'SOFIA', pos: [.54, .8], text: 'Mieux estimé ? On n’a fait aucune séance d’estimation.', em: 'soupçonneuse' }] },
  { img: '26', desc: 'Sofia à son bureau ouvre l’historique du backlog', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .45, y1: .4 }, mood: 'drama', min: 10, fx: {
    labels: [{ t: .8, x: .02, y: .05, text: 'HISTORIQUE : 14 HISTOIRES MODIFIÉES PAR YUKI, 22 H 14' }], glow: { u: .6, v: .7, r: .3, col: '170,215,255', flick: .15, a: .22 },
    heartbeat: [2.5, 10], gauge: { t: 5.0, from: 1, to: .7, ...G, x: 40, y: 660, ...TEAM }, sfx: [{ t: 2.2, type: 'sting', amp: .7 }] }, lines: [
    { k: 'think', who: 'SOFIA', pos: [.55, .8], text: 'Quatorze histoires. Toutes modifiées. Hier soir.', at: 2.4, em: 'choquée' },
    { k: 'whisper', who: 'SOFIA', pos: [.72, .78], text: 'Yuki… Non.', em: 'blessée' }] },

  // ---------------- ACTE 5 : LA TRAHISON ----------------
  { img: '27', desc: 'Petite salle vitrée : Sofia face à Yuki, l’ordinateur entre elles', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .5, y1: .3 }, mood: 'drama', min: 8, fx: { speed: .15, sfx: [{ t: .1, type: 'clunk', amp: .5 }], heartbeat: [.5, 5] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .8], text: 'Tu as doublé toutes les estimations. Sans rien dire à personne.', at: .8, em: 'en colère, la voix qui tremble' },
    { k: 'say', who: 'YUKI', side: 'r', pos: [.54, .8], text: 'Pour nous sauver ! Tu préfères qu’on soit séparés ?', em: 'sur la défensive' }] },
  { img: '28', desc: 'Gros plan Sofia, blessée', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .48, y1: .3 }, mood: 'drama', min: 9, fx: { glint: [{ t: 9, x: .447, y: .38 }], tunnel: { t: .3, end: 3.5, max: .3 }, heartbeat: [.4, 3.5] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .77], text: 'Je préfère qu’on soit séparés plutôt que de devenir l’équipe Phénix.', at: .8, em: 'blessée, ferme' },
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .77], text: 'J’ai défendu nos chiffres devant les clients. Devant Hélène. Tu m’as fait mentir sans me demander.', em: 'les larmes aux yeux' }] },
  { img: '29', desc: 'Yuki, les larmes aux yeux, elle crie', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .5, y1: .45 }, mood: 'drama', min: 9, fx: {
    speed: .35, impact: [{ t: .5, text: '!!', x: .84, y: .2, end: 4, size: 110, rot: .1, sfx: 'impact', shake: 10, flash: .1 }] }, lines: [
    { k: 'say', who: 'YUKI', side: 'r', pos: [.54, .8], text: 'Facile, pour toi ! Tu es PO, on aura toujours besoin de toi !', at: .8, em: 'elle crie, en larmes' },
    { k: 'say', who: 'YUKI', side: 'r', pos: [.54, .8], text: 'Moi, je suis la dernière arrivée. Si on coupe, c’est moi qu’on coupe.', em: 'désespérée, la voix brisée' }] },
  { img: '30', desc: 'Ren ouvre la porte, Marco derrière la vitre', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .35, y1: .3 }, mood: 'tension', min: 5, fx: { speed: .15,
    sfx: [{ t: .2, type: 'clunk', amp: .6 }] }, lines: [
    { k: 'say', who: 'REN', side: 'l', pos: [.02, .8], text: 'Arrêtez. Toutes les deux.', at: .7, em: 'ferme, sans crier' }] },
  { img: '31', desc: 'Sofia sort et passe devant Ren sans le regarder', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .5, y1: 0 }, mood: 'doubt', min: 8, fx: { darken: .12, sfx: [{ t: .2, type: 'whoosh', amp: .25 }],
    gauge: { t: 1.0, from: .7, to: .55, ...G, x: 40, y: 70, ...TEAM }, heartbeat: [1, 4] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .8], text: 'Tu savais ?', at: 2.4, em: 'froide' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Non. Mais j’aurais dû le voir venir.', em: 'touché, honnête' }] },

  // ---------------- ACTE 6 : LE THERMOMÈTRE ----------------
  { img: '32', desc: 'La salle de rétro : l’équipe tendue, Ren tient un thermomètre', cam: { z0: 1.12, x0: 0.6, y0: 0.35, z1: 1.0, x1: 0.5, y1: 0.5 }, mood: 'calm', min: 8, fx: { glint: [{ t: 5.5, x: .815, y: .355 }], glow: { u: .81, v: .36, r: .12, col: '255,240,200', pulse: .6, a: .25 }, sfx: [{ t: .3, type: 'murmur', amp: .2 }],
    labels: [{ t: .4, x: .06, y: .08, text: 'LE LENDEMAIN' }] }, lines: [
    { k: 'narr', pos: [.01, .86], who: 'NARRATEUR', text: 'Le lendemain, Ren réunit l’équipe. Sans tableau. Sans post-its.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', pos: [0.54, 0.8], text: 'J’ai apporté quelque chose.', em: 'calme, un sourire' }] },
  { img: '33', desc: 'Gros plan : Ren frotte le thermomètre entre ses paumes', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.25, x1: .5, y1: .55 }, mood: 'analysis', min: 9, fx: { glow: { u: .5, v: .575, r: .16, col: '255,120,70', pulse: 1.2, a: .4 }, glint: [{ t: 6.5, x: .5, y: .575 }], heartbeat: [4.5, 9],
    labels: [{ t: 2.5, x: .04, y: .06, text: '37,0°' }, { t: 4.5, x: .04, y: .16, text: '38,5°' }, { t: 6.5, x: .04, y: .26, text: '40,1°' }],
    sfx: [{ t: 2.5, type: 'beep', amp: .4 }, { t: 4.5, type: 'beep', amp: .5 }, { t: 6.5, type: 'beep', amp: .6 }] }, lines: [
    { k: 'say', who: 'REN', side: 'l', pos: [.55, .8], text: 'Si je frotte ce thermomètre entre mes mains… il monte.', at: .8, em: 'joueur, pédagogue' },
    { k: 'say', who: 'REN', side: 'l', pos: [.55, .8], text: 'Trente-huit. Trente-neuf. Quarante. J’ai de la fièvre ?', em: 'faussement inquiet' }] },
  { img: '34', desc: 'Kevin, hésitant', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .5, y1: .25 }, mood: 'comedy', min: 5, fx: { glint: [{ t: .7, x: .35, y: .39 }], sfx: [{ t: .6, type: 'whoosh', amp: .3 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', pos: [.02, .8], text: 'Non… Vous avez juste chauffé le thermomètre.', at: .8, em: 'hésitant, il comprend' }] },
  { img: '35', desc: 'Ren, calme, une légère aura bleue', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.15, x1: .48, y1: .3 }, mood: 'hero', min: 8, fx: { glint: [{ t: 1.2, x: .325, y: .51 }], sfx: [{ t: .2, type: 'whoosh', amp: .3 }],
    glow: { u: .5, v: .45, r: .35, col: '90,170,255', pulse: .6, a: .3 }, sunbeams: { u: .2, v: 0, ang: .5, col: '200,225,255', a: .25 } }, lines: [
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Si tu veux que le thermomètre monte, tu n’as pas besoin de soigner la fièvre.', at: .8, em: 'serein' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Il suffit de le chauffer.', em: 'un temps, puis simple' }] },
  { img: '36', desc: 'Ren face à l’équipe, le classement derrière la vitre', cam: { z0: 1.14, x0: .75, y0: .3, z1: 1.0, x1: .5, y1: .5 }, mood: 'analysis', min: 11, fx: {
    labels: [{ t: 1.0, x: .06, y: .08, text: 'LOI DE GOODHART' }], glint: [{ t: 1.0, x: .2, y: .1 }],
    glow: { u: .535, v: .37, r: .24, col: '255,60,60', pulse: .8, a: .35 }, sfx: [{ t: 1.0, type: 'gong', amp: .3 }] }, lines: [
    { k: 'say', who: 'REN', side: 'r', pos: [.02, .77], text: 'Ça a un nom : la loi de Goodhart. Quand une mesure devient un objectif, elle cesse d’être une bonne mesure.', at: 1.4, em: 'posé, clair' },
    { k: 'say', who: 'REN', side: 'r', pos: [.02, .77], text: 'Hegemon ne regarde plus les clients. Il regarde le thermomètre. Et toute la Tour le frotte.', em: 'grave' }] },
  { img: '37', desc: 'Yuki, la tête baissée', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.15, x1: 0.5, y1: 0.25 }, mood: 'soft', min: 8, fx: { darken: .15, heartbeat: [.6, 3] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', pos: [.02, .78], text: 'Et moi, je l’ai frotté aussi.', at: 1.0, em: 'tout bas, honteuse' },
    { k: 'say', who: 'YUKI', side: 'l', pos: [.02, .78], text: 'Je voulais juste qu’on reste ensemble.', em: 'la voix qui tremble' }] },
  { img: '38', desc: 'Marco pose la main sur l’épaule de Yuki', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: 0.55, y1: 0.35 }, mood: 'soft', min: 10, fx: { sunbeams: { u: .1, v: 0, ang: .7, col: '255,235,200', a: .22 }, heartbeat: [1, 5], glow: { u: .5, v: .4, r: .35, col: '255,230,190', pulse: .3, a: .25 } }, lines: [
    { k: 'say', who: 'MARCO', side: 'l', pos: [.02, .78], text: 'Tu sais combien de rapports verts j’ai signés sur des projets rouges, petite ? Pendant vingt ans.', at: .8, em: 'doux, un sourire amer' },
    { k: 'say', who: 'MARCO', side: 'l', pos: [.02, .78], text: 'Ça n’a jamais sauvé personne. Ça a juste repoussé le jour où tout explose.', em: 'sage' }] },
  { img: '39', desc: 'Sofia, bras croisés, se radoucit', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: 0.5, y1: 0 }, mood: 'hope', min: 8, fx: { glow: { u: .5, v: .4, r: .4, col: '255,225,180', pulse: .3, a: .2 },
    gauge: { t: 1.0, from: .55, to: .8, ...G, x: 40, y: 70, ...TEAM }, sunbeams: { u: .85, v: 0, ang: .8, col: '255,225,170', a: .3 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'r', pos: [.54, .78], text: 'Tu aurais dû nous le dire, Yuki. On aurait eu peur ensemble.', at: 1.8, em: 'adoucie, émue' },
    { k: 'say', who: 'YUKI', side: 'l', pos: [.02, .78], text: '…Pardon.', em: 'tout bas' }] },
  { img: '40', desc: 'Jo, adossé au mur, bras croisés', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: 0.65, y1: 0.2 }, mood: 'tension', min: 9, fx: { darken: .15, labels: [{ t: 2.2, x: .06, y: .08, text: 'JOURNAL DES SONDES : TOUT EST ENREGISTRÉ' }], sfx: [{ t: 2.2, type: 'beep', amp: .4 }],
    glint: [{ t: 3.5, x: .27, y: .1 }] }, lines: [
    { k: 'say', who: 'JO', side: 'l', pos: [.02, .78], text: 'Et pour info : les sondes enregistrent tout. Chaque modification, avec l’heure et le nom.', at: .8, em: 'pince-sans-rire, sérieux' },
    { k: 'say', who: 'JO', side: 'l', pos: [.02, .78], text: 'Si quelqu’un regarde un jour, ce n’est pas Phénix qu’ils choisiront de regarder. C’est nous.', em: 'grave' }] },

  // ---------------- ACTE 7 : LE CHOIX ----------------
  { img: '41', desc: 'L’équipe autour de la table, penchée vers le centre', cam: { z0: 1.15, x0: .5, y0: .35, z1: 1.0, x1: .5, y1: .5 }, mood: 'hope', min: 9, fx: { glow: { u: .5, v: .45, r: .3, col: '120,190,255', pulse: .4, a: .25 }, sfx: [{ t: .6, type: 'riser', amp: .4 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', pos: [.02, .78], text: 'Alors on fait quoi ? On remet les vraies estimations ?', at: .8, em: 'hésitant' },
    { k: 'say', who: 'SOFIA', side: 'r', pos: [.54, .78], text: 'Mieux : on arrête d’estimer en points. On compte ce qu’on termine, et combien de jours un client attend sa demande.', em: 'décidée' }] },
  { img: '43c', desc: 'Toute l’équipe lève le poing', cam: { z0: 1.15, x0: .5, y0: .2, z1: 1.0, x1: .5, y1: .5 }, mood: 'hope', min: 3.5, fx: {
    impact: [{ t: .4, text: 'OUI !', x: .5, y: .12, end: 2.6, size: 90 }], sunbeams: { u: .1, v: 0, ang: .7, col: '255,230,170', a: .35 },
    glint: [{ t: .5, x: .3, y: .18 }, { t: .7, x: .545, y: .25 }, { t: .9, x: .76, y: .18 }], sfx: [{ t: .3, type: 'fanfare', amp: .4 }] }, lines: [] },
  { img: '02', desc: 'Le classement repasse à 23', cam: 'push', mood: 'hope', min: 7, fx: {
    glow: { u: .5, v: .5, r: .45, col: '140,200,255', flick: .2, a: .2 }, sfx: [{ t: .5, type: 'beep', amp: .6 }], posterLabels: RANK(23, 58) }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'C’est fait. Vingt-troisièmes.', at: 1.2, em: 'soulagée, presque fière' },
    { k: 'say', who: 'JO', side: 'r', text: 'Bienvenue à la maison.', em: 'un demi-sourire' }] },
  { img: '43', desc: 'Ren sourit ; l’équipe se tourne vers lui', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.06, x1: .5, y1: .4 }, mood: 'hope', min: 10, fx: { glint: [{ t: 2.4, x: .73, y: .36 }], sunbeams: { u: .1, v: 0, ang: .7, col: '255,235,190', a: .25 },
    gauge: { t: 1.0, from: .8, to: .95, ...G, x: 40, y: 72, ...TEAM } }, lines: [
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .78], text: 'Et à la revue de sprint, on le dira. Devant tout le monde. Devant Daichi.', at: 2.4, em: 'calme, déterminé' },
    { k: 'say', who: 'MARCO', side: 'l', pos: [.02, .78], text: 'Tu veux qu’on avoue qu’on a triché ?', em: 'sceptique' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .78], text: 'Je veux qu’on explique pourquoi on a arrêté.', em: 'un sourire' }] },
  { img: '43b', desc: 'Jo redessine le tableau en colonnes Kanban', cam: { z0: 1.35, x0: 0.12, y0: 0.4, z1: 1.0, x1: 0.5, y1: 0.5 }, mood: 'comedy', min: 10, fx: {
    labels: [{ t: .4, x: .62, y: .06, text: 'KANBAN : LIMITER LE TRAVAIL EN COURS' }], glint: [{ t: 1.2, x: .24, y: .33 }, { t: 2.2, x: .285, y: .3 }],
    posterLabels: [['À FAIRE', .11, .195], ['EN COURS (MAX 3)', .19, .47], ['EN TEST (MAX 2)', .255, .555], ['CHEZ LE CLIENT', .31, .64]] }, lines: [
    { k: 'say', who: 'JO', side: 'l', pos: [0.02, 0.78], text: 'Et on limite le travail en cours. Trois cartes maximum. Fini de tout commencer sans rien finir.', at: 1.0, em: 'méthodique' },
    { k: 'say', who: 'MARCO', side: 'r', pos: [0.54, 0.78], text: '« Arrêter de commencer, commencer à finir. » Il m’a fallu trente ans pour comprendre cette phrase.', em: 'nostalgique, amusé' }] },
  { img: '44', desc: 'La nuit, sur le toit, Sofia et Ren seuls', cam: { z0: 1.08, x0: .5, y0: .3, z1: 1.0, x1: .5, y1: .5 }, mood: 'soft', min: 10, fx: { glint: [{ t: 3, x: .82, y: .2 }], sfx: [{ t: .2, type: 'whoosh', amp: .2 }],
    sunbeams: { u: .8, v: 0, ang: .7, col: '190,210,255', a: .2 }, labels: [{ t: .4, x: .06, y: .08, text: 'LA NUIT — SUR LE TOIT' }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .8], text: 'J’ai été dure avec elle.', at: 1.4, em: 'fatiguée' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Tu as été honnête. Demain, elle aura besoin que tu sois à côté d’elle.', em: 'doux' },
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .8], text: 'Je serai à côté d’elle.', em: 'un petit sourire' }] },

  // ---------------- ACTE 8 : LA REVUE DE SPRINT ----------------
  { img: '44b', desc: 'L’équipe pilote traverse l’open space, tous les regards sur elle', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.3, x1: .5, y1: .3 }, mood: 'tension', min: 4.5, fx: {
    speed: .2, heartbeat: [.3, 4], glow: { u: .5, v: .4, r: .35, col: '120,190,255', pulse: .5, a: .25 },
    sfx: [{ t: .2, type: 'murmur', amp: .4 }, { t: .4, type: 'impact', amp: .4 }, { t: 1.5, type: 'impact', amp: .4 }, { t: 2.6, type: 'riser', amp: .4 }] }, lines: [] },
  { img: '45', desc: 'La grande salle de revue, comble ; Daichi et Gérard au premier rang', cam: { z0: 1.3, x0: 0.52, y0: 0.45, z1: 1.0, x1: 0.5, y1: 0.5 }, mood: 'tension', min: 8, fx: { glint: [{ t: 1.2, x: .476, y: .527 }], heartbeat: [3, 7], sunbeams: { u: .15, v: 0, ang: .7, col: '255,240,210', a: .2 },
    labels: [{ t: .4, x: .06, y: .08, text: 'VENDREDI — REVUE DE SPRINT' }], sfx: [{ t: .3, type: 'murmur', amp: .5 }] }, lines: [
    { k: 'narr', pos: [.01, .86], who: 'NARRATEUR', text: 'Vendredi. Revue de sprint. Pour la première fois, Hegemon est dans la salle.', at: 1.4 }] },
  { img: '46', desc: 'Sofia présente ; des citations de clients s’affichent', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .42, y1: .15 }, mood: 'hope', min: 11, fx: {
    posterLabels: [['11 DEMANDES TERMINÉES', .305, .12, 1.8], ['DÉLAI CLIENT : 4 JOURS', .305, .2, 4.5], ['« ENFIN, JE PEUX PAYER EN TROIS FOIS ! »', .305, .32, 8], ['CLAIRE, CLIENTE', .305, .385, 8.4]],
    glow: { u: .305, v: .28, r: .35, col: '190,225,255', pulse: .4, a: .25 }, glint: [{ t: 1.8, x: .2, y: .1 }, { t: 8, x: .42, y: .3 }],
    sfx: [{ t: 1.8, type: 'beep', amp: .4 }, { t: 4.5, type: 'beep', amp: .4 }, { t: 8, type: 'beep', amp: .4 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .64], text: 'Ce sprint, nous avons terminé onze demandes. Un client attend en moyenne quatre jours entre sa demande et la mise en ligne. Et voici ce qu’en disent les clients, avec leurs mots.', at: 1.0, em: 'assurée, fière' }] },
  { img: '47', desc: 'Yuki s’avance, les mains qui tremblent ; Sofia juste à côté', cam: { z0: 1.0, x0: 0.5, y0: 0.5, z1: 1.2, x1: 0.42, y1: 0.2 }, mood: 'drama', min: 11, fx: { glow: { u: .43, v: .35, r: .3, col: '255,230,190', pulse: .3, a: .25 }, tunnel: { t: .3, end: 6, max: .2 }, heartbeat: [.3, 6] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', pos: [0.02, 0.76], text: 'Et je dois vous dire autre chose. La semaine dernière, j’ai doublé nos estimations. Pour monter au classement.', at: 1.2, em: 'la voix tremblante, courageuse' },
    { k: 'say', who: 'YUKI', side: 'l', pos: [0.02, 0.76], text: 'On a tout remis. Et on n’estime plus en points. Nous sommes derniers, et ce sont nos vrais chiffres.', em: 'plus ferme' }] },
  { img: '48', desc: 'Murmures ; les deux développeurs transpirent', cam: { z0: 1.12, x0: 0.4, y0: 0.4, z1: 1.12, x1: 0.6, y1: 0.4 }, mood: 'comedy', min: 7, fx: { glint: [{ t: .8, x: .365, y: .41 }, { t: 3.5, x: .64, y: .5 }], speed: .12,
    sfx: [{ t: .2, type: 'murmur', amp: .7 }] }, lines: [
    { k: 'whisper', who: 'DÉV 1', pos: [.03, .8], text: 'Elle est folle. Ils vont contrôler tout le monde.', at: .8, em: 'paniqué' },
    { k: 'whisper', who: 'DÉV 2', pos: [.55, .8], text: 'Treize points pour une connexion… Ils vont voir.', em: 'livide' }] },
  { img: '49', desc: 'Ren se lève au milieu du public', cam: { z0: 1.0, x0: 0.5, y0: 0.5, z1: 1.45, x1: .5, y1: .22 }, mood: 'hero', min: 10, fx: { glint: [{ t: .5, x: .505, y: .26 }], sfx: [{ t: .2, type: 'whoosh', amp: .5 }, { t: .5, type: 'murmur', amp: .4 }],
    glow: { u: .5, v: .32, r: .25, col: '90,170,255', pulse: .6, a: .25 } }, lines: [
    { k: 'say', who: 'REN', side: 'r', pos: [.02, .76], text: 'Votre indice mesure des points. Les points ne se comparent pas d’une équipe à l’autre. Le temps qu’un client attend, si.', at: .8, em: 'calme, clair' },
    { k: 'say', who: 'REN', side: 'r', pos: [.02, .76], text: 'Si vous voulez savoir qui travaille bien, demandez aux clients. Pas au thermomètre.', em: 'ferme, un demi-sourire' }] },
  { img: '50', desc: 'Gérard se penche vers Daichi, nerveux', cam: { z0: 1.0, x0: 0.5, y0: 0.5, z1: 1.15, x1: 0.5, y1: 0.3 }, mood: 'tension', min: 6, fx: { darken: .15, glint: [{ t: 3, x: .677, y: .515 }], heartbeat: [.3, 5] }, lines: [
    { k: 'whisper', who: 'GÉRARD', pos: [.03, .8], text: 'Monsieur Mori… Voulez-vous que j’interrompe ?', at: .8, em: 'nerveux, servile' }] },
  { img: '51', desc: 'Daichi se lève et applaudit lentement, seul', cam: { z0: 1.0, x0: 0.5, y0: 0.5, z1: 1.18, x1: 0.5, y1: 0.15 }, mood: 'villain', min: 9, fx: {
    glow: { u: .51, v: .35, r: .4, col: '255,60,60', pulse: .5, a: .3 },
    impact: [{ t: 0.6, end: 1.5, text: 'CLAP', x: 0.3, y: 0.2, size: 64, rot: -0.1, sfx: 'impact', amp: .25 }, { t: 1.8, end: 2.7, text: 'CLAP', x: 0.7, y: 0.24, size: 64, rot: 0.08, sfx: 'impact', amp: .25 }, { t: 3.0, end: 3.9, text: 'CLAP', x: 0.32, y: 0.3, size: 64, rot: 0.06, sfx: 'impact', amp: .25 }, { t: 4.2, end: 5.1, text: 'CLAP', x: 0.7, y: 0.14, size: 64, rot: -0.06, sfx: 'impact', amp: .25 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'r', pos: [0.54, 0.8], text: 'Magnifique.', at: 4.8, em: 'lentement, il applaudit' },
    { k: 'say', who: 'DAICHI', side: 'r', pos: [0.54, 0.8], text: 'Et totalement inutile.', em: 'sourire glacé' }] },
  { img: '52', desc: 'Gros plan Daichi, regard froid', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.15, x1: .5, y1: .35 }, mood: 'villain', min: 10, fx: { darken: .15, sfx: [{ t: .4, type: 'sting', amp: .4 }],
    glint: [{ t: .5, x: .58, y: .35 }], tunnel: { t: .3, end: 10, max: .25 } }, lines: [
    { k: 'say', who: 'DAICHI', side: 'r', pos: [.54, .78], text: 'L’honnêteté ne figure pas dans l’indice, Ren. Vos « délais clients » non plus. Vous êtes toujours derniers.', at: .8, em: 'poli, glacial' },
    { k: 'say', who: 'DAICHI', side: 'r', pos: [.54, .78], text: 'Et dans cinq semaines, les derniers seront réorganisés. Honnêtes ou pas.', em: 'calme, définitif' }] },
  { img: '53', desc: 'L’équipe figée devant l’écran', cam: { z0: 1.2, x0: .85, y0: .4, z1: 1.0, x1: .5, y1: .5 }, mood: 'drama', min: 8, fx: { glow: { u: .93, v: .35, r: .45, col: '255,60,60', pulse: .7, a: .25 },
    heartbeat: [.3, 5], gauge: { t: 1.0, from: .84, to: .78, ...G, x: 40, y: 660, ...REN } }, lines: [
    { k: 'think', who: 'REN', pos: [.28, .055], text: 'Il ne s’est même pas fâché. Il savait déjà comment ça finirait.', at: 2.6, em: 'ébranlé' }] },

  // ---------------- ACTE 9 : L'OFFRE ----------------
  { img: '54', desc: 'Le soir, Marco seul, son téléphone allumé', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .45, y1: .4 }, mood: 'night', min: 10, fx: { glow: { u: .64, v: .76, r: .2, col: '110,170,255', flick: .3, a: .35 }, glint: [{ t: 1.0, x: .64, y: .7 }],
    board: { t: 1.2, u0: .03, v0: .08, u1: .33, v1: .27, size: 22, text: 'Proposition : RTE Global — Hegemon Europe     De : Daichi Mori' },
    sfx: [{ t: 1.0, type: 'beep', amp: .6 }], heartbeat: [4, 10] }, lines: [
    { k: 'narr', pos: [.01, .86], who: 'NARRATEUR', text: 'Le soir même.', at: .6 },
    { k: 'think', who: 'MARCO', pos: [.02, .74], text: 'RTE Global… Le poste que j’attends depuis vingt ans.', em: 'troublé, ému' },
    { k: 'think', who: 'MARCO', pos: [.02, .74], text: 'Pourquoi maintenant ?', em: 'méfiant' }] },
  { type: 'black', mood: 'silence', min: 6, fx: { nextEp: { t: .6, title: 'LE COACH' } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Prochain épisode : « Le coach ».', at: 1.0 }] },
  { img: '56', desc: 'Siège Hegemon : Monsieur H. devant son mur d’écrans', cam: 'push', mood: 'teaser', min: 12, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'SIÈGE DE HEGEMON — CETTE NUIT' }], glint: [{ t: 1.4, x: .58, y: .3 }], sfx: [{ t: .8, type: 'sting', amp: .7 }], logo2: 10.0, fadeOut: 1.6 }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'r', text: 'Une équipe honnête… et dernière. Intéressant.', at: 2.0, em: 'voix grave, très calme' },
    { k: 'off', who: 'DAICHI', text: 'Ils se croient libres parce qu’ils disent la vérité.', em: 'au téléphone, posé' },
    { k: 'say', who: 'MONSIEUR H.', side: 'r', text: 'Retirez-leur leur testeur. Nous verrons combien de temps dure leur vérité.', em: 'très calme, implacable' }] },
];
