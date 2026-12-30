// SCRUM FIGHTERS — Saison 2, bonus « La veille » (Ren et Sofia) — découpage plan par plan (script : s2-bonus-01-script.md)
// Images préparées par ../tools/images_bonus_01.py. Réutilisées : 07 (plans 7 et 12), 15 (plans 15 et 17). 10 et 16 : mêmes images, Sofia bouche fermée.
// Répliques S2B01-001 et suivantes. La réplique de Sofia du plan 19 reprend la voix E07-109 de la saison 1.
window.EP_TITLE = 'La veille';
window.SEASON_TITLE = 'LA VEILLE';
window.HOLD = { calme: 2.0, soft: 1.1, dialogue: .8 };
const NUIT = '120,165,255', OR = '255,205,130';
const BL = [.02, .78], BR = [.56, .78];  // bulles en bas à gauche / à droite

window.SHOTS = [

  // ---------------- SCÈNE 1 : LA FIN DE LA JOURNÉE ----------------
  { img: '01', desc: 'La plante sur le rebord de la fenêtre, coucher de soleil', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.14, x1: .4, y1: .55 }, mood: 'soft', min: 11, fx: { sunbeams: { u: .6, v: .42, ang: .5, col: '255,205,130', a: .4 }, glow: { u: .6, v: .45, r: .4, col: OR, pulse: .3, a: .25 }, glint: [{ t: 1.4, x: .6, y: .43 }], subtitle: { t: 6.6, text: 'HORS-SÉRIE — LA VEILLE' }, sfx: [{ t: 6.5, type: 'glint', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Six mois après la chute de Monsieur H.', at: 1.2 },
    { k: 'narr', who: 'NARRATEUR', text: 'Un soir comme les autres. Ou presque.' }] },
  { img: '02', desc: 'Le groupe devant la baie vitrée, ciel orange', cam: { z0: 1.68, x0: .665, y0: .42, z1: 1.57, x1: .682, y1: .42 }, mood: 'soft', min: 8, fx: { sunbeams: { u: .5, v: .1, ang: .3, col: '255,180,120', a: .3 }, glow: { u: .5, v: .3, r: .6, col: '255,170,110', pulse: .25, a: .18 }, sfx: [{ t: .2, type: 'murmur', amp: .4 }] }, lines: [
    { k: 'off', who: 'JO', text: 'Marco est parti à dix-huit heures pile. Le modèle à suivre.', at: .9 },
    { k: 'say', who: 'YUKI', pos: [.02, .04], text: 'Demain, sur le toit, au lever du soleil. Tout le monde vient ?' }] },
  { img: '03', desc: 'Le groupe dit au revoir devant l’immeuble, la nuit', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .6, y1: .5 }, mood: 'comedy', min: 7, fx: { glow: [{ u: .82, v: .2, r: .22, col: OR, pulse: 1.6, a: .3 }, { u: .53, v: .24, r: .16, col: OR, pulse: 2.1, a: .22 }], glint: [{ t: .8, x: .55, y: .2 }, { t: 2.2, x: .8, y: .16 }, { t: 4.4, x: .9, y: .28 }] }, lines: [
    { k: 'say', who: 'YUKI', pos: [.55, .03], text: 'À demain, vous deux ! Ne rangez pas toute la nuit !', at: .8 },
    { k: 'whisper', who: 'JO', pos: [.4, .05], text: 'Ranger. Bien sûr.' }] },

  // ---------------- SCÈNE 2 : LE BUREAU VIDE ----------------
  { img: '04', desc: 'Sofia et Ren seuls devant la baie vitrée', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .54, y1: .32 }, mood: 'calm', min: 10, fx: { glow: { u: .12, v: .6, r: .4, col: OR, pulse: .4, a: .2 }, glint: [{ t: 1.2, x: .07, y: .5 }, { t: 3.0, x: .19, y: .62 }, { t: 5.6, x: .72, y: .55 }], sfx: [{ t: .2, type: 'clunk', amp: .25 }] }, lines: [
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Tu n’as rien dit de la soirée.', at: 1.2 },
    { k: 'say', who: 'REN', pos: BR, text: 'Je ne dis jamais grand-chose.' },
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Non. D’habitude, tu écoutes. Ce soir, tu te taisais.' }] },
  { img: '05', desc: 'Le reflet de Sofia dans la vitre', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .6, y1: .35 }, mood: 'doubt', min: 10, fx: { glow: { u: .75, v: .35, r: .3, col: NUIT, pulse: .5, a: .3 }, heartbeat: [3.6, 9], glint: [{ t: 1.4, x: .57, y: .52 }] }, lines: [
    { k: 'off', who: 'REN', text: 'On m’a proposé un poste. À Lyon. Pour longtemps.', at: 1.0 },
    { k: 'think', who: 'SOFIA', pos: BL, text: 'Ne lui demande pas de rester. Surtout, ne lui demande pas.' }] },
  { img: '06', desc: 'Leurs mains sur le rebord, presque à se toucher', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.32, x1: .5, y1: .72 }, mood: 'silence', min: 12, hold: 3.2, fx: { glow: { u: .495, v: .74, r: .16, col: '255,220,150', pulse: .8, a: .4 }, heartbeat: [.6, 5.5], glint: [{ t: 8.6, x: .495, y: .73 }] }, lines: [
    { k: 'off', who: 'SOFIA', y: 24, text: 'Et tu as répondu quoi ?', at: 1.4 },
    { k: 'off', who: 'REN', y: 24, text: 'Rien. Je voulais d’abord en parler à quelqu’un.' }] },

  // ---------------- SCÈNE 3 : LA RUE ----------------
  { img: '07', desc: 'La rue animée, les lanternes allumées', cam: { z0: 1.12, x0: .42, y0: .5, z1: 1.04, x1: .5, y1: .4 }, mood: 'comedy', min: 10, fx: { glow: [{ u: .1, v: .24, r: .16, col: '255,190,100', pulse: 1.1, a: .4 }, { u: .29, v: .3, r: .12, col: '255,190,100', pulse: 1.5, a: .3 }, { u: .76, v: .15, r: .14, col: OR, pulse: 1.2, a: .3 }], sfx: [{ t: .1, type: 'murmur', amp: .5 }] }, lines: [
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Tu te souviens de mon premier mot pour toi ?', at: 1.0 },
    { k: 'say', who: 'REN', pos: BR, text: '« Parfait. J’ai quatre cents exigences. »' },
    { k: 'say', who: 'SOFIA', pos: BL, text: '« Toutes prioritaires. »', em: 'amusée' }] },
  { img: '08', desc: 'Souvenir : Sofia débordée derrière ses piles de papier', cam: { z0: 1.12, x0: .5, y0: .3, z1: 1.0, x1: .5, y1: .5 }, mood: 'comedy', min: 11, fx: { film: .5, labels: [{ t: .4, x: .03, y: .06, text: 'LE PREMIER JOUR' }], impact: [{ t: 1.3, text: '400 !', x: .82, y: .17, size: 90, end: 3.6, rot: .06, sfx: 'bam', amp: .35 }], sfx: [{ t: .1, type: 'whoosh', amp: .5 }, { t: 1.0, type: 'whoosh', amp: .3 }] }, lines: [
    { k: 'off', who: 'SOFIA', text: 'J’en étais fière, en plus.', at: 1.2, em: 'elle rit' },
    { k: 'off', who: 'REN', text: 'Et la nuit de la grande panne, tu en as gardé combien ?' },
    { k: 'off', who: 'SOFIA', text: 'Deux. La connexion et le paiement. Personne n’a réclamé le reste.' }] },
  { img: '09', desc: 'Souvenir : Sofia glaciale, « Toi, peut-être ? »', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.14, x1: .52, y1: .35 }, mood: 'doubt', min: 11, fx: { film: .5, speed: .12, sfx: [{ t: .1, type: 'whoosh', amp: .5 }, { t: .5, type: 'crunch', amp: .35 }], heartbeat: [5.5, 9] }, lines: [
    { k: 'off', who: 'SOFIA', text: 'Et puis il y a eu la rumeur. Je ne t’ai même pas posé la question.', at: 1.2 },
    { k: 'off', who: 'REN', text: 'Tu avais peur.' },
    { k: 'off', who: 'SOFIA', text: 'Toi aussi. Et toi, tu demandais quand même.' }] },
  { img: '10', desc: 'La rue, cadrage serré sur Sofia', cam: { z0: 1.75, x0: .33, y0: .32, z1: 2.05, x1: .36, y1: .33 }, mood: 'soft', min: 7, fx: { glow: [{ u: .29, v: .3, r: .2, col: '255,190,100', pulse: .8, a: .3 }, { u: .42, v: .32, r: .16, col: '255,215,160', pulse: .4, a: .16 }], heartbeat: [2.4, 5] }, lines: [
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Je ne l’ai jamais dit à personne. Moi aussi, j’ai failli partir.', at: 1.2 },
    { k: 'say', who: 'REN', pos: BR, text: 'Quand ?' }] },
  { img: '11', desc: 'Souvenir : Sofia sort du bureau de Daichi, les mains tremblantes', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .62, y1: .5 }, mood: 'doubt', min: 11, fx: { film: .5, heartbeat: [.4, 6], glow: { u: .7, v: .66, r: .12, col: '255,230,190', pulse: 1.2, a: .3 }, sfx: [{ t: .1, type: 'whoosh', amp: .5 }, { t: .8, type: 'clunk', amp: .5 }] }, lines: [
    { k: 'off', who: 'SOFIA', text: 'Le soir où j’ai dit non à Hegemon. J’ai écrit ma lettre de démission.', at: 1.2 },
    { k: 'off', who: 'SOFIA', text: 'Trois lignes. Ma meilleure user story.' },
    { k: 'off', who: 'REN', text: 'Pourquoi tu ne l’as pas envoyée ?' }] },
  { img: '07', desc: 'Retour dans la rue, cadrage serré sur Ren qui écoute', cam: { z0: 1.6, x0: .62, y0: .24, z1: 1.85, x1: .63, y1: .24 }, mood: 'soft', min: 13, fx: { glow: [{ u: .76, v: .15, r: .2, col: OR, pulse: .8, a: .3 }, { u: .62, v: .24, r: .18, col: '255,215,160', pulse: .4, a: .14 }], glint: [{ t: 9.2, x: .635, y: .22 }] }, lines: [
    { k: 'off', who: 'SOFIA', text: 'Le lendemain matin, il y avait un café sur mon bureau. Encore chaud.', at: 1.0 },
    { k: 'off', who: 'SOFIA', text: 'Personne n’a jamais dit qui l’avait posé.' },
    { k: 'say', who: 'REN', pos: BR, text: 'Sûrement Jo.', em: 'gêné' },
    { k: 'off', who: 'SOFIA', text: 'Jo dort, le matin.', em: 'elle rit' }] },

  // ---------------- SCÈNE 4 : LA PASSERELLE ----------------
  { img: '13', desc: 'De dos, sur la passerelle', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.14, x1: .52, y1: .5 }, mood: 'calm', min: 11, fx: { glow: [{ u: .17, v: .03, r: .2, col: OR, pulse: .5, a: .3 }, { u: .85, v: .42, r: .25, col: '255,240,200', pulse: 2.4, a: .2 }], sfx: [{ t: .6, type: 'whoosh', amp: .45 }, { t: 1.4, type: 'whoosh', amp: .3 }], glint: [{ t: 1.0, x: .8, y: .42 }] }, lines: [
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Tu portes trop de choses à la fois. Une équipe, dix entreprises, et maintenant Lyon.', at: 1.6 },
    { k: 'say', who: 'REN', pos: BR, text: 'Tu veux me fixer une limite de travail en cours ?' },
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Une seule chose. Celle qui compte.' }] },
  { img: '14', desc: 'De face, Sofia rit', cam: { z0: 1.06, x0: .45, y0: .4, z1: 1.0, x1: .5, y1: .5 }, mood: 'comedy', min: 10, fx: { glint: [{ t: .9, x: .5, y: .07 }, { t: 3.2, x: .2, y: .1 }, { t: 5.6, x: .56, y: .12 }], glow: { u: .88, v: .2, r: .16, col: OR, pulse: .7, a: .3 } }, lines: [
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Il te faut combien de temps, pour décider ?', at: 1.0 },
    { k: 'say', who: 'REN', pos: BR, text: 'Je ne fais pas d’estimation.' },
    { k: 'say', who: 'SOFIA', pos: BL, text: 'J’aurais dû m’y attendre.', em: 'elle rit' }] },

  // ---------------- SCÈNE 5 : LA VILLE ----------------
  { img: '15', desc: 'La balustrade, la ville illuminée derrière eux', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .5, y1: .35 }, mood: 'soft', min: 11, fx: { glow: { u: .5, v: .55, r: .5, col: NUIT, pulse: .35, a: .16 }, glint: [{ t: 1.0, x: .82, y: .38 }, { t: 3.8, x: .5, y: .45 }, { t: 7.0, x: .06, y: .45 }], sfx: [{ t: .2, type: 'whoosh', amp: .2 }] }, lines: [
    { k: 'say', who: 'REN', pos: BR, text: 'Et si je me trompe ?', at: 1.2 },
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Tu l’as dit cent fois à l’équipe. On essaie, on regarde, on ajuste.' },
    { k: 'say', who: 'REN', pos: BR, text: 'Toi, tu voudrais que je fasse quoi ?' }] },
  { img: '16', desc: 'La balustrade, cadrage serré sur Sofia', cam: { z0: 1.45, x0: .33, y0: .4, z1: 1.7, x1: .33, y1: .37 }, mood: 'silence', min: 10, hold: 2.2, fx: { glow: { u: .33, v: .35, r: .25, col: '90,220,140', pulse: .5, a: .16 }, heartbeat: [.3, 9] }, lines: [
    { k: 'say', who: 'SOFIA', pos: BL, text: 'Je ne répondrai pas à ta place. C’est toi qui m’as appris ça.', at: 2.4 },
    { k: 'think', who: 'SOFIA', pos: BL, text: 'Reste.' }] },
  { img: '15', desc: 'La balustrade, cadrage serré sur Ren', cam: { z0: 1.45, x0: .69, y0: .3, z1: 1.3, x1: .62, y1: .32 }, mood: 'soft', min: 10, fx: { glow: { u: .69, v: .3, r: .3, col: '90,170,255', pulse: .5, a: .26 }, glint: [{ t: 7.6, x: .69, y: .22 }] }, lines: [
    { k: 'say', who: 'REN', pos: BR, text: 'Demain. Sur le toit. Tu auras ma réponse.', at: 1.0 },
    { k: 'say', who: 'SOFIA', pos: BL, text: 'J’apporte les cafés ?' },
    { k: 'say', who: 'REN', pos: BR, text: 'Non. Les cafés, c’est moi.' }] },

  // ---------------- SCÈNE 6 : REN, SEUL ----------------
  { img: '18', desc: 'Ren de dos, seul sur le toit, face à la ville', cam: { z0: 1.3, x0: .58, y0: .45, z1: 1.0, x1: .5, y1: .5 }, mood: 'calm', min: 11, hold: 1.8, fx: { dim: { to: .28, t: 2, end: 10 }, glow: { u: .585, v: .4, r: .22, col: '90,170,255', pulse: .35, a: .22 }, glint: [{ t: 2.0, x: .14, y: .3 }, { t: 5.0, x: .3, y: .35 }], sfx: [{ t: .2, type: 'whoosh', amp: .4 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Cette nuit-là, Ren n’est pas rentré chez lui.', at: 1.2 },
    { k: 'think', who: 'REN', pos: BL, text: 'J’ai toujours su quand partir. Personne ne m’a appris à rester.' }] },
  { img: '19', desc: 'Souvenir : les cinq sur le muret, au coucher du soleil', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .4, y1: .45 }, mood: 'soft', min: 14, fx: { film: .4, sunbeams: { u: .5, v: 0, ang: .2, col: '255,210,150', a: .3 }, sfx: [{ t: .1, type: 'whoosh', amp: .4 }, { t: .4, type: 'murmur', amp: .3 }] }, lines: [
    { k: 'off', who: 'SOFIA', y: 24, text: 'Et maintenant, Ren ? Tu vas partir sauver une autre boîte ?', at: 1.0, em: 'souvenir' },
    { k: 'think', who: 'REN', pos: BL, text: 'Un Scrum Master réussit quand on n’a plus besoin de lui.' },
    { k: 'think', who: 'REN', pos: BL, text: 'Mais un homme ? Il a peut-être le droit de rester sans être utile.' }] },
  { type: 'black', desc: 'Fond noir ; deux gobelets que l’on pose', mood: 'silence', min: 8, fx: { sfx: [{ t: .8, type: 'clunk', amp: .6 }, { t: 1.6, type: 'clunk', amp: .6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.25, .44], text: 'Le lendemain, il est arrivé le premier. Avec deux cafés.', at: 2.6 }] },
  { img: '21', desc: 'L’aube, leurs deux mains jointes (plan muet)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .54, y1: .4 }, mood: 'soft', min: 8, fadeIn: 1.6, fx: { sunbeams: { u: .71, v: .33, ang: .2, col: '255,210,140', a: .4 }, glow: { u: .71, v: .36, r: .35, col: '255,220,160', pulse: .3, a: .2 }, glint: [{ t: 3.2, x: .71, y: .33 }], heartbeat: [2, 6], fadeOut: 1.2 } },
  { type: 'black', desc: 'Carton de fin', mood: 'soft', min: 6, fx: { logo: .8, subtitle: { t: 2.0, text: 'SAISON 3 — LES MAÎTRES' }, fadeOut: 1.0 } },
];
