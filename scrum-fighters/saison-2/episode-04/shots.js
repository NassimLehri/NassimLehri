// SCRUM FIGHTERS — Saison 2, épisode 4 « ARGUS » — découpage plan par plan (script : script-episode-04.md)
// img : numéro de l'illustration (images/NN_xxx.png). Réutilisées : 12 (la Tour, carton titre), 48 (Monsieur H., S2E01 image 33).
// Jauge de Ren : 72 % → 68 % (plan 16b). Confiance de l'équipe : 65 % → 75 % (plan 43).
// Pratiques : carte de la chaîne de valeur et délai client (lean), entretiens et verbatims (recherche utilisateurs).
// Répliques S2E04-001 et suivantes, dans l'ordre de voix-episode-04.csv. Généré à partir du script, effets choisis plan par plan.
window.EP_TITLE = 'ARGUS';
window.SEASON_TITLE = 'L’EMPIRE HEGEMON';
window.HOLD = { calme: 2.0, dialogue: .8 };
const G = { x: 380, y: 640 };
const REN = { col: '#4ab0ff', label: 'MODE SÉRÉNITÉ' };
const TEAM = { col: '#ffc83a', label: 'CONFIANCE DE L’ÉQUIPE' };
const GER = { col: '#ff6b6b', label: 'JAUGE DE GÉRARD' };

