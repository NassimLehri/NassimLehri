// SCRUM FIGHTERS — Épisode 5 « Au fond du trou » — découpage plan par plan
// img : numéro de l'illustration (images/NN_xxx.png). Même moteur que les épisodes 1 et 2.
// Épisode le plus silencieux de la saison : plans longs, peu de musique, beaucoup de respiration.
window.EP_TITLE = 'Au fond du trou';
window.SHOTS = [
  // ---------------- PRÉ-GÉNÉRIQUE : LE TEMPS ARRÊTÉ ----------------
  { type: 'black', mood: 'silence', min: 6, lines: [
    { k: 'center', who: 'NARRATEUR', text: 'Dans les légendes, le héros se relève toujours au dernier moment.' }] },
  { type: 'black', mood: 'silence', min: 5, lines: [
    { k: 'center', who: 'NARRATEUR', text: 'Personne ne raconte ce qui se passe… quand il ne se relève pas.' }] },
  { img: '01', desc: 'Salon, rideaux tirés, Ren sur le canapé, J+1', cam: 'still', mood: 'silence', min: 7, fx: {
    labels: [{ t: .8, x: .84, y: .12, text: 'J+1' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le lendemain du Codir.', at: 2.4 }] },
  { img: '02', desc: 'Même cadre, J+4 : boîtes de livraison, café froid', cam: 'still', mood: 'silence', min: 7, fx: {
    labels: [{ t: .8, x: .84, y: .12, text: 'J+4' }] }, lines: [
    { k: 'think', who: 'REN', text: 'Je vais me lever. Dans cinq minutes.', at: 2.6 }] },
  { img: '03', desc: 'Ren ouvre son ordinateur : boîte mail débordante', cam: 'push', mood: 'tension', fx: {
    labels: [{ t: 1.2, x: .52, y: .24, text: 'BOÎTE DE RÉCEPTION : 147 NON LUS' }, { t: 2.4, x: .52, y: .34, text: 'G. BASTION — URGENT (x 12)' }],
    sfx: [{ t: 1.2, type: 'beep' }, { t: 2.4, type: 'beep' }] }, lines: [
    { k: 'think', who: 'REN', text: 'Juste un. Je lis juste un mail.', at: 3.6 }] },
  { img: '04', desc: 'Vue subjective : crise de panique, l’écran ondule', cam: { z0: 1.05, x0: .5, y0: .5, z1: 1.3, x1: .5, y1: .5 }, mood: 'tension', min: 7, fx: { wave: { t: .5, amp: 7 }, tunnel: { t: .3, end: 6.5 },
    heartbeat: [.3, 6.5] }, lines: [
    { k: 'think', who: 'REN', text: 'Respire. Respire… Pourquoi je n’arrive plus à respirer ?', at: 1.6 }] },
  { img: '05', desc: 'Ren au sol, dos contre le canapé, mains sur le visage', cam: 'pull', mood: 'drama', min: 8, lines: [
    { k: 'say', who: 'REN', text: 'Je n’arrive même plus… à ouvrir un mail.', em: 'brisé, à peine audible', at: 1.4 },
    { k: 'narr', who: 'NARRATEUR', text: 'Ren Takeda. Scrum Master. Combattant.' },
    { k: 'narr', who: 'NARRATEUR', text: 'Et, pour la première fois de sa vie… à terre.' }] },

  // ---------------- GÉNÉRIQUE ----------------
  { img: '05', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .6, logo: .1, subtitle: { t: 1.4, text: 'ÉPISODE 5 — AU FOND DU TROU' } } },

  // ---------------- ACTE 1 : LE CORPS DIT STOP ----------------
  { img: '06', desc: 'Rue, matin gris : Ren lent au milieu des passants pressés', cam: 'panR', mood: 'doubt', min: 7, fx: { rain: .42 }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'J+6. Ren sort pour la première fois.' },
    { k: 'think', who: 'REN', text: 'Tout le monde court. Moi, j’ai l’impression de marcher dans de l’eau.' }] },
  { img: '07', desc: 'Cabinet médical : Dr Morel face à Ren', cam: 'push', mood: 'calm', lines: [
    { k: 'say', who: 'DR MOREL', side: 'r', text: 'Depuis quand dormez-vous mal ?', em: 'calme, attentive' },
    { k: 'say', who: 'REN', side: 'l', text: 'Trois semaines. Peut-être plus. Je ne sais plus.' },
    { k: 'say', who: 'REN', side: 'l', text: 'Ce n’est rien. Juste une mauvaise période. Je dois y retourner lundi.' }] },
  { img: '09', desc: 'Dr Morel pose son stylo et l’écoute vraiment', cam: 'push', mood: 'soft', lines: [
    { k: 'say', who: 'DR MOREL', text: 'Monsieur Takeda. Posez une seconde votre « je dois ».', em: 'douce mais ferme' },
    { k: 'say', who: 'DR MOREL', text: 'Racontez-moi une journée. Une seule.' }] },
  { img: '08', desc: 'Gros plan Ren, les yeux qui se brouillent', cam: { z0: 1.0, x0: .5, y0: .45, z1: 1.15, x1: .5, y1: .42 }, mood: 'drama', min: 8, lines: [
    { k: 'say', who: 'REN', text: 'Je me réveille à quatre heures. Je relis mes mails. Je prépare des réponses à des attaques qui ne sont pas encore arrivées.', em: 'la voix qui se casse' },
    { k: 'say', who: 'REN', text: 'Et hier… j’ai pleuré devant une machine à café. Sans raison.' }] },
  { img: '09', desc: 'Même plan, resserré sur la Dr Morel', cam: { z0: 1.3, x0: .55, y0: .4, z1: 1.4, x1: .55, y1: .38 }, mood: 'soft', min: 7, lines: [
    { k: 'say', who: 'DR MOREL', text: 'Ce n’est pas « sans raison ». Ça porte un nom : épuisement professionnel.' },
    { k: 'say', who: 'DR MOREL', text: 'Votre corps a tiré le frein à main. Il faut l’écouter.' }] },
  { img: '10', desc: 'Ordonnance et arrêt de travail sur le bureau', cam: 'push', mood: 'calm', min: 7, fx: {
    labels: [{ t: 1.0, x: .08, y: .16, text: 'ARRÊT DE TRAVAIL — 4 SEMAINES' }] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Quatre semaines ? Mais l’équipe… le pilote… Gérard va dire que j’ai fui.', em: 'inquiet, voix posée' },
    { k: 'say', who: 'DR MOREL', side: 'r', text: 'S’arrêter, ce n’est pas perdre.' },
    { k: 'say', who: 'DR MOREL', side: 'r', text: 'C’est refuser de se faire détruire.', em: 'lentement' }] },
  { img: '11', desc: 'Ren dans la rue lève les yeux vers le ciel', cam: 'up', mood: 'hope', min: 7, fx: { rain: .36 }, lines: [
    { k: 'think', who: 'REN', text: 'Refuser de se faire détruire…', at: 1.2 },
    { k: 'think', who: 'REN', text: 'Depuis combien de temps je n’ai pas regardé le ciel ?' }] },

  // ---------------- ACTE 2 : LES VISITEURS ----------------
  { img: '12', desc: 'Ren contre la porte, la main sur la poignée', cam: 'push', mood: 'silence', min: 6.5, fx: {
    sfx: [{ t: .5, type: 'clunk', amp: .5 }, { t: 1.1, type: 'clunk', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'J+9. On frappe à la porte.', at: 1.6 },
    { k: 'think', who: 'REN', text: 'Si c’est quelqu’un du bureau… je n’ouvre pas.' }] },
  { img: '13', desc: 'Yuki sur le seuil avec un bento', cam: 'push', mood: 'soft', lines: [
    { k: 'say', who: 'YUKI', text: 'Je… j’ai fait trop de riz. Beaucoup trop. Par accident.', em: 'gênée, timide' },
    { k: 'say', who: 'REN', side: 'r', text: 'Yuki…' }] },
  { img: '14', desc: 'Ils mangent assis par terre, Yuki raconte', cam: 'panL', mood: 'soft', min: 7, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'Comment ça se passe… là-bas ?' },
    { k: 'say', who: 'YUKI', side: 'l', text: 'Gérard a démonté le tableau le lendemain. Il a mis Marco « RTE ».' },
    { k: 'say', who: 'YUKI', side: 'l', text: 'Et moi… il m’a mise sur la maintenance du vieux logiciel de paie.' }] },
  { img: '14', desc: 'Même plan, resserré sur Yuki', cam: { z0: 1.5, x0: .3, y0: .45, z1: 1.6, x1: .3, y1: .43 }, mood: 'drama', lines: [
    { k: 'say', who: 'YUKI', text: 'Il m’a écartée parce que je suis restée de ton côté.', em: 'sans colère, juste triste' },
    { k: 'say', who: 'YUKI', text: 'Mais je ne regrette pas. Pas une seconde.' }] },
  { img: '15', desc: 'Ren pleure en silence', cam: 'still', mood: 'drama', min: 7.5, lines: [
    { k: 'think', who: 'REN', text: 'Elle a payé pour moi. Et elle est quand même venue.', at: 2.2 }] },
  { img: '16', desc: 'Yuki lui tend un mouchoir, assise à côté', cam: 'pull', mood: 'soft', min: 7, lines: [
    { k: 'say', who: 'YUKI', text: 'Tu n’as pas à revenir.', em: 'doucement' },
    { k: 'say', who: 'YUKI', text: 'Mais tu n’as pas à rester seul non plus.' },
    { k: 'say', who: 'REN', side: 'l', text: 'Merci… pour le riz.', em: 'un premier sourire, mouillé' }] },

  { img: '17', desc: 'Nuit : Jo adossé à un réverbère devant l’immeuble', cam: 'push', mood: 'night', min: 7, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'J+12. 23h40.' },
    { k: 'say', who: 'JO', text: 'Tu ne dors pas non plus. Ça tombe bien. On marche ?', em: 'détendu, sans pression' }] },
  { img: '18', desc: 'Ren et Jo marchent dans la rue déserte', cam: 'panR', mood: 'night', min: 8, lines: [
    { k: 'say', who: 'JO', text: 'Tu sais combien de Scrum Masters j’ai vus passer dans cette tour ?' },
    { k: 'say', who: 'REN', side: 'l', text: 'Combien ?' },
    { k: 'say', who: 'JO', text: 'Sept.', em: 'un temps' },
    { k: 'say', who: 'JO', text: 'Aucun n’a tenu plus de quatre mois. Toi, tu en es à trois. Et tu es encore debout. À peu près.' }] },
  { img: '19', desc: 'La clé USB dans la paume de Jo', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.25, x1: .5, y1: .52 }, mood: 'tension', min: 7, fx: {
    glint: [{ t: .8, x: .5, y: .52 }], sfx: [{ t: .8, type: 'glint' }] }, lines: [
    { k: 'say', who: 'JO', text: 'Les logs du serveur. Le message anonyme. Les mails supprimés. Les horaires.', at: 1.6 },
    { k: 'say', who: 'JO', text: 'Tout ce que Gérard croit avoir effacé.', em: 'calme' }] },
  { img: '20', desc: 'Ren tend la main… et s’arrête', cam: 'push', mood: 'silence', min: 7.5, lines: [
    { k: 'think', who: 'REN', text: 'Avec ça, je le détruis. Demain matin.', at: .8 },
    { k: 'think', who: 'REN', text: 'Et après ? Je deviens quoi ?' },
    { k: 'say', who: 'REN', text: 'Pas maintenant.', em: 'calme, sûr de lui' }] },
  { img: '21', desc: 'Jo sourit vraiment', cam: 'push', mood: 'hope', min: 8, fx: {
    gauge: { t: 3.6, from: 0, to: .02, col: '#4ab0ff', label: 'MODE SÉRÉNITÉ' } }, lines: [
    { k: 'say', who: 'JO', text: 'Bonne réponse.' },
    { k: 'say', who: 'JO', text: 'C’est la première fois que je t’entends dire non.', em: 'un vrai sourire' }] },

  // ---------------- INTERLUDE : PENDANT CE TEMPS, À LA TOUR ----------------
  { type: 'black', mood: 'villain', min: 4.5, lines: [
    { k: 'center', who: 'NARRATEUR', text: 'Pendant ce temps, à la Tour Monolithe…' }] },
  { img: '22', desc: 'Open space : tableau Scrum démonté, bureau de Ren vide', cam: 'panL', mood: 'silence', min: 7, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le tableau a disparu. Les post-its aussi.', at: 1.6 },
    { k: 'narr', who: 'NARRATEUR', text: 'Comme si Ren n’était jamais venu.' }] },
  { img: '23', desc: 'Gérard tend une feuille de dates à Marco, badge neuf', cam: 'push', mood: 'pompous', fx: {
    sfx: [{ t: .3, type: 'fanfare', amp: .4 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Félicitations, Marco. Release Train Engineer. Vous le méritez.', em: 'jovial' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Les dates sont fixées. Votre rôle, c’est de faire rouler le train.' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Pas de choisir la destination.' }] },
  { img: '24', desc: 'Marco serre son badge, mal à l’aise', cam: 'push', mood: 'doubt', lines: [
    { k: 'think', who: 'MARCO', text: 'Un titre ronflant. Un badge neuf.' },
    { k: 'think', who: 'MARCO', text: 'Et pas une seule question sur ce que je pense.', em: 'amer, voix grave et posée' }] },
  { img: '25', desc: 'Gérard dicte ses priorités à Sofia par-dessus son épaule', cam: 'push', mood: 'villain', min: 7, lines: [
    { k: 'say', who: 'GÉRARD', text: 'Ça, en haut. Ça, vous supprimez. Et ça, le client attendra.', em: 'sec, pressé' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Mais le client pilote a demandé—' },
    { k: 'say', who: 'GÉRARD', text: 'Le client demande. Moi, je décide.' }] },
  { img: '25', desc: 'Même plan, resserré sur Sofia', cam: { z0: 1.5, x0: .35, y0: .45, z1: 1.6, x1: .35, y1: .43 }, mood: 'doubt', lines: [
    { k: 'think', who: 'SOFIA', text: 'Ren ne m’a jamais dit quoi prioriser.' },
    { k: 'think', who: 'SOFIA', text: 'Il me demandait toujours… ce que, moi, j’en pensais.' }] },
  { img: '26', desc: 'Cafétéria le soir : Sofia montre la vidéo à Marco', cam: 'push', mood: 'tension', min: 7, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Cafétéria. 20h05.' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'La vidéo du Codir. Celle où Ren explose. Regarde bien.' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Elle commence pile quand il se lève. On ne voit pas ce que Gérard lui a dit avant.' },
    { k: 'say', who: 'MARCO', side: 'r', text: 'Il manque le début.' }] },
  { img: '26', desc: 'Même plan, resserré sur la feuille de dates', cam: { z0: 1.4, x0: .6, y0: .6, z1: 1.55, x1: .6, y1: .62 }, mood: 'tension', min: 6.5, fx: {
    labels: [{ t: 1.0, x: .06, y: .18, text: 'PLANNING DU TRAIN — IMPRIMÉ LE 03/10' }, { t: 2.4, x: .06, y: .3, text: 'CODIR (CRAQUAGE DE REN) : 24/10' }] }, lines: [
    { k: 'say', who: 'MARCO', text: 'Et ce planning… sans Ren dedans… il est daté de trois semaines avant.', at: 3.4 }] },
  { img: '27', desc: 'Gros plan Marco : « Comme s’il savait »', cam: { z0: 1.0, x0: .5, y0: .45, z1: 1.18, x1: .5, y1: .42 }, mood: 'sting', fx: {
    sfx: [{ t: .2, type: 'sting' }], speed: .2 }, lines: [
    { k: 'say', who: 'MARCO', text: 'Comme s’il savait.', size: 40, em: 'glacé' },
    { k: 'say', who: 'SOFIA', text: 'Et si… c’était Ren qui avait raison ?', em: 'à voix basse' }] },
  { img: '28', desc: 'Kevin derrière la vitre, il a tout entendu', cam: 'push', mood: 'tension', fx: {
    sfx: [{ t: .4, type: 'heartbeat' }] }, lines: [
    { k: 'think', who: 'KEVIN', text: 'Il manque le début…' },
    { k: 'think', who: 'KEVIN', text: 'Évidemment qu’il manque le début. C’est moi qui l’ai coupé.' }] },
  { img: '29', desc: 'Kevin dans l’ascenseur, pouce au-dessus de « Supprimer »', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.3, x1: .52, y1: .55 }, mood: 'tension', min: 8, fx: {
    labels: [{ t: .8, x: .58, y: .2, text: 'CODIR_COMPLET.MP4' }, { t: 1.8, x: .58, y: .3, text: '[ SUPPRIMER ]' }], heartbeat: [2.0, 7.5] }, lines: [
    { k: 'whisper', who: 'GÉRARD', pos: [.05, .1], text: '« Tu coupes au moment où il se lève. Le reste, tu effaces. »', em: 'souvenir, voix lointaine', at: 2.2 },
    { k: 'think', who: 'KEVIN', text: 'Supprime. Et oublie.' },
    { k: 'think', who: 'KEVIN', text: '…Je n’y arrive pas.' }] },

  // ---------------- ACTE 3 : DEVENIR L'EAU ----------------
  { img: '30', desc: 'Appartement, rideaux à moitié ouverts, appel vidéo', cam: 'push', mood: 'calm', min: 6.5, fx: {
    sfx: [{ t: .4, type: 'beep' }, { t: 1.4, type: 'beep' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'J+15. Un appel venu de loin.', at: 2.0 },
    { k: 'say', who: 'OKABE', text: 'Ren. Tu as une tête de chat tombé dans une rivière.', em: 'malicieux' }] },
  { img: '31', desc: 'Okabe à l’écran, dans son jardin, tasse de thé', cam: 'push', mood: 'calm', min: 7, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Maître Okabe… J’ai perdu. Tout. Il a gagné.' },
    { k: 'say', who: 'OKABE', side: 'r', text: 'Hm. Tu as déjà dit ça une fois. Tu t’en souviens ?' },
    { k: 'say', who: 'OKABE', side: 'r', text: 'Ta première équipe. Tu avais vingt-six ans. Et tu avais raison sur tout.' }] },
  { img: '32', desc: 'Flashback N&B : jeune Ren frappe la table', cam: { z0: 1.12, x0: .5, y0: .45, z1: 1.0, x1: .5, y1: .5 }, mood: 'drama', min: 6.5, fx: { film: true,
    impact: [{ t: .4, text: 'BAM !', x: .78, y: .2, size: 110, rot: .1, sfx: 'bam', shake: 14, flash: .12 }] }, lines: [
    { k: 'say', who: 'REN', text: 'Vous ne comprenez rien ! C’est évident, ce qu’il faut faire !', em: 'jeune, furieux, souvenir', at: 1.4 }] },
  { img: '33', desc: 'Flashback N&B : Okabe ramasse les post-its', cam: 'push', mood: 'doubt', min: 7, fx: { film: true }, lines: [
    { k: 'off', who: 'OKABE', text: 'Ce jour-là, tu as gagné l’argument.' },
    { k: 'off', who: 'OKABE', text: 'Et tu as perdu l’homme en face de toi. Puis toute l’équipe.' }] },
  { img: '34', desc: 'Flashback N&B : Okabe verse de l’eau dans une tasse', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .5, y1: .55 }, mood: 'calm', min: 9, fx: { film: true, ripples: { t: 1.5, u: .55, v: .74, r: 140, flat: .3, per: 1.8 } }, lines: [
    { k: 'off', who: 'OKABE', text: 'Regarde l’eau.', em: 'lent, apaisant' },
    { k: 'off', who: 'OKABE', text: 'Elle ne se bat pas contre la tasse. Elle prend sa forme… et elle reste de l’eau.' },
    { k: 'off', who: 'OKABE', text: 'Elle ne frappe pas le rocher. Mais au bout de mille ans, c’est le rocher qui a cédé.' }] },
  { img: '31', desc: 'Retour au présent : Okabe sourit', cam: { z0: 1.3, x0: .6, y0: .42, z1: 1.4, x1: .6, y1: .4 }, mood: 'calm', lines: [
    { k: 'say', who: 'OKABE', text: 'Gérard est un rocher. Tu t’es jeté contre lui. Tu t’es brisé.' },
    { k: 'say', who: 'OKABE', text: 'La colère te rend prévisible. Le calme te rend imprenable.' }] },
  { img: '35', desc: 'Très gros plan : reflet bleu dans l’œil de Ren', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.22, x1: .5, y1: .5 }, mood: 'hope', min: 7, fx: { ripples: { t: 1.0, u: .5, v: .49, r: 560, flat: .9, per: 2.2, a: .45 },
    glint: [{ t: 1.8, x: .5, y: .48 }], sfx: [{ t: 1.8, type: 'glint' }] }, lines: [
    { k: 'off', who: 'OKABE', text: 'Sois l’eau, Ren.', em: 'murmuré', at: .8 },
    { k: 'think', who: 'REN', text: 'Être l’eau…', at: 3.6 }] },

  // ---------------- ACTE 4 : RECONSTRUCTION ----------------
  { img: '36', desc: 'Parc à l’aube, semaine 1 : Ren plié en deux, essoufflé', cam: 'panR', mood: 'hope', min: 6.5, fx: {
    labels: [{ t: .6, x: .84, y: .12, text: 'SEMAINE 1' }] }, lines: [
    { k: 'think', who: 'REN', text: 'Deux cents mètres. Pathétique.', at: 1.4 },
    { k: 'think', who: 'REN', text: '…Non. Deux cents mètres de plus qu’hier.' }] },
  { img: '37', desc: 'Psychologue : les mains de Ren se détendent', cam: 'push', mood: 'soft', min: 7, lines: [
    { k: 'off', who: 'NARRATEUR', text: 'Le mardi, une psychologue. Le jeudi aussi.' },
    { k: 'say', who: 'REN', text: 'Je croyais que ma valeur, c’était ce que je livrais. Que si j’arrêtais, je n’étais plus rien.', em: 'lentement, il découvre' }] },
  { img: '38', desc: 'Téléphone posé écran contre la table, 19h', cam: 'still', mood: 'calm', min: 6, fx: {
    labels: [{ t: .6, x: .84, y: .12, text: '19:00' }], sfx: [{ t: 1.6, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'think', who: 'REN', text: 'Après dix-neuf heures, le monde peut attendre.', at: 2.2 }] },
  { img: '39', desc: 'Parc, semaine 4 : Ren court, soleil levant', cam: 'panL', mood: 'hero', min: 7, fx: {
    labels: [{ t: .6, x: .84, y: .12, text: 'SEMAINE 4' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Il ne s’entraîne pas pour revenir plus fort que Gérard.', at: 1.6 },
    { k: 'narr', who: 'NARRATEUR', text: 'Il s’entraîne pour revenir… lui-même.' }] },
  { img: '40', desc: 'Le carnet : Ren écrit ses limites', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .5, y1: .52 }, mood: 'calm', min: 11, fx: {
    labels: [{ t: .8, x: .08, y: .14, text: 'MES LIMITES' }, { t: 2.0, x: .08, y: .24, text: '1. Pas de réunion avant 9h30.' }, { t: 3.6, x: .08, y: .32, text: '2. Pas de mail après 19h.' },
      { t: 5.2, x: .08, y: .4, text: '3. Je ne réponds plus aux attaques. Je réponds aux faits.' }, { t: 7.2, x: .08, y: .48, text: '4. L’équipe d’abord. Mais moi aussi.' }] }, lines: [
    { k: 'off', who: 'REN', text: 'L’équipe d’abord. Mais moi aussi.', at: 7.6 }] },
  { img: '41', desc: 'Dimanche 22h14 : le téléphone vibre, Ren respire', cam: 'push', mood: 'tension', min: 7, fx: {
    labels: [{ t: .6, x: .06, y: .12, text: 'DIMANCHE — 22:14' }, { t: 1.4, x: .4, y: .3, text: 'G. Bastion : « Votre arrêt se termine bientôt. On a beaucoup à discuter. »' }],
    sfx: [{ t: .5, type: 'beep' }, { t: 1.0, type: 'beep' }], heartbeat: [1.2, 3.6] }, lines: [
    { k: 'think', who: 'REN', text: 'Avant, ce message m’aurait volé ma nuit.', at: 3.4 }] },
  { img: '41', desc: 'Même plan, resserré : Ren inspire, expire', cam: { z0: 1.4, x0: .35, y0: .4, z1: 1.5, x1: .35, y1: .4 }, mood: 'calm', min: 8, fx: { breath: { line: 0, x: .74, y: .5 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Inspire. Quatre secondes.', at: .6 },
    { k: 'narr', who: 'NARRATEUR', text: 'Expire. Six secondes.' },
    { k: 'think', who: 'REN', text: 'Ce n’est qu’un message. Je répondrai lundi. À 9h30.' }] },
  { type: 'parallax', bg: '42', cut: '45', mood: 'hero', min: 9, fx: {
    darken: .5, gauge: { t: .8, from: 0, to: .6, col: '#4ab0ff', label: 'MODE SÉRÉNITÉ (EN ÉVEIL)' } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'La jauge ne remonte pas en flèche.', at: 3.2 },
    { k: 'narr', who: 'NARRATEUR', text: 'Elle se remplit lentement. Comme une tasse qu’on remplit d’eau.' }] },

  // ---------------- ÉPILOGUE : IL MANQUE LE DÉBUT ----------------
  { img: '42', desc: 'Ren ouvre grand les rideaux, la lumière inonde la pièce', cam: 'pull', mood: 'hope', min: 7, fx: { sunbeams: { u: .3, v: .04, ang: 1.0, a: 1.0 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'J+28.', at: 1.0 },
    { k: 'think', who: 'REN', text: 'Bonjour, le monde. Ça faisait longtemps.' }] },
  { img: '43', desc: 'La clé USB sur le rebord de la fenêtre, dans la lumière', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.25, x1: .5, y1: .55 }, mood: 'calm', min: 8, fx: {
    glint: [{ t: 1.0, x: .5, y: .55 }] }, lines: [
    { k: 'think', who: 'REN', text: 'Je vais m’en servir.', at: 1.6 },
    { k: 'think', who: 'REN', text: 'Pas pour me venger. Pour qu’ils puissent voir.' }] },
  { img: '43', desc: 'Même plan : message envoyé à Jo', cam: 'still', mood: 'hope', min: 6, fx: {
    labels: [{ t: .8, x: .08, y: .2, text: 'À Jo : « Je suis prêt. »' }, { t: 3.0, x: .08, y: .3, text: 'Jo : « Je sais. »' }],
    sfx: [{ t: .8, type: 'beep' }, { t: 3.0, type: 'beep' }] } },
  { img: '44', desc: 'Ren se retourne vers la porte, surpris (sonnette)', cam: 'push', mood: 'sting', min: 7, fx: {
    impact: [{ t: .5, text: 'DING', x: .74, y: .17, size: 90, rot: -.06, sfx: 'ding', shake: 4, amp: .6, end: 2.6 }, { t: 1.2, text: 'DONG', x: .82, y: .31, size: 90, rot: .08, sfx: 'dong', shake: 4, amp: .6, end: 2.6 }] }, lines: [
    { k: 'think', who: 'REN', text: 'Un dimanche matin ? Qui…', at: 2.7 }] },
  { type: 'black', mood: 'silence', min: 5, lines: [
    { k: 'off', who: 'KEVIN', text: 'Monsieur Takeda ? Il faut que je vous montre quelque chose. Le début.', em: 'derrière la porte, nerveux' }] },

  // ---------------- TEASER ----------------
  { img: '39', cam: 'push', mood: 'teaser', min: 12, fx: { darken: .35, nextEp: { t: .6, title: 'LE RETOUR' }, logo2: 7.0, fadeOut: 1.4 } },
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
    3: [R(.67, .25, 1.6, .22), S(['clunk', 1, .18], ['clunk', 2, .18], ['clunk', 3, .18], ['clunk', 4, .18])], 4: [R(.61, .25, 1.15, .36), S(['clunk', 1, .18], ['clunk', 2, .18], ['clunk', 3, .18])], 5: [L(.35, .62, .3)],
    7: [R(.77, .03, 2.25, .36, FROID), H(.5, 5)], 8: [S(['gong', .4, .4])], 9: [S(['murmur', .3, .4], ['whoosh', 1.2, .25])], 10: [R(.98, .08, 2.5, .28), S(['clunk', .5, .25])], 11: [R(.98, .1, 2.6, .26), S(['clunk', .7, .35])],
    12: [R(.98, .1, 2.6, .24), H(.5, 4.5)], 13: [L(.95, .2, .35, CHAUD, .12, .3), S(['glint', .8, .2])], 14: [R(.95, 0, 2.3, .28), S(['clunk', .5, .3])], 15: [S(['whoosh', .5, .25], ['glint', 2, .3])], 16: [L(.71, .5, .2, CHAUD, .2, .45)],
    17: [L(.5, .62, .35, CHAUD, .15, .32), S(['clunk', .2, .4], ['glint', 1.2, .35])], 18: [L(.6, .14, .28, CHAUD, .12, .38), S(['clunk', .8, .2], ['glint', 1.6, .2])], 19: [L(.6, .14, .28, CHAUD, .12, .38), S(['heartbeat', 1, .4])],
    20: [L(.9, .3, .32, CHAUD, .1, .3), H(.6, 5)], 21: [L(.85, .15, .32, CHAUD, .1, .3), S(['whoosh', .5, .2])], 22: [L(.72, .03, .32, '255,190,110', .1, .5), S(['clunk', .8, .25], ['clunk', 1.5, .2])],
    23: [L(.72, .32, .25, '255,180,100', .1, .45), S(['clunk', .5, .22], ['clunk', 1.1, .22], ['clunk', 1.7, .22], ['clunk', 2.3, .22])], 25: [L(.6, .55, .3, '255,170,90', .2, .35), H(.3, 4.5)], 26: [L(.92, .06, .28, '255,185,105', .1, .5), S(['glint', 1, .35])],
    28: [L(.71, .31, .28, '90,230,140', .3, .4), S(['beep', .8, .25], ['beep', 2.2, .2])], 29: [R(.08, .08, .8, .24, FROID)], 30: [{ glint: [{ t: .9, x: .17, y: .68 }] }, S(['glint', .9, .4], ['heartbeat', 2.4, .4])], 31: [T(.38, 3), S(['sting', .3, .3])],
    32: [L(.87, .47, .24), S(['heartbeat', .6, .45], ['heartbeat', 2.2, .4])], 33: [L(.56, .73, .14), S(['murmur', .3, .15], ['clunk', .6, .25])], 34: [L(.56, .73, .14), S(['clunk', .6, .3])], 36: [L(.68, .5, .3, CHAUD, .12, .35)],
    38: [R(.85, .1, 2.35, .32)], 39: [R(.3, 0, 1.15, .3), S(['glint', 1, .3])], 41: [S(['clunk', .6, .2], ['clunk', 1.8, .2])], 42: [S(['glint', .8, .3])], 43: [R(.3, 0, 1.15, .3), S(['glint', .8, .3])],
    45: [R(.72, .3, 2.4, .22, '255,200,190'), S(['heartbeat', .4, .6], ['heartbeat', 1.4, .55], ['heartbeat', 2.4, .5])], 46: [R(.3, .05, .95, .28), S(['glint', 1.2, .22])], 47: [R(.15, 0, .85, .28)], 48: [R(.72, .4, 2.4, .46, '255,214,150'), S(['whoosh', .3, .3], ['fanfare', .8, .22])],
    49: [R(.85, .05, 2.4, .28), S(['clunk', .5, .2], ['glint', 1.8, .22])], 51: [S(['glint', .5, .2])], 53: [S(['whoosh', .4, .5], ['glint', 1.2, .4])], 54: [S(['glint', .8, .4])], 55: [R(.5, .05, 1.3, .32)], 58: [S(['whoosh', .3, .4])]
  };
  for (const [n, L_] of Object.entries(PLUS)) { const sh = window.SHOTS[n - 1], f = sh.fx = sh.fx || {};
    for (const e of L_) for (const [k, v] of Object.entries(e)) if (k === 'sfx') f.sfx = (f.sfx || []).concat(v.filter(s => !(s.type === 'glint' && f.glint || s.type === 'thunder' && f.lightning || f.logo !== undefined || f.nextEp)));  // ces effets ont déjà leur son
      else if (f[k] === undefined) f[k] = v; }
})();
