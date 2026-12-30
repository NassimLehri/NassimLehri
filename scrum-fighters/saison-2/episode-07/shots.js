// SCRUM FIGHTERS — Saison 2, épisode 7 « Le visage » — découpage plan par plan (script : script-episode-07.md)
// img : numéro de l'illustration (images/NN_xxx.png). Réutilisées : 01 et 05 (la tour noire de Hegemon, S2E01 image 00).
// Jauge de Ren : 90 % → 100 % (plan 47). Jauge de Gérard : 15 → 30 % (plan 18) → 50 % (plan 42).
// Pratiques : kaizen, respect des personnes (lean), clients dans les revues de sprint (voix du client), toute l'équipe teste.
// Répliques S2E07-001 et suivantes, dans l'ordre de voix-episode-07.csv. Généré à partir du script, effets choisis plan par plan.
window.EP_TITLE = 'Le visage';
window.SEASON_TITLE = 'L’EMPIRE HEGEMON';
window.HOLD = { calme: 2.0, dialogue: .8 };
const G = { x: 380, y: 640 };
const REN = { col: '#4ab0ff', label: 'MODE SÉRÉNITÉ' };
const TEAM = { col: '#ffc83a', label: 'CONFIANCE DE L’ÉQUIPE' };
const GER = { col: '#ff6b6b', label: 'JAUGE DE GÉRARD' };

