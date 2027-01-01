// SCRUM FIGHTERS — Épisode 7 « Le Sprint Ultime » (final) — découpage plan par plan
// img : numéro de l'illustration (images/NN_xxx.png). R01 = Tour (épisode 1). 77 / 78 = fonds verts (écran VS).
// Jauge de Ren (mode sérénité) : 90 % → 100 %, puis elle disparaît. Jauge de Gérard (gris acier) : 78 % → 0 %.
window.EP_TITLE = 'Le Sprint Ultime';
const G = { x: 380, y: 640 };
const REN = { col: '#4ab0ff', label: 'MODE SÉRÉNITÉ' };
const GER = { col: '#a8b2be', label: 'JAUGE DE GÉRARD' };

window.SHOTS = [
  // ---------------- PRÉ-GÉNÉRIQUE : 23H40 ----------------
  { img: '01', desc: 'La Tour de nuit sous la pluie, un étage s’allume', cam: 'up', mood: 'night', min: 9, fx: {
    rain: .45, lightning: [5.2], labels: [{ t: .6, x: .06, y: .1, text: 'JEUDI — 23H40' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le Codir est dans dix heures. Le produit n’existe plus.', at: 1.6 },
    { k: 'narr', who: 'NARRATEUR', text: 'Au quarantième étage, une lumière s’allume.' }] },
  { img: '02', desc: 'Yuki saute d’un taxi, pyjama sous le manteau', cam: 'push', mood: 'tension', min: 6, fx: { rain: .3, sfx: [{ t: .4, type: 'clunk', amp: .5 }] }, lines: [
    { k: 'say', who: 'YUKI', side: 'r', text: 'Gardez la monnaie !', at: 1.0, em: 'en courant' }] },
  { img: '03', desc: 'Marco se gare de travers et claque la portière', cam: 'push', mood: 'tension', min: 5.5, fx: { rain: .3, sfx: [{ t: 1.2, type: 'clunk', amp: .9 }] }, lines: [
    { k: 'think', who: 'MARCO', text: 'Trente ans de carrière. Et je cours encore la nuit pour un gamin.', at: 1.6 }] },
  { img: '04', desc: 'Sofia court dans l’escalier de secours', cam: 'up', mood: 'tension', min: 5, fx: { speed: .5, sfx: [{ t: .3, type: 'whoosh', amp: .6 }] }, lines: [
    { k: 'think', who: 'SOFIA', text: 'Trente-huit étages. L’ascenseur est bloqué la nuit. Évidemment.', at: 1.0 }] },
  { img: '05', desc: 'Jo remonte du sous-sol avec trois cafés', cam: 'push', mood: 'comedy', min: 6, fx: { glow: { u: .5, v: .45, r: .35, col: '255,225,180', pulse: .3, a: .2 }, sfx: [{ t: .5, type: 'whoosh', amp: .4 }, { t: 1.4, type: 'clunk', amp: .5 }] }, lines: [
    { k: 'say', who: 'JO', side: 'r', text: 'Trois cafés. Le quatrième, c’est pour moi. Je l’ai déjà bu.', at: 1.0 }] },
  { img: '06', desc: 'Ren seul devant le tableau blanc, une phrase écrite', cam: 'push', mood: 'hero', min: 9, fx: { sfx: [{ t: .6, type: 'riser', amp: .4 }],
    rain: .15, board: { t: 1.0, u0: .19, v0: .36, u1: .52, v1: .64, size: 28, text: 'Cette nuit, personne ne se bat seul.' } }, lines: [
    { k: 'think', who: 'REN', text: 'La dernière fois, j’ai voulu tout porter seul. J’ai perdu.', at: 3.6 }] },
  { img: '07', desc: 'L’équipe entre, essoufflée', cam: 'pull', mood: 'tension', min: 9, fx: { speed: .3, sfx: [{ t: .3, type: 'whoosh', amp: .6 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'On est là. Dis-nous quoi faire.', at: .8, em: 'essoufflée' },
    { k: 'say', who: 'REN', side: 'r', text: 'Non. Pas cette fois.', em: 'calme' },
    { k: 'say', who: 'REN', side: 'r', text: 'C’est votre produit. Vous savez mieux que moi par où commencer.' }] },
  { img: 'R01', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, rain: .3, logo: .1, subtitle: { t: 1.4, text: 'ÉPISODE 7 — LE SPRINT ULTIME' }, lightning: [3.6] } },

  // ---------------- ACTE 1 : L'AUTO-ORGANISATION ----------------
  { img: '08', desc: 'Sofia prend le feutre et barre huit post-its d’un trait', cam: 'push', mood: 'hero', min: 9, fx: {
    impact: [{ t: 2.6, text: 'SHHHRAK !', x: .62, y: .3, size: 80, sfx: 'whoosh', shake: 6 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Huit fonctionnalités. On n’en remet que deux en ligne : la connexion et le paiement.', at: .6 },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Le reste attendra. Les clients veulent juste que ça marche.' }] },
  { img: '09', desc: 'Jo devant son terminal, sourire de vieux briscard', cam: 'push', mood: 'hero', min: 8, fx: { glow: { u: .3, v: .2, r: .4, col: '120,255,170', flick: .3, a: .4 },
    labels: [{ t: .6, x: .05, y: .08, text: 'restore --from=backup_jeudi_22h00' }, { t: 2.0, x: .05, y: .17, text: 'Sauvegarde trouvée : 98,7 %' }], sfx: [{ t: 2.0, type: 'beep' }] }, lines: [
    { k: 'say', who: 'JO', side: 'r', text: 'Il a effacé la prod. Pas mes sauvegardes de 22 heures.', at: 2.6, em: 'sourire de vieux briscard' },
    { k: 'say', who: 'JO', side: 'r', text: 'Douze ans de nuits. Je ne fais confiance à personne.' }] },
  { img: '10', desc: 'Marco ouvre son ordinateur, prêt', cam: 'push', mood: 'hero', min: 7, fx: { glow: { u: .5, v: .45, r: .3, col: '170,210,255', pulse: .5, a: .35 }, sfx: [{ t: .6, type: 'beep', amp: .5 }] }, lines: [
    { k: 'say', who: 'MARCO', side: 'r', text: 'Je prends les tests. Rien ne repart sans mon feu vert.', at: .8 },
    { k: 'think', who: 'MARCO', text: 'Pour une fois, personne ne me demande de signer sans regarder.' }] },
  { img: '11', desc: 'Split-screen en 4 cases : tout le monde au combat', cam: 'still', mood: 'epic', min: 8, fx: {
    labels: [{ t: .4, x: .37, y: .02, text: '00H52' }, { t: 2.4, x: .37, y: .02, text: '02H17' }, { t: 4.4, x: .37, y: .02, text: '03H40' }],
    sfx: [{ t: .4, type: 'beep', amp: .6 }, { t: 2.4, type: 'beep', amp: .6 }, { t: 4.4, type: 'beep', amp: .6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Pas de chef. Pas de comité de validation. Quatre personnes qui se parlent.', at: 1.0 }] },
  { img: '12', desc: 'Ren apporte des cafés, éloigne les distractions', cam: 'pull', mood: 'calm', min: 8, fx: { glow: { u: .5, v: .45, r: .35, col: '255,225,180', pulse: .3, a: .2 }, sfx: [{ t: .8, type: 'clunk', amp: .4 }, { t: 2.2, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Et un Scrum Master qui ne code pas une seule ligne.', at: .6 },
    { k: 'narr', who: 'NARRATEUR', text: 'Il remplit les tasses. Il coupe le bruit. Il garde la porte.' }] },
  { img: '13', desc: 'Yuki s’effondre sur son clavier, yeux qui brillent', cam: 'push', mood: 'drama', min: 8, fx: { tunnel: { t: .5, end: 5, max: .45 },
    labels: [{ t: .4, x: .55, y: .1, text: 'ÉCHEC : 2 TESTS ROUGES' }], sfx: [{ t: .4, type: 'alarm', amp: .6 }] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Ça ne marchera pas. Ça fait trois heures que je tourne en rond.', at: 1.4, em: 'la voix qui tremble' },
    { k: 'say', who: 'YUKI', side: 'l', text: 'C’est moi qui vais tout faire rater.' }] },
  { img: '14', desc: 'Ren accroupi à sa hauteur, il lui parle doucement', cam: 'push', mood: 'soft', min: 10, fx: { sfx: [{ t: 1.5, type: 'glint', amp: .3 }], glow: { u: .5, v: .45, r: .4, col: '255,230,190', pulse: .3, a: .25 } }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Yuki. Tu n’as pas à trouver seule.', at: .8, em: 'doucement' },
    { k: 'say', who: 'REN', side: 'l', text: 'Explique-moi le bug comme si j’avais cinq ans.' },
    { k: 'say', who: 'YUKI', side: 'r', text: 'La session… elle cherche l’ancienne base. Celle qui… attends.' },
    { k: 'say', who: 'YUKI', side: 'r', text: 'Celle qui n’existe plus.', em: 'elle comprend' }] },
  { img: '15', desc: 'Jo roule sa chaise vers Yuki', cam: 'pull', mood: 'comedy', min: 7, fx: { speed: .3, sfx: [{ t: .4, type: 'whoosh', amp: .5 }] }, lines: [
    { k: 'say', who: 'JO', side: 'l', text: 'L’ancienne base ? Je connais l’adresse par cœur. Pousse-toi, petite.', at: .9 },
    { k: 'say', who: 'YUKI', side: 'r', text: 'C’est « Yuki ». Et c’est mon clavier.', em: 'avec un sourire' }] },

  // ---------------- ACTE 2 : LA TRANSFORMATION ----------------
  { img: '16', desc: 'Les téléphones vibrent les uns après les autres', cam: 'push', mood: 'sting', min: 6, fx: { glow: [{ u: .66, v: .45, r: .12, col: '210,235,255', pulse: 1.3, a: .5 }, { u: .9, v: .7, r: .12, col: '210,235,255', pulse: 1.1, a: .5 }, { u: .82, v: .35, r: .08, col: '210,235,255', pulse: 1.5, a: .5 }],
    labels: [{ t: .4, x: .06, y: .1, text: '04H02 — G. BASTION (appel manqué ×6)' }],
    sfx: [{ t: .6, type: 'clunk', amp: .4 }, { t: 1.1, type: 'clunk', amp: .4 }, { t: 1.6, type: 'clunk', amp: .4 }, { t: 2.1, type: 'clunk', amp: .4 }, { t: 2.6, type: 'clunk', amp: .4 }] } },
  { img: '17', desc: 'Gérard, nuit, appelle et envoie des messages en rafale', cam: 'push', mood: 'villain', min: 9, fx: {
    labels: [{ t: 1.2, x: .55, y: .08, text: '« Rentrez chez vous. C’est un ordre. »' }, { t: 2.6, x: .55, y: .17, text: '« Accès non autorisé = faute grave. »' }, { t: 4.0, x: .55, y: .26, text: '« Ren vous manipule. »' }],
    sfx: [{ t: 1.2, type: 'beep' }, { t: 2.6, type: 'beep' }, { t: 4.0, type: 'beep' }] }, lines: [
    { k: 'whisper', who: 'GÉRARD', pos: [.06, .74], text: 'Ils vont lâcher. Ils lâchent toujours.', at: 5.0, em: 'murmure' }] },
  { img: '18', desc: 'L’équipe figée, fumée noire qui s’enroule vers les téléphones', cam: 'push', mood: 'dark', min: 9, fx: { heartbeat: [.4, 5] }, lines: [
    { k: 'say', who: 'MARCO', side: 'l', text: '« Faute grave »… Il a mis les RH en copie.', at: 1.0 },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Il fait exactement ce qu’il t’a fait. Il nous isole.' }] },
  { img: '19', desc: 'Ren retourne chaque téléphone, écran contre la table', cam: 'push', mood: 'calm', min: 8, fx: { glow: { u: .5, v: .55, r: .35, col: '170,200,255', pulse: .2, a: .18 },
    sfx: [{ t: 1.0, type: 'clunk', amp: .5 }, { t: 1.8, type: 'clunk', amp: .5 }, { t: 2.6, type: 'clunk', amp: .5 }, { t: 3.4, type: 'clunk', amp: .5 }] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Les messages, c’est mon travail. Le vôtre, c’est le produit.', at: 4.0, em: 'calme' }] },
  { img: '20', desc: 'Ren entre l’équipe et la porte, yeux fermés', cam: 'pull', mood: 'tension', min: 8, fx: { heartbeat: [.3, 4], ripples: { u: .5, v: .55, r: 500, flat: .5, per: 2.4, col: '170,220,255', a: .25 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Au PI Planning, la pression l’avait brisé.', at: .8 },
    { k: 'narr', who: 'NARRATEUR', text: 'Cette nuit, il la laisse venir.' }] },
  { img: '21', desc: 'Gros plan : visage de Ren, yeux fermés, goutte d’eau', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .5, y1: .48 }, mood: 'silence', min: 7, fx: { tunnel: { t: .3, end: 3, max: .25 },
    sfx: [{ t: 2.4, type: 'glint', amp: .7 }] }, lines: [
    { k: 'think', who: 'REN', text: 'Respire. Ce n’est pas toi qu’il attaque. C’est la peur de perdre le contrôle.', at: 2.8 }] },
  { img: '22', desc: 'TRANSFORMATION : aura bleu-blanc immobile, cheveux qui retombent', cam: 'up', mood: 'hero', min: 9, fx: { ripples: { u: .5, v: .5, r: 600, flat: .9, per: 2.0, col: '170,220,255', a: .4 },
    impact: [{ t: .5, text: 'MODE SÉRÉNITÉ', x: .5, y: .16, size: 110, sfx: 'gong', flash: .25, grad: ['#ffffff', '#bfe6ff', '#2a8fe0'] }],
    gauge: { t: 2.4, from: .9, to: 1, ...G, ...REN, label: 'MODE SÉRÉNITÉ — 100 %' } } },
  { img: '23', desc: 'Le dôme bleu enveloppe toute l’équipe', cam: 'pull', mood: 'hero', min: 7, fx: { ripples: { u: .5, v: .9, r: 700, flat: .35, per: 2.5, col: '150,220,255', a: .35 }, sfx: [{ t: .4, type: 'riser', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Pas une aura de combat. Une aura qui protège.', at: 1.4 }] },
  { img: '24', desc: 'La Tour de nuit, un étage baigné de lueur bleue', cam: 'up', mood: 'night', min: 5, fx: { sfx: [{ t: 2.5, type: 'thunder', amp: .35 }], glow: { u: .5, v: .4, r: .3, col: '120,190,255', pulse: .4, a: .5 }, rain: .25 } },
  { img: '25', desc: 'Split-screen : Ren calme appelle / Gérard décroche', cam: 'still', mood: 'tension', min: 11, fx: { glow: [{ u: .25, v: .45, r: .3, col: '120,190,255', pulse: .4, a: .35 }, { u: .75, v: .45, r: .3, col: '200,205,215', pulse: .6, a: .3 }], sfx: [{ t: .4, type: 'beep', amp: .5 }, { t: 1.4, type: 'beep', amp: .5 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Enfin. Vous allez leur dire de rentrer, Takeda ?', at: .8, em: 'au téléphone' },
    { k: 'say', who: 'REN', side: 'l', text: 'Non. Je vous appelle pour vous dire qu’ils ne répondront plus. C’est moi qui réponds pour eux.', em: 'parfaitement calme' },
    { k: 'say', who: 'REN', side: 'l', text: 'Et je vous invite à 10 heures. Vous verrez le produit. En direct.' }] },
  { img: '26', desc: 'Gérard, la main crispée sur le téléphone', cam: 'push', mood: 'villain', min: 7, fx: { heartbeat: [.3, 4] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Vous n’avez rien à montrer. Il n’y a plus rien.', at: .8 },
    { k: 'off', who: 'REN', text: 'Justement. Bonne nuit, Gérard.' }] },
  { img: '27', desc: 'Le bouclier : les messages se brisent sur le dôme', cam: 'push', mood: 'epic', min: 7, fx: {
    impact: [{ t: 1.0, text: 'CRASH !', x: .2, y: .25, size: 70, sfx: 'glass', shake: 6 }, { t: 2.2, text: 'CRASH !', x: .8, y: .3, size: 70, sfx: 'glass', shake: 6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Vingt-trois messages cette nuit-là. Aucun n’a traversé le dôme.', at: 3.4 }] },
  { img: '28', desc: 'Sous le dôme, les auras de l’équipe tournent autour de Ren', cam: 'push', mood: 'hero', min: 8, fx: { ripples: { u: .5, v: .6, r: 650, flat: .4, per: 2.2, col: '150,220,255', a: .35 }, sfx: [{ t: .4, type: 'riser', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Et sous le dôme, quelque chose d’autre s’allume.', at: .8 },
    { k: 'narr', who: 'NARRATEUR', text: 'Ce n’est plus l’aura d’un seul homme. C’est celle d’une équipe.' }] },

  // ---------------- ACTE 3 : L'AUBE ----------------
  { img: '29', desc: 'Marco et Yuki penchés sur les deux tests rouges', cam: 'push', mood: 'tension', min: 9, fx: { sfx: [{ t: .5, type: 'beep', amp: .6 }, { t: 1.3, type: 'beep', amp: .6 }],
    labels: [{ t: .4, x: .06, y: .08, text: '06H31 — TESTS : 412 / 414' }] }, lines: [
    { k: 'say', who: 'MARCO', side: 'r', text: 'Là. La ligne 212. Tu compares une date d’hier avec une date de demain.', at: 1.0 },
    { k: 'say', who: 'YUKI', side: 'r', text: 'Oh non… J’ai changé le fuseau horaire à trois heures du matin.' },
    { k: 'say', who: 'MARCO', side: 'r', text: 'Tout le monde fait ça à trois heures du matin.' }] },
  { img: '30', desc: 'Sofia décide : « On remet les clients »', cam: 'push', mood: 'hero', min: 8, fx: {
    labels: [{ t: .4, x: .06, y: .08, text: 'TESTS : 414 / 414 ✔' }], sfx: [{ t: .4, type: 'beep' }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Tout est vert.', at: 1.2 },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'On remet les clients. C’est ma décision.', em: 'sans trembler' }] },
  { img: '31', desc: 'Écran de supervision : la courbe des clients remonte', cam: 'push', mood: 'hope', min: 8, fx: {
    labels: [{ t: .6, x: .06, y: .08, text: 'Clients connectés : 0' }, { t: 2.2, x: .06, y: .17, text: '41 → 187' }, { t: 3.8, x: .06, y: .26, text: '312 / 312' }],
    sfx: [{ t: .6, type: 'beep' }, { t: 2.2, type: 'beep' }, { t: 3.8, type: 'fanfare', amp: .6 }] } },
  { img: '32', desc: 'Lever du soleil : soulagement, Yuki pleure, Marco la serre', cam: 'pull', mood: 'hope', min: 10, fx: { sfx: [{ t: .3, type: 'riser', amp: .5 }], sunbeams: { u: .05, v: .3, ang: .3, col: '255,220,160', a: .8 } }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Ils sont tous revenus… Les trois cent douze.', at: .8, em: 'en larmes' },
    { k: 'say', who: 'MARCO', side: 'l', text: 'Tu vois, petite ? Personne n’a rien fait rater.' },
    { k: 'say', who: 'JO', side: 'r', text: 'Café pour tout le monde ! Le vrai, cette fois !' }] },
  { img: '33', desc: 'Plan iconique : les cinq silhouettes devant le soleil levant', cam: 'pull', mood: 'epic', min: 8, fx: { sfx: [{ t: .6, type: 'gong', amp: .5 }], sunbeams: { u: .5, v: .55, ang: -1.57, n: 9, spread: .5, col: '255,225,170', a: .7 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: '7h14. Le produit est en ligne. Plus stable qu’avant.', at: 1.2 },
    { k: 'narr', who: 'NARRATEUR', text: 'Personne ne leur a dit quoi faire.' }] },
  { img: '34', desc: 'Gros plan Ren qui sourit en regardant son équipe', cam: 'push', mood: 'soft', min: 7, fx: { sfx: [{ t: 1, type: 'glint', amp: .4 }], sunbeams: { u: .1, v: .2, ang: .4, col: '255,225,170', a: .5 } }, lines: [
    { k: 'think', who: 'REN', text: 'Ils n’ont plus besoin de moi pour se battre.', at: 1.0 },
    { k: 'think', who: 'REN', text: 'C’est exactement ce que je voulais.' }] },
  { img: '35', desc: 'Kevin sur le seuil, 7h50, il découvre l’équipe', cam: 'push', mood: 'doubt', min: 7, fx: { sfx: [{ t: .3, type: 'clunk', amp: .5 }],
    labels: [{ t: .4, x: .06, y: .08, text: '07H50' }] }, lines: [
    { k: 'think', who: 'KEVIN', text: 'Ils ont passé la nuit ici. Pour le produit que Gérard a effacé.', at: 1.0 },
    { k: 'think', who: 'KEVIN', text: 'Et moi, j’ai effacé le début de la vidéo.' }] },
  { img: '36', desc: 'Kevin s’avance vers Ren, voix tremblante', cam: 'push', mood: 'drama', min: 12, fx: { heartbeat: [.3, 4] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Monsieur Takeda… C’est moi qui ai coupé la vidéo du PI Planning. Il me l’a demandé.', at: .8, em: 'voix tremblante' },
    { k: 'say', who: 'KEVIN', side: 'l', text: 'J’ai gardé l’original. Les six minutes. Tout ce qu’il vous a dit avant.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Tu sais ce que ça peut te coûter, Kevin ?' },
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Mon stage. Je sais. Mais je ne veux pas devenir comme lui.' }] },

  // ---------------- ACTE 4 : LE CODIR ----------------
  { img: '37', desc: 'Gérard au pupitre, yeux rougis, costume impeccable', cam: 'push', mood: 'pompous', min: 10, fx: { sfx: [{ t: .4, type: 'murmur', amp: .3 }],
    labels: [{ t: .4, x: .06, y: .08, text: 'VENDREDI — 10H00' }], gauge: { t: 4.6, from: .78, to: .78, ...G, ...GER } }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Mesdames, messieurs. Hier soir, l’équipe pilote a subi un incident majeur.', at: 1.2 },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Le produit est perdu. Je recommande la fin de l’expérimentation.' }] },
  { img: '38', desc: 'Les directeurs hochent la tête devant les slides vertes', cam: 'pull', mood: 'pompous', min: 7, fx: { glow: { u: .5, v: .35, r: .35, col: '150,255,170', pulse: .2, a: .18 }, sfx: [{ t: .6, type: 'murmur', amp: .4 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Le Train SAFe reprendra la main dès lundi. Sous ma responsabilité.', at: .8 },
    { k: 'narr', who: 'NARRATEUR', text: 'Les têtes hochent. Comme toujours.' }] },
  { img: '39', desc: 'La porte s’ouvre : l’équipe entre côte à côte', cam: 'pull', mood: 'epic', min: 7, fx: {
    sfx: [{ t: .4, type: 'clunk', amp: .9 }], impact: [{ t: .5, text: 'CLAC !', x: .74, y: .3, size: 80, sfx: 'whoosh', shake: 8 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Désolés pour le retard. On remettait le produit en ligne.', at: 2.0 }] },
  { img: '40', desc: 'Gérard se retourne, ombre puis sourire', cam: 'push', mood: 'villain', min: 9, fx: { darken: .2, glint: [{ t: 1.6, x: .52, y: .34 }], sfx: [{ t: 1.6, type: 'sting', amp: .6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Une ombre passe sur son visage. Une seconde. Puis le sourire revient.', at: .8 },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Quelle loyauté touchante. Dommage qu’elle repose sur un mensonge.' }] },
  { type: 'vs', left: '77', right: '78', labelL: 'REN — 100 %', labelR: 'GÉRARD — 78 %', top: 'ROUND FINAL', mood: 'epic', min: 6.5 },
  { img: '41', desc: 'Ren, trois secondes de silence, regard presque triste', cam: { z0: 1.0, x0: .5, y0: .45, z1: 1.12, x1: .5, y1: .42 }, mood: 'silence', min: 7, fx: { heartbeat: [.3, 3.5], tunnel: { t: .3, end: 3.5, max: .3 } }, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'Ce n’est pas moi qui vais présenter.', at: 3.2, em: 'après trois secondes de silence' }] },
  { img: '42', desc: 'Ren reste debout au fond, avec son équipe', cam: 'pull', mood: 'calm', min: 7, fx: { sfx: [{ t: .6, type: 'glint', amp: .3 }], glow: { u: .5, v: .45, r: .3, col: '120,190,255', pulse: .4, a: .25 } }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'C’est leur produit. C’est à eux de parler.', at: .8 },
    { k: 'narr', who: 'NARRATEUR', text: 'Et le Scrum Master reste au dernier rang. Debout, avec son équipe.' }] },
  { img: '43', desc: 'Sofia au pupitre lance la démo en direct', cam: 'push', mood: 'hero', min: 9, fx: {
    labels: [{ t: 2.4, x: .06, y: .08, text: 'EN DIRECT — 312 clients connectés' }], sfx: [{ t: 2.4, type: 'beep' }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Ce que vous voyez n’est pas une slide. C’est le produit. En ce moment même.', at: .8 },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Remis en ligne cette nuit. En sept heures.' }] },
  { img: '44', desc: 'Yuki présente, voix d’abord tremblante puis assurée', cam: 'push', mood: 'hope', min: 9, fx: { heartbeat: [.3, 2.5], glow: { u: .5, v: .4, r: .35, col: '255,235,200', pulse: .3, a: .25 } }, lines: [
    { k: 'say', who: 'YUKI', side: 'r', text: 'J’ai… j’ai corrigé le bug de connexion. Avec Jo.', at: .8, em: 'la voix tremblante' },
    { k: 'say', who: 'YUKI', side: 'r', text: 'Et je peux vous expliquer chaque ligne. Posez-moi n’importe quelle question.', em: 'de plus en plus assurée' }] },
  { img: '45', desc: 'Hélène se penche en avant, captivée', cam: 'push', mood: 'tension', min: 6, fx: { heartbeat: [.4, 3] }, lines: [
    { k: 'think', who: 'HÉLÈNE', text: 'En vingt ans, personne ne m’a jamais montré un produit en marche dans cette salle.', at: 1.0 }] },
  { img: '46', desc: 'Jo au pupitre, dans son sweat noir', cam: 'push', mood: 'tension', min: 12, fx: {
    labels: [{ t: 1.0, x: .45, y: .08, text: 'JEUDI 23H04 — PROD-PILOTE : SUPPRIMER' }, { t: 2.4, x: .45, y: .17, text: 'UTILISATEUR : g.bastion' }], sfx: [{ t: 2.4, type: 'beep' }] }, lines: [
    { k: 'say', who: 'JO', side: 'l', text: 'Je suis l’admin de nuit. Personne ne me voit jamais. Mais moi, je vois tout.', at: .8, em: 'calme, voix basse et posée' },
    { k: 'say', who: 'JO', side: 'l', text: 'Jeudi, 23h04. La prod a été supprimée. Depuis ce compte-là.' },
    { k: 'say', who: 'JO', side: 'l', text: 'Le « incident majeur », il a un nom d’utilisateur.' }] },
  { img: '47', desc: 'Gérard crispé sur le pupitre', cam: 'push', mood: 'sting', min: 8, fx: {
    heartbeat: [.3, 6], gauge: { t: 3.4, from: .78, to: .55, ...G, ...GER } }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'C’est… une erreur de manipulation. Un test. N’importe qui aurait pu…', at: .8, em: 'la voix serrée' }] },
  { img: '48', desc: 'Marco pose son badge sur la table du Codir', cam: 'push', mood: 'drama', min: 11, fx: { darken: .12, sfx: [{ t: .8, type: 'clunk', amp: .8 }] }, lines: [
    { k: 'say', who: 'MARCO', side: 'r', text: 'Mon badge de Release Train Engineer. Il me l’a offert trois semaines avant le craquage de Ren.', at: 1.4 },
    { k: 'say', who: 'MARCO', side: 'r', text: '« Ne t’inquiète pas pour Ren. Il ne sera bientôt plus un problème. » Ce sont ses mots.' },
    { k: 'say', who: 'MARCO', side: 'r', text: 'Je le lui rends.' }] },
  { img: '49', desc: 'Kevin projette la vidéo complète', cam: 'push', mood: 'drama', min: 11, fx: {
    labels: [{ t: 1.2, x: .06, y: .08, text: 'PI_Planning_RUSH_ORIGINAL.mp4 — 6 min 48 s' }], sfx: [{ t: 1.2, type: 'beep' }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'C’est la version complète. Celle d’avant le montage. C’est moi qui avais coupé le début.', at: 1.8, em: 'les mains qui tremblent' },
    { k: 'off', who: 'GÉRARD', text: '…Personne ne vous croit, Ren. Même pas votre équipe. Regardez-les.', em: 'enregistrement, chuchoté' }] },
  { img: '50', desc: 'Les directeurs se tournent lentement vers Gérard', cam: 'pull', mood: 'silence', min: 8, fx: { heartbeat: [.5, 3],
    gauge: { t: 2.0, from: .55, to: .3, ...G, ...GER } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Douze têtes se tournent. Lentement. Sans un mot.', at: 1.0 }] },
  { img: '51', desc: 'Très gros plan : yeux de Gérard, pupilles rétractées (miroir ép. 4)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .5, y1: .5 }, mood: 'sting', min: 6, fx: { tunnel: { t: 0, end: 1.2, max: .6 }, heartbeat: [.2, 5.5] }, lines: [
    { k: 'think', who: 'GÉRARD', text: 'Non. Non, non, non. Pas comme ça. Pas devant eux.', at: 1.4 }] },
  { img: '52', desc: 'Aura gris acier chaotique, le Gantt-cape se déchire', cam: 'up', mood: 'dark', min: 6, fx: {
    impact: [{ t: .4, text: 'RUPTURE', x: .5, y: .14, size: 110, sfx: 'thunder', shake: 12, flash: .2, grad: ['#ffffff', '#c8d0da', '#5a6470'] }], sfx: [{ t: 1.6, type: 'crunch' }] } },
  { img: '53', desc: 'BAM : Gérard frappe le pupitre et hurle', cam: 'push', mood: 'drama', min: 9, fx: {
    impact: [{ t: .4, text: 'BAM !', x: .3, y: .58, size: 130, shake: 18, flash: .2 }], gauge: { t: 4.4, from: .3, to: .05, ...G, ...GER } }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', y: 40, text: 'ASSEZ ! Vous ne comprenez rien ! Sans MOI, sans CONTRÔLE, cette boîte s’effondre !', at: .9, em: 'hurlant' },
    { k: 'say', who: 'GÉRARD', side: 'l', y: 40, text: 'Ces gens-là ne sont RIEN sans un chef !', em: 'hurlant' }] },
  { img: '54', desc: 'Tout le Codir sursaute', cam: 'push', mood: 'silence', min: 5, fx: { speed: .3, sfx: [{ t: .2, type: 'murmur', amp: .6 }] } },
  { img: '55', desc: 'Gérard essoufflé, l’aura retombe', cam: 'pull', mood: 'silence', min: 7, fx: { heartbeat: [.3, 3],
    gauge: { t: 1.4, from: .05, to: 0, ...G, ...GER } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le même cri. La même salle de réunion. Mais cette fois, c’est lui.', at: 1.0 }] },
  { img: '56', desc: 'Gérard comprend, goutte de sueur', cam: 'push', mood: 'silence', min: 6, fx: { tunnel: { t: .2, end: 3, max: .4 }, glint: [{ t: 1.0, x: .46, y: .3 }], sfx: [{ t: 1.0, type: 'glint', amp: .6 }] }, lines: [
    { k: 'think', who: 'GÉRARD', text: 'C’est ce que je lui ai fait. Exactement ça.', at: 1.6 }] },
  { img: '57', desc: 'Ren pose un verre d’eau devant lui', cam: 'push', mood: 'soft', min: 8, fx: { glow: { u: .5, v: .45, r: .35, col: '255,225,180', pulse: .3, a: .2 }, sfx: [{ t: .9, type: 'clunk', amp: .35 }] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Buvez un peu d’eau, Gérard.', at: 1.6, em: 'doucement, sans triomphe' },
    { k: 'say', who: 'REN', side: 'l', text: 'Ça m’a aidé, la dernière fois.' }] },
  { img: '58', desc: 'Très gros plan : le verre d’eau dont la surface s’immobilise', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.15, x1: .5, y1: .5 }, mood: 'silence', min: 5, fx: { ripples: { u: .5, v: .3, r: 120, flat: .3, per: 1.5, col: '255,255,255', a: .5, w: 2 }, sfx: [{ t: 1.0, type: 'glint', amp: .6 }] } },
  { img: '59', desc: 'Gérard fixe le verre, il a l’air vieux', cam: 'push', mood: 'soft', min: 7, fx: { darken: .2, heartbeat: [.6, 4] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Pour la première fois, Gérard Bastion a l’air de son âge.', at: 1.2 }] },
  { img: '60', desc: 'Hélène debout, froide, prononce la suspension', cam: 'push', mood: 'tension', min: 11, fx: { darken: .15, sfx: [{ t: 1.0, type: 'sting', amp: .7 }] }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'r', text: 'Gérard. Vous êtes suspendu, avec effet immédiat, en attendant l’enquête interne.', at: 1.0, em: 'froide, sans hausser le ton' },
    { k: 'say', who: 'HÉLÈNE', side: 'r', text: 'Vous avez détruit le produit de votre propre entreprise pour gagner une réunion.' },
    { k: 'say', who: 'HÉLÈNE', side: 'r', text: 'La sécurité vous raccompagnera.' }] },
  { img: '61', desc: 'Plongée zénithale : Gérard tout petit, entouré de vide', cam: { z0: 1.15, x0: .62, y0: .35, z1: 1.0, x1: .5, y1: .5 }, mood: 'silence', min: 6, fx: { heartbeat: [0, 4], darken: .25, tunnel: { t: 0, end: 4, max: .45 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le gardien du Gantt. Seul, dans un cercle de lumière.', at: 1.6 }] },
  { img: '62', desc: 'Hélène se tourne vers Ren et l’équipe', cam: 'push', mood: 'hope', min: 12, fx: { sfx: [{ t: .5, type: 'riser', amp: .3 }], sunbeams: { u: .9, v: .15, ang: 2.5, col: '255,230,180', a: .5 } }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Monsieur Takeda. Je vous dois des excuses. À vous tous.', at: .8, em: 'sincère' },
    { k: 'say', who: 'REN', side: 'r', text: 'Ne me les faites pas à moi. Ce sont eux qui ont tout fait cette nuit.' },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Alors c’est eux qui décideront de la suite. Pas un comité.' }] },

  // ---------------- ÉPILOGUE : SIX MOIS PLUS TARD ----------------
  { img: '63', desc: 'La Tour en été, ciel bleu, sans bannière', cam: 'up', mood: 'hope', min: 7, fx: { sfx: [{ t: .4, type: 'whoosh', amp: .5 }],
    labels: [{ t: .6, x: .06, y: .08, text: 'SIX MOIS PLUS TARD' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Six mois plus tard. Plus de bannière. Plus de Gantt sur les murs.', at: 1.6 }] },
  { img: '64', desc: 'Marco anime un PI Planning, les équipes collent leurs objectifs', cam: 'pull', mood: 'comedy', min: 9, fx: { sunbeams: { u: .9, v: .15, ang: 2.5, col: '255,230,180', a: .4 }, sfx: [{ t: .4, type: 'murmur', amp: .5 }, { t: 2.6, type: 'applause', amp: .4 }] }, lines: [
    { k: 'say', who: 'MARCO', side: 'l', text: 'C’est vous qui fixez vos objectifs. Moi, je tiens juste les post-its !', at: .8 },
    { k: 'narr', who: 'NARRATEUR', text: 'Marco a gardé un PI Planning. Mais c’est lui qui l’anime. À sa manière.' }] },
  { img: '65', desc: 'Sofia forme trois nouveaux PO', cam: 'push', mood: 'soft', min: 7, fx: { sfx: [{ t: 1.2, type: 'glint', amp: .3 }], sunbeams: { u: .9, v: .15, ang: 2.5, col: '255,230,180', a: .45 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Règle numéro un : un PO dit non. Souvent. Et poliment.', at: .8 }] },
  { img: '66', desc: 'Yuki fait une démo devant 200 personnes', cam: 'push', mood: 'hope', min: 7, fx: { glow: { u: .5, v: .3, r: .35, col: '255,240,200', pulse: .3, a: .25 }, sfx: [{ t: 2.4, type: 'applause', amp: .6 }] }, lines: [
    { k: 'say', who: 'YUKI', side: 'r', text: 'Bonjour à tous ! Aujourd’hui, je vais vous montrer comment on livre toutes les deux semaines.', at: .8, em: 'un peu nerveuse, mais souriante' }] },
  { img: '67', desc: 'Jo de jour, il plisse les yeux au soleil', cam: 'push', mood: 'comedy', min: 6, fx: { sunbeams: { u: .15, v: .05, ang: .9, col: '255,235,180', a: .8 }, glint: [{ t: 1.0, x: .2, y: .12 }] }, lines: [
    { k: 'say', who: 'JO', side: 'r', text: 'C’est quoi, cette grosse lampe jaune ? Éteignez-moi ça.', at: .8, em: 'ébloui' }] },
  { img: '68', desc: 'Kevin embauché, lettre encadrée sur son bureau', cam: 'push', mood: 'hope', min: 6, fx: { glint: [{ t: 1.2, x: .6, y: .35 }], sfx: [{ t: 1.2, type: 'fanfare', amp: .4 }] }, lines: [
    { k: 'think', who: 'KEVIN', text: 'CDI. Signé par Hélène Vasseur. Et par toute l’équipe, au dos.', at: 1.0 }] },
  { img: '69', desc: 'Le vieux fax dans une vitrine à l’accueil', cam: 'push', mood: 'comedy', min: 6, fx: {
    posterLabels: [['« Ici a reposé la dernière spécification de 4 327 pages »', .5, .82]], sfx: [{ t: 2.4, type: 'fax', amp: .5 }] } },
  { img: '70', desc: 'Toit au coucher du soleil : Ren assis avec son équipe', cam: 'pull', mood: 'soft', min: 12, fx: { sfx: [{ t: .5, type: 'riser', amp: .25 }], sunbeams: { u: .02, v: .2, ang: .35, col: '255,190,130', a: .6 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Et maintenant, Ren ? Tu vas partir sauver une autre boîte ?', at: .8 },
    { k: 'say', who: 'REN', side: 'r', text: 'Un Scrum Master réussit quand on n’a plus besoin de lui.' },
    { k: 'say', who: 'MARCO', side: 'r', text: 'Alors t’as raté. On a encore besoin de toi pour les cafés.' }] },
  { img: '71', desc: 'Les cinq silhouettes en contre-jour devant le couchant', cam: 'pull', mood: 'epic', min: 9, fx: { sunbeams: { u: .5, v: .5, ang: -1.57, col: '255,190,130', a: .5 }, sfx: [{ t: .5, type: 'fanfare', amp: .4 }], fadeOut: 2.0 }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Il était arrivé seul, sous la pluie.', at: 1.4 },
    { k: 'narr', who: 'NARRATEUR', text: 'Il n’est plus jamais seul.' }] },
  { type: 'black', mood: 'silence', min: 6, lines: [
    { k: 'center', who: 'NARRATEUR', text: 'SCRUM FIGHTERS — FIN DE LA SAISON 1' },
    { k: 'center', who: 'NARRATEUR', text: 'Merci d’avoir suivi Ren, Sofia, Marco, Yuki, Jo et Kevin.' }] },

  // ---------------- SCÈNE POST-GÉNÉRIQUE ----------------
  { img: '72', desc: 'Une tour plus haute dans une autre ville, nuit', cam: 'up', mood: 'teaser', min: 7, fx: { sfx: [{ t: .6, type: 'sting', amp: .6 }],
    labels: [{ t: .6, x: .06, y: .08, text: 'TROIS MOIS PLUS TARD — QUELQUE PART AILLEURS' }] } },
  { img: '73', desc: 'Gérard entre dans un bureau immense et minimaliste', cam: 'push', mood: 'villain', min: 7, fx: {
    glint: [{ t: 1.6, x: .38, y: .22 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Certains hommes ne tombent jamais vraiment.', at: 2.2 }] },
  { img: '74', desc: 'Gérard ouvre un carnet neuf', cam: 'push', mood: 'villain', min: 7, fx: { darken: .3, sfx: [{ t: 1.4, type: 'sting', amp: .6 }] }, lines: [
    { k: 'whisper', who: 'GÉRARD', pos: [.06, .1], text: 'Nouvelle entreprise. Nouveau Gantt. Et cette fois… pas de Scrum Master.', at: 1.2, em: 'sourire froid' }] },
  { img: '75', desc: 'Une main se pose sur son épaule : homme sans visage, lunettes brillantes', cam: 'push', mood: 'teaser', min: 9, fx: {
    glint: [{ t: 1.0, x: .67, y: .12 }], sfx: [{ t: .6, type: 'sting' }] }, lines: [
    { k: 'say', who: '???', side: 'r', text: 'Bienvenue chez Hegemon, monsieur Bastion.', at: 1.8, em: 'voix grave, très calme' },
    { k: 'say', who: '???', side: 'r', text: 'Ici, ce n’est pas vous qui tenez le Gantt.' }] },
  { img: '76', desc: 'Très gros plan : la peur dans les yeux de Gérard', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .5, y1: .45 }, mood: 'sting', min: 5, fx: { heartbeat: [.2, 4.6] } },
  { type: 'black', mood: 'silence', min: 2 },
  { img: 'R01', cam: 'push', mood: 'teaser', min: 12, fx: { darken: .55, nextEp: { t: .6, title: 'SAISON 2 : L’EMPIRE HEGEMON' }, logo2: 9.0, fadeOut: 1.6 }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le contrôle ne disparaît jamais. Il change juste d’adresse.', at: 3.2 }] },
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
    1: [S(['thunder', 1.4, .5])], 8: [S(['gong', .4, .4])], 12: [{ scan: { a: .2 } }], 18: [L(.92, .45, .28)], 30: [L(.88, .42, .22, ROUGE, .9, .4)], 31: [R(.95, .1, 2.6, .3, '255,205,190')], 32: [L(.6, .4, .4, '110,240,160', .4, .32)],
    36: [R(.35, .08, 1, .24)], 38: [R(.08, .08, .8, .24)], 45: [R(.08, .08, .8, .24)], 48: [L(.84, .25, .2, '255,140,120', .4, .32)], 51: [L(.72, .28, .2, '200,222,255', .3, .32)], 65: [R(.95, .02, 2.25, .38)],
    69: [S(['glint', .8, .35], ['murmur', .4, .2])], 75: [L(.54, .36, .26, '190,110,255', .5, .5)], 76: [S(['clunk', .5, .5], ['whoosh', .2, .25])], 81: [S(['whoosh', .3, .4])]
  };
  for (const [n, L_] of Object.entries(PLUS)) { const sh = window.SHOTS[n - 1], f = sh.fx = sh.fx || {};
    for (const e of L_) for (const [k, v] of Object.entries(e)) if (k === 'sfx') f.sfx = (f.sfx || []).concat(v.filter(s => !(s.type === 'glint' && f.glint || s.type === 'thunder' && f.lightning || f.logo !== undefined || f.nextEp)));  // ces effets ont déjà leur son
      else if (f[k] === undefined) f[k] = v; }
})();
