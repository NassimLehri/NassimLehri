// SCRUM FIGHTERS — Épisode 6 « Le retour » — découpage plan par plan
// img : numéro de l'illustration (images/NN_xxx.png). R01 = Tour (épisode 1), R43 = clé USB (épisode 5).
// Jauge de Ren (mode sérénité) : 60 % → 70 % → 90 %. Jauge de Gérard (gris acier) : 85 % → 78 %.
window.EP_TITLE = 'Le retour';
const G = { x: 380, y: 640 };
const REN = { col: '#4ab0ff', label: 'MODE SÉRÉNITÉ' };
const GER = { col: '#a8b2be', label: 'JAUGE DE GÉRARD' };
const round = (n, t = .3) => ({ impact: [{ t, text: 'ROUND ' + n, x: .5, y: .4, size: 130, sfx: 'impact', shake: 10, flash: .15 },
  { t: t + 1.1, text: 'FIGHT !', x: .5, y: .62, size: 110, grad: ['#ffffff', '#ffd27a', '#e05a10'] }] });
const win = (n, t) => ({ t, text: 'ROUND ' + n + ' — REN', x: .5, y: .82, size: 78, grad: ['#ffffff', '#9fd4ff', '#2a6fd0'] });

window.SHOTS = [
  // ---------------- PRÉ-GÉNÉRIQUE : LA VIDÉO COMPLÈTE ----------------
  { img: '01', desc: 'Salon de Ren : Sofia devant l’ordinateur, Ren à la fenêtre', cam: 'push', mood: 'tension', min: 9, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le soir même. Chez Ren. La clé USB de Jo est branchée.', at: .8 },
    { k: 'say', who: 'REN', side: 'r', text: 'Je te préviens. Je ne suis pas fier de ce que tu vas voir.', em: 'dos tourné' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Je l’ai déjà vue cinquante fois. C’est ce que je n’ai PAS vu qui m’intéresse.' }] },
  { img: 'R43', desc: 'La clé USB, le fichier complet', cam: { z0: 1.1, x0: .5, y0: .5, z1: 1.3, x1: .5, y1: .5 }, mood: 'sting', min: 5, fx: {
    darken: .25, labels: [{ t: .6, x: .06, y: .12, text: 'PI_Planning_RUSH_complet.mp4 — 6 min 48 s' }, { t: 2.2, x: .06, y: .22, text: '▶ LECTURE' }],
    sfx: [{ t: 2.2, type: 'beep' }] } },
  { img: '02', desc: 'Gros plan Sofia, éclairée par l’écran', cam: 'push', mood: 'tension', min: 9, fx: { glow: { u: .1, v: .75, r: .4, col: '150,190,255', flick: .25, a: .45 } }, lines: [
    { k: 'off', who: 'GÉRARD', text: '…Comme dans votre ancienne entreprise.', em: 'haut-parleur, lointain', at: 1.0 },
    { k: 'whisper', who: 'GÉRARD', pos: [.06, .08], text: '…Personne ne vous croit, Ren. Même pas votre équipe. Regardez-les.', em: 'chuchoté, à peine audible' }] },
  { img: '03', desc: 'La main de Sofia se crispe sur son genou', cam: 'push', mood: 'drama', min: 4.5, fx: { heartbeat: [.2, 4.5] } },
  { img: '04', desc: 'Sofia rembobine, écoute encore : voix blanche', cam: { z0: 1.0, x0: .5, y0: .45, z1: 1.18, x1: .48, y1: .38 }, mood: 'drama', min: 7, fx: {
    labels: [{ t: .4, x: .06, y: .12, text: '◀◀ 10 s — VOLUME MAX' }], sfx: [{ t: .4, type: 'beep' }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Il t’a dit ça. Juste avant.', em: 'voix blanche', at: 1.6 },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Et c’est là qu’ils ont coupé.' }] },
  { img: '01', desc: 'Ren, toujours à la fenêtre, dos à elle', cam: { z0: 1.6, x0: .74, y0: .42, z1: 1.7, x1: .74, y1: .4 }, mood: 'doubt', min: 7, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Ça n’excuse pas ce que j’ai fait. J’ai hurlé sur quelqu’un devant cent vingt personnes.' },
    { k: 'off', who: 'SOFIA', text: 'Ren… il t’a poussé jusqu’au bord. Et il avait installé la caméra pour filmer ta chute.' }] },
  { img: '02', desc: 'Sofia baisse les yeux', cam: { z0: 1.3, x0: .5, y0: .42, z1: 1.4, x1: .5, y1: .44 }, mood: 'soft', min: 7, fx: { glow: { u: .1, v: .75, r: .4, col: '150,190,255', flick: .25, a: .45 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Il m’a dit que tu me trouvais trop junior pour être PO. Je l’ai cru.' },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Je t’ai traité comme un ennemi pendant des semaines.' }] },
  { img: '05', desc: 'Ren se retourne enfin', cam: 'push', mood: 'soft', min: 7, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Je ne t’ai jamais rien reproché, Sofia.', at: 1.2, em: 'doucement' },
    { k: 'off', who: 'SOFIA', text: 'Je sais. Maintenant, je sais.' }] },
  { img: '06', desc: 'Sofia se lève, déterminée, face à Ren', cam: 'pull', mood: 'tension', min: 10, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Qu’est-ce qu’on fait ? On envoie ça à Hélène ? À tout le monde ?' },
    { k: 'say', who: 'REN', side: 'r', text: 'Non. Si je balance ça demain, ce sera ma parole contre la sienne. Il retournera tout, encore une fois.', em: 'calmement' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Alors quoi ?' },
    { k: 'say', who: 'REN', side: 'r', text: 'Alors je reviens. Et je le laisse se montrer tel qu’il est.' }] },
  { img: '07', desc: 'Très gros plan : les yeux de Ren, reflet bleu net', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.15, x1: .5, y1: .48 }, mood: 'hero', min: 6, fx: { glow: [{ u: .31, v: .5, r: .09, col: '120,180,255', pulse: .6, a: .5 }, { u: .71, v: .5, r: .09, col: '120,180,255', pulse: .6, a: .5 }],
    glint: [{ t: 1.0, x: .28, y: .48 }, { t: 1.2, x: .73, y: .48 }], sfx: [{ t: 1.0, type: 'glint' }],
    gauge: { t: 2.2, from: .6, to: .7, ...G, ...REN, label: 'MODE SÉRÉNITÉ (EN ÉVEIL)' } } },
  { img: 'R01', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'ÉPISODE 6 — LE RETOUR' } } },

  // ---------------- ACTE 1 : LE PREMIER JOUR ----------------
  { img: '08', desc: 'La Tour, lundi matin, bannière délavée', cam: 'up', mood: 'calm', min: 7, fx: {
    labels: [{ t: .6, x: .7, y: .12, text: 'LUNDI — 9H28' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Lundi matin. La bannière du PI Planning est toujours là. Un peu délavée.', at: 1.6 }] },
  { img: '09', desc: 'Ren passe le portique : bip vert, léger sourire', cam: 'push', mood: 'calm', min: 6, fx: {
    sfx: [{ t: 1.2, type: 'beep' }], glint: [{ t: 1.2, x: .3, y: .73 }] }, lines: [
    { k: 'think', who: 'REN', text: 'Toujours valide.', at: 2.4, em: 'léger sourire' }] },
  { img: '10', desc: 'Open space : Ren traverse, les serpents de fumée s’écartent', cam: 'pull', mood: 'tension', min: 9, fx: {
    sfx: [{ t: .3, type: 'murmur', amp: .5 }, { t: 3.6, type: 'whoosh', amp: .6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Les têtes se lèvent. Une collègue fait semblant de téléphoner pour ne pas avoir à le saluer.', at: .8 },
    { k: 'narr', who: 'NARRATEUR', text: 'Il ne baisse pas les yeux. Et les rumeurs s’écartent sur son passage.' }] },
  { img: '11', desc: 'Son ancien bureau couvert de cartons, un post-it', cam: 'push', mood: 'calm', min: 8, fx: {
    labels: [{ t: .6, x: .06, y: .12, text: '« Bureau réaffecté. Voir avec G. Bastion. »' }], sfx: [{ t: 3.0, type: 'glint', amp: .6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Avant, il aurait serré les poings. Là, il photographie le post-it.', at: 1.8 },
    { k: 'whisper', who: 'REN', pos: [.06, .74], text: 'Trace numéro 14.', em: 'murmure' }] },
  { img: '12', desc: 'Ren rédige un mail près de la fenêtre', cam: 'push', mood: 'calm', min: 11, fx: {
    labels: [{ t: 0.5, x: 0.55, y: 0.06, text: 'À : G. Bastion — Cc : RH' },
      { t: 1.6, x: 0.55, y: 0.16, text: '« Suite à votre message de dimanche 22h14,' },
      { t: 1.6, x: 0.55, y: 0.24, text: 'voici mes accès Jira. »' },
      { t: 3.6, x: 0.55, y: 0.34, text: '« Mes notes de rétro appartiennent à l’équipe. »' },
      { t: 5.6, x: 0.55, y: 0.44, text: '« Mon bureau a été réaffecté pendant mon arrêt :' },
      { t: 5.6, x: 0.55, y: 0.52, text: 'où dois-je m’installer ? »' },
      { t: 8.4, x: 0.04, y: 0.78, text: 'ENVOYÉ ✓' }], sfx: [{ t: 8.4, type: 'whoosh', amp: .8 }] } },
  { img: '13', desc: 'Gérard lit le mail, reflet dans ses lunettes', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.35, x1: .5, y1: .38 }, mood: 'villain', min: 7, fx: {
    glint: [{ t: 2.6, x: .53, y: .3 }], labels: [{ t: 1.6, x: .06, y: .12, text: 'Cc : RH' }], sfx: [{ t: 1.6, type: 'sting' }] } },
  { img: '14', desc: 'Vue scouter de Gérard : filtre vert sur Ren au loin', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.25, x1: .5, y1: .5 }, mood: 'analysis', min: 8, fx: { scan: { a: .3 },
    labels: [{ t: .6, x: .06, y: .82, text: 'CIBLE : REN TAKEDA' }, { t: 1.8, x: .4, y: .82, text: 'STRESS : 12… 10… 8…' }, { t: 4.0, x: .66, y: .82, text: 'ANOMALIE DÉTECTÉE' }],
    sfx: [{ t: .6, type: 'beep' }, { t: 1.8, type: 'beep' }, { t: 4.0, type: 'alarm', amp: .6 }] } },
  { img: '13', desc: 'Gérard plisse les yeux', cam: { z0: 1.45, x0: .5, y0: .34, z1: 1.55, x1: .5, y1: .33 }, mood: 'villain', min: 6, lines: [
    { k: 'whisper', who: 'GÉRARD', pos: [.06, .74], text: 'Il se croit guéri. On va voir combien de temps ça tient.', em: 'murmure', at: .8 }] },

  // ---------------- ACTE 2 : LES ROUNDS ----------------
  { type: 'black', mood: 'hero', min: 3.2, fx: round(1) },
  { img: '15', desc: 'Round 1 : la réunion fantôme, Gérard incrédule', cam: 'push', mood: 'comedy', min: 11, fx: {
    labels: [{ t: 0.4, x: 0.57, y: 0.05, text: 'Point de recadrage — 8h00 — OBLIGATOIRE' },
      { t: 1.8, x: 0.57, y: 0.14, text: 'Ren : « Disponible à partir de 9h30.' },
      { t: 1.8, x: 0.57, y: 0.21, text: 'Je vous propose 9h45. »' },
      { t: 3.6, x: 0.57, y: 0.3, text: 'Gérard : REFUSÉ — 8h00' },
      { t: 5.0, x: 0.57, y: 0.39, text: 'Ren : « Horaires validés avec la médecine' },
      { t: 5.0, x: 0.57, y: 0.46, text: 'du travail. Je vous confirme 9h45. »' },
      { t: 7.4, x: 0.57, y: 0.55, text: 'Gérard : ACCEPTÉ — 9h45' }],
    sfx: [{ t: .4, type: 'beep' }, { t: 1.8, type: 'beep' }, { t: 3.6, type: 'beep' }, { t: 5.0, type: 'beep' }, { t: 7.4, type: 'gong' }],
    impact: [win(1, 8.0)] } },
  { type: 'black', mood: 'hero', min: 3.2, fx: round(2) },
  { img: '16', desc: 'Round 2 : split-screen, Gérard éveillé, Ren dort', cam: 'still', mood: 'night', min: 9, fx: {
    labels: [{ t: .4, x: .05, y: .08, text: '23:41 — DISTRIBUÉ' }, { t: 3.0, x: .05, y: .17, text: '23:52 — non lu' }, { t: 5.4, x: .05, y: .26, text: '00:17 — non lu' }],
    sfx: [{ t: .6, type: 'clunk', amp: .2 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le téléphone de Ren est retourné, écran contre le bois. Il dort.', at: 1.2 }] },
  { img: '17', desc: 'Le lendemain, 9h35, café à la main', cam: 'push', mood: 'comedy', min: 9, fx: {
    labels: [{ t: 0.4, x: 0.05, y: 0.08, text: 'MARDI — 9H35' },
      { t: 1.4, x: 0.62, y: 0.04, text: 'Gérard : « Il faudrait refaire la présentation' },
      { t: 1.4, x: 0.62, y: 0.11, text: 'du pilote pour 8h demain. »' },
      { t: 4.0, x: 0.62, y: 0.21, text: 'Ren : « Je découvre votre message.' },
      { t: 4.0, x: 0.62, y: 0.28, text: '8h ne sera pas possible.' },
      { t: 4.0, x: 0.62, y: 0.35, text: 'Je vous la transmets jeudi. »' }],
    sfx: [{ t: 6.6, type: 'gong' }], impact: [win(2, 7.0)] } },
  { type: 'black', mood: 'hero', min: 3.2, fx: round(3) },
  { img: '18', desc: 'Round 3 : « Je n’ai jamais dit ça »', cam: 'pull', mood: 'tension', min: 11, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', y: 560, text: 'Ren, pourquoi avez-vous présenté des chiffres de vélocité au comité ? Je ne vous ai jamais demandé ça.' },
    { k: 'say', who: 'REN', side: 'r', y: 560, text: 'Votre mail de mardi, 14h02 : « Merci d’ajouter vos chiffres de vélocité pour le comité de jeudi. »', em: 'il tourne l’écran' },
    { k: 'say', who: 'REN', side: 'r', y: 560, text: 'Je peux le transférer à tout le monde, si c’est utile.' }] },
  { img: '19', desc: 'Une goutte de sueur sur la tempe de Gérard', cam: { z0: 1.0, x0: .55, y0: .5, z1: 1.25, x1: .66, y1: .55 }, mood: 'silence', min: 6, fx: { tunnel: { t: .3, end: 4, max: .5 },
    glint: [{ t: 1.2, x: .67, y: .55 }], sfx: [{ t: 1.0, type: 'glint' }, { t: 3.6, type: 'gong' }], impact: [win(3, 4.0)] } },
  { type: 'black', mood: 'hero', min: 3.2, fx: round(4) },
  { img: '20', desc: 'Round 4 : la cafétéria, Gérard lance sa pique', cam: 'push', mood: 'villain', min: 11, fx: {
    sfx: [{ t: .3, type: 'murmur', amp: .6 }, { t: 7.6, type: 'murmur', amp: .5 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Ah, notre coach du bonheur est de retour ! Pas trop dure, la reprise ?', em: 'assez fort pour tout le monde', at: .6 },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Vous ne nous ferez pas une petite crise aujourd’hui, j’espère ?' },
    { k: 'narr', who: 'NARRATEUR', text: 'Quelques rires gênés. Tout le monde regarde Ren. Il inspire sur quatre temps.' }] },
  { img: '21', desc: 'Ren se retourne avec un sourire tranquille', cam: 'push', mood: 'calm', min: 9, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'C’est gentil de t’inquiéter, Gérard.', at: 1.0, em: 'sourire tranquille' },
    { k: 'say', who: 'REN', side: 'r', text: 'Si tu as quelque chose à me dire sur ma santé, on peut en parler en tête-à-tête. Ou avec les RH, si tu préfères.' }] },
  { img: '22', desc: 'La cafétéria regarde Gérard, malaise', cam: 'pull', mood: 'silence', min: 9, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Plus personne ne rit. Cette fois, c’est Gérard qu’on regarde.', at: .8 },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Je… plaisantais.', em: 'il cherche ses mots' },
    { k: 'off', who: 'REN', text: 'Je sais.' }], fx: { sfx: [{ t: 8.0, type: 'gong' }], impact: [win(4, 8.2)] } },
  { img: '14', desc: 'Le scouter de Gérard s’affole et grésille', cam: { z0: 1.25, x0: .5, y0: .5, z1: 1.4, x1: .52, y1: .48 }, mood: 'sting', min: 6, fx: { scan: { a: .5 }, wave: { t: .3, amp: 4 },
    darken: .2, labels: [{ t: .4, x: .06, y: .82, text: 'STRESS DE LA CIBLE : 5… 3… 2…' }],
    impact: [{ t: 2.4, text: 'ERREUR', x: .5, y: .4, size: 120, sfx: 'glass', shake: 14, flash: .2, grad: ['#ffffff', '#a0ffb0', '#10803a'] },
      { t: 3.4, text: 'CIBLE NON RÉACTIVE', x: .5, y: .62, size: 64, grad: ['#ffffff', '#a0ffb0', '#10803a'] }],
    sfx: [{ t: .4, type: 'beep' }, { t: 1.0, type: 'beep' }, { t: 1.6, type: 'beep' }, { t: 2.4, type: 'alarm', amp: .6 }] } },
  { img: '23', desc: 'Gérard seul aux toilettes, devant le miroir', cam: 'push', mood: 'doubt', min: 10, fx: {
    gauge: { t: 2.0, from: .85, to: .85, ...G, ...GER } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Pour la première fois, une jauge apparaît au-dessus de Gérard. Lui ne la voit pas.', at: 4.0 },
    { k: 'whisper', who: 'GÉRARD', pos: [.55, .08], text: 'Qu’est-ce qui lui est arrivé ?', em: 'au miroir, entre ses dents' }] },

  // ---------------- ACTE 3 : LA RÉTRO DE LA VÉRITÉ ----------------
  { img: '24', desc: 'La Tour de nuit, une seule salle éclairée', cam: 'push', mood: 'night', min: 7, fx: { glow: { u: .63, v: .55, r: .22, col: '255,220,140', pulse: .3, a: .4 },
    labels: [{ t: .6, x: .06, y: .12, text: 'MERCREDI — 20H00' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'L’étage est désert. Une seule salle est encore allumée, au bout du couloir.', at: 1.6 }] },
  { img: '25', desc: 'Ren, Sofia, et Marco méfiant avec son badge de RTE', cam: 'push', mood: 'tension', min: 7, lines: [
    { k: 'say', who: 'MARCO', side: 'r', text: 'Sofia m’a dit de venir. J’ai vingt minutes.', at: 1.0, em: 'méfiant' }] },
  { img: '26', desc: 'Yuki arrive essoufflée', cam: 'pull', mood: 'comedy', min: 8, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'J’ai dit à mon nouveau chef que j’avais rendez-vous chez le dentiste.', at: .8, em: 'essoufflée' },
    { k: 'narr', who: 'NARRATEUR', text: 'Sofia rit. Pour la première fois depuis longtemps, l’air se détend.' }] },
  { img: '27', desc: 'Jo entre en dernier, gobelet de café', cam: 'push', mood: 'calm', min: 6, lines: [
    { k: 'say', who: 'JO', side: 'r', text: 'Je commence ma nuit dans une heure. Faites vite.', at: 1.0 }] },
  { img: '28', desc: 'Les cinq autour de la table, à hauteur d’yeux', cam: 'pull', mood: 'soft', min: 6, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Pas un conseil de guerre. Une rétro.', at: 1.4 }] },
  { img: '29', desc: 'Ren debout présente ses excuses', cam: 'push', mood: 'soft', min: 14, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'Avant toute chose, je vous dois des excuses.', at: .8 },
    { k: 'say', who: 'REN', side: 'r', text: 'Au PI Planning, j’ai perdu le contrôle. J’ai hurlé devant tout le monde.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Quelles que soient les raisons, ce n’est pas celui que je veux être. Ni ce qu’un Scrum Master doit faire.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Je suis désolé.' }] },
  { img: '30', desc: 'Marco surpris, ses bras se desserrent', cam: 'push', mood: 'soft', min: 5, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Marco ne s’attendait pas à des excuses.', at: 1.4 }] },
  { img: '29', desc: 'Ren poursuit', cam: { z0: 1.5, x0: .5, y0: .36, z1: 1.6, x1: .5, y1: .34 }, mood: 'calm', min: 7, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'Maintenant, je vais vous montrer ce que j’ai. Je ne vous demande pas de me croire.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Je vous demande de regarder. Et de décider par vous-mêmes.' }] },
  { img: '31', desc: 'Jo projette les preuves, une par une', cam: 'push', mood: 'analysis', min: 13, fx: { glow: { u: .72, v: .3, r: .35, col: '220,235,255', flick: .15, a: .4 },
    labels: [{ t: .6, x: .05, y: .03, text: 'VIDÉO COMPLÈTE — segment coupé : 12 s' },
      { t: 2.6, x: .05, y: .1, text: 'Slack « anonyme » — poste DIR-04 — session : g.bastion' },
      { t: 4.6, x: .05, y: .17, text: 'Imprimante — étage direction — 14h12 (Ren : rendez-vous client, hors site)' },
      { t: 6.6, x: .05, y: .24, text: '43 invitations à 8h00 — annulées entre 8h05 et 8h20' },
      { t: 8.6, x: .05, y: .31, text: 'Messages de 23h — supprimés le lendemain' }],
    sfx: [{ t: .6, type: 'beep' }, { t: 2.6, type: 'beep' }, { t: 4.6, type: 'beep' }, { t: 6.6, type: 'beep' }, { t: 8.6, type: 'beep' }] } },
  { img: '32', desc: 'Yuki, la main sur la bouche', cam: 'push', mood: 'silence', min: 4.5 },
  { img: '31', desc: 'Jo pose son gobelet', cam: { z0: 1.6, x0: .78, y0: .5, z1: 1.7, x1: .78, y1: .48 }, mood: 'drama', min: 8, lines: [
    { k: 'say', who: 'JO', side: 'l', text: 'Et ce n’est pas la première fois. Sept personnes avant Ren, en douze ans.' },
    { k: 'say', who: 'JO', side: 'l', text: 'Même schéma : épuisement, rumeurs, départ. Toutes dans l’équipe de Gérard.' }] },
  { img: '33', desc: 'Marco retire son badge et le pose sur la table', cam: 'push', mood: 'drama', min: 12, fx: {
    sfx: [{ t: .8, type: 'clunk', amp: .7 }] }, lines: [
    { k: 'say', who: 'MARCO', side: 'r', text: 'Il m’a promis ce poste trois semaines avant ton craquage.', at: 1.6 },
    { k: 'say', who: 'MARCO', side: 'r', text: 'Il m’a dit : « Ne t’inquiète pas pour Ren. Il ne sera bientôt plus un problème. »' },
    { k: 'say', who: 'MARCO', side: 'r', text: 'J’ai cru que c’était une façon de parler.', em: 'un temps' }] },
  { img: '34', desc: 'Sofia : « Et on l’a tous laissé faire »', cam: 'push', mood: 'drama', min: 10, lines: [
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Il m’a montée contre toi. Il a joué avec Marco. Il a écarté Yuki. Il a essayé de te détruire.' },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Et on l’a tous laissé faire.', em: 'aux autres' }] },
  { img: '28', desc: 'Silence dans la salle', cam: { z0: 1.1, x0: .5, y0: .5, z1: 1.15, x1: .5, y1: .5 }, mood: 'silence', min: 3.5 },
  { img: '29', desc: 'Ren, très calme', cam: { z0: 1.3, x0: .5, y0: .4, z1: 1.45, x1: .5, y1: .36 }, mood: 'hope', min: 12, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'Je ne veux pas qu’on se venge. Si on fait ça par vengeance, on devient comme lui.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Je veux qu’on finisse ce qu’on a commencé : livrer quelque chose de vrai, ensemble.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Et dire la vérité au bon moment, aux bonnes personnes.' }] },
  { img: '35', desc: 'Marco tend la main, presque un sourire', cam: 'push', mood: 'hope', min: 8, lines: [
    { k: 'say', who: 'MARCO', side: 'r', text: 'Tu sais combien de sauveurs j’ai vus passer, petit ?', at: .8 },
    { k: 'say', who: 'MARCO', side: 'r', text: 'T’es le premier qui s’excuse.', em: 'presque un sourire' }] },
  { img: '36', desc: 'Les mains se posent les unes sur les autres', cam: 'push', mood: 'hope', min: 6, fx: {
    sfx: [{ t: .8, type: 'clunk', amp: .25 }, { t: 1.6, type: 'clunk', amp: .25 }, { t: 2.4, type: 'clunk', amp: .25 }, { t: 3.2, type: 'clunk', amp: .25 }] } },
  { img: '37', desc: 'Fusion des auras autour du bleu de Ren', cam: { z0: 1.0, x0: .5, y0: .55, z1: 1.2, x1: .5, y1: .4 }, mood: 'hero', min: 10, fx: { ripples: { u: .5, v: .5, r: 600, flat: .8, per: 2.4, col: '120,190,255', a: .4 },
    sfx: [{ t: .3, type: 'riser', amp: .7 }, { t: 6.6, type: 'impact', amp: .6 }], glint: [{ t: 6.6, x: .48, y: .3 }],
    auras: { t: 0, rise: [0, 3], flow: [3, 6.5], burst: 6.6, hub: { u: .48, v: .55, col: '#4ab8ff' }, src: [
      { u: .16, v: .8, w: .12, h: .26, col: '#ff8a2a' }, { u: .32, v: .66, w: .09, h: .2, col: '#3ddc6a' },
      { u: .68, v: .68, w: .09, h: .2, col: '#ff6ad5' }, { u: .84, v: .72, w: .1, h: .22, col: '#a35cff' }] },
    gauge: { t: 7.4, from: .7, to: .9, ...G, ...REN } } },

  // ---------------- ACTE 4 : LE COUP D'AVANCE ----------------
  { img: '38', desc: 'Bureau d’Hélène : Ren calme face à elle', cam: 'push', mood: 'calm', min: 11, fx: {
    labels: [{ t: .4, x: .06, y: .12, text: 'JEUDI — 10H00' }] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Je ne viens pas me justifier. Je viens vous demander une chose.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'l', text: 'Laissez l’équipe pilote présenter au Codir final. Vingt minutes.' },
    { k: 'say', who: 'REN', side: 'l', text: 'Elle a des choses à vous montrer. Et pas seulement un produit.' }] },
  { img: '39', desc: 'Gros plan Hélène : « Vous n’êtes plus le même homme »', cam: 'push', mood: 'hope', min: 11, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'r', text: 'Vous n’êtes plus le même homme qu’au PI Planning.', at: 1.2 },
    { k: 'off', who: 'REN', text: 'Non. J’ai appris à ne plus me battre seul.' },
    { k: 'say', who: 'HÉLÈNE', side: 'r', text: 'Vingt minutes. Vendredi, 10h. Après la présentation de Gérard.', em: 'un temps' }] },
  { img: '40', desc: 'Couloir : Ren et Gérard se croisent', cam: 'pull', mood: 'tension', min: 6, fx: {
    sfx: [{ t: .4, type: 'whoosh', amp: .5 }, { t: 2.6, type: 'whoosh', amp: .4 }] } },
  { img: '41', desc: 'Très gros plans : yeux durs, yeux calmes', cam: 'still', mood: 'tension', min: 6, fx: {
    speed: .4, glint: [{ t: 1.4, x: .25, y: .45 }, { t: 2.6, x: .75, y: .45 }], sfx: [{ t: 1.4, type: 'glint' }, { t: 2.6, type: 'glint' }] } },
  { img: '42', desc: 'Gérard dos à la porte, le visage qui se décompose', cam: { z0: 1.35, x0: .52, y0: .2, z1: 1.55, x1: .52, y1: .2 }, mood: 'villain', min: 10, lines: [
    { k: 'off', who: 'HÉLÈNE', text: '…l’équipe pilote présentera vendredi…', em: 'étouffé, à travers la vitre', at: .6 },
    { k: 'narr', who: 'NARRATEUR', text: 'Hélène ne voit pas son visage. Une fraction de seconde, il se décompose.' },
    { k: 'narr', who: 'NARRATEUR', text: 'Puis le sourire revient. Plus mince. Plus froid.' }] },
  { img: '43', desc: 'Nuit, 23h04 : Gérard seul devant la console', cam: 'push', mood: 'villain', min: 9, fx: { glow: { u: .15, v: .55, r: .3, col: '160,200,255', flick: .3, a: .45 },
    labels: [{ t: .4, x: .06, y: .12, text: 'JEUDI — 23H04' }] }, lines: [
    { k: 'whisper', who: 'GÉRARD', pos: [.06, .74], text: 'Vingt minutes… pour présenter un produit qui n’existe plus.', at: 2.0, em: 'murmure' }] },
  { img: '44', desc: 'Très gros plan : le doigt de Gérard sur la souris', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .5, y1: .55 }, mood: 'sting', min: 9, fx: {
    labels: [{ t: .4, x: .05, y: .08, text: 'ENVIRONNEMENT : PROD-PILOTE' }, { t: 1.2, x: .05, y: .17, text: 'ACTION : SUPPRIMER' }, { t: 2.0, x: .05, y: .26, text: 'Êtes-vous sûr ?  [OUI]  [NON]' }],
    heartbeat: [2.4, 5.6], gauge: { t: 3.0, from: .85, to: .78, ...G, ...GER }, sfx: [{ t: 6.6, type: 'clunk', amp: .9 }],
    impact: [{ t: 6.6, text: 'CLIC.', x: .78, y: .7, size: 90, shake: 6, grad: ['#ffffff', '#ff9090', '#c01010'] }] } },
  { img: '45', desc: 'Salle serveurs : Jo à moitié endormi, alerte rouge', cam: 'push', mood: 'drama', min: 8, fx: { glow: { u: .75, v: .45, r: .45, col: '255,50,30', pulse: .8, a: .55 },
    labels: [{ t: .4, x: .05, y: .08, text: '23H12' }, { t: 1.6, x: .05, y: .78, text: 'CRITIQUE : PROD-PILOTE — SUPPRESSION EN COURS' },
      { t: 3.2, x: .05, y: .86, text: 'Clients connectés : 312 → 187 → 41 → 0' }],
    sfx: [{ t: 1.6, type: 'alarm' }, { t: 3.2, type: 'alarm', amp: .8 }] } },
  { img: '46', desc: 'Jo se redresse d’un bond', cam: 'push', mood: 'drama', min: 6, fx: {
    sfx: [{ t: .3, type: 'alarm', amp: .5 }] }, lines: [
    { k: 'say', who: 'JO', side: 'r', text: '…Oh, le salaud.', at: 1.6, em: 'le visage fermé' }] },
  { img: '47', desc: 'Ren se réveille et décroche dans la pénombre', cam: 'push', mood: 'night', min: 12, fx: { sunbeams: { u: .1, v: 0, ang: 1.0, col: '170,195,255', a: .5, dust: 0 }, glow: { u: .45, v: .45, r: .1, col: '200,225,255', a: .5 },
    labels: [{ t: .4, x: .05, y: .08, text: '23H14 — NE PAS DÉRANGER' }, { t: 1.4, x: .05, y: .17, text: 'Jo — Admin Nuit (contact d’urgence)' }],
    sfx: [{ t: 1.0, type: 'clunk', amp: .5 }, { t: 1.6, type: 'clunk', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Une seule exception à son mode « Ne pas déranger ».', at: 2.4 },
    { k: 'off', who: 'JO', text: 'Ren. Il a effacé la prod. Tout. Les clients sont déconnectés.', em: 'au téléphone' },
    { k: 'off', who: 'JO', text: 'Le Codir est dans onze heures.' }] },
  { img: '48', desc: 'Très gros plan : les yeux calmes de Ren dans le noir', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.15, x1: .5, y1: .5 }, mood: 'hero', min: 8, fx: {
    glint: [{ t: 1.0, x: .5, y: .5 }], sfx: [{ t: 1.0, type: 'glint' }], gauge: { t: 1.4, from: .9, to: .9, ...G, ...REN } }, lines: [
    { k: 'say', who: 'REN', side: 'r', y: 560, text: 'Appelle les autres. J’arrive.', at: 4.2, em: 'calme' }] },
  { type: 'vs', left: '49', right: '50', labelL: 'REN — 90 %', labelR: 'GÉRARD — 78 %', top: 'VENDREDI 10H', mood: 'epic', min: 6 },
  { type: 'black', mood: 'silence', min: 3 },
  { img: 'R01', cam: 'push', mood: 'teaser', min: 13, fx: { darken: .35, nextEp: { t: .6, title: 'LE SPRINT ULTIME' }, logo2: 10.0, fadeOut: 1.4 }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Onze heures. Un produit détruit. Une équipe épuisée.', at: 3.0 },
    { k: 'narr', who: 'NARRATEUR', text: 'Et un homme qui a juré de ne plus jamais se battre seul.' }] },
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
    1: [R(.12, .15, .7, .26), S(['clunk', .6, .25])], 3: [S(['murmur', .4, .18])], 5: [L(.1, .75, .32)], 6: [R(.12, .15, .7, .26), S(['heartbeat', .8, .4], ['heartbeat', 2.8, .4])], 7: [H(1.5, 6)], 8: [R(.45, .1, 1.1, .32), S(['glint', .8, .3])],
    9: [R(.08, .15, .65, .28), S(['whoosh', .3, .3])], 11: [S(['gong', .4, .4])], 12: [R(.85, .05, 2.25, .32), S(['murmur', .3, .18], ['whoosh', 1, .25])], 14: [T(.3, 3)], 15: [R(.72, .08, 1.9, .22)], 16: [R(.62, .05, 2.2, .3)],
    19: [T(.5, 3), H(.3, 4.5)], 23: [L(.39, .6, .2, '120,230,210', .5, .45)], 26: [L(.52, .62, .2), S(['clunk', .5, .35], ['murmur', .9, .25])], 29: [R(.05, .08, .7, .2)], 30: [R(.95, .08, 2.45, .36), S(['glint', .9, .35])],
    33: [T(.4, 4), S(['clunk', .8, .2], ['clunk', 2.2, .2], ['heartbeat', 3, .4])], 34: [S(['clunk', 1, .25])], 35: [L(.75, .1, .38, CHAUD, .1, .25), S(['clunk', .4, .5])], 36: [L(.8, .05, .36, CHAUD, .1, .25), S(['whoosh', .2, .5], ['clunk', .5, .5])],
    37: [L(.1, .2, .3, CHAUD, .1, .35), S(['clunk', .4, .45])], 38: [L(.5, .03, .42, CHAUD, .1, .28), S(['glint', .9, .2])], 39: [L(.5, .03, .42, CHAUD, .1, .28), S(['heartbeat', .5, .4], ['heartbeat', 3, .4], ['heartbeat', 6, .35])],
    40: [L(.5, .05, .4, CHAUD, .1, .28), S(['heartbeat', .8, .45], ['clunk', 2.2, .2])], 41: [L(.5, .03, .42, CHAUD, .1, .28), S(['glint', .9, .25])], 43: [L(.95, .6, .34), H(.3, 4)], 44: [L(.73, .3, .3, '200,225,255', .2, .32), S(['clunk', .5, .4])],
    45: [R(.92, 0, 2.3, .28)], 46: [L(.49, .05, .4, CHAUD, .1, .32), S(['sting', .4, .25])], 47: [D(.14), H(.5, 4.5)], 48: [L(.5, .03, .42, '150,200,255', .2, .3), S(['gong', .5, .28])], 49: [L(.5, .05, .42, CHAUD, .15, .36), S(['clunk', .7, .35], ['fanfare', 1.2, .22])],
    50: [L(.5, .5, .36, CHAUD, .35, .4)], 52: [R(.4, .05, 1.8, .26), S(['clunk', .4, .35])], 53: [R(.98, .1, 2.6, .28), S(['glint', .9, .3])], 54: [R(.5, .15, 1.57, .22)], 56: [T(.5, 6, 3), S(['sting', 4, .3], ['clunk', .4, .35])],
    57: [S(['clunk', .8, .22], ['clunk', 1.3, .2], ['heartbeat', 4, .45])], 60: [L(.88, .32, .3, ROUGE, 1.1, .5)], 65: [S(['whoosh', .3, .4])]
  };
  for (const [n, L_] of Object.entries(PLUS)) { const sh = window.SHOTS[n - 1], f = sh.fx = sh.fx || {};
    for (const e of L_) for (const [k, v] of Object.entries(e)) if (k === 'sfx') f.sfx = (f.sfx || []).concat(v.filter(s => !(s.type === 'glint' && f.glint || s.type === 'thunder' && f.lightning || f.logo !== undefined || f.nextEp)));  // ces effets ont déjà leur son
      else if (f[k] === undefined) f[k] = v; }
})();
