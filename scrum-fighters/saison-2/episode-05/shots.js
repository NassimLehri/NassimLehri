// SCRUM FIGHTERS — Saison 2, épisode 5 « Le gardien du Gantt » — découpage plan par plan (script : script-episode-05.md)
// img : numéro de l'illustration (images/NN_xxx.png). Réutilisées : 08 (la Tour, carton titre) ; le plan 43 reprend l'image 42 recadrée.
// Jauge de Ren : 68 % → 62 % (plan 39). Confiance de l'équipe : 75 % → 85 % (plan 17) → 70 % (plan 39).
// Jauge de Gérard (de retour) : 0 → 3 % sous la pluie (plan 26), 3 → 4 % aux archives (plan 43).
// Pratiques : voix du client (300 tickets, carte d'affinités, verbatim), arbre d'opportunités, tableau Kanban contre Gantt.
// Répliques S2E05-001 et suivantes, dans l'ordre de voix-episode-05.csv. Généré à partir du script, effets choisis plan par plan.
window.EP_TITLE = 'Le gardien du Gantt';
window.SEASON_TITLE = 'L’EMPIRE HEGEMON';
window.HOLD = { calme: 2.0, dialogue: .8 };
const G = { x: 380, y: 640 };
const REN = { col: '#4ab0ff', label: 'MODE SÉRÉNITÉ' };
const TEAM = { col: '#ffc83a', label: 'CONFIANCE DE L’ÉQUIPE' };
const GER = { col: '#ff6b6b', label: 'JAUGE DE GÉRARD' };

