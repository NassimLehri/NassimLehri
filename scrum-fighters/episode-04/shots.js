// SCRUM FIGHTERS — Épisode 4 « Le craquage » — découpage plan par plan
// img : numéro de l'illustration (images/NN_xxx.png). R01 = reprise de l'épisode 1.
// Jauge de résistance de Ren : 42 % → 38 % → 31 % → 24 % → 15 % → 0 % (elle explose).
window.EP_TITLE = 'Le craquage';
const G = { x: 380, y: 640 };
window.HOLD = { calme: 3.6, dialogue: 1.4 };  // allonge les plans d'ambiance (cible : plus de 8 min)
window.SHOTS = [
  // ---------------- PRÉ-GÉNÉRIQUE : TROIS NUITS ----------------
  { img: '01', desc: 'Appartement de Ren, nuit, écran bleu et post-its froissés', cam: 'push', mood: 'night', min: 7, fx: { glow: { u: .23, v: .5, r: .35, col: '170,200,255', flick: .35, a: .5 },
    labels: [{ t: .8, x: .6, y: .2, text: 'J-3 AVANT LE PI PLANNING — 02:14' }], sfx: [{ t: 2.4, type: 'clunk', amp: .2 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Trois jours avant le grand PI Planning de Gérard Bastion.', at: 2.6 }] },
  { img: '02', desc: 'Gros plan Ren, yeux rouges, il répète à voix basse', cam: { z0: 1.0, x0: .55, y0: .45, z1: 1.15, x1: .58, y1: .42 }, mood: 'night', min: 7, fx: { glow: { u: .1, v: .72, r: .4, col: '150,190,255', flick: .3, a: .45 } }, lines: [
    { k: 'whisper', who: 'REN', pos: [.05, .08], text: 'Faits. Seulement des faits.', em: 'murmure' },
    { k: 'whisper', who: 'REN', pos: [.05, .08], text: 'Ne pas réagir. Ne pas réagir…' }] },
  { img: '01', desc: 'Le téléphone vibre sur le bureau', cam: { z0: 1.6, x0: .3, y0: .5, z1: 1.75, x1: .3, y1: .52 }, mood: 'sting', min: 6.5, fx: { glow: { u: .23, v: .5, r: .35, col: '170,200,255', flick: .35, a: .5 },
    darken: .35, sfx: [{ t: .5, type: 'clunk', amp: .6 }, { t: 1.1, type: 'clunk', amp: .6 }],
    labels: [{ t: .6, x: .06, y: .12, text: 'Gérard Bastion — 1 nouveau message' }, { t: 1.8, x: .06, y: .22, text: '« Il me faudrait aussi l’historique complet de vos 6 sprints. Pour demain 8h. »' }] } },
  { img: '03', desc: 'J-2 : Ren endormi sur son clavier', cam: 'pull', mood: 'night', min: 6, fx: { glow: { u: .3, v: .35, r: .35, col: '170,200,255', flick: .35, a: .5 },
    labels: [{ t: .4, x: .78, y: .2, text: 'J-2 — 03:40' }, { t: 1.6, x: .2, y: .34, text: 'jjjjjjjjjjjjjjjjjjjjjjjjjjjjjj' }] } },
  { img: '02', desc: 'J-1 : il ne se reconnaît plus', cam: { z0: 1.5, x0: .58, y0: .42, z1: 1.6, x1: .58, y1: .4 }, mood: 'doubt', min: 5.5, fx: { glow: { u: .1, v: .72, r: .4, col: '150,190,255', flick: .3, a: .45 },
    darken: .2, labels: [{ t: .4, x: .78, y: .2, text: 'J-1 — 01:12' }] }, lines: [
    { k: 'think', who: 'REN', text: 'C’est qui, ce type ?', at: 1.6 }] },
  { img: '04', desc: 'Jour J : Ren au bord du lit, sa main tremble', cam: 'push', mood: 'drama', min: 9, fx: {
    labels: [{ t: .4, x: .76, y: .2, text: 'JOUR J — 05:58' }], sfx: [{ t: .3, type: 'alarm', amp: .5 }],
    gauge: { t: 3.2, from: .42, to: .42, ...G } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le réveil sonne. Ren a déjà les yeux ouverts. Il n’a pas dormi.', at: 1.2 },
    { k: 'narr', who: 'NARRATEUR', text: 'On dit qu’un guerrier n’est jamais aussi dangereux que lorsqu’il n’a plus rien à perdre.' },
    { k: 'narr', who: 'NARRATEUR', text: 'Mais un guerrier qui n’a pas dormi depuis trois jours… n’est dangereux que pour lui-même.' }] },
  { img: 'R01', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'ÉPISODE 4 — LE CRAQUAGE' } } },

  // ---------------- ACTE 1 : LES PRÉPARATIFS ----------------
  { img: '05', desc: 'La Tour à l’aube, immense bannière sur la façade', cam: 'up', mood: 'pompous', min: 7, fx: { sunbeams: { u: 1.0, v: .55, ang: 3.25, a: .7, spread: .06 },
    labels: [{ t: 1.4, x: .42, y: .5, text: 'PI PLANNING' }, { t: 2.0, x: .38, y: .58, text: 'ENSEMBLE VERS L’EXCELLENCE' }], sfx: [{ t: .4, type: 'fanfare', amp: .4 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le jour du PI Planning. Cent vingt personnes. Une seule vérité autorisée.', at: 2.8 }] },
  { img: '06', desc: 'Auditorium vide, Gérard dirige comme un général', cam: 'panR', mood: 'pompous', min: 7, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Les chaises en rangs serrés. Je veux voir toutes les équipes depuis l’estrade.', em: 'satisfait, autoritaire' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Et le pupitre bien au centre. Bien en lumière.' }] },
  { img: '07', desc: 'Gérard place Kevin et sa caméra face au pupitre', cam: 'push', mood: 'villain', min: 8, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Kevin, je veux la caméra ici. Cadrée sur le pupitre. Pas sur moi : sur le pupitre.' },
    { k: 'say', who: 'KEVIN', side: 'r', text: 'Euh… d’accord. C’est pour la vidéo de com ?', em: 'hésitant' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'On ne sait jamais quels moments forts on va capturer.', em: 'sourire' }] },
  { img: '08', desc: 'Très gros plan : objectif de la caméra, voyant REC', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.25, x1: .52, y1: .48 }, mood: 'villain', min: 5.5, fx: {
    glint: [{ t: .6, x: .68, y: .08 }], sfx: [{ t: .6, type: 'sting' }], labels: [{ t: .8, x: .78, y: .2, text: '● REC' }] } },
  { img: '09', desc: 'Ascenseur : Ren lit un message de Yuki', cam: 'push', mood: 'soft', min: 9, fx: {
    sfx: [{ t: .5, type: 'beep' }], labels: [{ t: .7, x: .05, y: .74, text: 'Yuki : « Gérard m’a mise en astreinte pile aujourd’hui. Je ne peux pas venir. »' },
      { t: 2.0, x: .05, y: .84, text: '« Courage. Ne le laisse pas te provoquer. »' }] }, lines: [
    { k: 'think', who: 'REN', text: 'Promis.', at: 4.2, em: 'petit sourire triste' },
    { k: 'narr', who: 'NARRATEUR', text: 'Il l’écrit. Puis il l’efface. Le message reste sans réponse.' }] },
  { img: '10', desc: 'Les portes s’ouvrent : Gérard attend devant', cam: 'pull', mood: 'tension', min: 8, fx: {
    sfx: [{ t: .3, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Ren ! Quelle bonne surprise. Vous avez une mine… épouvantable.', at: 1.0 },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Vous êtes sûr d’être en état ?' },
    { k: 'say', who: 'REN', side: 'l', text: 'Je vais très bien.' },
    { k: 'whisper', who: 'GÉRARD', pos: [.58, .1], text: 'Bien sûr.', em: 'à mi-voix, en passant' }] },
  { img: '10', desc: 'Même plan, resserré sur Ren', cam: { z0: 1.7, x0: .2, y0: .38, z1: 1.8, x1: .2, y1: .36 }, mood: 'doubt', min: 5, fx: {
    gauge: { t: .6, from: .42, to: .38, ...G } } },

  // ---------------- ACTE 2 : LE TRAIN DE L'ILLUSION ----------------
  { img: '11', desc: 'Auditorium plein, Gérard sur l’estrade sous les projecteurs', cam: 'pull', mood: 'pompous', min: 9, fx: { sunbeams: [{ u: .22, v: .02, ang: 1.25, n: 3, spread: .035, col: '255,250,235', a: .8, dust: 40 }, { u: .78, v: .02, ang: 1.9, n: 3, spread: .035, col: '255,250,235', a: .8, dust: 0 }],
    sfx: [{ t: .3, type: 'murmur', amp: .6 }] }, lines: [
    { k: 'say', who: 'GÉRARD', text: 'Bienvenue à tous dans notre Train ! Aujourd’hui, nous planifions ensemble les dix prochaines semaines.', em: 'voix de tribun', at: .8 },
    { k: 'say', who: 'GÉRARD', text: 'Ensemble. Alignés. Vers l’excellence.' }] },
  { img: '12', desc: 'Ren seul au dernier rang, chaises vides autour', cam: 'push', mood: 'doubt', min: 7, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Deux chaises vides de chaque côté. Sofia et Marco, trois rangs devant, ne se retournent pas.', at: 1.0 }] },
  { img: '13', desc: 'Vue scouter : filtre vert sur l’écran et la salle', cam: 'still', mood: 'analysis', min: 11, fx: {
    scouter: { label: 'ANALYSE DU PI PLANNING', steps: [[.8, 'OBJECTIFS : CRÉÉS IL Y A 3 SEMAINES'], [3.0, 'ENGAGEMENT : SOUS CONTRAINTE'], [5.2, 'STRUCTURE : CYCLE EN V — DÉGUISEMENT 94 %']], alert: 6.4 } }, lines: [
    { k: 'think', who: 'REN', text: 'C’est une illusion. Tout est déjà décidé.', at: 7.0 },
    { k: 'think', who: 'REN', text: 'Ils planifient… ce qu’on leur a ordonné de planifier.' }] },
  { img: '14', desc: 'Ren se lève lentement', cam: 'up', mood: 'tension', min: 6, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Excusez-moi. Une question aux équipes.', at: 1.4, em: 'fort, sans micro' }] },
  { type: 'black', mood: 'silence', min: 2.5 },
  { img: '15', desc: 'Très gros plan : les yeux de Gérard, éclat satisfait', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .5, y1: .5 }, mood: 'villain', min: 5, fx: {
    glint: [{ t: 1.2, x: .62, y: .45 }], sfx: [{ t: 1.2, type: 'glint' }] }, lines: [
    { k: 'think', who: 'GÉRARD', text: 'Enfin.', at: 2.2 }] },
  { img: '14', desc: 'Même plan : Ren debout', cam: { z0: 1.3, x0: .5, y0: .4, z1: 1.4, x1: .5, y1: .38 }, mood: 'tension', min: 5, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Qui, ici, a choisi les objectifs que vous venez de planifier ?' }] },
  { img: '16', desc: 'Panoramique : visages figés, Marco baisse les yeux', cam: 'panR', mood: 'silence', min: 7.5, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Une développeuse ouvre la bouche. Croise le regard de son manager. La referme.', at: 1.6 },
    { k: 'narr', who: 'NARRATEUR', text: 'Marco baisse les yeux.' }] },
  { img: '11', desc: 'Gérard au micro, bienveillant', cam: { z0: 1.9, x0: .66, y0: .46, z1: 2.0, x1: .66, y1: .44 }, mood: 'villain', min: 7, fx: { sunbeams: [{ u: .22, v: .02, ang: 1.25, n: 3, spread: .035, col: '255,250,235', a: .8, dust: 40 }, { u: .78, v: .02, ang: 1.9, n: 3, spread: .035, col: '255,250,235', a: .8, dust: 0 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Merci, Ren. Très bonne question.', em: 'sourire bienveillant' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Venez donc nous rejoindre sur l’estrade. Ce sera plus convivial.' }] },
  { img: '17', desc: 'Ren descend l’allée centrale, 120 regards le suivent', cam: 'down', mood: 'drama', min: 8, fx: {
    heartbeat: [.3, 7], gauge: { t: 3.0, from: .38, to: .31, ...G } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Ses pas résonnent. Cent vingt regards le suivent.', at: .8 }] },

  // ---------------- ACTE 3 : LA RUPTURE ----------------
  { img: '18', desc: 'Ren et Gérard côte à côte sur l’estrade', cam: 'push', mood: 'tension', min: 7, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Puisque vous êtes là, expliquez-nous pourquoi votre pilote n’a livré qu’une seule story ce sprint.', em: 'courtoisie appuyée' }] },
  { img: '20', desc: 'Gros plan Ren, il essaie de rester calme', cam: 'push', mood: 'tension', min: 7, lines: [
    { k: 'say', who: 'REN', y: 560, text: 'Parce que quatorze demandes urgentes ont été ajoutées en plein sprint.', em: 'calme, il inspire' },
    { k: 'say', who: 'REN', y: 560, text: 'Et que ma développeuse a été réaffectée sans concertation.' }] },
  { img: '19', desc: 'Gérard se tourne vers la salle comme un comédien', cam: 'pull', mood: 'villain', min: 7, fx: {
    sfx: [{ t: 4.0, type: 'murmur', amp: .5 }], gauge: { t: 4.6, from: .31, to: .24, ...G } }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Quatorze urgences… La réalité du métier, en somme.', em: 'doucement' },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Les autres équipes y arrivent, elles.' }] },
  { img: '20', desc: 'Ren répond', cam: { z0: 1.2, x0: .5, y0: .42, z1: 1.3, x1: .5, y1: .4 }, mood: 'tension', min: 5.5, lines: [
    { k: 'say', who: 'REN', y: 560, text: 'Les autres équipes n’ont pas reçu ces urgences. Elles venaient toutes de votre bureau.' }] },
  { img: '19', desc: 'Gérard, faussement peiné, en confidence', cam: { z0: 1.5, x0: .42, y0: .36, z1: 1.6, x1: .42, y1: .34 }, mood: 'villain', min: 7, fx: {
    sfx: [{ t: .2, type: 'murmur', amp: .4 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Toujours la faute des autres, Ren. N’est-ce pas ?', em: 'voix basse au micro' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Comme dans votre ancienne entreprise.' }] },
  { img: '20', desc: 'Acouphène : le son de la salle s’étouffe', cam: { z0: 1.4, x0: .5, y0: .42, z1: 1.6, x1: .5, y1: .42 }, mood: 'silence', min: 5, fx: { muffle: { t: .3 },
    darken: .3, sfx: [{ t: .2, type: 'glint', amp: 1.5 }], gauge: { t: 1.0, from: .24, to: .15, ...G } } },
  { img: '21', desc: 'La main de Ren se crispe sur le pupitre', cam: 'push', mood: 'drama', min: 5, fx: {
    heartbeat: [.2, 5] }, lines: [
    { k: 'whisper', who: 'YUKI', pos: [.06, .1], text: 'Ne le laisse pas te provoquer.', at: .6, em: 'souvenir' }] },
  { img: '22', desc: 'Gérard chuchote à l’oreille de Ren', cam: 'push', mood: 'villain', min: 7, fx: {
    heartbeat: [.2, 7] }, lines: [
    { k: 'whisper', who: 'GÉRARD', pos: [.3, .74], text: 'Personne ne vous croit, Ren. Même pas votre équipe.', em: 'chuchoté, hors micro', at: .8 },
    { k: 'whisper', who: 'GÉRARD', pos: [.3, .74], text: 'Regardez-les.' }] },
  { img: '23', desc: 'Vue subjective : Sofia détourne les yeux, des inconnus filment', cam: 'panL', mood: 'drama', min: 6, fx: {
    heartbeat: [.2, 6] } },
  { img: '24', desc: 'Très gros plan : yeux de Ren, pupilles rétractées', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .5, y1: .5 }, mood: 'drama', min: 4.5, fx: { tunnel: { t: 0, end: 1.2, max: .6 },
    heartbeat: [.1, 4.5] } },
  { img: '19', desc: 'Gérard reprend le micro, voix forte et compatissante', cam: 'push', mood: 'villain', min: 6.5, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Je crois qu’on sait tous, ici, pourquoi votre équipe ne vous fait pas confiance.' }] },
  { type: 'parallax', bg: '11', cut: '42', mood: 'drama', min: 6, fx: {
    darken: .55, gauge: { t: .3, from: .15, to: 0, ...G },
    impact: [{ t: 3.0, text: '0 %', x: .24, y: .32, size: 140, sfx: 'glass', shake: 18, flash: .2, grad: ['#ffffff', '#ff8080', '#900000'] }] } },
  { img: '25', desc: 'L’aura rouge sombre et chaotique jaillit', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.15, x1: .55, y1: .35 }, mood: 'drama', min: 5, fx: {
    sfx: [{ t: .2, type: 'thunder', amp: .8 }, { t: .4, type: 'riser', amp: .6 }] } },
  { img: '26', desc: 'BAM : Ren frappe le pupitre et hurle', cam: 'still', mood: 'drama', min: 6.5, fx: {
    impact: [{ t: .3, text: 'BAM !', x: .8, y: .2, size: 120, rot: .12, sfx: 'bam', shake: 22, flash: .15 },
      { t: 1.4, text: 'VOUS MENTEZ !!!', x: .5, y: .82, size: 100, sfx: 'impact', shake: 16, grad: ['#ffffff', '#ff9090', '#c01010'] }] } },
  { img: '27', desc: 'Toute la salle sursaute', cam: 'pull', mood: 'drama', min: 8, fx: {
    sfx: [{ t: .2, type: 'murmur', amp: .8 }] }, lines: [
    { k: 'off', who: 'REN', text: 'VOUS SABOTEZ TOUT DEPUIS LE PREMIER JOUR !', em: 'la voix qui se brise', at: .5 },
    { k: 'off', who: 'REN', text: 'LES MESSAGES À MINUIT, LES RÉUNIONS FANTÔMES, LES RUMEURS !!!' },
    { k: 'off', who: 'REN', text: 'ET TOUT LE MONDE VOUS LAISSE FAIRE !!!' }] },
  { img: '08', desc: 'Le voyant REC clignote, impassible', cam: { z0: 2.2, x0: .68, y0: .1, z1: 2.3, x1: .68, y1: .1 }, mood: 'silence', min: 3.5, fx: {
    sfx: [{ t: .5, type: 'beep', amp: .5 }, { t: 1.5, type: 'beep', amp: .5 }, { t: 2.5, type: 'beep', amp: .5 }] } },
  { img: '28', desc: 'Ren essoufflé, l’aura retombe', cam: 'pull', mood: 'silence', min: 7, lines: [
    { k: 'think', who: 'REN', text: '…Qu’est-ce que j’ai fait ?', at: 3.6, em: 'à peine audible' }] },
  { img: '29', desc: 'Sofia, la main sur la bouche', cam: 'push', mood: 'silence', min: 4.5 },
  { img: '30', desc: 'Gérard, compassion parfaite, main sur l’épaule de Ren', cam: 'push', mood: 'villain', min: 9, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', y: 560, text: 'Ren… je pense que vous devriez prendre du repos.', em: 'voix douce, au micro', at: .8 },
    { k: 'say', who: 'GÉRARD', side: 'l', y: 560, text: 'On s’inquiète tous beaucoup pour vous.' }] },
  { img: '31', desc: 'Plongée zénithale : Ren tout petit au centre de l’estrade', cam: 'pull', mood: 'silence', min: 8, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Il pose le micro au sol. Il sort par la porte latérale.', at: 2.4 }] },

  // ---------------- ACTE 4 : 12 SECONDES ----------------
  { img: '32', desc: 'Gérard et Kevin devant le logiciel de montage', cam: 'push', mood: 'villain', min: 9, fx: {
    labels: [{ t: 2.6, x: .06, y: .86, text: 'COUPE : « VOUS MENTEZ » → MAIN SUR L’ÉPAULE' }], sfx: [{ t: 2.6, type: 'crunch', amp: .7 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Coupez ici. Et ici.', at: .8 },
    { k: 'narr', who: 'NARRATEUR', text: 'Les provocations. L’ancienne entreprise. Le chuchotement. Tout disparaît.' }] },
  { img: '33', desc: 'Gros plan Kevin, mal à l’aise', cam: 'push', mood: 'tension', min: 9, fx: {
    labels: [{ t: 6.4, x: .06, y: .74, text: 'Export_PI_Planning_moment_fort.mp4 — 12 s' }], sfx: [{ t: 6.4, type: 'beep' }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Monsieur, c’est… c’est pas un peu sorti de son contexte ?', em: 'mal à l’aise' },
    { k: 'off', who: 'GÉRARD', text: 'Votre stage se termine bien en juin, Kevin ?', em: 'sans le regarder' },
    { k: 'off', who: 'GÉRARD', text: 'Ce serait dommage de ne pas avoir de lettre de recommandation.' }] },
  { img: '34', desc: 'Mur de téléphones et d’écrans qui diffusent la vidéo', cam: 'pull', mood: 'tension', min: 8, fx: { scan: { a: .3 }, glow: { u: .5, v: .5, r: .8, col: '170,210,255', flick: .5, a: .3 },
    sfx: [{ t: .3, type: 'beep' }, { t: .8, type: 'beep' }, { t: 1.2, type: 'beep' }, { t: 1.5, type: 'beep' }, { t: 1.8, type: 'beep' }, { t: 2.0, type: 'beep' }, { t: 2.2, type: 'beep' }],
    labels: [{ t: 1.0, x: .05, y: .12, text: '« Le Scrum Master a pété les plombs »' }, { t: 2.4, x: .4, y: .3, text: '« Je vous avais dit qu’il était instable »' }, { t: 3.8, x: .1, y: .7, text: '« Pauvre Gérard, il est resté super calme »' }] } },
  { img: '35', desc: 'Sofia regarde la vidéo et fronce les sourcils', cam: { z0: 1.05, x0: .5, y0: .5, z1: 1.3, x1: .5, y1: .38 }, mood: 'doubt', min: 7, lines: [
    { k: 'whisper', who: 'SOFIA', pos: [.06, .1], text: '…Il manque le début.', at: 2.0, em: 'murmure' },
    { k: 'narr', who: 'NARRATEUR', text: 'Elle hésite. Puis elle verrouille son téléphone. Elle ne dit rien.' }] },
  { img: '36', desc: 'Bureau d’Hélène : Ren debout, Hélène assise, vidéo en pause', cam: 'push', mood: 'drama', min: 12, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Expliquez-moi ça, Ren.' },
    { k: 'say', who: 'REN', side: 'r', y: 560, text: 'Il m’a provoqué. Il y avait tout un contexte, la vidéo est coupée…' },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'J’ai cent vingt témoins qui vous ont vu hurler sur un collègue en public.' },
    { k: 'say', who: 'REN', side: 'r', y: 560, text: 'Et aucun ne vous dira ce qu’il m’a chuchoté.' },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Je ne peux pas laisser passer ça. Le pilote est suspendu. Prenez quelques jours.', em: 'fatiguée' }] },
  { img: '37', desc: 'Couloir : Ren porte son carton, Gérard lève sa tasse', cam: 'push', mood: 'villain', min: 9, fx: {
    sfx: [{ t: .4, type: 'murmur', amp: .4 }], glint: [{ t: 4.0, x: .67, y: .3 }] }, lines: [
    { k: 'whisper', who: 'COLLÈGUE', pos: [.05, .08], text: 'C’est lui, celui de la vidéo…', at: 1.0 },
    { k: 'think', who: 'GÉRARD', text: 'À la vôtre, Scrum Master.', at: 4.4 }] },

  // ---------------- ÉPILOGUE : RIDEAUX TIRÉS ----------------
  { img: '38', desc: 'Appartement de Ren en plein jour, rideaux tirés, carton fermé', cam: 'push', mood: 'silence', min: 7, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le lendemain. Les rideaux sont restés tirés.', at: 1.6 }] },
  { img: '39', desc: 'Le téléphone vibre sur la table basse', cam: 'still', mood: 'silence', min: 6, fx: {
    sfx: [{ t: .4, type: 'clunk', amp: .4 }, { t: 1.0, type: 'clunk', amp: .4 }, { t: 2.6, type: 'clunk', amp: .4 }, { t: 3.2, type: 'clunk', amp: .4 }],
    labels: [{ t: .6, x: .06, y: .12, text: 'Yuki (7 appels manqués)' }, { t: 2.0, x: .06, y: .22, text: 'Numéro inconnu' }, { t: 3.4, x: .06, y: .32, text: 'Yuki (8 appels manqués)' }] } },
  { img: '40', desc: 'Ren allongé sur le canapé, regard vide', cam: 'pull', mood: 'silence', min: 7, fx: {
    gauge: { t: .8, from: 0, to: 0, ...G } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Il ne pleure pas. Il est vide.', at: 2.4 }] },
  { img: '41', desc: 'Au sol : le carnet de post-its ouvert', cam: 'push', mood: 'soft', min: 6, fx: {
    labels: [{ t: 1.6, x: .36, y: .74, text: '« L’équipe d’abord. Toujours. »' }] } },
  { img: '39', desc: 'Un dernier message : Jo', cam: { z0: 1.3, x0: .5, y0: .5, z1: 1.4, x1: .5, y1: .5 }, mood: 'hope', min: 8, fx: {
    sfx: [{ t: .4, type: 'beep' }], labels: [{ t: .6, x: .05, y: .12, text: 'Jo — Admin Nuit' },
      { t: 1.6, x: .05, y: .22, text: '« Le serveur garde tout. Même ce que la caméra de Kevin a enregistré AVANT la coupe. »' },
      { t: 3.6, x: .05, y: .32, text: '« Quand tu seras prêt. »' }] } },
  { img: '40', desc: 'L’œil de Ren glisse vers l’écran, un reflet bleu', cam: { z0: 2.0, x0: .64, y0: .36, z1: 2.3, x1: .64, y1: .34 }, mood: 'hope', min: 5, fx: {
    glint: [{ t: 2.0, x: .63, y: .33 }], sfx: [{ t: 2.0, type: 'glint' }] } },
  { type: 'black', mood: 'silence', min: 3 },
  { img: 'R01', cam: 'push', mood: 'teaser', min: 13, fx: { darken: .35, nextEp: { t: .6, title: 'AU FOND DU TROU' }, logo2: 8.0, fadeOut: 1.4 }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'On ne se relève pas en un jour. Mais on ne se relève jamais seul.', at: 3.0 }] },
];

// ---------- compléments d'effets : un effet visuel et un bruitage par plan (les plans calmes restent discrets) ----------
(() => {
  const R = (u, v, ang, a = .32, col) => ({ sunbeams: { u, v, ang, a, n: 7, dust: 45, ...(col ? { col } : {}) } });          // rayons
  const L = (u, v, r, col = '150,195,255', pulse = .25, a = .4) => ({ glow: { u, v, r, col, pulse, flick: .12, a } });       // halo
  const T = (max = .35, end = 3, t = 0) => ({ tunnel: { t, end, max } });                                                    // vignette
  const H = (a = .4, b = 5) => ({ heartbeat: [a, b] });
  const S = (...l) => ({ sfx: l.map(([type, t, amp]) => ({ type, t, amp })) });
  const D = d => ({ darken: d });
  const CHAUD = '255,214,150', ROUGE = '255,70,55', FROID = '190,212,245';
  const PLUS = {
    2: [S(['heartbeat', .6, .5], ['heartbeat', 2.4, .5])], 4: [S(['clunk', .8, .25], ['clunk', 2.4, .2])], 5: [H(.3, 4.5)], 6: [R(.28, .1, .9, .28, FROID)], 7: [S(['gong', .4, .4])],
    9: [R(.74, .03, 1.9, .3), S(['murmur', .3, .3], ['clunk', 1.2, .35], ['clunk', 2.1, .3])], 10: [L(.57, .44, .09, ROUGE, 1, .6), S(['beep', .8, .35], ['clunk', .4, .35])],
    12: [L(.36, .5, .2, '200,225,255', .4)], 13: [L(.5, .3, .32, '235,240,255', .1, .25)], 14: [T(.35, 3), H(.4, 4.5)], 16: [D(.14), S(['murmur', .3, .4])],
    17: [S(['beep', .8, .35], ['beep', 3, .35], ['beep', 5.2, .35])], 18: [R(.5, 0, 1.57, .28, FROID), S(['clunk', .5, .4], ['murmur', 1, .25])], 21: [R(.5, 0, 1.57, .28, FROID), S(['heartbeat', .5, .5], ['heartbeat', 2, .5])],
    22: [T(.3, 4), S(['murmur', .4, .2], ['heartbeat', 2.5, .4])], 23: [S(['applause', .3, .35])], 25: [R(.4, 0, 1.45, .3), S(['clunk', .5, .35], ['murmur', .8, .25])], 26: [R(.5, 0, 1.57, .28), H(.5, 4.5)],
    27: [R(.45, 0, 1.45, .28)], 28: [R(.5, 0, 1.57, .28), S(['heartbeat', .4, .5], ['heartbeat', 2.2, .5])], 29: [T(.4, 4)], 35: [R(.45, 0, 1.45, .28), S(['murmur', .3, .4])],
    37: [T(.5, 1.2), { wave: { t: .1, amp: 5 } }], 39: [{ wave: { t: 0, amp: 4 } }], 40: [L(.68, .08, .12, ROUGE, 1, .6)], 41: [R(.45, 0, 1.57, .26, FROID), H(.6, 5)], 42: [D(.12), H(.5, 4.5)],
    43: [R(.6, 0, 1.7, .26), S(['clunk', .6, .3], ['murmur', 1.2, .3])], 44: [L(.49, .57, .2, '240,244,255', .15, .35), S(['heartbeat', .6, .5], ['heartbeat', 2.4, .4], ['heartbeat', 4.2, .3])],
    45: [L(.87, .4, .24)], 46: [L(.12, .55, .3)], 48: [L(.59, .55, .18), S(['sting', 1, .35])], 49: [R(.5, .1, 1.9, .22, FROID), S(['clunk', .4, .4])], 51: [R(.58, .25, 1.05, .45), S(['clunk', 1, .2])],
    52: [L(.5, .55, .25, '160,210,255', .9, .5)], 53: [R(.25, .1, .9, .26), S(['heartbeat', 1, .4], ['heartbeat', 3, .35])], 54: [R(.8, 0, 2.1, .36), S(['glint', 1, .25])], 55: [L(.5, .55, .25, '160,210,255', .9, .5)],
    58: [S(['whoosh', .3, .4])]
  };
  for (const [n, L_] of Object.entries(PLUS)) { const sh = window.SHOTS[n - 1], f = sh.fx = sh.fx || {};
    for (const e of L_) for (const [k, v] of Object.entries(e)) if (k === 'sfx') f.sfx = (f.sfx || []).concat(v.filter(s => !(s.type === 'glint' && f.glint || s.type === 'thunder' && f.lightning || f.logo !== undefined || f.nextEp)));  // ces effets ont déjà leur son
      else if (f[k] === undefined) f[k] = v; }
})();
