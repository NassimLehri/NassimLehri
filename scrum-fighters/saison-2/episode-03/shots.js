// SCRUM FIGHTERS — Saison 2, épisode 3 « Le coach » — découpage plan par plan (script : script-episode-03.md)
// img : numéro de l'illustration (images/NN_xxx.png). Réutilisées : 01 (S2E01 image 30, flashback), 10 (la Tour, carton titre),
// 36a / 36b (écran VS Ren / Daichi, fonds verts de S2E01 31a / 31b).
// Jauge de Ren : 78 % → 85 % (gemba, plan 21) → 72 % (départ de Marco, plan 46). Confiance de l'équipe : 95 % → 65 % (plan 46).
// Pratiques : gemba (lean), limites de travail en cours (Kanban), double diamant, trio produit et appel client (discovery).
// Répliques S2E03-001 et suivantes, dans l'ordre de voix-episode-03.csv. Généré à partir du script, effets choisis plan par plan.
window.EP_TITLE = 'Le coach';
window.SEASON_TITLE = 'L’EMPIRE HEGEMON';
window.HOLD = { calme: 2.0, dialogue: .8 };
const G = { x: 380, y: 640 };
const REN = { col: '#4ab0ff', label: 'MODE SÉRÉNITÉ' };
const TEAM = { col: '#ffc83a', label: 'CONFIANCE DE L’ÉQUIPE' };
const GER = { col: '#ff6b6b', label: 'JAUGE DE GÉRARD' };