window.SHOTS = [

  // ---------------- ACTE 1 : L’HUMILIATION ----------------
  { img: '01', desc: 'Salle du comité de transformation ; Gérard devant un grand Gantt projeté', cam: 'pull', mood: 'pompous', min: 11, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'LUNDI — COMITÉ DE TRANSFORMATION' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Lundi. Comité de transformation. Gérard présente son plan.', at: 1.8 },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Phase un, phase deux, phase trois. Tout est planifié jusqu’en décembre. Chaque jalon a un responsable.' }] },
  { img: '02', desc: 'Daichi, au bout de la table, rit doucement ; autour de lui, des cadres de Hegemon sourient', cam: 'push', mood: 'villain', min: 7, fx: { sfx: [{ t: .3, type: 'murmur', amp: .4 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Un Gantt, Gérard ? En pleine transformation agile ?', at: 1.0 }] },
  { img: '03', desc: 'Gros plan Gérard, en sueur', cam: 'push', mood: 'tension', min: 8, fx: { heartbeat: [.3, 8], impact: [{ t: 4.5, text: '1995 !', x: .7, y: .3, size: 90, rot: .08, sfx: 'bam', shake: 6 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'C’est… un outil de pilotage. Il a fait ses preuves.', at: 1.0 },
    { k: 'off', who: 'DAICHI', text: 'Il a fait ses preuves en mille neuf cent quatre-vingt-quinze.' }] },
  { img: '04', desc: 'Daichi se lève, glacial', cam: 'up', mood: 'villain', min: 10, fx: { glow: { u: .5, v: .45, r: .4, col: '255,50,50', pulse: .7, a: .25 }, glint: [{ t: .6, x: .5, y: .35 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'ARGUS vous classe obsolète depuis trois mois. Je voulais vous laisser une chance de me prouver le contraire.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Vous venez de me prouver qu’il a raison.' }] },
  { img: '05', desc: 'Gérard figé, seul debout, toute la salle tournée vers lui', cam: 'pull', mood: 'drama', min: 8, fx: { tunnel: { t: .3, end: 8, max: .35 }, heartbeat: [.3, 8] }, lines: [
    { k: 'off', who: 'DAICHI', text: 'À partir d’aujourd’hui, votre équipe passe sous mon autorité. Votre bureau est réattribué. Votre titre aussi.', at: 1.0 }] },
  { img: '06', desc: 'Gros plan, la main d’un agent de sécurité qui détache le badge noir à l’hexagone', cam: { z0: 1.0, x0: 0.5, y0: 0.5, z1: 1.2, x1: 0.5, y1: 0.5 }, mood: 'sting', min: 7, fx: { impact: [{ t: 1.0, text: 'CLIC', x: .6, y: .3, size: 70, sfx: 'clunk', shake: 5 }], sfx: [{ t: 1.2, type: 'sting', amp: 0.7 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le badge noir à l’hexagone. Il l’avait porté comme une couronne.', at: 1.0 }] },
  { img: '07', desc: 'Ren, au fond de la salle, le visage fermé', cam: 'push', mood: 'doubt', min: 9, fx: { heartbeat: [.4, 3], darken: .1 }, lines: [
    { k: 'think', who: 'REN', side: 'l', text: 'Il y a un an, c’est moi qu’on humiliait dans une salle comme celle-ci. J’aurais cru que ça me ferait plaisir.', at: 1.0 },
    { k: 'think', who: 'REN', side: 'l', text: 'Ça ne me fait rien. J’ai juste froid.' }] },
  { img: '07b', desc: 'Le couloir ; Hélène rejoint Ren devant l’ascenseur', cam: 'panR', mood: 'doubt', min: 9, fx: { sfx: [{ t: .3, type: 'whoosh', amp: .3 }, { t: 2.6, type: 'clunk', amp: .3 }] }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Je l’ai suspendu il y a un an. Je devrais me sentir vengée.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', text: 'Moi aussi.' },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Ce n’est pas de la justice, ce qu’ils font. C’est un nettoyage.' }] },
  { img: '08', desc: 'Carton titre « LE GARDIEN DU GANTT » sur la Tour', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'SAISON 2 — ÉPISODE 5 — LE GARDIEN DU GANTT' } } },

  // ---------------- ACTE 2 : LA VITRINE ----------------
  { img: '09', desc: 'L’espace de l’équipe ; Daichi montre à Sofia une maquette en 3D sur sa tablette', cam: 'push', mood: 'villain', min: 10, fx: { glow: { u: .5, v: .45, r: .3, col: '120,220,255', flick: .3, a: .25 }, glint: [{ t: .8, x: .45, y: .45 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Sofia. Monsieur H. veut une nouvelle fonctionnalité pour le salon de Francfort : un tableau de bord en 3D. Pour la vitrine.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Vous la livrez dans trois semaines. Tout le reste attendra.' }] },
  { img: '10', desc: 'Sofia, calme, les bras croisés', cam: 'push', mood: 'tension', min: 8, fx: { glow: { u: .5, v: .45, r: .3, col: '255,220,150', pulse: .3, a: .2 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Je vais d’abord vérifier si les clients en ont besoin.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'r', text: 'Ce n’était pas une question, Sofia.', em: 'en partant' }] },
  { img: '11', desc: 'La nuit, la salle de rétro ; Sofia, Yuki, Kevin et Nadia trient des tickets imprimés en tas sur la table', cam: 'pull', mood: 'night', min: 11, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'LA NUIT — 300 TICKETS' }], glow: { u: .5, v: .4, r: .35, col: '255,230,180', flick: .15, a: .2 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Cette nuit-là, Sofia ouvre trois cents tickets du support. Un par un.', at: 1.6 },
    { k: 'say', who: 'NADIA', side: 'l', text: 'Personne ne parle de 3D. Pas un seul client.' },
    { k: 'say', who: 'YUKI', side: 'r', text: 'Par contre, cent douze tickets parlent de l’export. Ils n’arrivent pas à sortir leurs données.' }] },
  { img: '12', desc: 'Au mur, des post-its regroupés en familles (une carte d’affinités) ; Sofia dessine un arbre', cam: 'push', mood: 'analysis', min: 13, fx: { posterLabels: [['OBJECTIF : QUE LES CLIENTS RESTENT', .5, .4], ['BESOIN : RÉCUPÉRER LEURS DONNÉES', .5, .52], ['SOLUTION : EXPORT EN UN CLIC', .5, .64], ['TABLEAU 3D : AUCUN BESOIN', .5, .76]] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Un arbre d’opportunités. En haut, ce qu’on veut : que les clients restent. Dessous, ce dont ils ont besoin. Et seulement en bas, les solutions.', at: 1.6 },
    { k: 'say', who: 'KEVIN', side: 'r', text: 'Le tableau 3D n’est accroché à aucune branche.' }] },
  { img: '13', desc: 'Kevin lit ses notes d’appel ; le trio se penche vers lui', cam: 'push', mood: 'hope', min: 10, fx: { glint: [{ t: 5.0, x: .5, y: .4 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Madame Lemoine, la semaine dernière : « Je ne veux pas un plus joli tableau. Je veux mes chiffres dans mon tableur. »', at: 1.0 },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Voilà. Ça, c’est la voix du client. Pas un indice. Pas un salon.' }] },
  { img: '13b', desc: 'Le lendemain ; Kevin et Nadia raccrochent leurs téléphones, des notes partout', cam: 'panR', mood: 'comedy', min: 9, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'LE LENDEMAIN' }], sfx: [{ t: 0.6, type: 'beep', amp: 0.4 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Trois appels de plus. Trois fois l’export. Personne ne veut de 3D.', at: 1.6 },
    { k: 'say', who: 'NADIA', side: 'r', text: 'Un client m’a dit : « Je ne vais pas au salon de Francfort. Moi, je vais au bureau. »' }] },

  // ---------------- ACTE 3 : LE NON ----------------
  { img: '14', desc: 'L’ancien bureau vitré de Gérard, désormais celui de Daichi ; Sofia debout, l’arbre imprimé à la main', cam: 'push', mood: 'hero', min: 12, fx: { impact: [{ t: .9, text: 'NON.', x: .3, y: .3, size: 120, rot: -.05, sfx: 'bam', shake: 10, flash: .2 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Non.', at: 1.4 },
    { k: 'say', who: 'DAICHI', side: 'r', text: 'Pardon ?' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Non. Nous ne ferons pas le tableau 3D. Trois cents tickets. Cent douze demandes d’export. Zéro demande de 3D.' }] },
  { img: '15', desc: 'Daichi se renverse dans son fauteuil', cam: 'push', mood: 'tension', min: 12, fx: { glow: { u: .5, v: .45, r: .35, col: '255,60,60', pulse: .6, a: .2 } }, lines: [
    { k: 'say', who: 'DAICHI', side: 'r', text: 'Hegemon paie votre salaire, Sofia.', at: 1.0 },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Les clients paient celui de Hegemon.' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Je livre l’export en deux semaines. Si vous voulez une vitrine, montrez au salon des clients qui restent.' }] },
  { img: '16', desc: 'Daichi, sourire mince ; Sofia sort', cam: 'pull', mood: 'villain', min: 9, fx: { heartbeat: [4, 9] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'r', text: 'Vous avez dit non à Hegemon. Notez bien ce jour, Sofia.', at: 1.0 },
    { k: 'think', who: 'SOFIA', side: 'l', text: 'Mes mains tremblent. Mais je l’ai dit.', em: 'en refermant la porte' }] },
  { img: '17', desc: 'L’équipe accueille Sofia ; Yuki la serre dans ses bras', cam: 'pull', mood: 'hope', min: 9, fx: { gauge: { t: 1.0, from: 0.75, to: 0.85, ...G, ...TEAM }, sfx: [{ t: 0.3, type: 'applause', amp: 0.4 }] }, lines: [
    { k: 'say', who: 'JO', side: 'l', text: 'Première PO de l’histoire à dire non à quatre cents entreprises.', at: 1.0 },
    { k: 'say', who: 'YUKI', side: 'r', text: 'Marco aurait adoré voir ça.' }] },

  // ---------------- ACTE 4 : LA CHUTE ----------------
  { img: '18', desc: 'Le soir, Gérard (déchu : sans cravate, sans badge) traverse le couloir avec un carton', cam: 'panL', mood: 'doubt', min: 8, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'LE SOIR MÊME' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le soir même, Gérard vide son bureau. Il n’y a presque rien dedans.', at: 1.6 }] },
  { img: '19', desc: 'Gros plan dans le carton : un Gantt encadré, un stylo, une vieille plante morte', cam: 'push', mood: 'soft', min: 7, fx: { darken: .2, sfx: [{ t: .8, type: 'clunk', amp: .3 }] }, lines: [
    { k: 'think', who: 'GÉRARD', side: 'l', text: 'Trente ans de carrière. Un carton. Et un Gantt encadré.', at: 1.0 }] },
  { img: '20', desc: 'Deux développeurs se retournent sur son passage', cam: 'panR', mood: 'doubt', min: 7, fx: { sfx: [{ t: .4, type: 'murmur', amp: .5 }] }, lines: [
    { k: 'whisper', who: 'DÉV 1', pos: [0.06, 0.1], text: 'C’est lui qui faisait pleurer les stagiaires ?', at: 1.0 },
    { k: 'whisper', who: 'DÉV 2', pos: [0.54, 0.1], text: 'Laisse. Il ne fait plus peur à personne.' }] },
  { img: '20b', desc: 'L’ascenseur ; Kevin retient la porte pour Gérard et son carton', cam: 'push', mood: 'soft', min: 10, fx: { sfx: [{ t: .4, type: 'clunk', amp: .5 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Monsieur Bastion… Vous voulez que je vous aide à porter ?', at: 1.0 },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Pourquoi tu ferais ça, petit ? Après ce que je t’ai fait faire ?' },
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Parce que personne ne l’a fait pour moi, au début.' }] },

  // ---------------- ACTE 5 : SOUS LA PLUIE ----------------
  { img: '21', desc: 'La nuit, sous une pluie battante, Ren pousse la porte du toit', cam: 'push', mood: 'dark', min: 8, fx: { rain: .8, sfx: [{ t: 2.0, type: 'thunder', amp: 0.6 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Cette nuit-là, il pleut sur la Tour. Comme la nuit où Ren avait tout perdu.', at: 1.4 }] },
  { img: '22', desc: 'Gérard assis sur le muret, trempé, le carton à côté de lui', cam: 'pull', mood: 'dark', min: 10, fx: { rain: .8 }, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'Gérard.', at: 1.0 },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Takeda. Vous venez admirer la vue ? Elle est belle, d’en bas.', em: 'un rire amer' }] },
  { img: '23', desc: 'Ren lui tend un gobelet d’eau', cam: 'push', mood: 'soft', min: 8, fx: { rain: .8, ripples: { u: .5, v: .55, r: 60, flat: .35, per: 1.1, col: '200,220,255', a: .4, w: 2 } }, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'Tenez. De l’eau.', at: 1.0 },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'De l’eau…' }] },
  { img: '24', desc: 'Gérard rit, puis son rire se brise en sanglots', cam: 'push', mood: 'drama', min: 11, fx: { rain: .8, heartbeat: [5, 11] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Vous me rendez mon verre d’eau. Vous savez ce que c’est, l’humiliation, Takeda ? Moi, je le sais depuis ce matin.', at: 1.0 },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Je l’ai fait subir à tant de gens…', em: 'en pleurant' }] },
  { img: '25', desc: 'Ren s’assoit à côté de lui, sous la pluie', cam: 'pull', mood: 'soft', min: 11, fx: { rain: .8 }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Je sais. Je n’ai pas oublié.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'l', text: 'Mais ce soir, vous êtes juste un homme sous la pluie. Et personne ne devrait rester seul sous la pluie.' }] },
  { img: '26', desc: 'La jauge de Gérard réapparaît au-dessus de lui (0 → 3 %)', cam: 'up', mood: 'hope', min: 8, fx: { rain: .8, gauge: { t: 1.0, from: 0, to: 0.03, ...G, ...GER }, glow: { u: .5, v: .4, r: .3, col: '255,200,120', pulse: .5, a: .2 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Au-dessus de Gérard, une jauge réapparaît. Trois pour cent.', at: 2.4 }] },

  // ---------------- ACTE 6 : LE PROJET MONOLITHE ----------------
  { img: '27', desc: 'À l’abri sous l’auvent de la cage d’escalier ; Gérard essuie ses lunettes', cam: 'push', mood: 'tension', min: 10, fx: { rain: .4 }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Vous voulez savoir pourquoi ils m’ont fait revenir ? Ce n’était pas pour ma « connaissance du terrain ».', at: 1.0 },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'C’était pour avoir un coupable tout trouvé le jour où tout s’effondrerait.' }] },
  { img: '28', desc: 'Gérard sort de sa veste un dossier plié, l’hexagone sur la couverture', cam: 'push', mood: 'sting', min: 11, fx: { sfx: [{ t: 1.0, type: 'sting', amp: 0.7 }], glint: [{ t: .8, x: .5, y: .4 }], posterLabels: [['PROJET MONOLITHE – CONFIDENTIEL', 0.5, 0.3]] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Le Projet Monolithe. Prouver avec l’indice et ARGUS que la Tour est improductive.', at: 1.8 },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Puis la vendre en morceaux. Les bureaux à un fonds, les clients à un concurrent. Et les gens… à personne.' }] },
  { img: '29', desc: 'Gros plan Ren, stupéfait', cam: 'push', mood: 'drama', min: 10, fx: { heartbeat: [.5, 6] }, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'Le classement. ARGUS. Le plan d’accompagnement. Tout servait à fabriquer des preuves.', at: 1.0 },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Des chiffres qui accusent. Et un ancien tyran pour signer le rapport.' }] },
  { img: '30', desc: 'Ren regarde le dossier, puis Gérard', cam: 'push', mood: 'doubt', min: 9, fx: { tunnel: { t: .3, end: 9, max: .25 } }, lines: [
    { k: 'think', who: 'REN', side: 'l', text: 'Si Gérard témoigne, Hegemon tombe. Il suffit de l’utiliser.', at: 1.0 },
    { k: 'think', who: 'REN', side: 'l', text: 'Comme ils l’ont utilisé, lui.' }] },
  { img: '30b', desc: 'Gérard remet ses lunettes et regarde Ren en face', cam: 'push', mood: 'tension', min: 12, fx: { glint: [{ t: .8, x: .5, y: .32 }], sfx: [{ t: .8, type: 'glint', amp: .6 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Alors ? Vous allez vous servir de moi ? Je l’aurais fait, à votre place.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', text: 'Je sais. C’est pour ça que je ne le ferai pas.' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: '… Je ne comprends pas.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Je sais aussi.' }] },

  // ---------------- ACTE 7 : LE TABLEAU QUI DIT LA VÉRITÉ ----------------
  { img: '31', desc: 'Le lendemain, à l’aube, l’open space vide ; Ren amène Gérard devant le tableau Kanban de l’équipe', cam: 'panR', mood: 'soft', min: 9, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'LE LENDEMAIN — L’AUBE' }], sunbeams: { u: .85, v: 0, ang: .7, col: '255,210,180', a: .25 } }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Pourquoi vous m’amenez ici ?', at: 1.6 },
    { k: 'say', who: 'REN', side: 'r', text: 'Pour vous montrer ce que votre Gantt ne vous a jamais dit.' }] },
  { img: '32', desc: 'Gros plan sur le tableau ; une carte rouge, bloquée, dans la colonne « EN COURS »', cam: 'push', mood: 'analysis', min: 11, fx: { glow: { u: .5, v: .5, r: .1, col: '255,60,60', pulse: 1.0, a: .4 }, posterLabels: [['À FAIRE', .2, .15], ['EN COURS', .5, .15], ['TERMINÉ', .8, .15]] }, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'Votre Gantt racontait un plan. Ce tableau raconte ce qui se passe. Cette carte rouge est bloquée depuis hier : tout le monde le voit.', at: 1.0 },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Dans mon Gantt, on ne voyait les retards qu’à la fin. Quand il était trop tard pour avoir honte.' }] },
  { img: '33', desc: 'Gérard effleure la carte rouge, un drôle de sourire', cam: 'push', mood: 'hope', min: 8, fx: { glow: { u: .5, v: .4, r: .35, col: '255,230,190', pulse: .3, a: .25 } }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Un tableau qui dit la vérité à tout le monde en même temps… C’est terrifiant.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', text: 'Au début. Après, c’est reposant.' }] },

  // ---------------- ACTE 8 : LA DISPUTE ----------------
  { img: '34', desc: 'La salle de rétro ; toute l’équipe face à Ren', cam: 'pull', mood: 'tension', min: 7, fx: { heartbeat: [.3, 4] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Gérard m’a tout raconté. Le Projet Monolithe. Et je vais l’aider.', at: 1.0 }] },
  { img: '35', desc: 'Sofia se lève, furieuse', cam: { z0: 1.03, x0: 1, y0: .45, z1: 1.09, x1: 1, y1: .4 }, mood: 'drama', min: 10, fx: { impact: [{ t: .6, text: 'BAM !', x: .7, y: .65, size: 90, sfx: 'bam', shake: 10 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'L’aider ? Ren, il t’a détruit ! Il t’a fait craquer devant toute l’entreprise !', at: 1.0 },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Utilise ce qu’il sait, d’accord. Mais ne me demande pas de le plaindre.' }] },
  { img: '36', desc: 'Jo, bras croisés ; Yuki le regarde, inquiète', cam: 'panL', mood: 'drama', min: 8, fx: { heartbeat: [.4, 3.5], darken: .1 }, lines: [
    { k: 'say', who: 'JO', side: 'l', pos: [.03, .78], text: 'Moi, je dis : on prend ses preuves et on le laisse sous la pluie. Chacun son tour.', at: 1.0 },
    { k: 'say', who: 'YUKI', side: 'r', text: 'Jo…' }] },
  { img: '37', desc: 'Ren, calme, debout face à eux', cam: 'pull', mood: 'hero', min: 11, fx: { glow: { u: .5, v: .45, r: .3, col: '90,170,255', pulse: .6, a: .2 } }, lines: [
    { k: 'say', who: 'REN', side: 'l', pos: [.03, .76], text: 'Si je l’utilise comme une arme, je deviens Daichi. Un système qui se sert des gens, puis qui les jette.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'l', pos: [.03, .76], text: 'Je ne vous demande pas de lui pardonner. Je vous demande de ne pas devenir ce qui nous a fait mal.' }] },
  { img: '37b', desc: 'Yuki prend la parole, la voix hésitante ; Jo détourne les yeux', cam: 'push', mood: 'doubt', min: 9, fx: { heartbeat: [.3, 3] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', pos: [.03, .78], text: 'Moi, j’ai triché il y a deux mois. Vous m’avez laissé une chance. Pourquoi pas lui ?', at: 1.0 },
    { k: 'say', who: 'JO', side: 'r', pos: [.52, .78], text: 'Toi, tu ne m’as jamais fait passer trois nuits blanches pour un Gantt.' }] },
  { img: '38', desc: 'Nadia et Kevin, côte à côte', cam: 'push', mood: 'soft', min: 10, fx: { glow: { u: .5, v: .4, r: .35, col: '255,230,190', pulse: .3, a: .25 } }, lines: [
    { k: 'say', who: 'NADIA', side: 'r', pos: [.52, .78], text: 'Moi, je ne le connais pas, ce monsieur. Je vois juste quelqu’un qui est tout seul.', at: 1.0 },
    { k: 'say', who: 'KEVIN', side: 'l', pos: [.03, .78], text: 'Moi, je le connais. Il m’a fait couper la vidéo du PI Planning. Et on m’a pardonné, moi aussi.' }] },
  { img: '39', desc: 'Sofia sort de la salle', cam: 'pull', mood: 'drama', min: 9, fx: { gauge: { t: 1.0, from: 0.85, to: 0.7, ...G, ...TEAM }, sfx: [{ t: 0.4, type: 'clunk', amp: 0.5 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Tu nous demandes beaucoup, Ren.', at: 1.0, em: 'sans se retourner' },
    { k: 'think', who: 'REN', side: 'r', text: 'Elle a raison. Je leur demande beaucoup.' }] },

  // ---------------- ACTE 9 : L’EXPORT ----------------
  { img: '40', desc: 'Deux semaines plus tard ; l’équipe devant un écran de suivi', cam: 'push', mood: 'hope', min: 11, fx: { labels: [{ t: 0.4, x: 0.1, y: 0.07, text: 'DEUX SEMAINES PLUS TARD' }], sfx: [{ t: 0.5, type: 'fanfare', amp: 0.5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', pos: [.38, .04], text: 'Deux semaines plus tard, l’export en un clic est en ligne.', at: 1.8 },
    { k: 'say', who: 'YUKI', side: 'l', pos: [.03, .8], text: 'Quatre-vingts clients l’ont utilisé dès le premier jour.' },
    { k: 'say', who: 'SOFIA', side: 'r', pos: [.16, .82], text: 'Et plus un seul ticket sur l’export depuis.', em: 'un vrai sourire' }] },
  { img: '41', desc: 'Sofia croise le regard de Ren à travers l’open space ; un petit signe de tête', cam: 'pull', mood: 'soft', min: 7, fx: { glow: { u: .84, v: .4, r: .25, col: '120,190,255', pulse: .4, a: .25 }, sfx: [{ t: 1.2, type: 'glint', amp: .3 }] }, lines: [
    { k: 'think', who: 'SOFIA', side: 'l', pos: [.4, .05], text: 'Je n’ai toujours pas pardonné à Gérard. Mais je fais confiance à Ren.', at: 1.0 }] },
  { img: '41b', desc: 'Daichi au téléphone, dans son bureau vitré, les chiffres de l’export à l’écran', cam: 'push', mood: 'villain', min: 11, fx: { heartbeat: [7, 11] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Oui, Monsieur. Le tableau 3D ne sera pas prêt pour Francfort.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Non. Elle a dit non. Et les clients lui donnent raison.' },
    { k: 'think', who: 'DAICHI', side: 'l', text: 'Tu leur as appris à dire non, Ren. C’est plus dangereux que tout le reste.', em: 'il raccroche' }] },

  // ---------------- ACTE 10 : UNE JAUGE ET UN DOSSIER ----------------
  { img: '42', desc: 'La nuit, le sous-sol des archives ; Gérard, relégué, à un vieux bureau sous une ampoule ; il dessine trois colonnes sur une feuille', cam: 'pull', mood: 'night', min: 10, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'LES ARCHIVES — SOUS-SOL' }], glow: { u: .5, v: .2, r: .25, col: '255,230,160', flick: .2, a: .3 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Gérard a été relégué aux archives, au sous-sol. Ce soir-là, il fait une chose étrange.', at: 1.6 },
    { k: 'think', who: 'GÉRARD', side: 'l', text: 'Trois colonnes. Ce que j’ai fait. Ce que je peux réparer. Ce que je n’oserai jamais dire.' }] },
  { img: '42b', desc: 'Ren descend aux archives avec deux cafés ; Gérard lève les yeux', cam: 'panR', mood: 'soft', min: 8, fx: { glow: { u: .705, v: .22, r: .35, col: '255,210,150', pulse: .4, a: .3 }, sfx: [{ t: 1.0, type: 'clunk', amp: .3 }] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'On m’a dit que vous aviez déménagé.', at: 1.0 },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Au sous-sol. Avec les dossiers dont personne ne veut. On se comprend, eux et moi.' }] },
  { img: '42', desc: 'Gros plan sur la jauge de Gérard (3 → 4 %)', cam: { z0: 1.6, x0: 0.8, y0: 0.6, z1: 1.75, x1: 0.8, y1: 0.62 }, mood: 'hope', min: 7, fx: { gauge: { t: 1.0, from: 0.03, to: 0.04, ...G, ...GER } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'La jauge de Gérard remonte d’un point. Un seul.', at: 2.4 }] },
  { img: '44', desc: 'Le siège de Francfort, la nuit ; Marco seul devant son écran', cam: 'push', mood: 'tension', min: 10, fx: { labels: [{ t: 0.4, x: 0.8, y: 0.92, text: 'FRANCFORT — LA NUIT' }], scan: { a: .2 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Au même moment, à Francfort.', at: 1.8 },
    { k: 'think', who: 'MARCO', side: 'l', text: '« Accès à tout. » Projet Monolithe. Calendrier de cession par lots.' }] },
  { img: '45', desc: 'Gros plan Marco, le visage éclairé par l’écran, horrifié', cam: 'push', mood: 'sting', min: 9, fx: { sfx: [{ t: 0.5, type: 'sting', amp: 0.7 }], heartbeat: [.5, 9], tunnel: { t: .3, end: 9, max: .3 } }, lines: [
    { k: 'whisper', who: 'MARCO', pos: [0.06, 0.1], text: 'Ils vont vendre la Tour. Et l’équipe avec.', at: 1.0 },
    { k: 'think', who: 'MARCO', side: 'l', pos: [.54, .78], text: 'Et c’est moi qu’ils ont nommé pour signer la cession des équipes de test.' }] },
  { type: 'black', mood: 'silence', min: 6, fx: { nextEp: { t: .6, title: 'L’ALLIANCE' } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Prochain épisode : « L’alliance ».', at: 1.0 }] },
  { img: '47', desc: 'Post-générique : la salle serveurs ; Lina Cheng frappe à la porte, Jo ouvre', cam: 'push', mood: 'teaser', min: 12, fx: { labels: [{ t: 0.4, x: 0.09, y: 0.93, text: 'SALLE SERVEURS — CETTE NUIT' }], sfx: [{ t: 0.4, type: 'clunk', amp: 0.5 }], logo2: 10.0, fadeOut: 1.6 }, lines: [
    { k: 'say', who: 'LINA', side: 'l', pos: [.54, .8], text: 'Jo, c’est ça ? J’ai lu les entretiens de Nadia. Tous.', at: 1.6 },
    { k: 'say', who: 'JO', side: 'l', pos: [.03, .74], text: 'Et ?', em: 'méfiant' },
    { k: 'say', who: 'LINA', side: 'l', pos: [.54, .59], text: 'Et je crois que j’ai construit une arme. J’ai besoin de quelqu’un qui sait où sont les journaux.' }] },
];
