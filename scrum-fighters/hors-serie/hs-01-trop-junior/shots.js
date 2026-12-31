// SCRUM FIGHTERS — Hors-série 1, « Trop junior » (le passé de Sofia) — découpage plan par plan (script : hs-01-script.md)
// Reprises de la saison 1 : 01 (plans 1, 2, 32), 30, 31, 37. Le vert vif est réservé au bouton « C'est fait ».
window.EP_TITLE = 'Trop junior';
window.SEASON_TITLE = 'HORS-SÉRIE';
window.HOLD = { calme: 1.6, soft: 1.0, dialogue: .6 };
const OR = '255,205,130', FROID = '150,185,235', VERT = '70,230,120';
const BL = [.02, .78], BR = [.56, .78];
const JAUGE = { col: '#ffb84d', label: 'CONFIANCE DE SOFIA' };
const FAIT = 'C’EST|FAIT';

window.SHOTS = [
  // ---------------- PROLOGUE : LA QUESTION ----------------
  { img: '01', desc: 'Sofia forme trois nouveaux PO', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .45, y1: .42 }, mood: 'soft', min: 7, fx: { sunbeams: { u: .12, v: .05, ang: .9, col: '255,235,190', a: .35 }, glint: [{ t: .8, x: .53, y: .55 }], sfx: [{ t: .2, type: 'murmur', amp: .3 }] }, lines: [
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Règle numéro un : un PO dit non. Souvent. Et poliment.', at: 1.2 }] },
  { img: '02', desc: 'La jeune PO de droite, gros plan, son voisin flou derrière', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .62, y1: .5 }, mood: 'soft', min: 5.5, fx: { glow: { u: .5, v: .6, r: .35, col: OR, pulse: .4, a: .14 }, sfx: [{ t: .1, type: 'whoosh', amp: .3 }] }, lines: [
    { k: 'say', who: 'NOUVELLE PO', pos: BL, text: 'Et vous… vous avez toujours su dire non ?', at: .8, em: 'timide' }] },
  { img: '03', desc: 'Gros plan sur Sofia, son sourire s’efface', cam: { z0: 1.25, x0: .5, y0: .42, z1: 1.55, x1: .5, y1: .4 }, mood: 'doubt', min: 9, fx: { muffle: { t: .2, blur: 5, amp: 2 }, heartbeat: [.6, 4.5], dim: { to: .22, t: 1, end: 7 } }, lines: [
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Non. J’ai même passé des années à dire oui à tout.', at: 1.8 },
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Je vais vous raconter pourquoi.' }] },
  { type: 'black', desc: 'Titre « TROP JUNIOR »', mood: 'drama', min: 6, fx: { lightning: [2.0], impact: [{ t: .7, text: 'TROP', x: .5, y: .3, size: 170, rot: -.04, shake: 10 }, { t: 1.5, text: 'JUNIOR', x: .5, y: .56, size: 210, rot: -.04, shake: 18, flash: .25 }], fadeOut: .6 }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.3, .84], text: 'Scrum Fighters. Hors-série. Trop junior.', at: 2.4 }] },

  // ---------------- ACTE 1 : LE PREMIER JOUR ----------------
  { img: '05', desc: 'La jeune Sofia court dans la rue en pente', cam: { z0: 1.18, x0: .45, y0: .45, z1: 1.0, x1: .5, y1: .5 }, mood: 'comedy', min: 8, fx: { speed: .28, sunbeams: { u: .33, v: .3, ang: .4, col: '255,225,170', a: .3 }, sfx: [{ t: .1, type: 'whoosh', amp: .6 }, { t: 1.6, type: 'whoosh', amp: .4 }, { t: 3.4, type: 'whoosh', amp: .4 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Huit ans plus tôt. À l’autre bout de la ville.', at: .6 },
    { k: 'think', who: 'JEUNE SOFIA', pos: BL, text: 'Premier jour. Ne sois pas en retard. Ne sois pas en retard !', em: 'essoufflée' }] },
  { img: '06', desc: 'Victor accueille Sofia, les bras ouverts', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .45, y1: .38 }, mood: 'comedy', min: 9, fx: { sunbeams: { u: .47, v: .15, ang: 1.0, col: '255,240,200', a: .35 }, glint: [{ t: 1.0, x: .386, y: .17 }, { t: 4.2, x: .386, y: .17 }] }, lines: [
    { k: 'say', who: 'VICTOR', pos: BL, text: 'Sofia ! Notre petite nouvelle ! Tu vas a-do-rer.', at: 1.0 },
    { k: 'say', who: 'VICTOR', pos: BL, text: 'On fait une application pour les infirmières à domicile. Soixante fonctions !' }] },
  { img: '07', desc: 'Le mur de post-its, tous dans la même colonne', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .5, y1: .4 }, mood: 'doubt', min: 9, fx: { posterLabels: [['EN COURS : 60', .5, .035, .8], ['TERMINÉ : 0', .68, .1, 2.0]], glow: { u: .68, v: .1, r: .12, col: '255,60,50', pulse: 1.2, a: .45, t: 2.2 }, sfx: [{ t: .3, type: 'clunk', amp: .3 }, { t: .5, type: 'clunk', amp: .3 }, { t: .7, type: 'clunk', amp: .3 }, { t: 2.0, type: 'alarm', amp: .3 }] }, lines: [
    { k: 'say', who: 'JEUNE SOFIA', pos: BL, text: 'Et… il y en a combien de terminées ?', at: 2.4 },
    { k: 'whisper', who: 'AMIR', pos: [.6, .78], text: 'Bienvenue chez nous.' }] },
  { img: '08', desc: 'Victor, la main sur le mur ; jauge de Sofia', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.03, x1: .5, y1: .45 }, mood: 'doubt', min: 8.5, fx: { gauge: { t: .5, from: .6, to: .6, x: 340, y: 72, ...JAUGE }, glint: [{ t: 5.4, x: .36, y: .43 }], sfx: [{ t: .3, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'say', who: 'JEUNE SOFIA', pos: BR, text: 'Et les infirmières, elles en pensent quoi ?', at: 1.2 },
    { k: 'say', who: 'VICTOR', pos: BL, text: 'Les infirmières ? Elles n’ont pas le temps, voyons.', em: 'amusé' }] },
  { img: '09', desc: 'Sofia seule devant le mur, décidée', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.28, x1: .38, y1: .38 }, mood: 'hero', min: 6.5, fx: { sunbeams: { u: .05, v: .4, ang: -.2, col: '255,200,130', a: .35 }, glow: { u: .37, v: .4, r: .3, col: VERT, pulse: .5, a: .12 }, glint: [{ t: 3.4, x: .4, y: .31 }] }, lines: [
    { k: 'think', who: 'JEUNE SOFIA', pos: [.5, .78], text: 'Alors c’est moi qui irai les voir.', at: 1.6 }] },

  // ---------------- ACTE 2 : LA TOURNÉE ----------------
  { img: '10', desc: 'L’aube, dans la voiture de Rosa', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.14, x1: .5, y1: .45 }, mood: 'calm', min: 11, fx: { glow: [{ u: .365, v: .06, r: .1, col: OR, pulse: .6, a: .35 }, { u: .64, v: .055, r: .1, col: OR, pulse: .8, a: .35 }], glint: [{ t: 1.0, x: .36, y: .065 }], sfx: [{ t: .1, type: 'riser', amp: .15 }, { t: .4, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Cinq heures et demie du matin. Rosa, trente ans de métier.', at: .8 },
    { k: 'say', who: 'ROSA', pos: BR, text: 'Vous voulez vraiment me suivre toute la journée ?' },
    { k: 'say', who: 'JEUNE SOFIA', pos: BL, text: 'Faites comme si je n’étais pas là.' }] },
  { img: '11', desc: 'La cage d’escalier, Rosa chargée', cam: { z0: 1.16, x0: .56, y0: .62, z1: 1.04, x1: .5, y1: .46 }, mood: 'doubt', min: 7, fx: { sunbeams: { u: .64, v: .2, ang: 2.6, col: '215,228,245', a: .3 }, count: { t: .4, end: 5, from: 1, to: 5, x: .92, y: .1, label: 'ÉTAGE', col: '#fff', steps: [[.4, 1], [1.4, 2], [2.4, 3], [3.4, 4], [4.4, 5]] }, sfx: [.4, .9, 1.4, 1.9, 2.4, 2.9, 3.4, 3.9, 4.4].map(t => ({ t, type: 'clunk', amp: .3 })) }, lines: [
    { k: 'say', who: 'ROSA', pos: BL, text: 'Quatorze patients. Onze sans ascenseur.', at: 1.4, em: 'essoufflée' }] },
  { img: '12', desc: 'Le salon du vieux monsieur ; la tablette par terre', cam: { z0: 1.0, x0: .4, y0: .5, z1: 1.14, x1: .7, y1: .5 }, mood: 'soft', min: 9, fx: { glow: [{ u: .185, v: .4, r: .16, col: OR, pulse: .4, a: .3 }, { u: .757, v: .912, r: .12, col: FROID, pulse: .8, a: .3, t: 2.4 }], glint: [{ t: 2.6, x: .77, y: .9 }], sfx: [.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5].map(t => ({ t, type: 'clunk', amp: .14 })) }, lines: [
    { k: 'think', who: 'JEUNE SOFIA', pos: BL, text: 'La tablette est par terre. Elle ne l’a pas touchée de la matinée.', at: 2.4 }] },
  { img: '13', desc: 'Le gant sur les petits boutons', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.28, x1: .5, y1: .42 }, mood: 'drama', min: 9, fx: { glow: { u: .5, v: .4, r: .28, col: '255,40,40', flick: .4, a: .4 }, scan: { a: .12 }, impact: [{ t: .9, text: 'ERREUR', x: .5, y: .16, size: 84, end: 2.3, rot: -.04, amp: .25, shake: 6, grad: ['#ffd0c0', '#ff4030', '#8a0010'] }, { t: 2.9, text: 'ERREUR', x: .5, y: .16, size: 84, end: 4.6, rot: .04, amp: .25, shake: 6, grad: ['#ffd0c0', '#ff4030', '#8a0010'] }], sfx: [{ t: .6, type: 'beep', amp: .7 }, { t: .9, type: 'alarm', amp: .3 }, { t: 2.6, type: 'beep', amp: .7 }, { t: 2.9, type: 'alarm', amp: .3 }, { t: 5.0, type: 'beep', amp: .6 }] }, lines: [
    { k: 'off', who: 'ROSA', text: 'Trop petit. Avec les gants, ça ne marche pas.', at: 1.2 },
    { k: 'off', who: 'ROSA', text: 'Et dans les escaliers, il n’y a pas de réseau.' }] },
  { img: '14', desc: 'La voiture sous la pluie, Rosa recopie ses notes', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.06, x1: .54, y1: .5 }, mood: 'doubt', min: 11, fx: { rain: .3, glow: { u: .5, v: .22, r: .25, col: OR, pulse: .3, a: .3 }, sfx: [{ t: .4, type: 'whoosh', amp: .22 }, { t: 2.4, type: 'whoosh', amp: .22 }, { t: 4.4, type: 'whoosh', amp: .22 }, { t: 6.4, type: 'whoosh', amp: .22 }] }, lines: [
    { k: 'say', who: 'ROSA', pos: [.52, .03], text: 'Alors le soir, je recopie tout. Deux heures. Après ma journée.', at: 1.0, em: 'lasse' },
    { k: 'say', who: 'JEUNE SOFIA', pos: [.02, .03], text: 'Si vous pouviez ne garder qu’une seule chose ?' }] },
  { img: '15', desc: 'Gros plan sur Rosa, touchée', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.22, x1: .5, y1: .4 }, mood: 'silence', min: 11, hold: 1.4, fx: { rainBox: [.605, 0, 1, .72], glow: { u: .48, v: .35, r: .3, col: OR, pulse: .3, a: .2 }, heartbeat: [.6, 3], glint: [{ t: 7.4, x: .55, y: .35 }] }, lines: [
    { k: 'say', who: 'ROSA', pos: BL, text: 'Dire « c’est fait ». Et passer au patient suivant.', at: 2.2 },
    { k: 'say', who: 'ROSA', pos: BL, text: 'Vous savez, vous êtes la première à nous regarder travailler.', em: 'émue' }] },

  // ---------------- ACTE 3 : LE BOUTON ----------------
  { img: '16', desc: 'La nuit, Sofia découpe du carton', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.16, x1: .45, y1: .55 }, mood: 'soft', min: 9, fx: { glow: { u: .66, v: .35, r: .32, col: '255,210,130', pulse: .35, a: .35 }, glint: [{ t: 2.0, x: .47, y: .56 }, { t: 5.0, x: .47, y: .56 }], sfx: [.8, 1.3, 1.8, 3.2, 3.7, 4.2].map(t => ({ t, type: 'crunch', amp: .18 })) }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.02, .84], text: 'Cette nuit-là, Sofia ne dessine pas soixante écrans. Elle en dessine un.', at: 1.0 }] },
  { img: '17', desc: 'La tablette en carton, un gros bouton vert', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.25, x1: .52, y1: .48 }, mood: 'hero', min: 7.5, fx: { tag: { u: .524, v: .478, text: FAIT, size: .05, rot: -.05, t: 1.6 }, glow: { u: .52, v: .48, r: .35, col: VERT, pulse: .5, a: .3 }, glint: [{ t: 1.4, x: .57, y: .39 }], ripples: { u: .52, v: .48, r: 420, flat: .8, per: 2.4, col: '120,255,160', a: .28 }, sfx: [{ t: 1.6, type: 'gong', amp: .4 }] }, lines: [
    { k: 'think', who: 'JEUNE SOFIA', pos: BL, text: 'Un bouton. Assez gros pour un gant.', at: 2.4 }] },
  { img: '18', desc: 'Le parking, cinq infirmières testent le carton', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .55, y1: .45 }, mood: 'comedy', min: 10, fx: { sunbeams: { u: .6, v: 0, ang: 1.5, col: '255,245,210', a: .25 }, count: { t: .5, end: 5, from: 1, to: 5, x: .07, y: .085, label: 'ESSAIS', col: '#ffd400', steps: [[.5, 1], [1.5, 2], [2.5, 3], [3.5, 4], [4.5, 5]] }, glint: [.5, 1.5, 2.5, 3.5, 4.5].map(t => ({ t, x: .565, y: .55 })), sfx: [{ t: .2, type: 'murmur', amp: .4 }] }, lines: [
    { k: 'say', who: 'ROSA', pos: BL, text: 'Ça marche même sans piles !', at: 1.2, em: 'elle rit' },
    { k: 'say', who: 'JEUNE SOFIA', pos: BR, text: 'Cinq essais. Cinq fois du premier coup.' }] },
  { img: '19', desc: 'Amir ému ; la jauge monte', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.02, x1: .5, y1: .5 }, mood: 'hero', min: 11, fx: { tag: { u: .4835, v: .777, text: FAIT, size: .021, rot: .1 }, glow: { u: .483, v: .78, r: .22, col: VERT, pulse: .5, a: .22 }, sunbeams: { u: .1, v: .2, ang: .6, col: '255,235,190', a: .28 }, gauge: { t: 6.4, from: .6, to: .95, x: 600, y: 684, ...JAUGE }, sfx: [{ t: 8.4, type: 'fanfare', amp: .35 }] }, lines: [
    { k: 'say', who: 'AMIR', pos: [.5, .03], text: 'Ça, je te le code en deux semaines. Même sans réseau.', at: 1.0 },
    { k: 'say', who: 'JEUNE SOFIA', pos: [.5, .03], text: 'Alors on arrête le reste, et on finit celui-là.' }] },

  // ---------------- ACTE 4 : TROP JUNIOR ----------------
  { img: '20', desc: 'Sofia présente le carton aux dirigeants', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.14, x1: .5, y1: .42 }, mood: 'doubt', min: 8, fx: { glow: [{ u: .5, v: .29, r: .28, col: '190,220,255', pulse: .3, a: .25 }, { u: .545, v: .376, r: .08, col: VERT, pulse: .7, a: .4 }], sfx: [{ t: .2, type: 'murmur', amp: .5 }] }, lines: [
    { k: 'say', who: 'JEUNE SOFIA', pos: [.24, .8], text: 'Elles n’ont pas besoin de soixante fonctions. Elles ont besoin de celle-ci.', at: 1.2 }] },
  { img: '21', desc: 'Victor tient le carton entre deux doigts', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .48, y1: .42 }, mood: 'doubt', min: 9.5, fx: { tag: { u: .609, v: .413, text: FAIT, size: .026, rot: .2 }, glow: { u: .609, v: .414, r: .2, col: VERT, flick: .6, a: .25 }, glint: [{ t: 1.8, x: .36, y: .41 }], sfx: [{ t: .2, type: 'whoosh', amp: .3 }, { t: 2.8, type: 'murmur', amp: .6 }] }, lines: [
    { k: 'say', who: 'VICTOR', pos: BL, text: 'C’est… mignon.', at: 1.4 },
    { k: 'say', who: 'VICTOR', pos: BL, text: 'Du carton. On a promis soixante fonctions aux investisseurs, Sofia.' }] },
  { img: '22', desc: 'Victor se penche vers elle, souriant', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.14, x1: .52, y1: .4 }, mood: 'drama', min: 10, fx: { dim: { to: .34, t: 2.5, end: 8 }, wash: { a: .4, t: 2, end: 8 }, heartbeat: [4, 10], glint: [{ t: 5.5, x: .43, y: .27 }] }, lines: [
    { k: 'say', who: 'JEUNE SOFIA', pos: BR, text: 'Mais j’ai passé dix jours avec elles. Elles ont dit…', at: .8 },
    { k: 'say', who: 'VICTOR', pos: BL, text: 'Tu as beaucoup d’enthousiasme. Mais tu es encore trop junior pour comprendre.', em: 'doux et condescendant' }] },
  { img: '23', desc: 'Gros plan : Sofia blessée', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .5, y1: .42 }, mood: 'silence', min: 7, hold: 1.4, fx: { wash: .35, impact: [{ t: .6, text: 'TROP', x: .16, y: .3, size: 130, rot: -.1, shake: 12, flash: .15 }, { t: 1.2, text: 'JUNIOR', x: .84, y: .3, size: 118, rot: .08, shake: 16 }], glint: [{ t: 4.6, x: .445, y: .44 }], tunnel: { t: 1.5, end: 7 }, sfx: [{ t: 1.25, type: 'glass', amp: .8 }] }, lines: [
    { k: 'think', who: 'JEUNE SOFIA', pos: BL, text: 'Trop junior.', at: 2.8, em: 'brisée' }] },
  { img: '24', desc: 'Autour de la table, chacun baisse les yeux', cam: { z0: 1.3, x0: .4, y0: .45, z1: 1.3, x1: .62, y1: .52 }, mood: 'silence', min: 9, fx: { wash: .35, dim: { to: .18, t: 0, end: 5 }, glow: { u: .5, v: .02, r: .3, col: FROID, flick: .15, a: .2 }, sfx: [.6, 1.6, 2.6, 3.6, 4.6, 5.6, 6.6, 7.6].map(t => ({ t, type: 'clunk', amp: .16 })) }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.02, .84], text: 'Dans la salle, quatre personnes savent qu’elle a raison. Aucune ne parle.', at: 1.4 }] },
  { img: '25', desc: 'La tablette en carton dans la corbeille', cam: { z0: 1.35, x0: .5, y0: .48, z1: 1.0, x1: .5, y1: .5 }, mood: 'silence', min: 7, fx: { tag: { u: .509, v: .487, text: FAIT, size: .034, rot: -.42 }, wash: { a: .85, t: 1.5, end: 5.5 }, dim: { to: .3, t: 2, end: 6 }, sfx: [{ t: .15, type: 'whoosh', amp: .5 }, { t: .4, type: 'bam', amp: .5 }, { t: .5, type: 'crunch', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'On garde les soixante fonctions.', at: 1.8 }] },

  // ---------------- ACTE 5 : LA FAUTE ----------------
  { img: '26', desc: 'Rosa abandonne sa tablette et s’en va', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.14, x1: .58, y1: .45 }, mood: 'doubt', min: 10, fx: { rainBox: [.527, .13, .913, .62], wash: .25, count: { t: 2.6, end: 7.4, from: 300, to: 0, x: .12, y: .5, label: 'UTILISATRICES', col: '#ff5a46' }, sfx: [{ t: .4, type: 'clunk', amp: .6 }, { t: 7.5, type: 'bam', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Six mois plus tard, l’application sort. Trois cents infirmières l’essaient. Elles l’abandonnent toutes.', at: 1.0 }] },
  { img: '27', desc: 'Victor désigne Sofia, tous la regardent', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.2, x1: .46, y1: .38 }, mood: 'drama', min: 12, fx: { wash: .3, glow: { u: .485, v: .35, r: .2, col: '255,250,235', pulse: .3, a: .4 }, dim: { to: .3, t: 1, end: 5 }, heartbeat: [3.5, 11], sfx: [{ t: .8, type: 'clunk', amp: .6 }, { t: .3, type: 'murmur', amp: .3 }] }, lines: [
    { k: 'say', who: 'VICTOR', pos: BL, text: 'Je l’avais dit. Notre PO était trop junior.', at: 1.2, em: 'faussement désolé' },
    { k: 'say', who: 'JEUNE SOFIA', pos: [.4, .78], text: 'Mais… vous ne m’avez pas écoutée !', em: 'bouleversée' },
    { k: 'say', who: 'VICTOR', pos: BL, text: 'Tu aurais dû insister.' }] },
  { img: '28', desc: 'Devant le miroir, Sofia enfile le gilet beige', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.16, x1: .4, y1: .38 }, mood: 'silence', min: 14, hold: 1.6, fx: { wash: { a: .55, t: 0, end: 6 }, gauge: { t: 1.0, from: .95, to: .1, x: 590, y: 684, ...JAUGE }, glow: { u: .36, v: .02, r: .25, col: '235,240,255', flick: .25, a: .25 }, sfx: [{ t: .5, type: 'crunch', amp: .4 }, { t: 3.2, type: 'glass', amp: .4 }] }, lines: [
    { k: 'think', who: 'JEUNE SOFIA', pos: BL, text: 'Plus jamais on ne dira que je suis trop jeune.', at: 1.6, em: 'dure' },
    { k: 'think', who: 'JEUNE SOFIA', pos: BL, text: 'Je dirai oui. À tout. À tout le monde. Comme ça, ce ne sera plus jamais ma faute.' }] },
  { img: '29', desc: 'Sofia entre dans la Tour Monolithe', cam: { z0: 1.5, x0: .5, y0: .8, z1: 1.0, x1: .5, y1: .5 }, mood: 'drama', min: 9.5, fx: { wash: .3, dim: { to: .2, t: 2, end: 8 }, speed: .06, sfx: [{ t: .2, type: 'whoosh', amp: .6 }, { t: 2.0, type: 'gong', amp: .6 }, { t: 4.4, type: 'whoosh', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Quelques mois plus tard, une tour l’embauche. Elle y dira oui pendant six ans.', at: 1.2 }] },
  { img: '30', desc: 'Sofia débordée derrière ses piles (saison 1)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .49, y1: .4 }, mood: 'drama', min: 11, fx: { count: { t: 1.0, end: 5.2, from: 10, to: 400, x: .1, y: .32, label: 'EXIGENCES', steps: [[1.0, 10], [2.2, 100], [3.4, 400]] }, speed: .1, sfx: [{ t: .2, type: 'murmur', amp: .6 }, { t: 1.0, type: 'whoosh', amp: .4 }, { t: 2.2, type: 'whoosh', amp: .5 }, { t: 3.4, type: 'bam', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Dix exigences. Cent. Quatre cents.', at: 1.0 },
    { k: 'off', who: 'SOFIA', text: 'Et puis un jour, un homme trempé m’a demandé ce que, moi, j’en pensais.' }] },
  { img: '31', desc: 'Sofia blessée, fond rouge (saison 1)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.14, x1: .52, y1: .42 }, mood: 'drama', min: 10, fx: { lightning: [.5], glow: { u: .15, v: .5, r: .5, col: '255,30,30', pulse: .6, a: .35 }, impact: [{ t: .5, text: 'TROP JUNIOR', x: .2, y: .22, size: 92, rot: -.1, shake: 12, end: 4.6, grad: ['#ffd0c0', '#ff4030', '#8a0010'] }], heartbeat: [2, 8] }, lines: [
    { k: 'off', who: 'SOFIA', text: 'Alors, quand on m’a répété ces deux mots, je n’ai même pas vérifié. Ils me faisaient trop peur.', at: 1.4 }] },

  // ---------------- ÉPILOGUE : LE BOUTON VERT ----------------
  { img: '01', desc: 'Retour dans la salle de formation', cam: { z0: 1.25, x0: .68, y0: .42, z1: 1.1, x1: .6, y1: .45 }, mood: 'soft', min: 5, fadeIn: 1, fx: { sunbeams: { u: .12, v: .05, ang: .9, col: '255,235,190', a: .35 }, glint: [{ t: .8, x: .72, y: .7 }] }, lines: [
    { k: 'say', who: 'NOUVELLE PO', pos: BR, text: 'Et l’application des infirmières ?', at: 1.0 }] },
  { img: '03', desc: 'Sofia baisse les yeux', cam: { z0: 1.35, x0: .5, y0: .4, z1: 1.5, x1: .5, y1: .4 }, mood: 'doubt', min: 5.5, fx: { glow: { u: .5, v: .4, r: .4, col: OR, pulse: .3, a: .14 }, heartbeat: [.4, 3] }, lines: [
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Je n’ai jamais su. Je n’ai jamais osé regarder.', at: 1.0, em: 'à voix basse' }] },
  { img: '33', desc: 'Le soir, un manteau rouge de dos', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.45, x1: .49, y1: .45 }, mood: 'silence', min: 8, hold: 1.2, fx: { sunbeams: { u: .95, v: .15, ang: 2.6, col: '255,200,120', a: .4 }, glow: { u: .49, v: .52, r: .22, col: '255,70,60', pulse: .8, a: .2 }, heartbeat: [1.6, 6] }, lines: [
    { k: 'think', who: 'SOFIA', pos: BL, text: 'Ce manteau…', at: 3.0 }] },
  { img: '34', desc: 'La main gantée sur le vrai bouton vert', cam: { z0: 1.3, x0: .54, y0: .45, z1: 1.0, x1: .5, y1: .5 }, mood: 'hero', min: 12, fx: { tag: { u: .55, v: .31, text: 'C’EST FAIT', size: .056, rot: .2 }, ripples: { u: .555, v: .48, r: 620, flat: .9, per: 2.2, col: '120,255,160', a: .32 }, glow: { u: .555, v: .48, r: .42, col: VERT, pulse: .5, a: .25 }, glint: [{ t: .6, x: .5, y: .27 }], sfx: [{ t: .6, type: 'gong', amp: .4 }] }, lines: [
    { k: 'off', who: 'ROSA', text: 'Le grand barbu avait repêché un carton dans une corbeille. Il l’a codé tout seul. La nuit, en cachette.', at: 1.4 },
    { k: 'off', who: 'ROSA', text: 'Il a dit que c’était l’idée d’une jeune femme. Et qu’il aurait dû parler, ce jour-là.' }] },
  { img: '35', desc: 'Rosa et Sofia face à face, au couchant', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.16, x1: .5, y1: .4 }, mood: 'soft', min: 13, hold: 2, fx: { sunbeams: { u: .95, v: .1, ang: 2.6, col: '255,205,130', a: .45 }, glow: { u: .5, v: .35, r: .5, col: OR, pulse: .3, a: .2 }, glint: [{ t: 2.0, x: .66, y: .29 }, { t: 7.2, x: .62, y: .3 }], heartbeat: [9, 14] }, lines: [
    { k: 'say', who: 'ROSA', pos: BL, text: 'Huit mille infirmières. Et chaque soir, deux heures de sommeil en plus.', at: 1.2 },
    { k: 'say', who: 'ROSA', pos: BL, text: 'Il m’a confié votre carton. Pour vous, si un jour je vous croisais.' },
    { k: 'say', who: 'ROSA', pos: BL, text: 'Vous n’étiez pas trop jeune. Ils étaient trop sourds.', em: 'tendre' }] },
  { img: '36', desc: 'La vieille tablette en carton sur la table', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.35, x1: .64, y1: .72 }, mood: 'soft', min: 8, fx: { tag: { u: .6485, v: .746, text: FAIT, size: .021, sy: .55, rot: .06 }, sunbeams: { u: .25, v: 0, ang: .8, col: '255,240,200', a: .45 }, glow: { u: .647, v: .75, r: .2, col: VERT, pulse: .5, a: .3 }, glint: [{ t: 2.2, x: .66, y: .72 }] }, lines: [
    { k: 'off', who: 'SOFIA', y: 28, text: 'Règle numéro deux. Quand vous savez, et qu’on ne vous écoute pas…', at: 1.4 }] },
  { img: '37', desc: 'Ren, un café à la main, sourit', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .3, y1: .6 }, mood: 'soft', min: 5, fx: { glow: { u: .2, v: .35, r: .35, col: '90,170,255', pulse: .5, a: .24 }, sunbeams: { u: 0, v: .1, ang: .5, col: '255,240,210', a: .3 }, glint: [{ t: .8, x: .2, y: .3 }] }, lines: [
    { k: 'say', who: 'REN', pos: [.5, .7], text: '… on ne se tait pas ?', at: 1.0, em: 'souriant' }] },
  { img: '38', desc: 'Gros plan : Sofia radieuse ; la jauge à 100 %', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .5, y1: .47 }, mood: 'hero', min: 8.2, hold: 1.4, fx: { sunbeams: { u: .15, v: .1, ang: .7, col: '255,235,180', a: .45 }, glow: { u: .5, v: .4, r: .45, col: VERT, pulse: .5, a: .16 }, glint: [{ t: 1.0, x: .56, y: .37 }, { t: 6.6, x: .44, y: .37 }], gauge: { t: 3.6, from: .1, to: 1, x: 590, y: 684, ...JAUGE }, sfx: [{ t: 5.6, type: 'fanfare', amp: .5 }] }, lines: [
    { k: 'say', who: 'SOFIA', pos: BL, text: 'On insiste. Et on emmène quelqu’un avec soi.', at: 1.2 }] },
  { type: 'black', desc: 'Fond noir', mood: 'silence', min: 9, fx: { sfx: [{ t: .4, type: 'gong', amp: .4 }], fadeOut: .8 }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.2, .42], text: 'À tous ceux à qui l’on a dit « trop junior ». Regardez mieux. Vous aviez peut-être raison.', at: 1.2 }] },
  { type: 'black', desc: 'Carton de fin', mood: 'soft', min: 6, fx: { logo: .8, subtitle: { t: 2.0, text: 'SAISON 2 — L’EMPIRE HEGEMON' }, fadeOut: 1.0 } },
];