window.SHOTS = [

  // ---------------- ACTE 1 : LE SIÈGE ----------------
  { img: '01', desc: 'La tour noire de Hegemon à l’aube', cam: 'up', mood: 'dark', min: 10, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'VENDREDI — 8 H 50' }], sunbeams: { u: .5, v: 0, ang: .3, col: '255,220,170', a: .2 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Vendredi. Huit heures cinquante. La tour noire de Hegemon.', at: 1.6 },
    { k: 'narr', who: 'NARRATEUR', text: 'Dix personnes traversent le parvis. Ensemble.' }] },
  { img: '02', desc: 'Contre-plongée : les dix marchent de front sur le parvis : Ren devant, l’équipe, Nadia, Hélène, Lina et Gérard', cam: { z0: 1.05, x0: .5, y0: .6, z1: 1.0, x1: .5, y1: .5 }, mood: 'hero', min: 10, fx: { speed: .15, sfx: [{ t: 0.3, type: 'whoosh', amp: 0.6 }] }, lines: [
    { k: 'say', who: 'MARCO', side: 'l', text: 'La dernière fois que je suis entré ici, j’avais un costume trop serré.', at: 1.0 },
    { k: 'say', who: 'JO', side: 'r', text: 'Cette fois, t’as des amis trop bruyants.' }] },
  { img: '03', desc: 'L’ascenseur ; tout le monde serré, Nadia entre Kevin et Gérard', cam: 'push', mood: 'comedy', min: 10, fx: { sfx: [{ t: .3, type: 'clunk', amp: .5 }, { t: 3.0, type: 'beep', amp: .3 }] }, lines: [
    { k: 'whisper', who: 'NADIA', pos: [0.06, 0.1], text: 'Si ça tourne mal, on fait quoi ?', at: 1.0 },
    { k: 'whisper', who: 'KEVIN', pos: [.5, .04], text: 'On reste ensemble. C’est tout le plan.' },
    { k: 'think', who: 'GÉRARD', side: 'r', text: 'Je suis déjà monté dans cet ascenseur. Seul. Pour vendre ce qui me restait.' }] },
  { img: '03b', desc: 'Le couloir du dernier étage ; Hélène marche à côté de Ren', cam: 'panR', mood: 'tension', min: 8, fx: { heartbeat: [.4, 3], sfx: [{ t: .4, type: 'whoosh', amp: .3 }] }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', pos: [.03, .82], text: 'Vous avez peur, Ren ?', at: 1.0, em: 'à voix basse' },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Oui. Mais cette fois, je ne la porte pas seul.' }] },
  { img: '04', desc: 'Les portes s’ouvrent sur une salle immense, blanche et vide ; au fond, un homme de dos devant la baie vitrée, mains gantées dans le dos', cam: 'push', mood: 'silence', min: 8, fx: { glow: { u: .5, v: .4, r: .6, col: '255,255,255', a: .12 }, sfx: [{ t: 0.3, type: 'clunk', amp: 0.5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Une salle immense. Blanche. Vide. Et un homme de dos.', at: 1.6 }] },
  { img: '05', desc: 'Carton titre « LE VISAGE » sur la tour noire', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'SAISON 2 — ÉPISODE 7 (FINAL) — LE VISAGE' } } },

  // ---------------- ACTE 2 : L’OFFRE ----------------
  { img: '06', desc: 'Monsieur H. de dos, au loin ; le groupe au premier plan', cam: 'pull', mood: 'villain', min: 9, fx: { glow: { u: .5, v: .4, r: .6, col: '255,255,255', a: .12 } }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'r', text: 'Je vous avais demandé de venir seul, monsieur Takeda.', at: 1.0, em: 'très calme' },
    { k: 'say', who: 'REN', side: 'l', text: 'Je sais. Je vous ai répondu.' }] },
  { img: '07', desc: 'Daichi, debout contre le mur latéral, silencieux, le regard ailleurs', cam: 'push', mood: 'doubt', min: 6, fx: { glow: { u: .5, v: .45, r: .3, col: '255,60,60', pulse: .8, a: .2 } }, lines: [
    { k: 'think', who: 'REN', side: 'l', text: 'Daichi est là. Il ne me regarde pas.', at: 1.0 }] },
  { img: '08', desc: 'Monsieur H., toujours de dos, la ville à ses pieds', cam: 'push', mood: 'villain', min: 11, fx: { glint: [{ t: .8, x: .405, y: .28 }] }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'r', text: 'Vous avez fait tomber mon indice. Retourné ma directrice du bien-être. Repris mon testeur. Et même mon ancien directeur.', at: 1.0 },
    { k: 'say', who: 'MONSIEUR H.', side: 'r', text: 'Je n’ai pas l’habitude qu’on me prenne des choses.' }] },
  { img: '09', desc: 'Monsieur H. lève une main gantée', cam: { z0: 1.1, x0: .4, y0: .5, z1: 1.0, x1: .5, y1: .5 }, mood: 'pompous', min: 12, fx: { glint: [{ t: .5, x: .56, y: .35 }], sfx: [{ t: 0.4, type: 'sting', amp: 0.5 }] }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'l', pos: [.02, .04], text: 'Alors je vous fais une offre. Vendez-moi votre méthode, monsieur Takeda.', at: 1.0 },
    { k: 'say', who: 'MONSIEUR H.', side: 'l', pos: [.02, .04], text: 'Je la déploierai dans quatre cents entreprises. Votre nom sur chaque bureau. Vous serez riche. Et célèbre.' }] },
  { img: '10', desc: 'Yuki et Kevin regardent Ren ; Sofia reste droite', cam: 'panL', mood: 'doubt', min: 7, fx: { heartbeat: [.4, 3] }, lines: [
    { k: 'whisper', who: 'YUKI', pos: [.42, .05], text: 'Quatre cents entreprises…', at: 1.0 },
    { k: 'whisper', who: 'SOFIA', pos: [.01, .03], text: 'Il ne veut pas la méthode. Il veut la mettre en cage.' }] },
  { img: '11', desc: 'Ren s’avance seul de quelques pas, une aura bleue très calme', cam: { z0: 1.08, x0: .5, y0: .05, z1: 1.02, x1: .5, y1: .2 }, mood: 'hero', min: 9, fx: { glow: { u: .5, v: .45, r: .4, col: '90,170,255', pulse: .5, a: .25 } }, lines: [
    { k: 'say', who: 'REN', side: 'l', pos: [.01, .05], text: 'Ce n’est pas une méthode.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'l', pos: [.01, .05], text: 'Ce sont des gens qui se font confiance. Ça ne se vend pas.' }] },
  { img: '12', desc: 'Monsieur H., immobile', cam: 'push', mood: 'villain', min: 6, fx: { darken: .2, glint: [{ t: .8, x: .515, y: .59 }], sfx: [{ t: .8, type: 'sting', amp: .6 }] }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'r', text: 'Tout se vend, monsieur Takeda. Je l’ai prouvé quatre cents fois.', at: 1.0 }] },
  { img: '12b', desc: 'Monsieur H. tourne légèrement la tête vers le groupe, sans montrer son visage', cam: { z0: 1.02, x0: .5, y0: .2, z1: 1.1, x1: .6, y1: .02 }, mood: 'comedy', min: 14, fx: { glint: [{ t: .6, x: .57, y: .23 }, { t: .6, x: .6, y: .22 }] }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'r', pos: [.02, .04], text: 'Mademoiselle Yuki, un poste de référente à Francfort. Monsieur Jo, un contrat sans clause de confidentialité. Docteur Cheng, votre laboratoire.', at: 1.0 },
    { k: 'say', who: 'YUKI', side: 'l', text: 'Non merci. J’ai déjà essayé de tricher pour rester. Ça ne marche pas.' },
    { k: 'say', who: 'JO', side: 'l', text: 'Moi, j’aime bien ma salle serveurs. Elle, au moins, ne me surveille pas.' }] },
  { img: '12c', desc: 'Lina, les yeux fermés, tourne la page', cam: 'push', mood: 'soft', min: 5, fx: { glow: { u: .5, v: .4, r: .4, col: '200,225,255', pulse: .4, a: .22 }, sfx: [{ t: 2.6, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'say', who: 'LINA', side: 'l', at: .8, pos: [.03, .82], text: 'Mon laboratoire, c’est ARGUS. Je le débranche.' }] },
  { img: '13', desc: 'Sofia rejoint Ren, à sa hauteur', cam: { z0: 1.08, x0: .5, y0: .05, z1: 1.02, x1: .5, y1: .2 }, mood: 'hero', min: 10, fx: { glow: { u: .5, v: .45, r: .35, col: '90,220,140', pulse: .6, a: .2 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .8], text: 'Votre indice compte ce qu’on fabrique. Nous, on écoute pour qui on le fabrique.', at: 1.0 },
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .8], text: 'Ça ne s’achète pas. Ça se fait. Tous les jours.' }] },

  // ---------------- ACTE 3 : LES PREUVES ----------------
  { img: '14', desc: 'Hélène fait un pas en avant', cam: 'push', mood: 'hero', min: 9, fx: { sunbeams: { u: .9, v: .12, ang: 2.5, col: '255,230,180', a: .5 }, sfx: [{ t: .4, type: 'whoosh', amp: .4 }] }, lines: [
    { k: 'off', who: 'MONSIEUR H.', text: 'Très touchant. Mais mes chiffres disent que votre Tour est improductive.', at: 1.0 },
    { k: 'say', who: 'HÉLÈNE', side: 'l', pos: [.01, .04], text: 'Vos chiffres, nous les avons aussi. Et vous avez raison : nous ne sommes pas venus seuls.' }] },
  { img: '15', desc: 'Jo ouvre son ordinateur, Kevin branche un projecteur ; le mur blanc s’allume de douze visages en visio', cam: 'pull', mood: 'epic', min: 10, fx: { scan: { a: .3 }, sfx: [{ t: 0.5, type: 'beep', amp: 0.5 }, { t: 1.0, type: 'beep', amp: 0.5 }, { t: 1.5, type: 'riser', amp: 0.5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .012], text: 'Sur le mur, douze visages s’allument. Le conseil d’administration de Hegemon. En direct.', at: 1.0 },
    { k: 'say', who: 'LINA', side: 'l', pos: [.54, .78], text: 'Mesdames et messieurs du conseil. Je suis Lina Cheng. C’est moi qui ai conçu ARGUS.' }] },
  { img: '16', desc: 'Les preuves projetées', cam: 'push', mood: 'analysis', min: 11, fx: { posterLabels: [['PROJET MONOLITHE', .22, .44], ['EXPORT RH — VALIDÉ PAR : D. MORI', .76, .4], ['INDICE DE STRESS : +60 % DEPUIS LE RACHAT', .25, .64]], scan: { a: .25 } }, lines: [
    { k: 'say', who: 'LINA', side: 'l', text: 'ARGUS n’a jamais servi à prévenir les burn-out. Il a servi à dresser une liste de licenciements.', at: 2.4 },
    { k: 'say', who: 'JO', side: 'r', text: 'Les journaux sont là. Dates, heures, signatures. Je suis admin de nuit : je garde tout.' }] },
  { img: '17', desc: 'Kevin devant la carte de la chaîne de valeur projetée', cam: 'push', mood: 'analysis', min: 10, fx: { posterLabels: [['TRAVAIL : 2 JOURS', .2, .45], ['ATTENTE : 19 JOURS', .3, .62]] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Et voici la chaîne de valeur de la Tour. Deux jours de travail, dix-neuf jours d’attente. Toute l’attente vient d’ici.', at: 1.8 },
    { k: 'say', who: 'KEVIN', side: 'l', text: 'La Tour n’est pas improductive. Elle attend vos signatures.' }] },
  { img: '18', desc: 'Gérard s’avance, déchu mais droit', cam: { z0: 1.08, x0: .5, y0: .2, z1: 1.02, x1: .5, y1: .3 }, mood: 'hope', min: 11, fx: { gauge: { t: 1.0, from: 0.15, to: 0.3, ...G, x: 540, ...GER } }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', pos: [.005, .03], text: 'Je suis Gérard Bastion. On m’a fait revenir pour servir de coupable le jour de la vente. J’ai tout écrit. Douze pages.', at: 2.2 },
    { k: 'say', who: 'GÉRARD', side: 'l', pos: [.005, .03], text: 'Je n’ai pas été un homme bien. Mais aujourd’hui, je dis la vérité.' }] },
  { img: '19', desc: 'Marco pose un badge noir à l’hexagone sur la table', cam: 'push', mood: 'hero', min: 7, fx: { impact: [{ t: .8, text: 'CLAC', x: .22, y: .55, size: 80, sfx: 'clunk', shake: 5 }] }, lines: [
    { k: 'say', who: 'MARCO', side: 'l', text: 'Et le calendrier de cession, c’est moi qui devais le signer. Je vous le rends. Avec le badge.', at: 1.0 }] },
  { img: '20', desc: 'Sur le mur, un membre du conseil se penche vers sa caméra', cam: 'push', mood: 'tension', min: 6, fx: { scan: { a: .3 }, heartbeat: [1, 6] }, lines: [
    { k: 'say', who: 'MEMBRE DU CONSEIL', side: 'l', pos: [.03, .82], text: 'Monsieur le Président… Est-ce exact ?', at: 1.0 }] },

  // ---------------- ACTE 4 : LE VISAGE ----------------
  { img: '21', desc: 'Silence ; Monsieur H. commence à se retourner, lentement, à contre-jour', cam: { z0: 1.05, x0: 0.5, y0: 0.5, z1: 1.25, x1: .46, y1: .3 }, mood: 'silence', min: 7, fx: { darken: .18, glow: { u: .2, v: .25, r: .5, col: '255,250,235', pulse: .3, a: .25 }, glint: [{ t: 4.2, x: .48, y: .22 }], heartbeat: [.3, 7], tunnel: { t: .3, end: 7, max: .3 }, sfx: [{ t: 0.3, type: 'riser', amp: 0.6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.02, .86], text: 'Alors, pour la première fois, Monsieur H. se retourne.', at: 1.6 }] },
  { img: '22', desc: 'Gros plan : un visage rond et fatigué, une fine moustache blanche, des lunettes enfin transparentes', cam: 'push', mood: 'sting', min: 8, fx: { impact: [{ t: .2, text: '…', x: -.5, y: .3, size: 60, sfx: 'gong', shake: 4, flash: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.2, .84], text: 'Pas de monstre. Pas de masque. Un vieil homme fatigué, avec une moustache blanche.', at: 1.8 }] },
  { img: '23', desc: 'Nadia et Jo, côte à côte', cam: 'push', mood: 'comedy', min: 7, fx: { sfx: [{ t: 1.0, type: 'whoosh', amp: .3 }] }, lines: [
    { k: 'whisper', who: 'NADIA', pos: [.03, .05], text: 'C’est… juste un monsieur.', at: 1.0 },
    { k: 'whisper', who: 'JO', pos: [.72, .05], text: 'Ils le sont presque toujours.' }] },
  { img: '24', desc: 'Monsieur H. se tourne vers la ville, la main vers la vitre ; la voix qui se fêle', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .52, y1: .35 }, mood: 'drama', min: 12, fx: { tunnel: { t: .3, end: 4, max: .35 }, heartbeat: [.4, 4] }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'l', pos: [.01, .04], text: 'Il y a trente ans, j’ai fondé une petite entreprise. Avec mon meilleur ami.', at: 1.0 }] },
  { img: '22', desc: 'Retour sur son visage : la trahison', cam: { z0: 1.12, x0: .5, y0: .3, z1: 1.3, x1: .5, y1: .3 }, mood: 'drama', min: 8, fx: { darken: .22, heartbeat: [.4, 5], sfx: [{ t: .3, type: 'sting', amp: .3 }] }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'l', at: .8, pos: [.03, .78], text: 'Un matin, il est parti avec nos clients, notre argent et la moitié de l’équipe. Je n’avais rien vu venir.' }] },
  { img: '25', desc: 'Il regarde ses mains gantées', cam: 'push', mood: 'drama', min: 12, fx: { darken: .2, heartbeat: [.6, 4] }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'l', pos: [.005, .03], text: 'Depuis, je mesure tout. Chaque heure, chaque frappe, chaque sourire. Pour ne plus jamais avoir à faire confiance.', at: 1.0 }] },
  { img: '25c', desc: 'Sofia l’écoute, touchée', cam: 'push', mood: 'soft', min: 6, fx: { glow: { u: .5, v: .4, r: .4, col: '255,225,190', pulse: .4, a: .18 }, heartbeat: [.6, 4] }, lines: [
    { k: 'off', who: 'MONSIEUR H.', at: .8, text: 'Quatre cents entreprises… et je n’ai jamais dormi tranquille.' }] },
  { img: '25b', desc: 'Gérard, au dernier rang du groupe, le regarde sans y croire', cam: 'push', mood: 'doubt', min: 7, fx: { glint: [{ t: 1.0, x: .51, y: .22 }], sfx: [{ t: 1.0, type: 'glint', amp: .4 }] }, lines: [
    { k: 'think', who: 'GÉRARD', side: 'l', pos: [.005, .03], text: 'Trente ans que j’obéis à des hommes qui avaient encore plus peur que moi.', at: 1.0 }] },
  { img: '26', desc: 'Gros plan Ren, qui comprend', cam: 'push', mood: 'soft', min: 9, fx: { glow: { u: .5, v: .45, r: .3, col: '90,170,255', pulse: .5, a: .2 } }, lines: [
    { k: 'think', who: 'REN', side: 'l', pos: [.03, .82], text: 'Ce n’est pas le contrôle qui le fait tenir. C’est la peur.', at: 1.0 },
    { k: 'think', who: 'REN', side: 'l', pos: [.03, .82], text: 'Comme Gérard. Comme moi, il y a douze ans.' }] },
  { img: '27', desc: 'Ren traverse la salle blanche et pose un verre d’eau devant lui', cam: { z0: 1.12, x0: .45, y0: .6, z1: 1.0, x1: .5, y1: .5 }, mood: 'soft', min: 9, fx: { ripples: { u: .496, v: .84, r: 34, flat: .35, per: 1.1, col: '200,230,255', a: .4, w: 2 } }, lines: [
    { k: 'say', who: 'REN', side: 'l', pos: [.03, .04], text: 'Buvez un peu d’eau.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'l', pos: [.03, .04], text: 'Ça nous a aidés, nous aussi. Tous, à un moment.' }] },
  { img: '28', desc: 'Gros plan : Monsieur H. retire son gant et prend le verre ; sa main nue tremble', cam: { z0: 1.0, x0: 0.5, y0: 0.5, z1: 1.14, x1: .45, y1: .7 }, mood: 'soft', min: 9, fx: { heartbeat: [2.5, 8], ripples: { u: .526, v: .39, r: 60, flat: .35, per: 1.1, col: '200,230,255', a: .5, w: 2 } }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'r', pos: [.54, .03], text: '… Merci.', at: 1.0, em: 'presque inaudible' },
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .012], text: 'Il retire son gant. Sa main tremble. C’est une main ordinaire.' }] },

  // ---------------- ACTE 5 : LE CHOIX DE DAICHI ----------------
  { img: '29', desc: 'Daichi quitte le mur et s’avance au centre', cam: { z0: 1.1, x0: .35, y0: .6, z1: 1.0, x1: .5, y1: .5 }, mood: 'tension', min: 11, fx: { glow: { u: .3, v: .5, r: .25, col: '255,60,60', pulse: .8, a: .2 }, sfx: [{ t: .4, type: 'whoosh', amp: .5 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.02, .03], text: 'Monsieur le Président. Mesdames et messieurs du conseil.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.02, .03], text: 'C’est moi qui ai validé les exports. Le plan d’accompagnement, c’était moi. Je l’assume.' }] },
  { img: '30', desc: 'Gros plan : Daichi détache son épinglette hexagonale et la pose à côté du verre d’eau', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.18, x1: .4, y1: .85 }, mood: 'sting', min: 7, fx: { glint: [{ t: .8, x: .43, y: .84 }], impact: [{ t: 1.6, text: 'TIC', x: .56, y: .9, size: 60, sfx: 'clunk', shake: 3 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.54, .03], text: 'Je démissionne. Avec effet immédiat.', at: 1.0 }] },
  { img: '30b', desc: 'Monsieur H., le verre à la main, regarde Daichi', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .55, y1: .3 }, mood: 'doubt', min: 9, fx: { sfx: [{ t: .3, type: 'whoosh', amp: .25 }], ripples: { u: .347, v: .8, r: 34, flat: .25, per: 2.0, col: '200,230,255', a: .3 } }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'l', pos: [.02, .04], text: 'Vous aussi, monsieur Mori ? Je vous ai tout donné.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.02, .04], text: 'Vous m’avez donné un volant, Monsieur. Mais la voiture n’allait nulle part.' }] },
  { img: '31', desc: 'Ren et Daichi face à face, comme à l’épisode 1', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .5, y1: .3 }, mood: 'tension', min: 10, fx: { heartbeat: [.3, 5] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.02, .8], text: 'Tu m’as demandé qui me porterait le jour où je tomberais.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.02, .8], text: 'Je suis tombé, Ren. Ce matin. Devant tout le monde.' }] },
  { img: '32', desc: 'Ren lui tend la main ; cette fois, le sourire de Daichi atteint ses yeux', cam: { z0: 1.05, x0: .5, y0: .9, z1: 1.0, x1: .5, y1: .5 }, mood: 'hope', min: 13, fx: { sunbeams: { u: .5, v: 0, ang: .3, col: '255,240,210', a: .25 }, glow: { u: .47, v: .8, r: .3, col: '255,235,190', pulse: .4, a: .25 }, glint: [{ t: .8, x: .47, y: .85 }], heartbeat: [1, 6] }, lines: [
    { k: 'say', who: 'REN', side: 'r', pos: [.56, .82], text: 'Alors je te porte. Comme tu l’as fait pour moi.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.005, .82], text: 'Quatre cents entreprises. Tu veux vraiment les aider ?' },
    { k: 'say', who: 'REN', side: 'r', pos: [.56, .82], text: 'Pas toutes en même temps. Une équipe à la fois. Avec elles, pas à leur place.' }] },
  { img: '33', desc: 'Les deux auras, bleue et rouge, se rejoignent au-dessus d’eux au lieu de s’affronter', cam: { z0: 1.12, x0: .5, y0: .9, z1: 1.0, x1: .5, y1: .5 }, mood: 'epic', min: 10, fx: { auras: { t: 0, rise: [0, 3], flow: [3, 6.5], burst: 6.6, hub: { u: .5, v: .2, col: '#c08aff' }, src: [{ u: .4, v: .62, w: .1, h: .3, col: '#4ab8ff' }, { u: .61, v: .62, w: .1, h: .3, col: '#ff4a4a' }] }, glint: [{ t: 6.6, x: .485, y: .73 }], sfx: [{ t: 6.5, type: 'fanfare', amp: 0.6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .86], text: 'Pour la première fois en douze ans, les deux auras ne s’affrontent pas.', at: 1.6 }] },

  // ---------------- ACTE 6 : LA TOUR ----------------
  { img: '34', desc: 'Sur le mur, le membre du conseil, grave', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .5, y1: .35 }, mood: 'tension', min: 10, fx: { scan: { a: .3 } }, lines: [
    { k: 'say', who: 'MEMBRE DU CONSEIL', side: 'l', pos: [.02, .78], text: 'Le conseil a délibéré. Le Projet Monolithe est annulé. La Tour Monolithe est rendue à sa direction.', at: 1.0 },
    { k: 'say', who: 'HÉLÈNE', side: 'r', pos: [.54, .82], text: 'Pas à sa direction.' }] },
  { img: '35', desc: 'Gros plan Hélène, droite, souriante', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.07, x1: .5, y1: .2 }, mood: 'hope', min: 11, fx: { sunbeams: { u: .8, v: 0, ang: .6, col: '255,235,200', a: .3 }, glint: [{ t: 1.2, x: .56, y: .33 }] }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', pos: [.02, .78], text: 'À ceux qui y travaillent. La Tour deviendra une coopérative. Chaque salarié en sera propriétaire.', at: 1.0 },
    { k: 'say', who: 'HÉLÈNE', side: 'l', pos: [.02, .78], text: 'Et chaque équipe choisira sa façon de travailler.' }] },
  { img: '36', desc: 'L’équipe qui éclate de joie dans la salle blanche', cam: { z0: 1.08, x0: .3, y0: .4, z1: 1.0, x1: .5, y1: .5 }, mood: 'epic', min: 9, fx: { sfx: [{ t: 0.2, type: 'applause', amp: 0.8 }, { t: 0.2, type: 'fanfare', amp: 0.6 }], speed: .2, sunbeams: { u: .1, v: 0, ang: -.5, col: '255,235,190', a: .35 } }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', pos: [.02, .03], text: 'Une coopérative ?! On est… propriétaires ?', at: 1.0 },
    { k: 'say', who: 'MARCO', side: 'l', pos: [.02, .03], text: 'Trente ans de métier. Et me voilà patron. Avec cent quarante autres.' }] },
  { img: '36b', desc: 'Avant de partir, Ren revient vers Monsieur H., seul devant la baie vitrée, le verre d’eau à la main', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .5, y1: .3 }, mood: 'soft', min: 13, fx: { sfx: [{ t: .3, type: 'whoosh', amp: .2 }], glow: { u: .5, v: .45, r: .3, col: '120,190,255', pulse: .4, a: .25 }, sunbeams: { u: .9, v: .12, ang: 2.5, col: '255,230,180', a: .5 } }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'r', pos: [.54, .8], text: 'Monsieur Takeda… Si l’une de mes entreprises vous appelait. Une seule.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'l', pos: [.03, .8], text: 'On viendrait. Et on commencerait par écouter.' },
    { k: 'say', who: 'MONSIEUR H.', side: 'r', pos: [.54, .8], text: 'Écouter… J’ai oublié comment on fait.', em: 'l’ombre d’un sourire' },
    { k: 'say', who: 'REN', side: 'l', pos: [.03, .8], text: 'Ça revient. Il suffit parfois d’un verre d’eau.' }] },

  // ---------------- ACTE 7 : SIX MOIS PLUS TARD ----------------
  { img: '37', desc: 'La Tour Monolithe au printemps, sans écran de classement, les fenêtres ouvertes', cam: { z0: 1.12, x0: .5, y0: .9, z1: 1.0, x1: .5, y1: .5 }, mood: 'hope', min: 7, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'SIX MOIS PLUS TARD' }], sunbeams: { u: .5, v: 0, ang: .3, col: '255,245,220', a: .3 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Six mois plus tard.', at: 1.6 }] },
  { img: '38a', desc: 'Dans le hall, Sofia et Hélène accueillent un client venu à la revue', cam: { z0: 1.06, x0: .5, y0: .2, z1: 1.0, x1: .5, y1: .3 }, mood: 'calm', min: 6, fx: { sunbeams: { u: .85, v: 0, ang: .6, col: '255,240,205', a: .3 }, sfx: [{ t: 0.3, type: 'murmur', amp: 0.3 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .012], text: 'Les clients assistent aux revues de sprint. Ils ont même une chaise à leur nom.', at: 1.0 }] },
  { img: '38', desc: 'Une revue de sprint ; des clients assis au premier rang, dont Madame Lemoine', cam: { z0: 1.08, x0: .7, y0: .4, z1: 1.0, x1: .5, y1: .5 }, mood: 'calm', min: 6, fx: { sunbeams: { u: .12, v: 0, ang: -.5, col: '255,245,220', a: .3 }, labels: [{ t: 0.4, x: 0.55, y: 0.87, text: 'REVUE DE SPRINT — LES CLIENTS AU PREMIER RANG' }], sfx: [{ t: 0.3, type: 'murmur', amp: 0.3 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .04], at: 1.0, text: 'Madame Lemoine, à vous. Qu’est-ce qu’on a raté, ce sprint ?' }] },
  { img: '38b', desc: 'Nadia montre à Sofia un prototype dessiné, avant d’écrire une seule ligne de code (plan muet)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .45, y1: .5 }, mood: 'hope', min: 4.5, fx: { labels: [{ t: 0.4, x: 0.03, y: 0.87, text: 'DISCOVERY — ON TESTE L’IDÉE AVANT DE LA CODER' }], glint: [{ t: 1.4, x: .42, y: .7 }], sfx: [{ t: .3, type: 'whoosh', amp: .3 }, { t: 1.4, type: 'glint', amp: .4 }] } },
  { img: '39', desc: 'Un tableau « améliorations de la semaine » ; Kevin anime une rétro avec une autre équipe, Nadia à côté de lui', cam: { z0: 1.0, x0: .5, y0: .3, z1: 1.06, x1: .55, y1: .3 }, mood: 'calm', min: 10, fx: { posterLabels: [['KAIZEN – UNE AMÉLIORATION PAR SEMAINE', 0.5, 0.06]] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', pos: [.02, .8], text: 'Une seule amélioration par semaine. Petite. Mais tous les vendredis. Ça s’appelle le kaizen.', at: 1.6 },
    { k: 'say', who: 'NADIA', side: 'r', pos: [.54, .82], text: 'Et c’est l’équipe qui la choisit. Pas un indice.' }] },
  { img: '40', desc: 'Lina, assise en cercle avec des employés ; au mur, le boîtier d’ARGUS débranché', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .5, y1: .4 }, mood: 'soft', min: 11, fx: { glow: { u: .48, v: .45, r: .35, col: '255,230,190', pulse: .3, a: .25 } }, lines: [
    { k: 'say', who: 'LINA', side: 'l', pos: [.02, .03], text: 'ARGUS est débranché. À la place, on se parle. Une fois par mois, avec Nadia, on écoute ceux qui le veulent.', at: 1.0 },
    { k: 'say', who: 'LINA', side: 'l', pos: [.02, .03], text: 'Le respect des personnes. Le second pilier du lean. Celui que tout le monde oublie.' }] },
  { img: '41', desc: 'Marco devant un groupe de jeunes développeurs, un post-it à la main', cam: { z0: 1.06, x0: .3, y0: .3, z1: 1.03, x1: .7, y1: .3 }, mood: 'comedy', min: 7, fx: { glint: [{ t: 1.6, x: .48, y: .36 }], sfx: [{ t: .6, type: 'whoosh', amp: .3 }, { t: 2.6, type: 'applause', amp: .3 }] }, lines: [
    { k: 'say', who: 'MARCO', side: 'l', pos: [.03, .8], text: 'Ici, tout le monde teste. Le testeur, c’est l’équipe. Moi, je suis juste le plus vieux.', at: 1.0 }] },
  { img: '41b', desc: 'Yuki, référente technique, devant de nouveaux développeurs, un tableau Kanban derrière elle', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.07, x1: .45, y1: .4 }, mood: 'calm', min: 8, fx: { sunbeams: { u: .9, v: .12, ang: 2.5, col: '255,230,180', a: .5 } }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', pos: [.03, .78], text: 'Combien de points ? Aucun. On découpe petit, on termine, on compte. Et on regarde combien de jours le client attend.', at: 1.0 }] },
  { img: '41c', desc: 'La première assemblée de la coopérative ; Hélène à la tribune, une forêt de mains levées', cam: { z0: 1.12, x0: .7, y0: .5, z1: 1.0, x1: .5, y1: .5 }, mood: 'epic', min: 7, fx: { sfx: [{ t: 3.5, type: 'applause', amp: 0.7 }] }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', pos: [.02, .03], text: 'Qui est pour retirer les écrans de classement ? … À l’unanimité.', at: 1.0 }] },
  { img: '42', desc: 'Une salle de classe d’école de management ; Gérard au tableau', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .72, y1: .35 }, mood: 'hope', min: 11, fx: { sunbeams: { u: .2, v: 0, ang: -.5, col: '255,230,170', a: .35 }, labels: [{ t: 0.4, x: 0.74, y: 0.05, text: 'ÉCOLE DE MANAGEMENT' }], gauge: { t: 1.0, from: 0.3, to: 0.5, ...G, ...GER } }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .012], text: 'Gérard enseigne, maintenant. Dans une école de management.', at: 2.2 },
    { k: 'say', who: 'GÉRARD', side: 'l', pos: [.02, .03], text: 'Leçon numéro un : un Gantt ne vous dira jamais la vérité. Vos équipes, si. Si vous les écoutez.' }] },
  { img: '43', desc: 'Un petit bureau modeste à deux tables ; Daichi et Ren, en chemise, des post-its partout', cam: { z0: 1.05, x0: .35, y0: .5, z1: 1.0, x1: .5, y1: .5 }, mood: 'comedy', min: 11, fx: { sunbeams: { u: .1, v: .1, ang: -.4, col: '255,225,160', a: .3 }, posterLabels: [['COACHS – SUR DEMANDE DES ÉQUIPES', 0.5, 0.06]] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.03, .8], text: 'Une entreprise de Lyon nous appelle. Ils veulent un indice de vélocité.', at: 1.6 },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Alors on commencera par leur demander pourquoi.' },
    { k: 'say', who: 'DAICHI', side: 'l', pos: [.03, .8], text: 'Toujours le romantique de nous deux.', em: 'il rit' }] },
  { img: '44', desc: 'Jo devant la plante de l’épisode 1, devenue immense', cam: { z0: 1.12, x0: .4, y0: .9, z1: 1.0, x1: .5, y1: .5 }, mood: 'comedy', min: 6, fx: { glint: [{ t: 2.2, x: .5, y: .25 }], sunbeams: { u: .8, v: 0, ang: .6, col: '255,240,200', a: .3 } }, lines: [
    { k: 'say', who: 'JO', side: 'l', pos: [.02, .04], text: 'Elle a survécu à Hegemon. Comme moi.', at: 1.0 }] },
  { img: '44b', desc: 'Toute l’équipe autour d’un café, éclat de rire général (plan muet)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.07, x1: .5, y1: .5 }, mood: 'comedy', min: 4, fx: { sunbeams: { u: .3, v: 0, ang: -.3, col: '255,220,150', a: .4 }, glow: { u: .5, v: .5, r: .5, col: '255,220,160', pulse: .3, a: .15 }, sfx: [{ t: .2, type: 'murmur', amp: .5 }] } },

  // ---------------- ACTE 8 : LE TOIT ----------------
  { img: '45', desc: 'Le toit au lever du soleil ; sept silhouettes alignées sur le muret', cam: { z0: 2.0, x0: .59, y0: .45, z1: 1.0, x1: .5, y1: .5 }, mood: 'epic', min: 11, fx: { sunbeams: { u: .71, v: .3, ang: .2, col: '255,200,120', a: .4 }, glow: { u: .71, v: .3, r: .35, col: '255,215,140', pulse: .3, a: .25 }, glint: [{ t: 2.0, x: .71, y: .3 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .012], text: 'Il était arrivé seul, sous la pluie.', at: 1.6 },
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .012], text: 'Ce matin, ils sont sept sur le toit. Et aucun d’eux n’est seul.' }] },
  { img: '45b', desc: 'Kevin, sur le muret, se tourne vers Ren', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .5, y1: .25 }, mood: 'comedy', min: 11, fx: { glint: [{ t: 9.5, x: .37, y: .36 }], sunbeams: { u: .95, v: 0, ang: .6, col: '255,215,160', a: .55 } }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', pos: [.02, .8], text: 'Monsieur Takeda… L’équipe de Nadia m’a demandé de devenir son Scrum Master.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Et tu as répondu quoi ?' },
    { k: 'say', who: 'KEVIN', side: 'l', pos: [.02, .8], text: 'Que j’étais « à accompagner ». Et que j’acceptais.', em: 'un grand sourire' }] },
  { img: '46', desc: 'Sofia et Ren, un peu à l’écart, le soleil dans le dos', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .48, y1: .3 }, mood: 'soft', min: 10, fx: { glint: [{ t: 1.0, x: .505, y: .36 }], heartbeat: [6, 9], sunbeams: { u: .505, v: .36, ang: .2, col: '255,210,140', a: .35 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .03], text: 'Tu restes, alors ?', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', pos: [.54, .8], text: 'Tant qu’on aura besoin de quelqu’un pour les cafés.' },
    { k: 'say', who: 'SOFIA', side: 'l', pos: [.02, .03], text: 'Alors tu restes longtemps.', em: 'elle rit' }] },
  { img: '46b', desc: 'Main dans la main face au soleil ; Sofia pose la tête sur l’épaule de Ren (plan muet)', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.08, x1: .54, y1: .3 }, mood: 'soft', min: 7, fx: { sunbeams: { u: .71, v: .33, ang: .2, col: '255,210,140', a: .4 }, glow: { u: .71, v: .36, r: .35, col: '255,220,160', pulse: .3, a: .2 }, glint: [{ t: 2.4, x: .71, y: .33 }], heartbeat: [.6, 5.5] } },
  { img: '47', desc: 'Gros plan Ren face au soleil ; sa jauge monte à 100 %', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.05, x1: .5, y1: .1 }, mood: 'hero', min: 11, fx: { gauge: { t: 1.0, from: 0.9, to: 1, ...G, x: 600, ...REN }, sunbeams: { u: .71, v: .33, ang: .2, col: '255,215,150', a: .4 }, glow: { u: .5, v: .45, r: .45, col: '90,170,255', pulse: .5, a: .25 } }, lines: [
    { k: 'think', who: 'REN', side: 'l', pos: [.03, .8], text: 'Un Scrum Master réussit quand on n’a plus besoin de lui.', at: 2.4 },
    { k: 'think', who: 'REN', side: 'l', pos: [.03, .8], text: 'Une équipe réussit quand elle n’a plus peur.' }] },
  { type: 'black', mood: 'silence', min: 6, fx: { logo: .8 }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Scrum Fighters. Fin de la saison 2.', at: 1.0 }] },
  { img: '49', desc: 'Post-générique : Tokyo, un petit jardin japonais à l’aube ; Okabe, très âgé, verse de l’eau dans deux tasses', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .55, y1: .45 }, mood: 'teaser', min: 12, fx: { labels: [{ t: 0.4, x: 0.03, y: 0.87, text: 'TOKYO' }], sunbeams: { u: .3, v: 0, ang: .4, col: '255,225,170', a: .3 }, ripples: { u: .523, v: .81, r: 26, flat: .35, per: 1.3, col: '220,230,255', a: .3, w: 2 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.01, .012], text: 'Tokyo.', at: 1.6 },
    { k: 'say', who: 'OKABE', side: 'l', pos: [.02, .03], text: 'Mon élève a grandi.', em: 'très calme' },
    { k: 'say', who: 'OKABE', side: 'l', pos: [.02, .03], text: 'Il est temps qu’il rencontre les autres.' }] },
  { img: '50', desc: 'Les deux tasses fumantes sur une table basse, l’une devant une place vide', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.25, x1: .48, y1: .85 }, mood: 'teaser', min: 9, fx: { sunbeams: { u: .3, v: 0, ang: .4, col: '255,225,170', a: .3 }, glint: [{ t: 1.2, x: .523, y: .81 }], subtitle: { y: 30, t: 1.4, text: 'SAISON 3 — LES MAÎTRES' }, logo2: 7.0, logo2y: 190, fadeOut: 1.8 } },
];
