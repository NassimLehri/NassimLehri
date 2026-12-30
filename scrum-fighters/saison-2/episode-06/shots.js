// SCRUM FIGHTERS — Saison 2, épisode 6 « L’alliance » — découpage plan par plan (script : script-episode-06.md)
// img : numéro de l'illustration (images/NN_xxx.png). Réutilisées : 08 (la Tour, carton titre), 32 (écran de classement, S2E01 image 09),
// 36a / 36b (écran VS Ren / Daichi, fonds verts de S2E01 31a / 31b).
// Jauge de Ren : 62 % → 80 % (forum, plan 25) → 90 % (plan 39). Confiance de l'équipe : 70 → 80 (plan 7) → 95 (plan 25) → 100 % (plan 43).
// Jauge de Gérard : 4 → 10 % (plan 15) → 15 % (plan 17).
// Pratiques : forum ouvert, andon (lean), prévision par le débit (no estimate), prototype en papier et test d'hypothèse (discovery).
// Répliques S2E06-001 et suivantes, dans l'ordre de voix-episode-06.csv. Généré à partir du script, effets choisis plan par plan.
window.EP_TITLE = 'L’alliance';
window.SEASON_TITLE = 'L’EMPIRE HEGEMON';
window.HOLD = { calme: 2.0, dialogue: .8 };
const G = { x: 380, y: 640 };
const REN = { col: '#4ab0ff', label: 'MODE SÉRÉNITÉ' };
const TEAM = { col: '#ffc83a', label: 'CONFIANCE DE L’ÉQUIPE' };
const GER = { col: '#ff6b6b', label: 'JAUGE DE GÉRARD' };

