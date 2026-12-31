// SCRUM FIGHTERS — Hors-série 2, « Premier jour » (le passé de Kevin) — découpage plan par plan (script : hs-02-script.md)
// Reprises de la saison 1 : 01, 24, 26, 27, 28, 29, 31, 34, 35. Le rouge vif est réservé au voyant REC et au cordon.
// La couleur baisse à chaque coupe (fx.cut + fx.wash, plans 19 à 31) et revient au plan 33.
window.EP_TITLE = 'Premier jour';
window.SEASON_TITLE = 'HORS-SÉRIE';
window.HOLD = { calme: 1.6, soft: 1.0, dialogue: .6 };
const OR = '255,205,130', FROID = '150,185,235', ROUGE = '255,40,40';
const BL = [.02, .78], BR = [.56, .78], NB = [.02, .85];
const FILM = v => ({ t: .3, end: 1, x: .15, y: .15, label: 'DURÉE DU FILM', steps: v });

window.SHOTS = [
  // ---------------- PROLOGUE : LA QUESTION ----------------
  { img: '01', desc: 'Kevin à son bureau, la lettre encadrée (saison 1)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .45, y1: .4 }, mood: 'soft', min: 9, fx: { sunbeams: { u: .75, v: .05, ang: 2.4, col: '255,240,200', a: .35 }, glint: [{ t: 1.4, x: .83, y: .42 }], sfx: [{ t: .2, type: 'murmur', amp: .3 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: NB, text: 'Kevin. Ancien stagiaire. Embauché par toute une équipe.', at: 1.0 },
    { k: 'say', who: 'KEVIN', pos: BL, text: 'On me demande souvent pourquoi j’ai gardé la vidéo.' }] },
  { img: '01', desc: 'Même image, serrée sur son visage', cam: { z0: 1.8, x0: .4, y0: .3, z1: 2.1, x1: .4, y1: .28 }, mood: 'doubt', min: 7, fx: { muffle: { t: .2, blur: 5, amp: 2 }, heartbeat: [1, 4.5], dim: { to: .22, t: 1, end: 6 }, glint: [{ t: 4.4, x: .42, y: .285 }] }, lines: [
    { k: 'say', who: 'KEVIN', pos: BL, text: 'On ne me demande jamais pourquoi je l’ai coupée.', at: 1.6 }] },
  { type: 'black', desc: 'Titre « PREMIER JOUR »', mood: 'drama', min: 6.5, fx: { viewfinder: { t: .3 }, impact: [{ t: 1.0, text: 'PREMIER', x: .5, y: .33, size: 160, rot: -.03, shake: 10 }, { t: 1.8, text: 'JOUR', x: .5, y: .58, size: 210, rot: -.03, shake: 18, flash: .25 }], sfx: [{ t: .3, type: 'beep', amp: .7 }], fadeOut: .6 }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.29, .79], text: 'Scrum Fighters. Hors-série. Premier jour.', at: 2.6 }] },

  // ---------------- ACTE 1 : LE PREMIER BONJOUR ----------------
  { img: '04', desc: 'Kevin, tout petit au pied de la Tour', cam: { z0: 1.7, x0: .5, y0: .92, z1: 1.0, x1: .5, y1: .5 }, mood: 'calm', min: 12, fx: { sunbeams: { u: .5, v: 0, ang: 1.57, col: '220,228,240', a: .22 }, sfx: [{ t: .1, type: 'whoosh', amp: .4 }, { t: 3.2, type: 'whoosh', amp: .35 }, { t: 6.4, type: 'whoosh', amp: .35 }, { t: 5.2, type: 'gong', amp: .4 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Un lundi, huit heures vingt. Un mois avant l’arrivée de Ren.', at: 1.0 },
    { k: 'think', who: 'KEVIN', pos: BL, text: 'La plus grande tour de la ville. Et moi, j’ai la veste de mon père.', em: 'impressionné' }] },
  { img: '05', desc: 'Kevin seul sur le banc du hall, la foule passe', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.16, x1: .5, y1: .52 }, mood: 'doubt', min: 12, fx: { count: { t: .5, end: 8, x: .85, y: .14, label: 'KEVIN ATTEND', col: '#fff', steps: [[.5, '8 H 30'], [3.6, '9 H 15'], [5.6, '10 H'], [7.4, '10 H 45']] }, speed: .07, dim: { to: .18, t: 4, end: 11 }, sfx: [{ t: .1, type: 'murmur', amp: .7 }, ...[1, 2, 3, 4, 5, 6, 7, 8, 9].map(t => ({ t, type: 'clunk', amp: .16 })), { t: 2.4, type: 'whoosh', amp: .4 }, { t: 5.0, type: 'whoosh', amp: .4 }] }, lines: [
    { k: 'say', who: 'KEVIN', pos: [.02, .08], text: 'Bonjour ! Je suis le nouveau stag…', at: 1.0, em: 'poli, coupé dans son élan' },
    { k: 'think', who: 'KEVIN', pos: BL, text: 'Personne ne savait que j’arrivais.', at: 7.4, em: 'le sourire qui s’éteint' }] },
  { img: '06', desc: 'L’homme au carton sort de l’ascenseur', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .45, y1: .4 }, mood: 'soft', min: 11, hold: 1.2, fx: { glow: { u: .29, v: .06, r: .28, col: '255,250,230', flick: .15, a: .25 }, glint: [{ t: .5, x: .61, y: .54 }], heartbeat: [6, 9], sfx: [{ t: .2, type: 'gong', amp: .35 }, { t: .7, type: 'clunk', amp: .5 }] }, lines: [
    { k: 'say', who: 'HOMME AU CARTON', pos: BL, text: 'Premier jour ?', at: 1.4, em: 'fatigué' },
    { k: 'say', who: 'KEVIN', pos: BR, text: 'Oui !', em: 'rayonnant' },
    { k: 'say', who: 'HOMME AU CARTON', pos: BL, text: 'Moi, c’est le dernier. Bon courage, petit.', em: 'doucement' }] },
  { img: '07', desc: 'Gérard, chaleureux, lui serre la main', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .48, y1: .42 }, mood: 'hope', min: 10, fx: { sunbeams: { u: .95, v: .05, ang: 2.55, col: '255,240,205', a: .5 }, glow: { u: .48, v: .64, r: .22, col: OR, pulse: .4, a: .3 }, glint: [{ t: 4.6, x: .385, y: .22 }], sfx: [{ t: .3, type: 'riser', amp: .2 }] }, lines: [
    { k: 'say', who: 'GÉRARD', pos: BL, text: 'Kevin, c’est bien ça ? Gérard Bastion.', at: 1.2, em: 'chaleureux' },
    { k: 'say', who: 'GÉRARD', pos: BL, text: 'Pardon pour l’attente. On aurait dû descendre.', em: 'chaleureux, sincère' }] },
  { img: '08', desc: 'Gros plan : Kevin bouleversé', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .5, y1: .4 }, mood: 'soft', min: 7, hold: 1.6, fx: { glow: { u: .5, v: .35, r: .45, col: OR, pulse: .4, a: .25 }, sunbeams: { u: .95, v: .1, ang: 2.6, col: '255,225,170', a: .3 }, heartbeat: [1, 5], glint: [{ t: 3.8, x: .57, y: .34 }] }, lines: [
    { k: 'think', who: 'KEVIN', pos: BL, text: 'Il connaît mon prénom.', at: 1.8, em: 'ému' }] },
  { img: '09', desc: 'Le bureau de Gérard ; la veste accrochée', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .45, y1: .42 }, mood: 'soft', min: 13, fx: { sunbeams: { u: .7, v: .1, ang: 2.5, col: '255,225,170', a: .4 }, glow: { u: .53, v: .58, r: .12, col: '120,230,150', a: .2 }, glint: [{ t: 9, x: .42, y: .215 }], sfx: [{ t: .4, type: 'crunch', amp: .3 }, { t: 2.0, type: 'whoosh', amp: .25 }] }, lines: [
    { k: 'say', who: 'GÉRARD', pos: BL, text: 'Posez cette veste. Retroussez vos manches. Voilà. Vous êtes des nôtres.', at: 1.0, em: 'paternel' },
    { k: 'say', who: 'GÉRARD', pos: BL, text: 'Moi aussi, j’ai commencé stagiaire. Personne ne m’a dit bonjour.', em: 'plus bas, sincère' }] },
  { img: '10', desc: 'Le soir, Kevin appelle sa mère', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.16, x1: .47, y1: .4 }, mood: 'soft', min: 10, fx: { glow: [{ u: .82, v: .45, r: .25, col: OR, pulse: .3, a: .35 }, { u: .74, v: .36, r: .18, col: '130,170,255', flick: .2, a: .18 }], glint: [{ t: 5.4, x: .5, y: .27 }], sfx: [{ t: .2, type: 'beep', amp: .3 }] }, lines: [
    { k: 'off', who: 'MÈRE', text: 'Et on s’occupe bien de toi ?', at: 1.0, em: 'au téléphone, tendre' },
    { k: 'say', who: 'KEVIN', pos: BR, text: 'Oui, maman. Un directeur. Il m’a payé à déjeuner !', em: 'radieux' }] },

  // ---------------- ACTE 2 : LE FILM ----------------
  { img: '11', desc: 'Kevin filme l’open space, émerveillé', cam: { z0: 1.12, x0: .6, y0: .45, z1: 1.0, x1: .5, y1: .5 }, mood: 'comedy', min: 11, fx: { sunbeams: { u: .1, v: .1, ang: .6, col: '255,240,200', a: .35 }, glow: { u: .655, v: .285, r: .05, col: ROUGE, pulse: 1.4, a: .7 }, glint: [{ t: 1.0, x: .64, y: .41 }, { t: 7.0, x: .8, y: .28 }], sfx: [{ t: .3, type: 'beep', amp: .6 }, { t: .5, type: 'murmur', amp: .35 }] }, lines: [
    { k: 'off', who: 'GÉRARD', text: 'Faites-moi un film, Kevin. « Un jour dans la Tour ». Montrez les gens.', at: 1.0, em: 'chaleureux' },
    { k: 'think', who: 'KEVIN', pos: BL, text: 'Les gens. J’ai adoré ça.', em: 'heureux' }] },
  { img: '12', desc: 'Dans le viseur : Marco, les bras croisés', cam: { z0: 1.02, x0: .5, y0: .5, z1: 1.14, x1: .5, y1: .42 }, mood: 'comedy', min: 9, fx: { viewfinder: { t: 0, time: 62 }, scan: { a: .1 }, sfx: [{ t: .1, type: 'beep', amp: .6 }] }, lines: [
    { k: 'say', who: 'MARCO', pos: [.05, .74], text: 'Mon métier ? J’attends qu’on me dise d’attendre.', at: 1.0, em: 'pince-sans-rire' },
    { k: 'say', who: 'MARCO', pos: [.05, .74], text: 'Ça, tu le gardes. Chiche.', em: 'malicieux' }] },
  { img: '13', desc: 'Dans le viseur : Yuki, derrière son ordinateur', cam: { z0: 1.14, x0: .5, y0: .42, z1: 1.03, x1: .5, y1: .5 }, mood: 'soft', min: 9, fx: { viewfinder: { t: 0, time: 248, focus: 2.4 }, scan: { a: .1 }, sfx: [{ t: .1, type: 'beep', amp: .6 }, { t: 1.0, type: 'whoosh', amp: .15 }] }, lines: [
    { k: 'say', who: 'YUKI', pos: [.05, .74], text: 'J’ai terminé trois choses ce mois-ci. Personne ne les a encore utilisées.', at: 1.4, em: 'timide' }] },
  { img: '14', desc: 'Au support, Kevin écoute un appel', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.22, x1: .4, y1: .38 }, mood: 'doubt', min: 11, hold: 1.2, fx: { ripples: { u: .325, v: .28, r: 330, flat: .9, per: 2, col: '150,200,255', a: .3 }, dim: { to: .22, t: 1, end: 5 }, heartbeat: [6, 9.5], glint: [{ t: 8, x: .4, y: .3 }], sfx: [{ t: .1, type: 'murmur', amp: .5 }, { t: .8, type: 'beep', amp: .4 }] }, lines: [
    { k: 'off', who: 'CLIENTE', text: 'Ça fait trois semaines que j’attends. Il y a quelqu’un qui m’écoute ?', at: 1.4, em: 'au téléphone, fatiguée' },
    { k: 'think', who: 'KEVIN', pos: BL, text: 'Moi, je vous écoute.', em: 'grave' }] },
  { img: '15', desc: 'Le sous-sol : Jo explique le cordon rouge', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .48, y1: .42 }, mood: 'calm', min: 16, fx: { glow: [{ u: .27, v: .3, r: .35, col: '80,230,200', flick: .3, a: .2 }, { u: .465, v: .13, r: .1, col: ROUGE, pulse: .6, a: .3, t: 3 }, { u: .85, v: .27, r: .15, col: OR, a: .22 }], glint: [{ t: 3.2, x: .467, y: .1 }], sfx: [{ t: .2, type: 'riser', amp: .12 }, { t: 1.6, type: 'beep', amp: .2 }, { t: 5.4, type: 'beep', amp: .2 }] }, lines: [
    { k: 'say', who: 'JO', pos: BL, text: 'Dans les bonnes usines, il y a un cordon rouge au-dessus de la chaîne.', at: 1.0 },
    { k: 'say', who: 'JO', pos: BL, text: 'Celui qui voit un problème tire dessus. N’importe qui. Même le stagiaire.' },
    { k: 'say', who: 'KEVIN', pos: BR, text: 'Et on l’engueule ?', em: 'incrédule' },
    { k: 'say', who: 'JO', pos: BL, text: 'On lui dit merci.', em: 'sourire en coin' }] },
  { img: '16', desc: 'Vision : l’ouvrière tire le cordon, la chaîne s’arrête', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .52, y1: .35 }, mood: 'hero', min: 9.5, hold: 1.2, fx: { sunbeams: { u: .3, v: .05, ang: 1.1, col: '255,220,150', a: .5 }, glow: [{ u: .48, v: .22, r: .16, col: ROUGE, pulse: .8, a: .4 }, { u: .5, v: .5, r: .8, col: '255,170,70', a: .12, t: 1.2 }], ripples: { u: .485, v: .22, r: 500, flat: .8, per: 2.6, col: '255,190,120', a: .28 }, sfx: [{ t: .1, type: 'murmur', amp: .5 }, { t: .3, type: 'clunk', amp: .5 }, { t: .7, type: 'clunk', amp: .5 }, { t: 1.1, type: 'bam', amp: .7 }, { t: 1.4, type: 'gong', amp: .5 }] }, lines: [
    { k: 'off', who: 'JO', text: 'Ici, il n’y a pas de cordon. Alors tout le monde regarde passer.', at: 2.6 }] },
  { img: '17', desc: 'La nuit, Kevin monte son film, heureux', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .54, y1: .38 }, mood: 'hero', min: 8.5, fx: { count: FILM([[.6, '12 MIN']]), glow: [{ u: .42, v: .62, r: .35, col: '150,200,255', flick: .3, a: .22 }, { u: .16, v: .33, r: .2, col: OR, a: .25 }], glint: [{ t: 1.6, x: .575, y: .32 }], sfx: [{ t: 3.4, type: 'fanfare', amp: .35 }, ...[.3, .5, .8, 1.0, 1.3].map(t => ({ t, type: 'clunk', amp: .12 }))] }, lines: [
    { k: 'think', who: 'KEVIN', pos: BL, text: 'Douze minutes. Et tout est vrai.', at: 1.4, em: 'fier' }] },

  // ---------------- ACTE 3 : LES COUPES ----------------
  { img: '18', desc: 'Gérard regarde le film, la main sur l’épaule de Kevin', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.14, x1: .48, y1: .38 }, mood: 'soft', min: 11.5, fx: { glow: { u: .5, v: .85, r: .55, col: '150,195,255', flick: .3, a: .25 }, glint: [{ t: 3.6, x: .42, y: .215 }], heartbeat: [7.5, 10.5], sfx: [{ t: .2, type: 'riser', amp: .15 }] }, lines: [
    { k: 'say', who: 'GÉRARD', pos: BL, text: 'C’est beau, Kevin. C’est très beau.', at: 1.6, em: 'sincère, ému' },
    { k: 'say', who: 'GÉRARD', pos: BL, text: 'On va juste enlever une ou deux choses.', em: 'doux' }] },
  { img: '19', desc: 'Le doigt au-dessus de la touche', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .42, y1: .56 }, mood: 'tension', min: 7.5, fx: { count: FILM([[.3, '12 MIN'], [5.0, '11 MIN']]), cut: [5.0], wash: { a: .15, t: 5.0, end: 5.1 }, glow: { u: .3, v: .2, r: .3, col: '150,190,255', flick: .3, a: .2 } }, lines: [
    { k: 'off', who: 'GÉRARD', text: 'Ce soupir, là. Il ne sert à rien.', at: .8, em: 'doux' }] },
  { img: '19', desc: 'Le doigt, plus serré', cam: { z0: 1.35, x0: .4, y0: .6, z1: 1.45, x1: .39, y1: .62 }, mood: 'tension', min: 7.5, fx: { count: FILM([[.1, '11 MIN'], [5.2, '7 MIN']]), cut: [5.2], wash: { from: .15, a: .4, t: 5.2, end: 5.3 }, glow: { u: .3, v: .2, r: .3, col: '150,190,255', flick: .3, a: .16 }, heartbeat: [2, 5] }, lines: [
    { k: 'off', who: 'GÉRARD', text: 'La phrase de Marco. On la comprendrait mal.', at: .8, em: 'doux' }] },
  { img: '19', desc: 'Le doigt, très serré, presque en noir et blanc', cam: { z0: 1.8, x0: .37, y0: .64, z1: 2.05, x1: .36, y1: .66 }, mood: 'drama', min: 12, fx: { count: FILM([[.1, '7 MIN'], [5.0, '3 MIN']]), cut: [5.0], wash: { from: .4, a: .85, t: 5.0, end: 5.1 }, tunnel: { t: 4, end: 12, max: .6 }, heartbeat: [3, 11.5] }, lines: [
    { k: 'off', who: 'GÉRARD', text: 'Et cette cliente. Elle n’est pas représentative.', at: .7, em: 'toujours aussi doux' },
    { k: 'think', who: 'KEVIN', pos: BL, text: 'Une seconde. Puis une phrase. Puis quelqu’un.', at: 6.0, em: 'honteux' }] },
  { img: '22', desc: 'Des applaudissements sans joie', cam: { z0: 1.12, x0: .4, y0: .5, z1: 1.0, x1: .5, y1: .5 }, mood: 'pompous', min: 9, fx: { count: FILM([[.4, '1 MIN 30']]), wash: .5, glow: { u: .5, v: .05, r: .5, col: FROID, flick: .15, a: .15 }, dim: { to: .15, t: 3, end: 8 }, sfx: [{ t: .2, type: 'applause', amp: .4 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.2, .85], text: 'Une minute trente. Tout le monde sourit. Plus personne ne parle.', at: 1.4 }] },
  { img: '23', desc: 'Marco s’éloigne, Kevin seul à la machine à café', cam: { z0: 1.0, x0: .6, y0: .5, z1: 1.16, x1: .46, y1: .42 }, mood: 'silence', min: 10, hold: 1.4, fx: { wash: .5, tunnel: { t: 4, end: 14, max: .5 }, glow: { u: .82, v: .07, r: .25, col: '225,240,235', flick: .5, a: .2 }, sfx: [{ t: .3, type: 'crunch', amp: .3 }, ...[1.0, 1.7, 2.4, 3.1, 3.8, 4.5].map((t, i) => ({ t, type: 'clunk', amp: .3 - i * .04 }))] }, lines: [
    { k: 'say', who: 'MARCO', pos: [.55, .05], text: 'C’était donc ça, ton film.', at: 1.2, em: 'sans se retourner, déçu' },
    { k: 'think', who: 'KEVIN', pos: BL, text: 'Je n’ai rien inventé. J’ai juste coupé.', em: 'honteux' }] },
  { img: '24', desc: 'Un mois plus tard, Ren passe le portique (saison 1)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.14, x1: .42, y1: .4 }, mood: 'hope', min: 7, fx: { glow: { u: .39, v: .3, r: .3, col: '90,170,255', pulse: .5, a: .28 }, wash: .15, glint: [{ t: 1.0, x: .53, y: .74 }], sfx: [{ t: .9, type: 'beep', amp: .7 }, { t: 1.2, type: 'clunk', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: NB, text: 'Un mois plus tard, un nouveau Scrum Master arrive.', at: 1.4 }] },
  { img: '25', desc: 'Ren porte le trépied de Kevin', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .5, y1: .38 }, mood: 'soft', min: 11, hold: 1.2, fx: { sunbeams: { u: .05, v: .1, ang: .6, col: '235,242,255', a: .35 }, glow: { u: .4, v: .3, r: .3, col: '90,170,255', pulse: .5, a: .18 }, glint: [{ t: 7.4, x: .635, y: .29 }], sfx: [.4, 1.0, 1.6, 2.2].map(t => ({ t, type: 'clunk', amp: .15 })) }, lines: [
    { k: 'say', who: 'REN', pos: BL, text: 'Tu filmes quoi, Kevin ?', at: 1.0, em: 'curieux' },
    { k: 'say', who: 'KEVIN', pos: BR, text: 'Ce qu’on me demande, monsieur.', em: 'gêné' },
    { k: 'say', who: 'REN', pos: BL, text: 'Et toi, tu filmerais quoi ?', em: 'sincère' }] },
  { img: '26', desc: 'L’auditorium, le jour du PI Planning (saison 1)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .55, y1: .42 }, mood: 'tension', min: 9, fx: { wash: .25, glow: { u: .595, v: .43, r: .045, col: ROUGE, pulse: 1.4, a: .7 }, glint: [{ t: 5.2, x: .2, y: .16 }], sfx: [{ t: .2, type: 'murmur', amp: .4 }, { t: .8, type: 'beep', amp: .6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: NB, text: 'Puis vient le jour du PI Planning.', at: .8 },
    { k: 'say', who: 'GÉRARD', pos: BL, text: 'On ne sait jamais quels moments forts on va capturer.' }] },
  { img: '27', desc: 'Ren frappe le pupitre, vu dans le viseur (saison 1)', cam: { z0: 1.2, x0: .5, y0: .42, z1: 1.04, x1: .5, y1: .5 }, mood: 'drama', min: 10, fx: { viewfinder: { t: 0, time: 361 }, wash: .25, muffle: { t: 1.2, blur: 4, amp: 2 }, speed: .2, impact: [{ t: .4, text: 'BAM', x: .16, y: .3, size: 130, rot: -.12, shake: 18, flash: .25, end: 1.8 }] }, lines: [
    { k: 'off', who: 'KEVIN', text: 'J’ai tout filmé. Ce qu’il a crié. Et les six minutes d’avant.', at: 2.4, em: 'grave' }] },
  { img: '28', desc: 'Gérard, devant le logiciel de montage (saison 1)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.16, x1: .42, y1: .4 }, mood: 'villain', min: 9.5, fx: { wash: .3, glow: { u: .85, v: .4, r: .3, col: '130,180,255', flick: .3, a: .25 }, glint: [{ t: 2.2, x: .4, y: .28 }], dim: { to: .2, t: 1, end: 7 }, sfx: [1, 2, 3, 4, 5, 6, 7, 8].map(t => ({ t, type: 'clunk', amp: .16 })) }, lines: [
    { k: 'whisper', who: 'GÉRARD', pos: [.02, .74], text: '« Tu coupes au moment où il se lève. Le reste, tu effaces. »', at: 1.0 }] },
  { img: '29', desc: 'Gros plan : Kevin face à l’écran (saison 1)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .52, y1: .35 }, mood: 'drama', min: 12, hold: 1.4, fx: { cut: [5.0], wash: { from: .3, a: .95, t: 5.0, end: 5.1 }, tunnel: { t: 4, end: 12 }, heartbeat: [1, 11.5], glow: { u: .5, v: .38, r: .3, col: '130,190,255', flick: .3, a: .2 } }, lines: [
    { k: 'off', who: 'GÉRARD', text: 'Votre stage se termine bien en juin, Kevin ?', at: 1.0 },
    { k: 'think', who: 'KEVIN', pos: BL, text: 'Une seconde. Une phrase. Et maintenant, un homme.', at: 6.0, em: 'brisé' }] },

  // ---------------- ACTE 4 : LE CORDON ----------------
  { img: '30', desc: 'La nuit, Kevin par terre, au téléphone', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .46, y1: .42 }, mood: 'night', min: 14.5, hold: 1.4, fx: { wash: .35, rainBox: [.594, .07, .868, .49], glow: [{ u: .49, v: .39, r: .12, col: '140,190,255', flick: .25, a: .35 }, { u: .3, v: .28, r: .16, col: FROID, pulse: .3, a: .12 }], heartbeat: [9, 15], sfx: [{ t: .2, type: 'thunder', amp: .25 }] }, lines: [
    { k: 'off', who: 'MÈRE', text: 'On a vu la vidéo de ta tour, mon chéri. Ce monsieur qui crie. Tu le connais ?', at: 1.0, em: 'au téléphone, inquiète' },
    { k: 'whisper', who: 'KEVIN', pos: [.66, .62], text: '… Un peu.', em: 'à voix basse' },
    { k: 'off', who: 'MÈRE', text: 'Il avait l’air si malheureux.', em: 'au téléphone, tendre' }] },
  { img: '31', desc: 'L’ascenseur, le pouce au-dessus de « Supprimer » (saison 1)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.35, x1: .5, y1: .55 }, mood: 'tension', min: 7.5, hold: 1.4, fx: { wash: .5, tunnel: { t: .5, end: 7 }, heartbeat: [.5, 8], glow: { u: .625, v: .7, r: .14, col: '170,210,255', pulse: .8, a: .3 }, sfx: [{ t: .1, type: 'riser', amp: .4 }] }, lines: [
    { k: 'think', who: 'KEVIN', pos: BL, text: 'Supprime. Et oublie.', at: 1.6 }] },
  { img: '32', desc: 'Vision : le cordon rouge dans le noir', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.3, x1: .55, y1: .4 }, mood: 'silence', min: 12, hold: 1.6, fx: { glow: { u: .5, v: .28, r: .28, col: ROUGE, pulse: .5, a: .35 }, ripples: { u: .5, v: .5, r: 420, flat: .35, per: 3.2, col: '255,80,70', a: .2 }, heartbeat: [5, 11], sfx: [{ t: .3, type: 'gong', amp: .3 }] }, lines: [
    { k: 'off', who: 'JO', text: 'Celui qui voit un problème tire dessus. N’importe qui.', at: 1.6, em: 'souvenir, lointain' },
    { k: 'think', who: 'KEVIN', pos: [.02, .55], text: 'Même le stagiaire.', em: 'il se décide' }] },
  { img: '33', desc: 'Sa main se referme sur le cordon et tire', cam: { z0: 1.0, x0: .5, y0: .42, z1: 1.18, x1: .5, y1: .55 }, mood: 'hero', min: 5.5, hold: .6, fx: { impact: [{ t: .7, text: 'STOP', x: .2, y: .24, size: 190, rot: -.08, shake: 24, flash: .5, grad: ['#ffe0d8', '#ff4030', '#a00010'] }], ripples: { u: .5, v: .52, r: 760, flat: 1, per: 1.4, col: '255,120,90', a: .5, t: .7 }, glow: { u: .5, v: .5, r: .4, col: ROUGE, pulse: 1, a: .3 }, speed: .25, sfx: [{ t: .1, type: 'whoosh', amp: .8 }, { t: .75, type: 'bam', amp: .9 }, { t: 1.2, type: 'gong', amp: .6 }] }, lines: [] },
  { img: '34', desc: 'Kevin avoue tout à Ren (saison 1)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.16, x1: .42, y1: .38 }, mood: 'hope', min: 9, fx: { sunbeams: { u: .1, v: .05, ang: .7, col: '255,238,200', a: .4 }, glow: { u: .72, v: .3, r: .25, col: '90,170,255', pulse: .4, a: .14 }, heartbeat: [.6, 6], glint: [{ t: 6.6, x: .34, y: .31 }] }, lines: [
    { k: 'say', who: 'KEVIN', pos: BL, text: 'Monsieur Takeda… C’est moi qui ai coupé la vidéo du PI Planning. Il me l’a demandé.', at: 1.0 }] },
  { img: '35', desc: 'La vidéo complète devant le Codir (saison 1)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.25, x1: .72, y1: .32 }, mood: 'epic', min: 8.5, fx: { count: { t: .5, end: 1, x: .13, y: .14, label: 'SANS UNE COUPE', steps: [[.5, '6 MIN']] }, glow: { u: .73, v: .3, r: .22, col: '200,220,255', flick: .3, a: .35 }, ripples: { u: .735, v: .3, r: 520, flat: .6, per: 2.8, col: '200,220,255', a: .22 }, sfx: [{ t: 5.4, type: 'gong', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: NB, text: 'Six minutes. Sans une seule coupe. Et la chaîne s’est arrêtée.', at: 1.2 }] },

  // ---------------- ACTE 5 : CEUX QUI N’ÉTAIENT PAS DESCENDUS ----------------
  { img: '36', desc: 'Après le Codir, Kevin assis par terre dans un couloir', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.25, x1: .46, y1: .52 }, mood: 'silence', min: 12, hold: 1.8, fx: { sunbeams: { u: .84, v: .28, ang: 2.6, col: '255,238,205', a: .35 }, dim: { from: .15, to: .05, t: 4, end: 10 }, glint: [{ t: 7.5, x: .575, y: .69 }], heartbeat: [6, 10], sfx: [{ t: .2, type: 'murmur', amp: .18 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Tout le monde croit que Kevin a gagné, ce jour-là.', at: 1.2 },
    { k: 'say', who: 'KEVIN', pos: BL, text: 'C’est le premier qui m’a dit bonjour.', em: 'la voix cassée' }] },
  { img: '37', desc: 'Sofia et Marco s’assoient de chaque côté de lui', cam: { z0: 1.12, x0: .45, y0: .5, z1: 1.04, x1: .5, y1: .48 }, mood: 'soft', min: 13, hold: 1.4, fx: { sunbeams: { u: .9, v: .05, ang: 2.5, col: '255,225,170', a: .42 }, glow: { u: .5, v: .5, r: .5, col: OR, pulse: .3, a: .2 }, sfx: [{ t: .3, type: 'crunch', amp: .2 }] }, lines: [
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Je sais. Et ça, ce n’est pas ta faute. C’est la nôtre.', at: 1.4, em: 'doucement' },
    { k: 'say', who: 'MARCO', pos: BR, text: 'On était trente à l’étage. C’était à nous de descendre.', em: 'sincère' }] },
  { img: '38', desc: 'Jo lui tend un petit cordon rouge', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .5, y1: .48 }, mood: 'hope', min: 12, fx: { glow: { u: .52, v: .74, r: .17, col: ROUGE, pulse: .5, a: .22 }, sunbeams: { u: .1, v: .05, ang: .7, col: '255,235,190', a: .3 }, glint: [{ t: 1.0, x: .52, y: .67 }] }, lines: [
    { k: 'say', who: 'JO', pos: BL, text: 'Tiens. Pour ton bureau.', at: 1.2, em: 'bourru et tendre' },
    { k: 'say', who: 'KEVIN', pos: BR, text: 'Et si je tire dessus ?', em: 'ému' },
    { k: 'say', who: 'JO', pos: BL, text: 'On s’arrête. Et on te dit merci.', em: 'sourire en coin' }] },

  // ---------------- ÉPILOGUE : LE DEUXIÈME BONJOUR ----------------
  { img: '39', desc: 'Le même banc, au soleil ; Claire attend', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.16, x1: .5, y1: .52 }, mood: 'calm', min: 7.5, fx: { count: { t: .5, end: 1, x: .85, y: .14, label: 'CLAIRE ATTEND', col: '#fff', steps: [[.5, '8 H 30']] }, sunbeams: { u: .95, v: .02, ang: 2.4, col: '255,238,190', a: .5 }, sfx: [{ t: .2, type: 'murmur', amp: .35 }, ...[1, 2, 3, 4].map(t => ({ t, type: 'clunk', amp: .14 }))] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: NB, text: 'Aujourd’hui. Même hall. Même banc.', at: 1.4 }] },
  { img: '40', desc: 'Kevin lui tend la main', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .48, y1: .42 }, mood: 'hope', min: 11, hold: 1.2, fx: { sunbeams: { u: .95, v: .05, ang: 2.55, col: '255,240,205', a: .55 }, glow: { u: .48, v: .64, r: .24, col: OR, pulse: .4, a: .35 }, glint: [{ t: 1.0, x: .385, y: .23 }], heartbeat: [6.5, 9.5] }, lines: [
    { k: 'say', who: 'KEVIN', pos: BL, text: 'Claire, c’est bien ça ? Moi, c’est Kevin. On vous attendait.', at: 1.2, em: 'chaleureux' },
    { k: 'say', who: 'CLAIRE', pos: BR, text: 'Vous connaissez mon prénom ?', em: 'surprise, émue' }] },
  { img: '41', desc: 'Toute l’équipe accueille Claire', cam: { z0: 1.12, x0: .55, y0: .48, z1: 1.0, x1: .5, y1: .5 }, mood: 'hero', min: 13, fx: { glow: { u: .418, v: .47, r: .1, col: ROUGE, pulse: .6, a: .35 }, sunbeams: { u: .1, v: .02, ang: .8, col: '255,238,195', a: .45 }, glint: [{ t: 1.0, x: .418, y: .45 }], sfx: [{ t: .2, type: 'murmur', amp: .45 }, { t: 9.5, type: 'fanfare', amp: .35 }] }, lines: [
    { k: 'say', who: 'KEVIN', pos: [.3, .78], text: 'Si quelque chose vous semble bizarre, vous tirez là-dessus.', at: 1.0, em: 'souriant' },
    { k: 'say', who: 'CLAIRE', pos: BL, text: 'Même le premier jour ?', em: 'amusée' },
    { k: 'say', who: 'REN', pos: BR, text: 'Surtout le premier jour.', em: 'souriant' }] },
  { img: '42', desc: 'Le cordon rouge dans le soleil', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .5, y1: .48 }, mood: 'hero', min: 6, fx: { sunbeams: { u: .9, v: 0, ang: 2.3, col: '255,235,180', a: .55 }, glow: { u: .5, v: .5, r: .3, col: ROUGE, pulse: .4, a: .18 }, glint: [{ t: 1.2, x: .5, y: .4 }, { t: 4.0, x: .5, y: .72 }], sfx: [{ t: 1.2, type: 'gong', amp: .3 }, { t: .2, type: 'murmur', amp: .25 }] }, lines: [] },
  { type: 'black', desc: 'Fond noir', mood: 'silence', min: 9, fx: { sfx: [{ t: .4, type: 'gong', amp: .4 }], fadeOut: .8 }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.2, .42], text: 'On se souvient toujours du premier qui nous a dit bonjour. Alors, descendez.', at: 1.2 }] },
  { type: 'black', desc: 'Carton de fin', mood: 'soft', min: 6, fx: { logo: .8, subtitle: { t: 2.0, text: 'SAISON 2 — L’EMPIRE HEGEMON' }, fadeOut: 1.0 } },
];