window.SHOTS = [

  // ---------------- ACTE 1 : LES SONDES ----------------
  { img: '01', desc: 'La salle serveurs, la nuit ; Jo devant un écran de trafic inconnu', cam: 'push', mood: 'night', min: 9, fx: { sfx: [{ t: 1.0, type: 'beep', amp: .2 }, { t: 3.5, type: 'beep', amp: .2 }], labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'SALLE SERVEURS — LA NUIT' }], scan: { a: .2 }, glow: { u: .5, v: .45, r: .35, col: '90,255,160', flick: .2, a: .2 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Trois semaines après le départ de Marco.', at: 1.6 },
    { k: 'think', who: 'JO', side: 'l', text: 'Ces sondes ne mesurent pas le réseau. Elles mesurent les gens.' }] },
  { img: '02', desc: 'Gros plan sur l’écran de Jo', cam: 'push', mood: 'tension', min: 8, fx: { sfx: [{ t: 0.6, type: 'beep', amp: 0.4 }, { t: 1.1, type: 'beep', amp: 0.4 }, { t: 1.6, type: 'beep', amp: 0.4 }], heartbeat: [4, 8], posterLabels: [['FRAPPES CLAVIER', 0.5, 0.3], ['MESSAGES : ANALYSE DU TON', 0.5, 0.41], ['PAUSE CAFÉ : 4 MIN 12', 0.5, 0.52]] }, lines: [
    { k: 'whisper', who: 'JO', pos: [0.06, 0.1], text: 'Même mes pauses café. Elles sont chronométrées.', at: 3.0 }] },
  { img: '03', desc: 'Jo, lampe torche à la main, suit un câble jusqu’à un boîtier noir à l’hexagone, au plafond', cam: 'up', mood: 'villain', min: 9, fx: { glow: { u: .5, v: .3, r: .12, col: '255,255,255', pulse: 1.4, a: .5 }, sfx: [{ t: 4.5, type: 'sting', amp: 0.7 }], glint: [{ t: 4.0, x: .5, y: .3 }], posterLabels: [['ARGUS', 0.5, 0.25]] }, lines: [
    { k: 'think', who: 'JO', side: 'l', text: 'Fabriqué par Hegemon. Nom de code…', at: 1.6 },
    { k: 'whisper', who: 'JO', pos: [0.06, 0.1], text: 'ARGUS.' }] },

  // ---------------- ACTE 2 : LA STAGIAIRE ----------------
  { img: '04', desc: 'Le hall le matin ; Nadia arrive, badge de stagiaire, chignon avec un crayon planté dedans', cam: 'panR', mood: 'comedy', min: 9, fx: { namecard: { t: .4, title: 'NADIA', sub: 'STAGIAIRE', col: '#e0b030', out: 5 }, sunbeams: { u: .2, v: 0, ang: .5, col: '255,245,220', a: .25 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Ce matin-là, une nouvelle stagiaire arrive à la Tour.', at: 1.6 },
    { k: 'say', who: 'NADIA', side: 'l', text: 'Bonjour ! Je suis Nadia, la stagiaire ! On m’a dit de demander Kevin ?', em: 'enjouée' }] },
  { img: '05', desc: 'Kevin, rouge et fier, devant Jo qui sourit en coin', cam: 'push', mood: 'comedy', min: 8, fx: { impact: [{ t: 1.0, text: 'MOI ?!', x: .3, y: .25, size: 90, rot: -.08, sfx: 'bam', shake: 5 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Moi ? On m’a confié une stagiaire ? À moi ?', at: 1.4 },
    { k: 'say', who: 'JO', side: 'r', text: 'Bienvenue au club des étiquettes, petit.' }] },
  { img: '06', desc: 'Nadia, le nez levé vers l’écran de classement ; Yuki à côté d’elle', cam: 'up', mood: 'calm', min: 8, fx: { sfx: [{ t: .5, type: 'whoosh', amp: .3 }], glow: { u: .5, v: .2, r: .3, col: '140,200,255', flick: .2, a: .2 } }, lines: [
    { k: 'say', who: 'NADIA', side: 'l', text: 'Pourquoi tout le monde regarde cet écran au lieu de se parler ?', at: 1.0 },
    { k: 'say', who: 'YUKI', side: 'r', text: 'Excellente question. Personne n’a la réponse.' }] },

  // ---------------- ACTE 3 : LE BOUCLIER ----------------
  { img: '07', desc: 'Salle du Codir ; Lina Cheng devant l’écran ; Hélène, Daichi, Gérard et Ren autour de la table', cam: 'pull', mood: 'pompous', min: 10, fx: { namecard: { t: .4, title: 'DR LINA CHENG', sub: 'DIRECTRICE DU BIEN-ÊTRE — HEGEMON', col: '#c0c8d0', out: 5 } }, lines: [
    { k: 'say', who: 'LINA', side: 'l', text: 'Je suis le docteur Lina Cheng. J’ai passé dix ans à soigner des burn-out.', at: 1.6 },
    { k: 'say', who: 'LINA', side: 'l', text: 'ARGUS les détecte avant qu’ils n’arrivent. C’est un bouclier.' }] },
  { img: '08', desc: 'L’écran : une carte de chaleur des étages de la Tour', cam: 'push', mood: 'analysis', min: 8, fx: { sfx: [{ t: .6, type: 'beep', amp: .3 }, { t: 1.2, type: 'beep', amp: .3 }, { t: 1.8, type: 'beep', amp: .3 }], scan: { a: .25 }, glow: { u: .5, v: .5, r: .45, col: '255,60,60', flick: .3, a: .25 }, posterLabels: [['ARGUS – INDICE DE STRESS PAR ÉTAGE', 0.5, 0.12]] }, lines: [
    { k: 'say', who: 'LINA', side: 'l', text: 'Rythme de frappe, heures de connexion, ton des messages. ARGUS voit la fatigue avant vous.', at: 1.6 }] },
  { img: '09', desc: 'Gros plan Ren', cam: 'push', mood: 'doubt', min: 8, fx: { heartbeat: [4, 8] }, lines: [
    { k: 'think', who: 'REN', side: 'l', text: 'Un bouclier anti-burn-out. Si on m’avait offert ça il y a douze ans…', at: 1.0 },
    { k: 'think', who: 'REN', side: 'l', text: 'Alors pourquoi j’ai froid dans le dos ?' }] },
  { img: '10', desc: 'Hélène se penche en avant ; Daichi sourit', cam: 'panR', mood: 'villain', min: 10, fx: { glint: [{ t: 6.5, x: .7, y: .35 }] }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Et qui verra ces données, docteur ?', at: 1.0 },
    { k: 'say', who: 'LINA', side: 'r', text: 'Les ressources humaines. Uniquement pour protéger les employés.' },
    { k: 'say', who: 'DAICHI', side: 'r', text: 'Évidemment.', em: 'sourire' }] },
  { img: '11', desc: 'Gérard prend des notes, mal à l’aise', cam: 'push', mood: 'doubt', min: 7, fx: { heartbeat: [.4, 3] }, lines: [
    { k: 'think', who: 'GÉRARD', side: 'l', text: '« Pour protéger. » J’ai dit cette phrase cent fois. Je n’y ai jamais cru.', at: 1.0 }] },
  { img: '11b', desc: 'Le couloir après la réunion ; Hélène marche à côté de Ren', cam: 'panL', mood: 'tension', min: 11, fx: { sunbeams: { u: .85, v: 0, ang: .9, col: '235,240,255', a: .25 }, sfx: [{ t: .4, type: 'whoosh', amp: .3 }] }, lines: [
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Vous avez froid dans le dos, vous aussi ?', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', text: 'Un outil qui mesure la peur finit toujours par la créer.' },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Je n’ai plus le pouvoir de l’arrêter, Ren. Seulement celui de regarder.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Alors regardez bien. On aura besoin d’un témoin.' }] },
  { img: '12', desc: 'Carton titre « ARGUS » sur la Tour', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'SAISON 2 — ÉPISODE 4 — ARGUS' } } },

  // ---------------- ACTE 4 : LES ALERTES ----------------
  { img: '13', desc: 'L’écran de Kevin, une fenêtre d’alerte', cam: 'push', mood: 'comedy', min: 7, fx: { sfx: [{ t: 0.5, type: 'alarm', amp: 0.4 }], glow: { u: .5, v: .5, r: .45, col: '255,60,60', flick: .3, a: .25 }, posterLabels: [['ARGUS – ALERTE : ENGAGEMENT FAIBLE – KEVIN', 0.5, 0.55]] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: '« Engagement faible » ? J’ai fait des heures supplémentaires toute la semaine !', at: 1.8 }] },
  { img: '14', desc: 'L’écran de Nadia, une autre alerte', cam: 'push', mood: 'comedy', min: 8, fx: { sfx: [{ t: 0.5, type: 'alarm', amp: 0.4 }], impact: [{ t: 2.0, text: '?!', x: .3, y: .3, size: 90, rot: .1, sfx: 'bam', shake: 5 }], posterLabels: [['ARGUS – RISQUE DE DÉPART : ÉLEVÉ – NADIA', 0.5, 0.55]] }, lines: [
    { k: 'say', who: 'NADIA', side: 'l', text: 'Risque de départ ? Je suis arrivée il y a trois jours !', at: 1.8 },
    { k: 'say', who: 'JO', side: 'r', text: 'Justement. T’as pas encore eu le temps de t’attacher.', em: 'pince-sans-rire' }] },
  { img: '15', desc: 'L’open space ; des fenêtres rouges s’ouvrent sur plusieurs écrans, les gens se lèvent, inquiets', cam: 'pull', mood: 'tension', min: 8, fx: { sfx: [{ t: 0.3, type: 'alarm', amp: 0.5 }, { t: 0.4, type: 'murmur', amp: 0.6 }, { t: 2.0, type: 'alarm', amp: 0.4 }], glow: { u: .5, v: .5, r: .45, col: '255,60,60', flick: .3, a: .25 }, ripples: { u: .5, v: .5, r: 700, flat: .4, per: 2.2, col: '255,80,80', a: .3, w: 4 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'En une semaine, deux cents alertes. Personne ne sait ce qu’elles déclenchent.', at: 1.6 }] },
  { img: '16', desc: 'Sofia rejoint Ren près de la fenêtre', cam: 'push', mood: 'doubt', min: 8, fx: { sfx: [{ t: .5, type: 'whoosh', amp: .3 }], sunbeams: { u: .9, v: .12, ang: 2.5, col: '255,230,180', a: .5 } }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Les gens n’osent plus faire de pause, Ren. Ils pensent qu’ARGUS compte.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', text: 'Il compte.' }] },
  { img: '16b', desc: 'L’écran de Ren, une alerte à son nom', cam: 'push', mood: 'drama', min: 12, fx: { gauge: { t: 1.0, from: 0.72, to: 0.68, ...G, ...REN }, sfx: [{ t: 0.5, type: 'alarm', amp: 0.4 }], heartbeat: [.5, 5], posterLabels: [['ARGUS – REN TAKEDA – STRESS : CRITIQUE – SUIVI RECOMMANDÉ', 0.5, 0.5]] }, lines: [
    { k: 'think', who: 'REN', side: 'r', text: 'Stress critique. Pour une fois, il a raison.', at: 2.6 },
    { k: 'think', who: 'REN', side: 'r', text: 'Mais il ne sait pas pourquoi. Il ne sait jamais pourquoi.' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Toi aussi ?', em: 'par-dessus son épaule' },
    { k: 'say', who: 'REN', side: 'r', text: 'Moi surtout. J’ai un passé chargé.', em: 'un demi-sourire' }] },

  // ---------------- ACTE 5 : LA CARTE DE LA CHAÎNE DE VALEUR ----------------
  { img: '17', desc: 'La salle de rétro ; Kevin ouvre son carnet devant l’équipe', cam: 'panR', mood: 'analysis', min: 8, fx: { scan: { a: .2 }, sfx: [{ t: .8, type: 'whoosh', amp: .3 }] }, lines: [
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Vous vous souvenez de la développeuse qui attendait une signature ? J’ai suivi dix demandes comme la sienne.', at: 1.0 }] },
  { img: '18', desc: 'Sofia dessine au tableau des cases et des flèches', cam: 'push', mood: 'analysis', min: 12, fx: { glint: [{ t: 1.5, x: .42, y: .45 }], posterLabels: [['TRAVAIL : 2 JOURS', .25, .45], ['ATTENTE : 19 JOURS', .7, .45], ['VALIDATION HEGEMON', .5, .58], ['COMITÉ HEGEMON', .5, .68], ['SIGNATURE HEGEMON', .5, .78]], sfx: [{ t: 5.0, type: 'sting', amp: 0.5 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Une carte de la chaîne de valeur. Chaque case, c’est du travail. Chaque flèche, c’est de l’attente.', at: 1.6 },
    { k: 'say', who: 'KEVIN', side: 'r', text: 'Deux jours de travail. Dix-neuf jours d’attente. Validation, comité, signature. Tout chez Hegemon.' }] },
  { img: '19', desc: 'Yuki, bras croisés, et Ren devant le tableau', cam: 'push', mood: 'analysis', min: 8, fx: { sfx: [{ t: .6, type: 'whoosh', amp: .3 }], scan: { a: .2 } }, lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Donc on n’est pas lents. On attend.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'r', text: 'Et ARGUS mesure les gens, alors que le problème, c’est le flux.' }] },
  { img: '20', desc: 'Jo, adossé au mur, sombre', cam: 'push', mood: 'doubt', min: 7, fx: { darken: .2, heartbeat: [.5, 3] }, lines: [
    { k: 'say', who: 'JO', side: 'l', text: 'Leurs sondes voient chaque frappe. Mais pas une seule des dix-neuf journées d’attente.', at: 1.0 }] },
  { img: '20b', desc: 'Toute l’équipe devant la carte, Ren au centre', cam: 'pull', mood: 'hope', min: 12, fx: { glint: [{ t: 2.0, x: .38, y: .3 }], sunbeams: { u: .8, v: 0, ang: .6, col: '255,235,200', a: .2 } }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Qu’est-ce qu’on peut changer nous-mêmes, sans attendre Hegemon ?', at: 1.0 },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Regrouper les validations. Une seule demande par semaine au lieu de dix.' },
    { k: 'say', who: 'KEVIN', side: 'l', text: 'Et livrer en petits morceaux. Un petit morceau, ça se valide plus vite.' },
    { k: 'say', who: 'YUKI', side: 'r', text: 'On essaie un sprint. Et on mesure le délai client, pas les frappes au clavier.' }] },

  // ---------------- ACTE 6 : LES ENTRETIENS DE NADIA ----------------
  { img: '21', desc: 'Nadia et Sofia à la machine à café', cam: 'panR', mood: 'calm', min: 8, fx: { sunbeams: { u: .85, v: 0, ang: .9, col: '255,245,225', a: .25 }, sfx: [{ t: .6, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'say', who: 'NADIA', side: 'l', text: 'Sofia, comment on sait ce que les gens ressentent, vraiment ?', at: 1.0 },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'On leur demande. En les écoutant, pas en les mesurant.' }] },
  { img: '22', desc: 'La cafétéria ; Nadia, carnet ouvert, face à une employée fatiguée', cam: 'push', mood: 'soft', min: 9, fx: { darken: .15, sfx: [{ t: .3, type: 'murmur', amp: .4 }], labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'ENTRETIEN 1 / 5' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Nadia prend son carnet. Elle choisit cinq personnes notées « à risque » par ARGUS.', at: 1.6 },
    { k: 'say', who: 'NADIA', side: 'l', text: 'Je ne suis pas des RH. Je veux juste comprendre. Qu’est-ce qui vous fatigue le plus ?' }] },
  { img: '22b', desc: 'Un autre employé, la cravate desserrée, répond à Nadia', cam: 'push', mood: 'soft', min: 9, fx: { darken: .12, sfx: [{ t: .3, type: 'murmur', amp: .35 }], labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'ENTRETIEN 3 / 5' }] }, lines: [
    { k: 'say', who: 'EMPLOYÉ', side: 'l', text: 'Ce qui me fatigue ? Refaire trois fois le même dossier parce que personne ne sait qui doit signer.', at: 1.4, em: 'las' },
    { k: 'say', who: 'NADIA', side: 'r', text: 'Merci. Je peux noter vos mots exacts ?' }] },
  { img: '23', desc: 'Trois visages d’employés en médaillons, des citations s’affichent', cam: 'still', mood: 'soft', min: 11, fx: { glint: [{ t: 1.0, x: .2, y: .4 }, { t: 3.0, x: .5, y: .4 }, { t: 5.0, x: .8, y: .4 }], posterLabels: [['« Attendre des validations pendant des semaines. »', .5, .52], ['« Ne pas savoir ce que deviennent mes données. »', .5, .64], ['« Me sentir surveillé. »', .5, .76]] }, lines: [
    { k: 'think', who: 'NADIA', side: 'l', text: 'Cinq personnes. Cinq fois la même réponse. Ce n’est pas le travail qui les épuise.', at: 2.4 },
    { k: 'think', who: 'NADIA', side: 'l', text: 'C’est d’attendre. Et d’être regardés.' }] },
  { img: '24', desc: 'Le couloir ; Nadia tend son carnet à Lina Cheng', cam: 'panL', mood: 'tension', min: 10, fx: { heartbeat: [.3, 3], sfx: [{ t: 1.2, type: 'sting', amp: .4 }] }, lines: [
    { k: 'say', who: 'NADIA', side: 'l', text: 'Docteur Cheng ? J’ai parlé aux gens qu’ARGUS a classés. Ils ne disent pas ce que disent vos graphiques.', at: 1.0 },
    { k: 'say', who: 'LINA', side: 'r', text: 'Cinq entretiens contre dix mille points de données, mademoiselle ?', em: 'froide' },
    { k: 'say', who: 'NADIA', side: 'l', text: 'Oui. Mais eux, ils m’ont répondu.' }] },
  { img: '25', desc: 'Gros plan Lina, seule, le carnet de Nadia entre les mains', cam: 'push', mood: 'doubt', min: 8, fx: { heartbeat: [2, 8] }, lines: [
    { k: 'think', who: 'LINA', side: 'l', text: '« Ne pas savoir ce que deviennent mes données. »', at: 1.0 },
    { k: 'think', who: 'LINA', side: 'l', text: 'Moi non plus, je ne le sais pas vraiment.' }] },

  // ---------------- ACTE 7 : LA LISTE ----------------
  { img: '26', desc: 'La nuit, la salle serveurs ; Jo découvre un export d’ARGUS', cam: 'push', mood: 'sting', min: 7, fx: { sfx: [{ t: 1.0, type: 'sting', amp: 0.7 }], glow: { u: .5, v: .5, r: .45, col: '255,60,60', flick: .3, a: .25 }, posterLabels: [['EXPORT RH – PLAN DE RÉDUCTION – CANDIDATS', 0.7, 0.42]] }, lines: [
    { k: 'think', who: 'JO', side: 'l', text: 'Ce n’est pas un bouclier. C’est une liste.', at: 1.8 }] },
  { img: '27', desc: 'Gros plan sur la liste', cam: 'push', mood: 'drama', min: 8, fx: { tunnel: { t: .3, end: 8, max: .3 }, heartbeat: [.5, 8], posterLabels: [['NADIA – RISQUE DE DÉPART – PRIORITÉ 1', 0.5, 0.4], ['KEVIN – ENGAGEMENT FAIBLE – PRIORITÉ 2', 0.5, 0.51]] }, lines: [
    { k: 'whisper', who: 'JO', pos: [0.06, 0.1], text: 'Kevin. Nadia. Ils choisissent qui licencier avec ça.', at: 2.0 }] },
  { img: '28', desc: 'Jo, son contrat de travail sur le bureau, une clause surlignée', cam: 'down', mood: 'doubt', min: 10, fx: { heartbeat: [1, 6], glow: { u: .5, v: .35, r: .2, col: '255,240,120', pulse: .8, a: .3 }, posterLabels: [['ARTICLE 14 : CONFIDENTIALITÉ', 0.4, 0.78]] }, lines: [
    { k: 'think', who: 'JO', side: 'l', text: 'Si je sors ces fichiers, je viole mon contrat. Douze ans de maison, et la porte.', at: 1.8 },
    { k: 'think', who: 'JO', side: 'l', text: 'Si je ne dis rien, ce sont eux qui prennent la porte.' }] },
  { img: '29', desc: 'L’aube ; Ren entre dans la salle serveurs avec deux cafés', cam: 'panR', mood: 'soft', min: 11, fx: { sfx: [{ t: .4, type: 'clunk', amp: .3 }], labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'L’AUBE' }], sunbeams: { u: .2, v: 0, ang: .4, col: '255,200,150', a: .3 } }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Tu n’as pas dormi.', at: 1.6 },
    { k: 'say', who: 'JO', side: 'r', text: 'Je suis admin de nuit, Ren. Je ne dors jamais.' },
    { k: 'say', who: 'JO', side: 'r', text: 'Mais d’habitude, c’est parce que je surveille les serveurs. Pas parce que les serveurs surveillent les gens.' }] },
  { img: '30', desc: 'Ren s’assoit à côté de Jo, face à l’écran', cam: 'push', mood: 'hope', min: 11, fx: { sfx: [{ t: .8, type: 'beep', amp: .15 }, { t: 4.0, type: 'beep', amp: .15 }], glow: { u: .6, v: .4, r: .3, col: '170,210,255', pulse: .5, a: .3 } }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Ne fais rien seul. Cette fois, on décide ensemble.', at: 1.0 },
    { k: 'say', who: 'JO', side: 'r', text: 'Ensemble, on se fait virer à six au lieu d’un.' },
    { k: 'say', who: 'REN', side: 'l', text: 'Alors on trouvera un moyen légal. Mais tu ne portes pas ça seul.' }] },

  // ---------------- ACTE 8 : AILLEURS ----------------
  { img: '31', desc: 'Le siège européen de Hegemon, un plateau blanc et vide ; Marco seul à un immense bureau', cam: 'pull', mood: 'doubt', min: 10, fx: { sunbeams: { u: .9, v: 0, ang: 1.1, col: '235,245,255', a: .3 }, sfx: [{ t: .5, type: 'whoosh', amp: .3 }], labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'FRANCFORT — SIÈGE EUROPÉEN DE HEGEMON' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'À Francfort, au siège européen de Hegemon.', at: 1.6 },
    { k: 'say', who: 'EMPLOYÉ HEGEMON', side: 'l', text: 'Bonjour, RTE Global.', em: 'en passant' },
    { k: 'think', who: 'MARCO', side: 'r', text: 'Trois semaines. Personne ne m’a appelé par mon prénom.' }] },
  { img: '32', desc: 'Marco regarde une photo de l’équipe sur son téléphone', cam: 'push', mood: 'soft', min: 7, fx: { heartbeat: [1, 4], glow: { u: .5, v: .55, r: .25, col: '210,235,255', pulse: .3, a: .3 } }, lines: [
    { k: 'think', who: 'MARCO', side: 'l', text: 'Le daily doit commencer, là-bas. Qui teste, maintenant ?', at: 1.0 }] },
  { img: '32b', desc: 'Daichi entre dans le bureau de Marco, les mains dans les poches', cam: 'panL', mood: 'villain', min: 11, fx: { glint: [{ t: 5.0, x: .4, y: .35 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Alors, Marco ? Ce nouveau bureau ?', at: 1.0 },
    { k: 'say', who: 'MARCO', side: 'r', text: 'Grand. Très grand.' },
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Vous avez accès à tout, maintenant. Profitez-en.' },
    { k: 'think', who: 'MARCO', side: 'r', text: 'Accès à tout… Même aux dossiers qu’on ne m’a jamais montrés ?', em: 'après son départ' }] },
  { img: '33', desc: 'Le soir, Gérard seul devant ARGUS dans son bureau vitré', cam: 'push', mood: 'night', min: 8, fx: { glow: { u: .3, v: .45, r: .3, col: '140,200,255', flick: .2, a: .25 }, sfx: [{ t: .8, type: 'beep', amp: .3 }], labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'LE SOIR' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Ce soir-là, Gérard fait une chose qu’il n’a jamais faite. Il cherche son propre nom.', at: 1.0 }] },
  { img: '34', desc: 'Gros plan sur l’écran', cam: 'push', mood: 'sting', min: 7, fx: { sfx: [{ t: 0.8, type: 'sting', amp: 0.8 }], glow: { u: .5, v: .5, r: .45, col: '255,60,60', flick: .3, a: .25 }, heartbeat: [1, 7], posterLabels: [['BASTION G. – OBSOLESCENCE PRÉVUE : T3', 0.5, 0.45]] }, lines: [
    { k: 'whisper', who: 'GÉRARD', pos: [0.06, 0.1], text: 'Obsolescence… prévue.', at: 2.2 }] },
  { img: '35', desc: 'Les mains de Gérard tremblent au-dessus du clavier', cam: { z0: 1.0, x0: 0.5, y0: 0.5, z1: 1.3, x1: 0.5, y1: 0.5 }, mood: 'drama', min: 10, fx: { heartbeat: [.3, 10], tunnel: { t: .3, end: 10, max: .4 } }, lines: [
    { k: 'think', who: 'GÉRARD', side: 'l', text: 'J’ai servi le système trente ans. Et le système a déjà fixé ma date de péremption.', at: 1.0 },
    { k: 'think', who: 'GÉRARD', side: 'l', text: 'C’est donc ça qu’ils ont ressenti. Tous ceux que j’ai écrasés.' }] },
  { img: '36', desc: 'Daichi passe derrière la vitre, voit Gérard et sourit sans s’arrêter', cam: 'panR', mood: 'villain', min: 7, fx: { glint: [{ t: .6, x: .6, y: .35 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Bonsoir, Gérard. Ne restez pas trop tard. ARGUS n’aime pas ça.', at: 1.0, em: 'à travers la porte' }] },
  { img: '36b', desc: 'Gérard seul dans l’ascenseur, son reflet dans les portes métalliques', cam: 'push', mood: 'doubt', min: 8, fx: { darken: .2, sfx: [{ t: .3, type: 'clunk', amp: .5 }] }, lines: [
    { k: 'think', who: 'GÉRARD', side: 'l', text: 'Le troisième trimestre. Dans trois mois. « Il ne tiendra pas trois mois. » C’est moi qui disais ça de Takeda.', at: 1.0 }] },

  // ---------------- ACTE 9 : LE PLAN D’ACCOMPAGNEMENT ----------------
  { img: '37', desc: 'La grande salle de réunion, comble ; Daichi devant un écran', cam: 'pull', mood: 'villain', min: 11, fx: { glow: { u: .3, v: .3, r: .25, col: '220,235,255', pulse: .4, a: .25 }, sfx: [{ t: 0.3, type: 'murmur', amp: 0.4 }], posterLabels: [['PLAN D’ACCOMPAGNEMENT ARGUS', 0.31, 0.3]] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Grâce à ARGUS, nous savons qui souffre. Nous allons accompagner ces personnes…', at: 1.8 },
    { k: 'say', who: 'DAICHI', side: 'l', text: '…vers d’autres horizons.', em: 'sourire' }] },
  { img: '38', desc: 'Nadia se lève au milieu de la salle, le carnet à la main', cam: 'up', mood: 'hero', min: 9, fx: { speed: .35, sfx: [{ t: .2, type: 'murmur', amp: .5 }] }, lines: [
    { k: 'say', who: 'NADIA', side: 'l', text: 'Excusez-moi, je suis stagiaire. J’ai une question naïve.', at: 1.0 },
    { k: 'say', who: 'NADIA', side: 'l', text: 'Est-ce que quelqu’un a demandé aux personnes concernées ce qu’elles voulaient ?' }] },
  { img: '39', desc: 'Daichi, sourire inchangé, le silence de la salle', cam: 'push', mood: 'silence', min: 6, fx: { heartbeat: [1, 5], glow: { u: .5, v: .45, r: .3, col: '255,60,60', pulse: .8, a: .2 }, tunnel: { t: .2, end: 3, max: .3 } }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Les données parlent pour elles, mademoiselle.', at: 1.0 }] },
  { img: '40', desc: 'Ren se lève, la carte de la chaîne de valeur imprimée à la main', cam: 'up', mood: 'hero', min: 11, fx: { speed: .4, sfx: [{ t: .4, type: 'bam', amp: .6 }], glow: { u: .5, v: .45, r: .35, col: '90,170,255', pulse: .6, a: .25 } }, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Les données disent aussi que nos équipes passent dix-neuf jours sur vingt et un à attendre des validations Hegemon.', at: 1.0 },
    { k: 'say', who: 'REN', side: 'l', text: 'Ce n’est pas le stress des gens qu’il faut soigner. C’est votre chaîne de validations.' }] },
  { img: '41', desc: 'Lina, au bout de la rangée, regarde tour à tour Ren et Nadia', cam: 'push', mood: 'doubt', min: 7, fx: { glint: [{ t: 1.2, x: .5, y: .3 }], sfx: [{ t: 1.2, type: 'glint', amp: .4 }] }, lines: [
    { k: 'think', who: 'LINA', side: 'l', text: 'Dix-neuf jours d’attente. Ce n’était dans aucun de mes modèles.', at: 1.0 }] },
  { img: '42', desc: 'Daichi ferme son ordinateur', cam: 'push', mood: 'villain', min: 7, fx: { impact: [{ t: .3, text: 'CLAC', x: .6, y: .7, size: 70, sfx: 'clunk', shake: 4 }] }, lines: [
    { k: 'say', who: 'DAICHI', side: 'l', text: 'Merci, Ren. Toujours le sens du spectacle. Le plan d’accompagnement commence lundi.', at: 1.0 }] },
  { img: '42b', desc: 'Le couloir ; Lina rattrape Nadia', cam: 'panR', mood: 'soft', min: 9, fx: { sunbeams: { u: .9, v: 0, ang: 1.0, col: '240,245,255', a: .25 }, sfx: [{ t: .4, type: 'whoosh', amp: .4 }] }, lines: [
    { k: 'say', who: 'LINA', side: 'l', text: 'Mademoiselle. Vos cinq entretiens… Vous pourriez en faire cinq de plus ?', at: 1.0 },
    { k: 'say', who: 'NADIA', side: 'r', text: 'Pour vous ?', em: 'surprise' },
    { k: 'say', who: 'LINA', side: 'l', text: 'Pour moi.', em: 'après un temps' }] },

  // ---------------- ACTE 10 : LA NUIT ----------------
  { img: '43c', desc: 'Gros plan : la main de Jo lève la clé USB, la nuit sur le toit', cam: 'push', mood: 'night', min: 6, fx: { glint: [{ t: .6, x: .33, y: .6 }], heartbeat: [1.2, 5], sfx: [{ t: .3, type: 'whoosh', amp: .3 }] }, lines: [
    { k: 'say', who: 'JO', side: 'l', text: 'J’ai les preuves. Mais je ne peux pas m’en servir sans tout perdre.', at: 1.0 }] },
  { img: '43', desc: 'La nuit sur le toit ; Jo montre une clé USB à l’équipe', cam: 'pull', mood: 'night', min: 11, fx: { gauge: { t: 1.0, from: 0.65, to: 0.75, ...G, ...TEAM }, glint: [{ t: .8, x: .5, y: .45 }] }, lines: [
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Alors on attend le bon moment. Et on reste ensemble.', at: 1.0 },
    { k: 'say', who: 'YUKI', side: 'l', text: 'Ensemble. Même ceux qui ne sont plus là.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Ils ont un œil qui voit tout. Nous, on a des gens qui se parlent. On verra lequel tient le plus longtemps.' }] },
  { img: '44', desc: 'Kevin et Nadia, assis sur le muret', cam: 'push', mood: 'soft', min: 9, fx: { sfx: [{ t: .6, type: 'whoosh', amp: .2 }], sunbeams: { u: .1, v: .1, ang: .6, col: '255,215,160', a: .5 } }, lines: [
    { k: 'say', who: 'NADIA', side: 'l', text: 'Kevin… On est tous les deux sur la liste.', at: 1.0 },
    { k: 'say', who: 'KEVIN', side: 'r', text: 'Alors on fera nos entretiens à deux. Les étiquettes, ça se décolle.' }] },
  { img: '45', desc: 'Le bureau de Lina, la nuit ; sur l’écran, le stress de toute la Tour qui monte en flèche', cam: 'push', mood: 'doubt', min: 10, fx: { sfx: [{ t: 1.0, type: 'riser', amp: .4 }], scan: { a: .2 }, glow: { u: .5, v: .5, r: .45, col: '255,60,60', flick: .3, a: .25 }, posterLabels: [['INDICE DE STRESS – TOUR MONOLITHE', 0.3, 0.78], ['RACHAT', 0.3, 0.88]] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Cette nuit-là, Lina Cheng reste seule avec ses graphiques.', at: 2.0 },
    { k: 'think', who: 'LINA', side: 'l', text: 'Le stress de toute la Tour… Il monte depuis le rachat. Depuis nous.' }] },
  { img: '46', desc: 'Gros plan, la main de Lina qui referme son ordinateur', cam: 'still', mood: 'silence', min: 6, fx: { sfx: [{ t: 1.0, type: 'clunk', amp: .5 }], darken: .2 }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Et pour la première fois, c’est elle qui ferme l’ordinateur la première.', at: 1.0 }] },
  { type: 'black', mood: 'silence', min: 6, fx: { nextEp: { t: .6, title: 'LE GARDIEN DU GANTT' } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Prochain épisode : « Le gardien du Gantt ».', at: 1.0 }] },
  { img: '48', desc: 'Post-générique au siège Hegemon ; Monsieur H. devant son mur d’écrans', cam: 'push', mood: 'teaser', min: 12, fx: { labels: [{ t: 0.4, x: 0.6, y: 0.87, text: 'SIÈGE DE HEGEMON — CETTE NUIT' }], glint: [{ t: 1.4, x: .58, y: .3 }], sfx: [{ t: 0.8, type: 'sting', amp: 0.7 }], logo2: 10.0, fadeOut: 1.6 }, lines: [
    { k: 'say', who: 'MONSIEUR H.', side: 'l', text: 'Monsieur Bastion a consulté sa propre fiche.', at: 1.6, em: 'très calme' },
    { k: 'off', who: 'DAICHI', text: 'Je sais. Que dois-je faire de lui ?', em: 'au téléphone' },
    { k: 'say', who: 'MONSIEUR H.', side: 'l', text: 'Ce qu’on fait des outils usés, monsieur Mori. En public.' }] },
];