window.SHOTS = [

  // ---------------- ACTE 1 : LE RETOUR ----------------
  { img: '01', desc: 'Le hall de la Tour au matin ; Marco pousse la porte, une valise à la main, dans son vieux gilet noir', cam: 'push', mood: 'soft', min: 8, fx: { sunbeams: { u: .5, v: 0, ang: .3, col: '255,240,210', a: .3 }, sfx: [{ t: 0.6, type: 'clunk', amp: 0.3 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Un mardi matin, quelqu’un pousse la porte de la Tour. Avec une valise.', at: 1.0 }] },
  { img: '02', desc: 'L’équipe en plein daily devant le tableau Kanban, tous se retournent', cam: 'pull', mood: 'comedy', min: 8, fx: { impact: [{ t: .6, text: '!!', x: .5, y: .25, size: 110, sfx: 'bam', shake: 6 }] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', pos: [.14, .84], text: 'Marco ?!', at: 1.0 },
    { k: 'say', who: 'JO', side: 'r', pos: [.03, .84], text: 'Tiens. Le RTE Global.', em: 'pince-sans-rire' }] },
  { img: '03', desc: 'Gros plan Marco, honteux, le regard bas', cam: 'push', mood: 'soft', min: 9, fx: { darken: .15, heartbeat: [.5, 3] }, lines: [
    { k: 'say', who: 'MARCO', side: 'l', text: 'Le titre était beau. Le bureau aussi.', at: 1.0 },
    { k: 'say', who: 'MARCO', side: 'l', text: 'Mais là-bas, personne ne m’appelait par mon prénom.' }] },
  { img: '04', desc: 'Yuki se jette dans ses bras ; Sofia sourit derrière', cam: 'pull', mood: 'hope', min: 9, fx: { sunbeams: { u: .8, v: 0, ang: .6, col: '255,235,200', a: .3 } }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Marco. Marco, Marco, Marco. Voilà, ça fait quatre fois.', at: 1.0 },
    { k: 'say', who: 'MARCO', side: 'r', pos: [.54, .84], text: 'Ça me suffira pour l’année, petite.', em: 'un rire ému' }] },
  { img: '05', desc: 'Marco pose un dossier sur la table', cam: 'push', mood: 'tension', min: 10, fx: { sfx: [{ t: 1.0, type: 'sting', amp: 0.6 }], glint: [{ t: .8, x: .5, y: .5 }], posterLabels: [['PROJET MONOLITHE – CALENDRIER DE CESSION', 0.44, 0.7]] }, lines: [
    { k: 'say', who: 'MARCO', side: 'l', text: 'Je n’ai pas seulement démissionné. J’ai rapporté ça.', at: 1.8 },
    { k: 'say', who: 'MARCO', side: 'l', text: 'La Tour sera vendue par lots dans soixante jours. Les équipes de test d’abord.' }] },
  { img: '06', desc: 'Ren et l’équipe penchés sur le dossier', cam: { z0: 1.0, x0: .5, y0: .3, z1: 1.07, x1: .5, y1: .3 }, mood: 'analysis', min: 9, fx: { scan: { a: .25 }, sfx: [{ t: .6, type: 'whoosh', amp: .3 }] }, lines: [
    { k: 'say', who: 'REN', side: 'l', pos: [.03, .8], text: 'Gérard disait vrai. Et maintenant, on a deux témoins.', at: 1.0 },
    { k: 'say', who: 'JO', side: 'r', pos: [.54, .8], text: 'Deux témoins, ça ne pèsera rien contre quatre cents entreprises.' }] },
  { img: '06b', desc: 'Plus tard, Marco et Ren seuls devant la machine à café', cam: 'panR', mood: 'soft', min: 11, fx: { glow: { u: .5, v: .4, r: .35, col: '255,230,190', pulse: .3, a: .25 }, sfx: [{ t: .8, type: 'clunk', amp: .3 }] }, lines: [
    { k: 'say', who: 'MARCO', side: 'l', pos: [.03, .8], text: 'Tu ne me demandes pas pourquoi je suis parti ?', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Je sais pourquoi. Vingt ans de « l’année prochaine, Marco ».' },
    { k: 'say', who: 'MARCO', side: 'l', pos: [.03, .8], text: 'Et tu ne m’en veux pas ?' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Je t’en voudrais si tu n’étais pas revenu.' }] },
  { img: '07', desc: 'Ren regarde l’écran de classement par la vitre', cam: 'push', mood: 'hero', min: 8, fx: { gauge: { t: 1.0, from: 0.7, to: 0.8, ...G, ...TEAM }, glow: { u: .6, v: .3, r: .3, col: '140,200,255', flick: .2, a: .2 } }, lines: [
    { k: 'think', who: 'REN', side: 'l', pos: [.55, .04], text: 'Il a raison. Une seule équipe ne suffira jamais.', at: 2.4 },
    { k: 'think', who: 'REN', side: 'l', pos: [.55, .04], text: 'Il faut toute la Tour.' }] },
  { img: '08', desc: 'Carton titre « L’ALLIANCE » sur la Tour', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'SAISON 2 — ÉPISODE 6 — L’ALLIANCE' } } },

  // ---------------- ACTE 2 : L’INVITATION ----------------
  { img: '09', desc: 'Le bureau de Ren ; une grande affiche à la main', cam: 'push', mood: 'hope', min: 12, fx: { posterLabels: [['FORUM OUVERT – CE SOIR, 22 H', 0.74, 0.12], ['SUR LE TOIT – TOUT LE MONDE EST INVITÉ', 0.74, 0.19]] }, lines: [
    { k: 'say', who: 'REN', side: 'l', pos: [.03, .76], text: 'Un forum ouvert. Pas d’ordre du jour imposé. Chacun propose le sujet qui le brûle, et on avance avec ceux qui veulent.', at: 1.8 },
    { k: 'say', who: 'KEVIN', side: 'r', pos: [.54, .82], text: 'Et qui va l’animer ?' },
    { k: 'say', who: 'REN', side: 'l', pos: [.03, .8], text: 'Toi. Avec moi.' }] },
  { img: '10', desc: 'Kevin, paniqué, les mains en l’air', cam: 'push', mood: 'comedy', min: 8, fx: { impact: [{ t: .5, text: 'MOI ?!', x: .82, y: .17, size: 110, rot: .08, sfx: 'bam', shake: 8 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', pos: [.03, .8], text: 'Moi ? Je suis « à accompagner » !', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Justement. Personne ne te prendra pour un chef. C’est exactement ce qu’il faut.' }] },
  { img: '11', desc: 'Kevin et Nadia collent des affiches dans l’ascenseur et près de la machine à café', cam: 'panR', mood: 'comedy', min: 9, fx: { sfx: [{ t: .6, type: 'clunk', amp: .4 }, { t: 1.6, type: 'clunk', amp: .4 }, { t: 2.6, type: 'whoosh', amp: .4 }] }, lines: [
    { k: 'say', who: 'NADIA', side: 'l', pos: [.54, .8], text: 'On invite aussi Phénix ? Ceux qui trichent ?', at: 1.0 },
    { k: 'say', who: 'KEVIN', side: 'r', pos: [.03, .75], text: 'Surtout eux. Monsieur Takeda dit que les tricheurs sont souvent juste des gens qui ont peur.' }] },
  { img: '11b', desc: 'Plus tard, Daichi seul dans l’ascenseur devant une affiche ; il la décolle, la plie et la met dans sa poche', cam: 'push', mood: 'villain', min: 7, fx: { glint: [{ t: .6, x: .5, y: .4 }] }, lines: [
    { k: 'think', who: 'DAICHI', side: 'l', text: 'Un forum ouvert. Sur le toit. Tu n’as jamais su faire autrement, Ren.', at: 1.0 }] },

  // ---------------- ACTE 3 : LA CLÉ ----------------
  { img: '12', desc: 'La nuit, la salle serveurs ; Lina tend une carte d’accès à Jo', cam: 'push', mood: 'night', min: 9, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'SALLE SERVEURS — LA NUIT' }], scan: { a: .2 }, glint: [{ t: 1.2, x: .45, y: .55 }] }, lines: [
    { k: 'say', who: 'LINA', side: 'l', pos: [.03, .8], text: 'Mes codes d’administratrice. Les journaux d’ARGUS. Tout ce que les RH ont exporté.', at: 1.6 },
    { k: 'say', who: 'JO', side: 'r', pos: [.54, .8], text: 'Pourquoi vous faites ça ? Vous allez perdre votre poste.' }] },
  { img: '13', desc: 'Gros plan Lina, le regard droit', cam: 'push', mood: 'hope', min: 10, fx: { glow: { u: .5, v: .45, r: .35, col: '90,255,160', flick: .2, a: .15 } }, lines: [
    { k: 'say', who: 'LINA', side: 'l', pos: [.03, .8], text: 'J’ai créé ARGUS pour soigner les gens. Ils s’en servent pour choisir qui jeter.', at: 1.0 },
    { k: 'say', who: 'LINA', side: 'l', pos: [.03, .8], text: 'Une stagiaire de vingt ans m’a rappelé ce que veut dire écouter. J’avais oublié.' }] },
  { img: '14', desc: 'Jo devant les journaux qui défilent', cam: 'push', mood: 'hero', min: 10, fx: { scan: { a: .3 }, sfx: [{ t: 0.4, type: 'beep', amp: 0.5 }, { t: 0.8, type: 'beep', amp: 0.5 }], posterLabels: [['EXPORT RH – VALIDÉ PAR : D. MORI', 0.78, 0.92]] }, lines: [
    { k: 'say', who: 'JO', side: 'l', text: 'Les exports RH, avec les dates… et la signature de Daichi Mori.', at: 1.8 },
    { k: 'say', who: 'JO', side: 'l', text: 'Cette fois, je ne viole aucun contrat. C’est la directrice d’ARGUS elle-même qui m’ouvre la porte.' }] },
  { img: '14b', desc: 'Le lendemain, la machine à café ; Nadia aborde Lina', cam: 'panR', mood: 'comedy', min: 11, fx: { labels: [{ t: 0.4, x: 0.84, y: 0.07, text: 'LE LENDEMAIN' }] }, lines: [
    { k: 'say', who: 'NADIA', side: 'l', pos: [.03, .8], text: 'Docteur Cheng ? Jo m’a dit que vous étiez de notre côté, maintenant.', at: 1.6 },
    { k: 'say', who: 'LINA', side: 'r', pos: [.54, .8], text: 'Je ne suis d’aucun côté, Nadia. Je suis du côté des données honnêtes.' },
    { k: 'say', who: 'NADIA', side: 'l', pos: [.03, .8], text: 'C’est un côté, ça. C’est même le nôtre.' },
    { k: 'say', who: 'LINA', side: 'r', pos: [.54, .84], text: '… Admettons.', em: 'l’ombre d’un sourire' }] },

  // ---------------- ACTE 4 : LE TÉMOIGNAGE ----------------
  { img: '15', desc: 'Le sous-sol des archives ; Gérard écrit à la main sous l’ampoule', cam: 'push', mood: 'soft', min: 8, fx: { gauge: { t: 1.0, from: 0.04, to: 0.1, ...G, ...GER }, glow: { u: .705, v: .22, r: .25, col: '255,230,160', flick: .2, a: .3 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Aux archives, Gérard écrit. À la main. Douze pages.', at: 2.2 }] },
  { img: '16', desc: 'Gros plan sur la lettre', cam: 'down', mood: 'soft', min: 8, fx: { posterLabels: [['TÉMOIGNAGE – GÉRARD BASTION – PROJET MONOLITHE', 0.5, 0.15]] }, lines: [
    { k: 'think', who: 'GÉRARD', side: 'l', pos: [.52, .78], text: 'Pour la première fois de ma vie, j’écris un document qui ne protège que les autres.', at: 1.8 }] },
  { img: '17', desc: 'Gérard tend l’enveloppe à Sofia, dans le couloir', cam: 'push', mood: 'doubt', min: 10, fx: { gauge: { t: 5.0, from: 0.1, to: 0.15, ...G, x: 620, ...GER } }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', pos: [.01, .8], text: 'Mademoiselle… C’est pour vous. Vous m’avez détesté à juste titre.', at: 1.0 },
    { k: 'say', who: 'SOFIA', side: 'r', pos: [.54, .025], text: 'Je vous déteste encore un peu.', em: 'froide, puis plus douce' },
    { k: 'say', who: 'SOFIA', side: 'r', pos: [.54, .025], text: 'Mais merci.' }] },
  { img: '17b', desc: 'Sofia lit la lettre, Ren à côté d’elle', cam: 'push', mood: 'soft', min: 10, fx: { glow: { u: .5, v: .4, r: .35, col: '255,230,190', pulse: .3, a: .25 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.03, .75], text: 'Il raconte tout. Les nuits qu’il t’a imposées. La vidéo coupée. Ce qu’il appelle « mes années de lâcheté ».', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .82], text: 'Il lui a fallu du courage pour écrire ça.' },
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.03, .82], text: 'Je sais. C’est bien ce qui m’énerve.' }] },

  // ---------------- ACTE 5 : LE FORUM OUVERT ----------------
  { img: '18', desc: 'Le toit la nuit, des guirlandes lumineuses, des dizaines d’employés qui arrivent et s’assoient en cercle', cam: 'pull', mood: 'hope', min: 9, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: '22 H — SUR LE TOIT' }], glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 }, sfx: [{ t: 0.3, type: 'murmur', amp: 0.6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Vingt-deux heures. Ils devaient être vingt. Ils sont cent quarante.', at: 1.6 }] },
  { img: '19', desc: 'Kevin au centre du cercle, un feutre à la main, qui tremble', cam: 'push', mood: 'tension', min: 10, fx: { glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 }, heartbeat: [.3, 4] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', pos: [.01, .77], text: 'Bonsoir… Euh. Il n’y a qu’une règle, ce soir. Les personnes présentes sont les bonnes personnes.', at: 1.0 },
    { k: 'say', who: 'KEVIN', side: 'l', pos: [.01, .77], text: 'Et si un groupe ne vous apprend rien, partez en rejoindre un autre. C’est la loi des deux pieds.' }] },
  { img: '20', desc: 'Un mur de feuilles couvert de sujets écrits à la main', cam: { z0: 1.05, x0: 0, y0: .5, z1: 1.05, x1: .5, y1: .5 }, mood: 'hope', min: 8, fx: { posterLabels: [['ARGUS ?', .09, .36], ['NOS VRAIS CHIFFRES', .28, .46], ['LES VALIDATIONS HEGEMON', .46, .37], ['PEUR D’ÊTRE RÉORGANISÉS', .64, .47]], glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'En dix minutes, le mur se couvre de sujets. Personne ne les a imposés.', at: 2.6 }] },
  { img: '20b', desc: 'Un petit groupe sous le panneau « ARGUS ? » ; Lina debout au milieu', cam: 'push', mood: 'soft', min: 9, fx: { glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 }, sfx: [{ t: 5.0, type: 'applause', amp: 0.3 }] }, lines: [
    { k: 'say', who: 'LINA', side: 'l', pos: [.01, .77], text: 'Oui, ARGUS mesure vos frappes. Non, ce n’est pas pour votre santé. Je suis désolée.', at: 1.0 },
    { k: 'say', who: 'JO', side: 'r', pos: [.55, .8], text: 'Applaudissez-la. Il en faut, pour dire ça devant cent quarante personnes.' }] },
  { img: '21', desc: 'Un homme se lève dans le cercle : le chef de l’équipe Phénix', cam: { z0: 1.1, x0: .5, y0: .1, z1: 1.02, x1: .5, y1: .3 }, mood: 'drama', min: 10, fx: { glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 }, heartbeat: [4, 10] }, lines: [
    { k: 'say', who: 'CHEF DE PHÉNIX', side: 'l', pos: [.03, .8], text: 'Je dirige l’équipe Phénix. Première au classement.', at: 1.0 },
    { k: 'say', who: 'CHEF DE PHÉNIX', side: 'l', pos: [.03, .77], text: 'Nos points sont faux. On a triplé toutes nos estimations. Et on n’en peut plus de mentir.', em: 'la voix qui se casse' }] },
  { img: '22', desc: 'Silence ; Dév 2 se lève à son tour, Dév 1 à côté de lui', cam: 'push', mood: 'soft', min: 8, fx: { glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 } }, lines: [
    { k: 'say', who: 'DÉV 2', side: 'l', pos: [.03, .8], text: 'Nous aussi. Treize points pour une connexion. Pardon, Yuki.', at: 1.0 },
    { k: 'say', who: 'YUKI', side: 'r', pos: [.54, .84], text: 'Bienvenue au club.', em: 'émue' }] },
  { img: '23', desc: 'Marco, debout, sous les guirlandes', cam: { z0: 1.1, x0: .5, y0: 0, z1: 1.02, x1: .5, y1: .2 }, mood: 'hero', min: 12, fx: { glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 }, glow: { u: .5, v: .4, r: .35, col: '255,170,80', pulse: .6, a: .2 } }, lines: [
    { k: 'say', who: 'MARCO', side: 'l', pos: [.03, .72], text: 'Dans les usines Toyota, n’importe quel ouvrier peut tirer une corde et arrêter toute la chaîne s’il voit un défaut. Ça s’appelle l’andon.', at: 1.0 },
    { k: 'say', who: 'MARCO', side: 'l', pos: [.03, .78], text: 'Ce soir, le défaut, c’est l’indice. Et on est cent quarante à tenir la corde.' }] },
  { img: '24', desc: 'Sofia se lève à côté de Marco', cam: 'push', mood: 'hero', min: 10, fx: { glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.03, .78], text: 'Alors on publie nos vrais chiffres. Toutes les équipes. Le même jour, à la même heure.', at: 1.0 },
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.03, .8], text: 'Ils peuvent réorganiser trois équipes. Pas vingt-trois.' }] },
  { img: '25', desc: 'Des mains levées partout dans le cercle', cam: 'pull', mood: 'epic', min: 9, fx: { glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 }, gauge: { t: 0.6, from: 0.8, to: 0.95, ...G, ...TEAM }, sfx: [{ t: 0.4, type: 'applause', amp: 0.6 }, { t: 0.4, type: 'fanfare', amp: 0.5 }], speed: .15 }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Vingt-trois équipes. Vingt-trois mains levées.', at: 1.4 }] },
  { img: '25b', desc: 'Hélène arrive sur le toit, en manteau ; le cercle s’écarte pour elle', cam: 'push', mood: 'hero', min: 13, fx: { glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 }, gauge: { t: 1.0, from: 0.62, to: 0.8, ...G, ...REN } }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Je n’ai plus le pouvoir de décider grand-chose. Mais il me reste celui de signer.', at: 1.0 },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Les vrais chiffres, je les transmettrai moi-même au conseil de Hegemon. Avec ma signature.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Vous risquez votre poste.' },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Sur le papier, Ren. Seulement sur le papier.' }] },

  // ---------------- ACTE 6 : LE DÉBIT ET LE PAPIER ----------------
  { img: '26', desc: 'Un petit groupe autour de l’ordinateur de Kevin, sur le toit', cam: 'push', mood: 'analysis', min: 9, fx: { glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 } }, lines: [
    { k: 'say', who: 'CHEF DE PHÉNIX', side: 'l', pos: [.54, .8], text: 'Mais sans points, comment on promet une date aux clients ?', at: 1.0 },
    { k: 'say', who: 'KEVIN', side: 'r', pos: [.03, .77], text: 'On compte ce qu’on termine chaque semaine. Nous, c’est entre huit et douze demandes.' }] },
  { img: '27', desc: 'L’écran de Kevin, un graphique simple', cam: 'push', mood: 'analysis', min: 11, fx: { glow: { u: .5, v: .5, r: .35, col: '140,255,180', a: .15 }, posterLabels: [['DÉBIT : 8 À 12 DEMANDES PAR SEMAINE', 0.36, 0.17], ['40 DEMANDES RESTANTES → 4 À 5 SEMAINES', 0.36, 0.235]] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', pos: [.03, .77], text: 'Il reste quarante demandes. Donc entre quatre et cinq semaines. Sans une seule estimation.', at: 1.8 },
    { k: 'say', who: 'MARCO', side: 'r', pos: [.54, .77], text: 'Le petit fait de la prévision par le débit. J’ai mis trente ans à comprendre ça.' }] },
  { img: '28', desc: 'Un autre coin du toit ; Sofia, Yuki et Nadia découpent un prototype en carton', cam: 'push', mood: 'comedy', min: 10, fx: { glow: { u: .5, v: .15, r: .5, col: '255,210,140', flick: .15, a: .2 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Notre hypothèse : les clients veulent valider leurs demandes eux-mêmes, sans passer par trois comités.', at: 1.0 },
    { k: 'say', who: 'YUKI', side: 'r', text: 'Le moyen le moins cher de la tester ? Du papier, des ciseaux et un vrai client.' }] },
  { img: '29', desc: 'À l’aube, la terrasse d’un café au pied de la Tour ; une cliente teste le prototype en papier avec Nadia', cam: 'pull', mood: 'soft', min: 11, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: '6 H DU MATIN — TEST DU PROTOTYPE' }], sunbeams: { u: .2, v: 0, ang: .4, col: '255,215,160', a: .3 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Six heures du matin. Une cliente accepte de tester le prototype. Sur la terrasse d’un café.', at: 1.6 },
    { k: 'think', who: 'NADIA', side: 'l', text: 'Elle ne regarde pas les boutons. Elle cherche le bouton « Annuler »… et il n’existe pas.' }] },
  { img: '30', desc: 'Sofia et Yuki, des notes plein les mains, sourient', cam: 'push', mood: 'hope', min: 8, fx: { sunbeams: { u: .85, v: 0, ang: .7, col: '255,215,160', a: .3 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.03, .77], text: 'Hypothèse à moitié fausse. Tant mieux : on l’a appris avec du papier, pas avec trois mois de code.', at: 1.0 }] },

  // ---------------- ACTE 7 : ON TIRE LA CORDE ----------------
  { img: '31', desc: 'L’open space à 10 h ; tout le monde devant son clavier ; Kevin compte', cam: 'push', mood: 'tension', min: 7, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: '10 H 00' }], heartbeat: [.3, 5], impact: [{ t: 4.6, text: 'ANDON !', x: .2, y: .42, size: 110, sfx: 'bam', shake: 10, flash: .3 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Trois… deux… un…', at: 1.4 },
    { k: 'say', who: 'KEVIN', side: 'l', text: 'On tire la corde !' }] },
  { img: '32', desc: 'L’écran de classement se dérègle, les chiffres s’effondrent', cam: 'push', mood: 'epic', min: 9, fx: { posterLabels: [['INDICE DE VÉLOCITÉ : ERREUR', .8, .15], ['1. ÉQUIPE PHÉNIX — 168 → 54', .36, .31]], wave: { t: 1.0, amp: 6 }, impact: [{ t: 1.0, text: 'CRAC !', x: .3, y: .7, size: 100, rot: -.1, sfx: 'glass', shake: 14, flash: .4 }], sfx: [{ t: 0.4, type: 'riser', amp: 0.6 }, { t: 1.0, type: 'alarm', amp: 0.4 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'En une seconde, l’indice s’effondre. Toutes les équipes reviennent à leurs vrais chiffres.', at: 2.4 }] },
  { img: '33', desc: 'L’open space explose de joie ; on s’embrasse, on applaudit', cam: 'pull', mood: 'epic', min: 9, fx: { sfx: [{ t: 0.2, type: 'applause', amp: 0.8 }], speed: .2 }, lines: [
    { k: 'say', who: 'DÉV 1', side: 'l', text: 'On est vingtièmes ! Et on est honnêtes !', at: 1.0 },
    { k: 'say', who: 'JO', side: 'r', text: 'Vingt-trois équipes, toutes dans les mêmes eaux. Bonne chance pour en choisir trois.' }] },
  { img: '33b', desc: 'Au sous-sol des archives, Gérard regarde la scène sur un petit écran, et rit doucement', cam: 'push', mood: 'soft', min: 7, fx: { glow: { u: .77, v: .56, r: .2, col: '200,225,255', pulse: .4, a: .35 }, darken: .15 }, lines: [
    { k: 'think', who: 'GÉRARD', side: 'l', text: 'Mon Gantt n’a jamais fait pleurer de joie un open space.', at: 1.0 }] },

  // ---------------- ACTE 8 : LA MENACE ----------------
  { img: '34', desc: 'Daichi entre en trombe dans le bureau de Ren ; pour la première fois, il a perdu son calme', cam: 'push', mood: 'drama', min: 9, fx: { impact: [{ t: .3, text: 'BLAM !', x: .8, y: .2, size: 100, sfx: 'bam', shake: 12 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.03, .8], text: 'Tu as détruit l’indice. Six mois de travail.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Non. On a juste arrêté de chauffer le thermomètre.' }] },
  { img: '35', desc: 'Gros plan Daichi, son aura rouge qui s’embrase', cam: { z0: 1.08, x0: .5, y0: .15, z1: 1.02, x1: .5, y1: .3 }, mood: 'villain', min: 12, fx: { glow: { u: .5, v: .45, r: .5, col: '255,40,40', pulse: 1.2, a: .35 }, speed: .25, heartbeat: [.3, 12] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.03, .77], text: 'Tu crois avoir gagné ? Monsieur H. peut fermer cette Tour d’un trait de stylo. Et tes cent quarante amis avec.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.03, .8], text: 'Arrête maintenant, Ren. Pour eux. Pour toi.' }] },
  { type: 'vs', left: '36a', right: '36b', labelL: 'REN TAKEDA', labelR: 'DAICHI MORI', top: 'QUI TE PORTERA ?', mood: 'epic', min: 8, lines: [
    { k: 'off', who: 'DAICHI', text: 'Je t’ai protégé jusqu’ici. Je ne pourrai plus.', at: 2.2, y: 545 },
    { k: 'off', who: 'REN', text: 'Tu ne m’as jamais protégé, Daichi. Tu t’es protégé de moi.', y: 545 }] },
  { img: '37', desc: 'Ren s’avance, calme', cam: { z0: 1.08, x0: .5, y0: .15, z1: 1.02, x1: .5, y1: .3 }, mood: 'hero', min: 11, fx: { glow: { u: .5, v: .45, r: .35, col: '90,170,255', pulse: .6, a: .25 } }, lines: [
    { k: 'say', who: 'REN', side: 'l', pos: [.54, .8], text: 'Tu m’as porté jusqu’à l’ambulance. Je te dois la vie.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'l', pos: [.54, .8], text: 'Mais toi, Daichi… Le jour où tu tomberas, qui te portera ?' }] },
  { img: '38', desc: 'Très gros plan, les yeux de Daichi qui tremblent (comme ceux de Ren à l’épisode 1)', cam: { z0: 1.1, x0: 0.5, y0: 0.5, z1: 1.4, x1: 0.5, y1: 0.5 }, mood: 'silence', min: 9, fx: { tunnel: { t: .3, end: 9, max: .4 }, heartbeat: [.3, 9] }, lines: [
    { k: 'think', who: 'DAICHI', side: 'l', text: 'Qui me portera… ?', at: 1.0 },
    { k: 'narr', who: 'NARRATEUR', text: 'Pour la première fois depuis douze ans, Daichi Mori n’a rien à répondre.' }] },
  { img: '39', desc: 'Daichi sort sans un mot ; Ren seul', cam: 'pull', mood: 'hope', min: 8, fx: { gauge: { t: 1.0, from: 0.8, to: 0.9, ...G, ...REN } }, lines: [
    { k: 'think', who: 'REN', side: 'l', pos: [.55, .06], text: 'Il y a encore quelqu’un, derrière le système. Je l’ai vu.', at: 2.4 }] },
  { img: '39b', desc: 'Daichi seul dans l’ascenseur qui descend ; dans le reflet des portes, le jeune Daichi en noir et blanc', cam: 'push', mood: 'doubt', min: 8, fx: { film: true, glint: [{ t: 1.0, x: .42, y: .42 }] }, lines: [
    { k: 'think', who: 'DAICHI', side: 'l', pos: [.03, .8], text: '« Je te tiens. Je ne te lâche pas. » C’est moi qui disais ça.', at: 1.0 }] },

  // ---------------- ACTE 9 : LA CONVOCATION ----------------
  { img: '40', desc: 'Le soir, le bureau d’Hélène ; une enveloppe noire à l’hexagone sur la table', cam: 'push', mood: 'tension', min: 8, fx: { labels: [{ t: 0.4, x: 0.84, y: 0.07, text: 'LE SOIR' }], glint: [{ t: 1.0, x: .44, y: .87 }] }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Une convocation au siège. Vendredi. Pour vous et pour moi.', at: 1.8 }] },
  { img: '41', desc: 'L’écran d’Hélène : un appel vidéo, la silhouette sans visage de Monsieur H.', cam: 'push', mood: 'villain', min: 10, fx: { scan: { a: .3 }, glint: [{ t: 1.0, x: .5, y: .32 }], sfx: [{ t: 0.4, type: 'beep', amp: 0.5 }, { t: 0.6, type: 'sting', amp: 0.5 }] }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'l', pos: [.03, .8], text: 'Madame Vasseur. Monsieur Takeda. Je souhaite vous rencontrer.', at: 1.0, em: 'très calme' },
    { k: 'say', who: 'MONSIEUR H.', side: 'l', pos: [.03, .84], text: 'Venez seul, monsieur Takeda.' }] },
  { img: '42', desc: 'Gros plan Ren, un léger sourire', cam: 'push', mood: 'hero', min: 8, fx: { glow: { u: .5, v: .45, r: .3, col: '90,170,255', pulse: .6, a: .2 } }, lines: [
    { k: 'say', who: 'REN', side: 'l', pos: [.03, .84], text: 'Non.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'l', pos: [.03, .8], text: 'Je ne viens plus jamais seul.' }] },
  { img: '43', desc: 'Derrière Ren, à travers la vitre, ils sont huit : l’équipe, Nadia, Lina et Gérard', cam: 'pull', mood: 'epic', min: 10, fx: { gauge: { t: 1.0, from: 0.95, to: 1, ...G, ...TEAM }, sunbeams: { u: .5, v: 0, ang: .3, col: '255,240,210', a: .25 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.38, .04], text: 'Derrière la vitre, ils sont huit. Lina Cheng. Gérard Bastion. Et toute l’équipe.', at: 2.0 }] },
  { img: '43b', desc: 'La nuit, sur le toit ; les huit autour de Ren, qui préparent le voyage', cam: 'pull', mood: 'night', min: 12, fx: { glow: { u: .5, v: .2, r: .3, col: '200,220,255', a: .15 } }, lines: [
    { k: 'say', who: 'JO', side: 'l', pos: [.03, .8], text: 'On y va comment, au siège ? Avec les preuves, Lina, Gérard…', at: 1.0 },
    { k: 'say', who: 'MARCO', side: 'r', pos: [.54, .8], text: 'Et un thermomètre, au cas où.' },
    { k: 'say', who: 'YUKI', side: 'l', pos: [.03, .84], text: 'Et un verre d’eau.' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .84], text: 'Toujours.', em: 'un sourire' }] },
  { type: 'black', mood: 'silence', min: 7, fx: { nextEp: { t: .6, title: 'LE VISAGE' } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Prochain épisode : « Le visage ». Le dernier épisode de la saison.', at: 1.0 }] },
  { img: '45', desc: 'Post-générique : Monsieur H. seul dans une salle blanche, il retire lentement un gant ; sa main nue tremble', cam: 'push', mood: 'teaser', min: 12, fx: { labels: [{ t: 0.4, x: 0.1, y: 0.9, text: 'SIÈGE DE HEGEMON' }], glint: [{ t: 1.0, x: .585, y: .23 }], heartbeat: [4, 12], sfx: [{ t: 0.6, type: 'sting', amp: 0.7 }], logo2: 10.0, fadeOut: 1.6 }, lines: [
    { k: 'whisper', who: 'MONSIEUR H.', pos: [0.06, 0.1], text: 'Dix personnes… Ils viennent à dix.', at: 1.6 },
    { k: 'think', who: 'MONSIEUR H.', side: 'l', pos: [.03, .06], text: 'Il y a trente ans, j’ai fait confiance à un seul homme. Une seule fois.' }] },
];