window.SHOTS = [

  // ---------------- ACTE 1 : IL Y A DOUZE ANS ----------------
  { img: '01', desc: 'Deux jeunes Scrum Masters qui rient devant un tableau blanc', cam: 'still', mood: 'soft', min: 9, fx: { film: true, labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'IL Y A DOUZE ANS' }], sfx: [{ t: .1, type: 'glint', amp: .9 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Il y a douze ans. Une autre entreprise. Deux jeunes Scrum Masters inséparables.', at: 1.0 },
    { k: 'narr', who: 'NARRATEUR', text: 'Ils voulaient changer le monde du travail. En commençant par le leur.' }] },
  { img: '02', desc: 'Open space des années 2010, noir et blanc ; un manager hurle, le jeune Ren et le jeune Daichi devant lui', cam: 'push', mood: 'drama', min: 9, fx: { film: true, impact: [{ t: 1.0, text: 'BAM !', x: .3, y: .62, size: 90, rot: -.1, sfx: 'bam', shake: 10 }] }, lines: [
    { k: 'say', who: 'MANAGER', side: 'l', text: 'Le client veut tout pour vendredi ! Tout ! Je me fiche de votre « capacité » !', at: 1.4, em: 'hurlant' },
    { k: 'whisper', who: 'JEUNE DAICHI', pos: [0.06, 0.1], text: 'Ren… Laisse tomber. On ne gagnera pas contre lui.' },
    { k: 'say', who: 'JEUNE REN', side: 'r', text: 'Si on laisse tomber, l’équipe va s’effondrer.' },
    { k: 'say', who: 'MANAGER', side: 'l', text: 'Et si ça ne vous plaît pas, la porte est là !' }] },
  { img: '03', desc: 'Trois heures du matin, le jeune Ren seul à son bureau, entouré de post-its', cam: 'push', mood: 'night', min: 8, fx: { film: true, glow: { u: .5, v: .4, r: .25, col: '255,240,200', flick: .3, a: .25 }, labels: [{ t: 0.4, x: 0.6, y: 0.87, text: '3 H 07' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Alors Ren porte tout. Les nuits. Les urgences. Les colères.', at: 1.0 },
    { k: 'think', who: 'JEUNE REN', side: 'l', text: 'Encore une nuit. Juste une. Après, ça ira mieux.' }] },
  { img: '04', desc: 'Couloir ; le jeune Ren s’effondre, le jeune Daichi accourt', cam: { z0: 1.0, x0: 0.5, y0: 0.5, z1: 1.3, x1: 0.5, y1: 0.5 }, mood: 'drama', min: 6, fx: { film: true, wave: { t: .3, amp: 6 }, tunnel: { t: .2, end: 6, max: .5 }, impact: [{ t: .4, text: 'REN !', x: .62, y: .2, size: 110, rot: .06, sfx: 'impact', shake: 14, flash: .4 }], heartbeat: [.2, 5] }, lines: [
    { k: 'say', who: 'JEUNE DAICHI', side: 'l', text: 'Ren ! REN ! Appelez une ambulance !', at: 1.0, em: 'criant' }] },
  { img: '05', desc: 'Le jeune Daichi porte Ren sur son dos dans l’escalier, vers la lumière bleue des gyrophares', cam: 'down', mood: 'drama', min: 7, fx: { film: true, glow: { u: .5, v: .85, r: .4, col: '90,140,255', pulse: 1.2, a: .35 }, heartbeat: [.3, 7], speed: .15 }, lines: [
    { k: 'say', who: 'JEUNE DAICHI', side: 'l', text: 'Tiens bon. Je te tiens. Je ne te lâche pas.', at: 1.0, em: 'à bout de souffle' }] },
  { img: '06', desc: 'Sous la pluie, le jeune Daichi regarde partir l’ambulance ; à la fenêtre, le manager, indifférent', cam: 'pull', mood: 'dark', min: 10, fx: { film: true, rain: .7, sfx: [{ t: 3.0, type: 'thunder', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le lendemain, le projet a été livré. Sans Ren.', at: 1.0 },
    { k: 'narr', who: 'NARRATEUR', text: 'Personne, dans cette entreprise, n’a demandé de ses nouvelles.' }] },

  // ---------------- ACTE 2 : LA LEÇON DE DAICHI ----------------
  { img: '07', desc: 'Aujourd’hui, la nuit, le bureau de Ren ; Daichi debout à la fenêtre, Ren assis (couleur)', cam: 'panR', mood: 'night', min: 10, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'AUJOURD’HUI — LA NUIT' }], glow: { u: .5, v: .45, r: .25, col: '255,230,180', flick: .15, a: .2 } }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Ce jour-là, j’ai compris quelque chose. Toi, tu étais à l’hôpital. Moi, j’étais devant le bureau de ce type.', at: 1.6 },
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Il n’a même pas levé les yeux. Le système avait gagné. Comme toujours.' }] },
  { img: '08', desc: 'Gros plan Daichi, son reflet dans la vitre', cam: 'push', mood: 'villain', min: 8, fx: { glow: { u: .5, v: .5, r: .35, col: '255,60,60', pulse: .8, a: .2 }, glint: [{ t: .8, x: .45, y: .4 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'On ne change pas le système de l’extérieur, Ren. On en prend le volant.', at: 1.0 },
    { k: 'off', who: 'REN', text: 'Et une fois au volant, tu écrases qui ?' }] },
  { img: '09', desc: 'Ren se lève, face à lui', cam: 'up', mood: 'tension', min: 12, fx: { heartbeat: [9, 13] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Tu m’as porté jusqu’à l’ambulance. Je ne l’ai jamais oublié.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'l', text: 'Mais ce qui m’a sauvé, après, ce n’est pas un système. Ce sont des gens.' },
    { k: 'say', who: 'DAICHI', side: 'r', text: 'Des gens. Tu as toujours été le romantique de nous deux.', em: 'sourire triste' },
    { k: 'say', who: 'DAICHI', side: 'r', text: 'Moi, j’ai choisi de ne plus jamais être celui qui porte un ami dans un escalier.' }] },
  { img: '10', desc: 'Carton titre « LE COACH » sur la Tour', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'SAISON 2 — ÉPISODE 3 — LE COACH' } } },

  // ---------------- ACTE 3 : LE BOOTCAMP ----------------
  { img: '11', desc: 'Une affiche géante dans le hall', cam: 'up', mood: 'pompous', min: 9, fx: { sfx: [{ t: 0.3, type: 'fanfare', amp: 0.5 }], posterLabels: [['BOOTCAMP AGILE HEGEMON – OBLIGATOIRE', 0.5, 0.25], ['CERTIFICATION – EXAMEN – MINDSET SCORE', 0.5, 0.36]] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Lundi. Le Bootcamp Agile Hegemon devient obligatoire. Pour tout le monde.', at: 1.8 },
    { k: 'say', who: 'JO', side: 'l', text: 'Un examen pour prouver qu’on est agiles. On aura tout vu.' }] },
  { img: '12', desc: 'Une salle de formation, des rangées d’écrans ; Daichi au fond de la salle, bras croisés', cam: 'panL', mood: 'villain', min: 9, fx: { scan: { a: .2 }, sfx: [{ t: 0.3, type: 'beep', amp: 0.5 }], glint: [{ t: 1.0, x: .85, y: .3 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Quarante questions. Trente minutes. Le score sera affiché sur votre profil.', at: 1.0, em: 'voix de formateur' },
    { k: 'whisper', who: 'YUKI', pos: [0.06, 0.1], text: '« Affiché sur votre profil »… C’est un examen ou une étiquette ?' }] },
  { img: '12b', desc: 'Jo et Yuki côte à côte devant leurs écrans, effarés', cam: 'push', mood: 'comedy', min: 8, fx: { impact: [{ t: 4.0, text: '?!', x: .5, y: .2, size: 100, rot: .1, sfx: 'bam', shake: 5 }] }, lines: [
    { k: 'whisper', who: 'JO', pos: [0.06, 0.1], text: 'Question sept : « Qui décide dans une équipe auto-organisée ? » Réponse attendue : « le coach certifié ».', at: 1.0 },
    { k: 'whisper', who: 'YUKI', pos: [0.54, 0.1], text: 'C’est une blague ?' },
    { k: 'whisper', who: 'JO', pos: [0.06, 0.1], text: 'Non. C’est noté sur quarante.' }] },
  { img: '13', desc: 'Gros plan sur l’écran d’un QCM', cam: 'push', mood: 'analysis', min: 8, fx: { board: { t: .6, u0: .15, v0: .3, u1: .85, v1: .6, size: 26, text: 'Question 12 : Combien de minutes dure un daily ?   A) 10   B) 15   C) 20   D) Ça dépend de l’équipe' }, sfx: [{ t: 0.4, type: 'beep', amp: 0.4 }] }, lines: [
    { k: 'think', who: 'KEVIN', side: 'l', text: '« Ça dépend de l’équipe. » C’est la vraie réponse. Ça doit être un piège.', at: 3.0 }] },
  { img: '14', desc: 'Kevin, en sueur, clique ; le résultat s’affiche', cam: 'push', mood: 'sting', min: 7, fx: { posterLabels: [['KEVIN — 22 / 40 — STATUT : À ACCOMPAGNER', .5, .7]], sfx: [{ t: 1.0, type: 'alarm', amp: 0.4 }, { t: 1.1, type: 'sting', amp: 0.7 }], tunnel: { t: 1.0, end: 7, max: .35 } }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'À accompagner…', at: 2.2, em: 'tout bas' }] },
  { img: '14b', desc: 'L’écran des scores dans l’open space ; l’équipe devant', cam: 'panR', mood: 'comedy', min: 10, fx: { posterLabels: [['SOFIA – 39 / 40', 0.55, 0.4], ['YUKI – 31 / 40', 0.55, 0.51], ['JO – 27 / 40', 0.55, 0.62], ['KEVIN – 22 / 40', 0.55, 0.73]] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Sofia a eu trente-neuf ?', at: 2.6 },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'J’ai répondu ce qu’ils voulaient entendre. Pas ce que je pense.', em: 'gênée' },
    { k: 'say', who: 'REN', side: 'l', text: 'C’est exactement ce que ce test mesure.' }] },
  { img: '15', desc: 'Le couloir ; Kevin marche, voûté ; des collègues chuchotent sur son passage', cam: 'panL', mood: 'doubt', min: 8, fx: { sfx: [{ t: .2, type: 'murmur', amp: .5 }], heartbeat: [3, 8] }, lines: [
    { k: 'whisper', who: 'DÉV 2', pos: [0.06, 0.1], text: 'C’est lui, le « à accompagner » ?', at: 1.0 },
    { k: 'think', who: 'KEVIN', side: 'l', text: 'Hier, j’étais en CDI. Aujourd’hui, je suis une étiquette.' }] },
  { img: '16', desc: 'Gérard, l’écran des scores dans le dos, félicite un employé ; il croise Kevin', cam: 'push', mood: 'pompous', min: 9, fx: { sfx: [{ t: .4, type: 'applause', amp: .3 }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Trente-huit sur quarante ! Voilà un vrai profil agile !', at: 1.0 },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Courage, mon garçon. On repasse l’examen dans trois mois.', em: 'plus bas, gêné en voyant Kevin' }] },

  // ---------------- ACTE 4 : LE GEMBA ----------------
  { img: '17', desc: 'Ren rattrape Kevin devant l’ascenseur', cam: 'panR', mood: 'hope', min: 8, fx: { sfx: [{ t: .3, type: 'whoosh', amp: .5 }, { t: 2.4, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Kevin. Laisse ton ordinateur. Viens avec moi.', at: 1.0 },
    { k: 'say', who: 'KEVIN', side: 'r', text: 'Où ça ? Je dois réviser le Guide Scrum…' },
    { k: 'say', who: 'REN', side: 'l', text: 'On va voir le vrai travail.' }] },
  { img: '18', desc: 'Ren et Kevin, debout et discrets, au fond d’un plateau ; une autre équipe travaille devant un tableau', cam: 'pull', mood: 'analysis', min: 10, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'GEMBA — « LE LIEU RÉEL »' }], sunbeams: { u: .2, v: 0, ang: .5, col: '255,245,220', a: .2 } }, lines: [
    { k: 'whisper', who: 'REN', pos: [0.06, 0.1], text: 'Les Japonais appellent ça le gemba. L’endroit où le travail se fait vraiment.', at: 1.6 },
    { k: 'whisper', who: 'REN', pos: [0.54, 0.1], text: 'On ne pose pas de questions. On regarde. Dis-moi ce que tu vois.' }] },
  { img: '19', desc: 'Ce que voit Kevin : une développeuse qui attend, les bras croisés, devant un écran « en attente de validation »', cam: 'push', mood: 'analysis', min: 8, fx: { posterLabels: [['EN ATTENTE DE VALIDATION — 11 JOURS', .5, .3]] }, lines: [
    { k: 'whisper', who: 'KEVIN', pos: [0.06, 0.1], text: 'Elle… elle attend. Depuis qu’on est arrivés, elle n’a rien pu faire.', at: 1.6 },
    { k: 'whisper', who: 'KEVIN', pos: [0.54, 0.1], text: 'Son ticket est bloqué. Il attend une signature de Hegemon.' }] },
  { img: '20', desc: 'Un développeur qui ouvre un quatrième sujet, le tableau débordant de cartes « en cours »', cam: 'panR', mood: 'comedy', min: 7, fx: { posterLabels: [['EN COURS : 4', .5, .25]], impact: [{ t: 1.0, text: '+1 !', x: .7, y: .3, size: 80, rot: .1, sfx: 'bam', shake: 4 }] }, lines: [
    { k: 'whisper', who: 'KEVIN', pos: [0.06, 0.1], text: 'Et lui, il commence un nouveau sujet sans avoir fini les trois autres. Comme nous, avant le Kanban.', at: 1.6 }] },
  { img: '21', desc: 'Ren sourit, Kevin a les yeux qui brillent', cam: 'up', mood: 'hope', min: 11, fx: { gauge: { t: 1.0, from: 0.78, to: 0.85, ...G, ...REN }, glint: [{ t: .6, x: .6, y: .35 }] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'En dix minutes, tu as vu deux problèmes que le QCM ne verra jamais.', at: 2.4 },
    { k: 'say', who: 'REN', side: 'l', text: 'Un Scrum Master, ce n’est pas quelqu’un qui connaît les réponses. C’est quelqu’un qui sait regarder.' },
    { k: 'say', who: 'KEVIN', side: 'r', text: 'Alors je peux être « à accompagner »… et quand même voir des choses.', em: 'ému' }] },
  { img: '21b', desc: 'Kevin s’approche de la développeuse qui attend, carnet à la main ; Ren reste en retrait', cam: 'push', mood: 'soft', min: 9, fx: { glow: { u: .5, v: .4, r: .35, col: '255,230,190', pulse: .3, a: .25 } }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Excusez-moi… Depuis combien de temps votre ticket attend ? … Onze jours ? Pour une signature ?', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', text: 'Note-le, Kevin. Un jour, quelqu’un aura besoin de ce chiffre.' }] },

  // ---------------- ACTE 5 : LE DOUBLE DIAMANT ----------------
  { img: '22', desc: 'Une salle de réunion ; Sofia face à quatre nouveaux PO ; une feuille de route Hegemon sur l’écran', cam: 'panL', mood: 'calm', min: 9, fx: { posterLabels: [['FEUILLE DE ROUTE HEGEMON – T2 : 14 FONCTIONNALITÉS VALIDÉES', 0.5, 0.22]] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Hegemon vous donne quatorze fonctionnalités déjà décidées. Question : quel problème résolvent-elles ?', at: 1.6 },
    { k: 'say', who: 'NOUVEAU PO', side: 'r', text: 'Euh… Ce n’est pas écrit.', em: 'voix de Dév 1' }] },
  { img: '23', desc: 'Sofia dessine au tableau deux losanges côte à côte', cam: 'push', mood: 'analysis', min: 11, fx: { board: { t: .8, u0: .2, v0: .62, u1: .85, v1: .75, size: 24, text: 'LE PROBLÈME  ◇  LA SOLUTION  —  EXPLORER → CHOISIR' } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Le double diamant. D’abord, on ouvre : on va voir les clients, on écoute, on comprend leur problème.', at: 1.6 },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Ensuite, on choisit le bon problème. Et seulement après, on cherche des solutions.' }] },
  { img: '24', desc: 'Daichi apparaît dans l’encadrement de la porte, souriant', cam: 'push', mood: 'villain', min: 8, fx: { glow: { u: .5, v: .4, r: .3, col: '255,60,60', pulse: .8, a: .18 }, glint: [{ t: .5, x: .5, y: .35 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Charmant, Sofia. Vraiment.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Mais un peu lent. Chez Hegemon, les problèmes sont déjà choisis. Par ceux qui paient.' }] },
  { img: '25', desc: 'Sofia soutient son regard', cam: 'still', mood: 'hero', min: 6, fx: { glow: { u: .5, v: .45, r: .3, col: '90,220,140', pulse: .6, a: .18 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Ceux qui paient ne sont pas ceux qui utilisent. C’est toute la différence.', at: 1.0 }] },
  { img: '26', desc: 'Le soir, Sofia, Yuki et Kevin autour d’un téléphone en haut-parleur (le trio produit)', cam: 'panR', mood: 'calm', min: 11, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'LE SOIR — LE TRIO PRODUIT' }], sfx: [{ t: 0.5, type: 'beep', amp: 0.4 }, { t: 0.9, type: 'beep', amp: 0.4 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Bonsoir, madame Lemoine. On a dix minutes pour vous écouter. Pas pour vous vendre quelque chose.', at: 1.6 },
    { k: 'say', who: 'YUKI', side: 'r', text: 'Elle dit qu’elle n’utilise jamais le tableau de bord. Elle exporte tout dans un tableur.', em: 'elle note' },
    { k: 'say', who: 'KEVIN', side: 'l', text: 'La fonctionnalité numéro un de la feuille de route… c’est un tableau de bord.', em: 'à voix basse' }] },
  { img: '27', desc: 'Les trois se regardent, puis éclatent de rire', cam: 'pull', mood: 'comedy', min: 7, fx: { impact: [{ t: .3, text: 'HA HA HA !', x: .5, y: .2, size: 90, rot: -.05, sfx: 'bam', shake: 4 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'On appellera un client chaque semaine. Tous les trois. C’est notre nouveau rituel.', at: 1.2 }] },

  // ---------------- ACTE 6 : L’HÉSITATION DE MARCO ----------------
  { img: '28', desc: 'La nuit, le parking de la Tour ; Marco seul dans sa voiture, le téléphone allumé', cam: 'push', mood: 'night', min: 10, fx: { glow: { u: .5, v: .55, r: .18, col: '170,210,255', flick: .2, a: .3 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Pendant ce temps, Marco n’a toujours rien dit.', at: 1.0 },
    { k: 'think', who: 'MARCO', side: 'l', text: 'RTE Global. Un bureau à Francfort. Le salaire de deux vies de testeur.' }] },
  { img: '29', desc: 'Flash : Marco jeune, le jour où on lui a refusé une promotion (couleurs passées)', cam: 'still', mood: 'soft', min: 6, fx: { film: true, sfx: [{ t: 0.1, type: 'glint', amp: 0.6 }] }, lines: [
    { k: 'think', who: 'MARCO', side: 'l', text: 'Vingt ans à entendre « l’année prochaine, Marco ». Vingt ans.', at: 1.0 }] },
  { img: '30', desc: 'Le lendemain, la machine à café ; Jo tend un gobelet à Marco', cam: 'panR', mood: 'calm', min: 7, fx: { sfx: [{ t: .8, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'say', who: 'JO', side: 'l', text: 'T’as une tête de type qui ne dort plus. Je m’y connais.', at: 1.0 },
    { k: 'say', who: 'MARCO', side: 'r', text: 'Rien. Des histoires de vieux.', em: 'il évite son regard' }] },
  { img: '31', desc: 'Kevin, au loin, remarque l’hexagone noir sur une enveloppe dans la poche de Marco', cam: 'push', mood: 'tension', min: 6, fx: { glint: [{ t: .8, x: .7, y: .55 }], heartbeat: [2, 6] }, lines: [
    { k: 'think', who: 'KEVIN', side: 'l', text: 'Le logo de Hegemon… Pourquoi Marco a une lettre de Hegemon ?', at: 1.0 }] },
  { img: '31b', desc: 'Yuki montre son plan de tests à Marco, qui le parcourt sans vraiment le lire', cam: 'push', mood: 'doubt', min: 10, fx: { heartbeat: [.4, 3] }, lines: [
    { k: 'say', who: 'MARCO', side: 'r', text: 'Tes tests sont bons, petite. Meilleurs que les miens.', at: 1.0 },
    { k: 'say', who: 'YUKI', side: 'l', text: 'Ne dis pas ça. Tu parles comme quelqu’un qui s’en va.', em: 'inquiète' },
    { k: 'say', who: 'MARCO', side: 'r', text: 'Moi ? Où veux-tu que j’aille ?', em: 'un rire forcé' }] },
  { img: '32', desc: 'Marco face à la fenêtre, la Tour en contre-jour', cam: 'pull', mood: 'doubt', min: 10, fx: { sunbeams: { u: .5, v: 0, ang: .3, col: '255,210,150', a: .25 } }, lines: [
    { k: 'think', who: 'MARCO', side: 'l', text: 'Si je pars, l’équipe perd son testeur. Si je reste, je perds ma dernière chance.', at: 1.0 },
    { k: 'think', who: 'MARCO', side: 'l', text: 'Et personne ne me demandera jamais ce que je veux, moi.' }] },

  // ---------------- ACTE 7 : LE DUEL SUR LE TOIT ----------------
  { img: '33', desc: 'Le toit au crépuscule ; Daichi attend, accoudé au muret ; Ren arrive', cam: 'panR', mood: 'tension', min: 10, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'LE TOIT — AU CRÉPUSCULE' }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Tu connais l’histoire de la grenouille dans l’eau qui chauffe, Ren ?', at: 1.6 },
    { k: 'say', who: 'REN', side: 'r', text: 'Je connais surtout l’histoire du thermomètre qu’on frotte.' }] },
  { img: '34', desc: 'Daichi se retourne, sourire froid', cam: 'push', mood: 'villain', min: 10, fx: { glow: { u: .5, v: .45, r: .4, col: '255,50,50', pulse: .7, a: .25 } }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Ton équipe est dernière. Ton stagiaire est « à accompagner ». Et tu continues à parler de gens.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Hegemon a quatre cents entreprises. Tu ne peux pas aller faire ton gemba dans chacune.' }] },
  { img: '35', desc: 'Ren, calme ; aura bleue qui monte', cam: 'up', mood: 'hero', min: 10, fx: { glow: { u: .5, v: .5, r: .45, col: '90,170,255', pulse: .6, a: .3 }, speed: .15 }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Non. Mais chacune a des gens capables de regarder. Il suffit de leur en laisser le droit.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'l', text: 'Ton QCM ne mesure pas l’agilité, Daichi. Il mesure l’obéissance.' }] },
  { type: 'vs', left: '36a', right: '36b', labelL: 'REN TAKEDA', labelR: 'DAICHI MORI', top: 'CONFIANCE CONTRE OBÉISSANCE', mood: 'epic', min: 8, lines: [
    { k: 'off', who: 'DAICHI', text: 'L’obéissance, c’est ce qui permet aux grandes choses de tenir debout.', at: 2.2, y: 545 },
    { k: 'off', who: 'REN', text: 'Non. Ça, c’est la confiance.', y: 545 }] },
  { img: '37', desc: 'Les deux auras s’affrontent au-dessus du toit, le ciel se fend en bleu et en rouge', cam: 'up', mood: 'epic', min: 8, fx: { speed: .3, ripples: { u: .5, v: .4, r: 600, flat: .5, per: 1.6, col: '180,120,255', a: .3, w: 4 }, sfx: [{ t: 0.3, type: 'thunder', amp: 0.6 }], heartbeat: [3, 8] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Deux auras. Le même vocabulaire. Deux intentions opposées.', at: 1.0 }] },
  { img: '38', desc: 'Daichi s’éloigne vers la porte du toit, de dos', cam: 'pull', mood: 'villain', min: 9, fx: { glow: { u: .5, v: .45, r: .3, col: '255,60,60', pulse: .8, a: .2 }, sfx: [{ t: 1.8, type: 'clunk', amp: .5 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Tu crois qu’on gagne en ayant raison, Ren. On gagne en restant debout.', at: 1.0 },
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Demande à ton testeur ce qu’il en pense.', em: 'sans se retourner' }] },
  { img: '39', desc: 'Gros plan Ren, troublé', cam: 'push', mood: 'sting', min: 6, fx: { tunnel: { t: .3, end: 6, max: .3 }, sfx: [{ t: 1.4, type: 'sting', amp: 0.7 }] }, lines: [
    { k: 'think', who: 'REN', side: 'l', text: 'Mon testeur ? … Marco.', at: 1.0 }] },

  // ---------------- ACTE 8 : LA SIGNATURE ----------------
  { img: '40', desc: 'Le lendemain, le daily ; une place vide devant le tableau Kanban', cam: 'panR', mood: 'doubt', min: 8, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'LE LENDEMAIN — DAILY' }] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Quelqu’un a vu Marco ? Il n’est jamais en retard au daily.', at: 1.6 },
    { k: 'say', who: 'JO', side: 'r', text: 'Sa voiture n’est pas au parking.' }] },
  { img: '41', desc: 'Kevin hésite, puis parle', cam: 'push', mood: 'drama', min: 8, fx: { heartbeat: [3, 8] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Hier, j’ai vu une lettre de Hegemon dans sa poche. Avec l’hexagone.', at: 1.0 },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Une lettre ? … Non. Pas Marco.' }] },
  { img: '42', desc: 'Le siège Hegemon, un bureau blanc immense ; Marco, en costume neuf, face à un contrat ; Daichi lui tend un stylo', cam: 'pull', mood: 'villain', min: 11, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'SIÈGE DE HEGEMON' }], glint: [{ t: 1.2, x: .55, y: .5 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'r', text: 'Marco. Le poste que vous méritez depuis vingt ans.', at: 1.6 },
    { k: 'say', who: 'MARCO', side: 'l', text: 'Et l’équipe ? Qui fera les tests ?' },
    { k: 'say', who: 'DAICHI', side: 'r', text: 'Ce ne sera plus votre problème. Vous serez au-dessus de ça.', em: 'doucement' }] },
  { img: '43', desc: 'Gros plan, la main de Marco au-dessus du contrat, le stylo qui tremble', cam: { z0: 1.0, x0: 0.5, y0: 0.5, z1: 1.3, x1: 0.5, y1: 0.5 }, mood: 'tension', min: 8, fx: { heartbeat: [.3, 8], tunnel: { t: .3, end: 8, max: .3 } }, lines: [
    { k: 'think', who: 'MARCO', side: 'l', text: '« Au-dessus de ça. » Comme si l’équipe était un problème.', at: 1.0 }] },
  { img: '44', desc: 'La signature', cam: 'still', mood: 'silence', min: 5, fx: { impact: [{ t: 1.0, text: '…', x: .5, y: .3, size: 80, sfx: 'clunk', shake: 6, flash: .2 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Il signe.', at: 1.6 }] },
  { img: '45', desc: 'Ren reçoit un message sur son téléphone, dans le couloir', cam: 'push', mood: 'drama', min: 8, fx: { board: { t: .6, u0: .2, v0: .62, u1: .8, v1: .78, size: 24, text: 'Marco : Pardon, petit. Je n’ai pas eu le courage de vous le dire en face.' }, sfx: [{ t: 0.4, type: 'beep', amp: 0.6 }] }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Marco…', at: 3.5, em: 'tout bas' }] },
  { img: '46', desc: 'L’open space ; l’équipe devant le bureau vide de Marco', cam: 'panL', mood: 'drama', min: 11, fx: { gauge: { t: 1.0, from: 0.85, to: 0.72, ...G, ...REN }, heartbeat: [.5, 4] }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Il n’a même pas dit au revoir.', at: 1.0, em: 'la voix brisée' },
    { k: 'say', who: 'JO', side: 'r', text: 'Trente ans de métier. Et il part par un texto.' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Ce n’est pas lui qui est parti. C’est Hegemon qui l’a acheté. Comme le reste.' }] },
  { img: '47', desc: 'Gros plan, sur le bureau vide : le badge de l’équipe pilote de Marco, posé à côté d’une tasse', cam: 'push', mood: 'soft', min: 8, fx: { sunbeams: { u: .8, v: 0, ang: .6, col: '255,235,200', a: .2 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Sur le bureau, il a laissé une seule chose.', at: 1.0 },
    { k: 'narr', who: 'NARRATEUR', text: 'Son badge de l’équipe pilote.' }] },
  { img: '47b', desc: 'Le tableau Kanban ; Sofia retire l’aimant de Marco de la colonne « EN TEST »', cam: 'push', mood: 'soft', min: 8, fx: { gauge: { t: 1.0, from: 0.95, to: 0.65, ...G, ...TEAM } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'La colonne « En test » est vide.', at: 1.0 },
    { k: 'say', who: 'JO', side: 'r', text: 'Non. On la remplira à tour de rôle.' }] },
  { img: '48', desc: 'Kevin prend le badge et le regarde, puis regarde Ren', cam: 'up', mood: 'hope', min: 9, fx: { glint: [{ t: 1.0, x: .3, y: .55 }], sfx: [{ t: 1.0, type: 'glint', amp: .5 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Monsieur Takeda… Qui va tester, maintenant ?', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', text: 'Tout le monde. Ensemble. Comme Marco nous l’a appris.' }] },
  { img: '48b', desc: 'Gérard, derrière la vitre de son bureau, regarde le bureau vide de Marco', cam: 'push', mood: 'villain', min: 7, fx: { darken: .2, glint: [{ t: 1.4, x: .42, y: .3 }], sfx: [{ t: 1.4, type: 'sting', amp: .5 }] }, lines: [
    { k: 'think', who: 'GÉRARD', side: 'l', text: 'Ils l’ont acheté comme ils m’ont acheté. Il découvrira vite le prix.', at: 1.0 }] },
  { img: '49', desc: 'Ren seul sur le toit, la nuit, le badge de Marco dans la main', cam: 'pull', mood: 'night', min: 11, fx: { glow: { u: .5, v: .2, r: .3, col: '200,220,255', a: .15 } }, lines: [
    { k: 'think', who: 'REN', side: 'l', text: 'Daichi a raison sur un point. Il sait où frapper.', at: 1.0 },
    { k: 'think', who: 'REN', side: 'l', text: 'Mais il oublie une chose. Les gens qu’on achète ne restent jamais achetés.' }] },
  { type: 'black', mood: 'silence', min: 6, fx: { nextEp: { t: .6, title: 'ARGUS' } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Prochain épisode : « ARGUS ».', at: 1.0 }] },
  { img: '51', desc: 'Post-générique : un laboratoire blanc chez Hegemon ; Lina Cheng devant un mur de graphiques ; Monsieur H. de dos', cam: 'push', mood: 'teaser', min: 12, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'SIÈGE DE HEGEMON — LABORATOIRE' }], scan: { a: .25 }, glint: [{ t: 1.4, x: .3, y: .3 }], sfx: [{ t: 0.8, type: 'sting', amp: 0.7 }], logo2: 10.0, fadeOut: 1.6 }, lines: [
    { k: 'say', who: 'LINA', side: 'r', text: 'ARGUS est prêt. Il détectera le stress de chaque employé avant qu’il ne soit trop tard.', at: 1.6, em: 'posée' },
    { k: 'say', who: 'MONSIEUR H.', side: 'l', text: 'Admirable, docteur Cheng. Commencez par la Tour Monolithe.', em: 'très calme' },
    { k: 'say', who: 'LINA', side: 'r', text: 'Pourquoi celle-là ?' },
    { k: 'say', who: 'MONSIEUR H.', side: 'l', text: 'Parce que c’est là qu’ils croient encore être libres.' }] },
];
