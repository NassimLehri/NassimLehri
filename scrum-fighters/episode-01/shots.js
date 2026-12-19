// SCRUM FIGHTERS — Épisode 1 « Deux visions » — découpage plan par plan (version longue)
// img : numéro de l'illustration (images/NN_xxx.png). Absente → carton « illustration à venir ».
// cam : mouvement de caméra (push, pull, panR, panL, up, down, still) ou objet {z0,x0,y0,z1,x1,y1}.
// lines : k = say (bulle), think (pensée), whisper (chuchotement), off (voix off), narr (récitatif), center (texte centré).
// fx : effets ; temps en secondes depuis le début du plan.
window.SHOTS = [
  // ---------------- PROLOGUE ----------------
  { type: 'black', mood: 'dark', min: 10, lines: [
    { k: 'center', who: 'NARRATEUR', text: 'Dans un monde où les projets durent plus longtemps que les CDD…' },
    { k: 'center', who: 'NARRATEUR', text: '…un homme va oser poser une question interdite.' }] },
  { img: '16', desc: 'Flash-forward : Ren à genoux sur un toit, sous la pluie', cam: 'push', mood: 'dark', fx: { rain: .35 }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Dans trois mois.' },
    { k: 'off', who: 'REN', text: 'Je croyais pouvoir tout changer seul. J’avais tort.', em: 'brisé, à voix basse' }] },
  { type: 'black', mood: 'dark', min: 4.5, fx: { impact: [{ t: .3, text: '« ET SI ON LIVRAIT TOUTES LES DEUX SEMAINES ? »', x: .5, y: .5, size: 48, sfx: 'impact', amp: .6 }] } },
  { img: '01', cam: 'up', mood: 'epic', min: 6, fx: { rain: .3, lightning: [1.2, 4.6] } },
  { img: '01', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .5, rain: .3, logo: .1, subtitle: { t: 1.4, text: 'ÉPISODE 1 — DEUX VISIONS' }, lightning: [3.8] } },
  { img: '17', desc: 'Quartier d’affaires à l’aube, la tour noire domine', cam: 'panR', mood: 'calm', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Trois mois plus tôt. Lundi, 8h52.' },
    { k: 'off', who: 'NARRATEUR', text: 'Groupe Monolithe. Douze mille salariés. Et un planning validé jusqu’en 2029.' }] },

  // ---------------- ARRIVÉE ----------------
  { img: '02', cam: { z0: 1.02, x0: .5, y0: .6, z1: 1.18, x1: .5, y1: .58 }, mood: 'tension', fx: { rain: .25 }, lines: [
    { k: 'off', who: 'REN', text: 'Premier jour. Ils disent qu’ils veulent changer.' },
    { k: 'off', who: 'REN', text: 'On va voir s’ils le pensent vraiment.' }] },
  { img: '03', cam: 'push', mood: 'hero', fx: { namecard: { t: .4, title: 'REN TAKEDA', sub: 'SCRUM MASTER', col: '#5fb0ff' } }, lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'Bon. Voyons ce qu’on peut faire ici.', at: 2.2 }] },
  { img: '18', desc: 'Hall en marbre, portiques, vieux gardien sévère', cam: 'panL', mood: 'comedy', lines: [
    { k: 'say', who: 'GARDIEN', text: 'Badge provisoire. Votre accès définitif sera validé… sous quinzaine.' },
    { k: 'say', who: 'REN', side: 'l', text: 'Quinze jours… pour un badge ?' },
    { k: 'say', who: 'GARDIEN', text: 'Procédure.' }] },
  { img: '19', desc: 'Couloir couvert de spécifications, Ren minuscule au bout', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.35, x1: .5, y1: .5 }, mood: 'tension', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le Mur des Exigences : 4 327 pages de spécifications.' },
    { k: 'think', who: 'REN', text: 'Personne n’a lu tout ça. Personne.' }] },
  { img: '04', cam: 'panR', mood: 'analysis', min: 8.5, fx: {
    scouter: { label: 'NIVEAU D’AGILITÉ', steps: [[1.6, '3'], [2.9, '2'], [4.2, '0,5']], alert: 5.2 },
    labels: [{ t: 2.0, x: .62, y: .2, text: 'CYCLE EN V DÉTECTÉ : 18 MOIS' }, { t: 3.4, x: .1, y: .3, text: 'DERNIÈRE LIVRAISON : 2024' }] } },
  { img: '20', desc: 'Gros plan sur un vieux fax beige, filmé comme un monument', cam: 'push', mood: 'comedy', fx: { impact: [{ t: .3, text: 'BZZZT…', x: .75, y: .25, size: 90, rot: .1, sfx: 'fax' }] }, lines: [
    { k: 'think', who: 'REN', side: 'l', text: '…Un fax. En 2026.', at: 1.6 }] },
  { img: '04', cam: { z0: 1.6, x0: .42, y0: .62, z1: 1.8, x1: .44, y1: .62 }, mood: 'tension', lines: [
    { k: 'say', who: 'REN', side: 'r', text: 'Depuis quand votre équipe n’a pas livré quelque chose à un client ?' },
    { k: 'say', who: 'EMPLOYÉ', side: 'l', text: 'Livré ? La dernière mise en production… c’était en 2024, je crois.', em: 'résigné' }] },
  { img: '05', cam: { z0: 1.0, x0: .5, y0: .45, z1: 1.12, x1: .5, y1: .45 }, mood: 'sting', fx: { speed: .35, sfx: [{ t: 0, type: 'sting' }] }, lines: [
    { k: 'say', who: 'REN', side: 'r', y: 520, text: 'Impossible… Ce niveau est presque nul !', em: 'choqué' }] },
  { img: '30', desc: 'Gros plan de Ren, inquiet et pensif', cam: 'still', mood: 'doubt', lines: [
    { k: 'think', who: 'REN', text: 'Ils veulent évoluer… mais est-ce que quelqu’un ici y croit vraiment ?' }] },

  // ---------------- L'ÉQUIPE ----------------
  { type: 'parallax', bg: '04', cut: '03b', mood: 'comedy', min: 8, lines: [
    { k: 'whisper', who: 'COLLÈGUE', pos: [.06, .12], text: 'C’est lui, le nouveau ?', at: 1.0 },
    { k: 'whisper', who: 'COLLÈGUE', pos: [.66, .2], text: 'Encore un consultant…', at: 2.6 },
    { k: 'whisper', who: 'COLLÈGUE', pos: [.1, .62], text: 'Il tiendra un mois. Pas plus.', at: 4.2 }] },
  { img: '21', desc: 'Sofia ensevelie sous des piles de papier', cam: 'push', mood: 'comedy', lines: [
    { k: 'say', who: 'SOFIA', text: 'Vous êtes le Scrum Master ? Parfait. J’ai quatre cents exigences. Toutes prioritaires.', em: 'débordée, rapide' },
    { k: 'say', who: 'REN', side: 'l', text: 'Toutes ?' },
    { k: 'say', who: 'SOFIA', text: 'Le Codir les veut toutes pour juin.' }] },
  { img: '22', desc: 'Yuki seule à son bureau, lève timidement les yeux', cam: 'push', mood: 'soft', lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Bonjour, je suis Ren.' },
    { k: 'say', who: 'YUKI', text: '…Yuki. Développeuse.', em: 'très timide, presque inaudible' },
    { k: 'say', who: 'YUKI', text: 'Je… je ne parle pas beaucoup en réunion.' }] },
  { img: '23', desc: 'Marco renversé sur sa chaise, bras croisés, mug à la main', cam: 'pull', mood: 'comedy', lines: [
    { k: 'say', who: 'MARCO', text: 'Un Scrum Master. Le troisième en cinq ans.', em: 'blasé' },
    { k: 'say', who: 'MARCO', text: 'Tu sais combien de sauveurs j’ai vus passer, petit ?' },
    { k: 'say', who: 'REN', side: 'l', text: 'Je ne suis pas un sauveur.' },
    { k: 'say', who: 'MARCO', text: 'C’est ce qu’ils disent tous.' }] },
  { img: '24', desc: 'Ren au tableau face à Sofia, Yuki et Marco, méfiants', cam: 'panR', mood: 'tension', lines: [
    { k: 'say', who: 'REN', text: 'Je vous propose quelque chose de simple : on travaille par cycles de deux semaines. Et à la fin, on montre ce qu’on a fait.' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Et mes quatre cents exigences ?' },
    { k: 'say', who: 'MARCO', text: 'Et quand Gérard ajoutera ses urgences ?' }] },
  { img: '24', desc: 'Même plan, resserré sur l’équipe silencieuse', cam: { z0: 1.45, x0: .74, y0: .58, z1: 1.55, x1: .72, y1: .58 }, mood: 'silence', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Silence.' },
    { k: 'say', who: 'REN', side: 'l', text: 'Qu’est-ce qui vous bloque, aujourd’hui ?' },
    { k: 'say', who: 'MARCO', text: 'Rien. Comme d’habitude.' }] },
  { img: '29', desc: 'Gros plan de Ren, demi-sourire déterminé', cam: 'push', mood: 'hope', lines: [
    { k: 'say', who: 'REN', text: 'Alors on commence par ce qui compte vraiment. Une seule chose. Et on la livre.', em: 'calme, déterminé' }] },
  { img: '25', desc: 'Ren colle des post-its sur un tableau en trois colonnes', cam: 'panL', mood: 'hope', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Sprint 0.' },
    { k: 'think', who: 'REN', text: 'Petit. Visible. Concret.' }] },
  { img: '22', desc: 'Yuki, gros plan sur son visage', cam: { z0: 1.45, x0: .6, y0: .42, z1: 1.55, x1: .6, y1: .42 }, mood: 'soft', lines: [
    { k: 'think', who: 'YUKI', text: 'Il… m’a demandé mon avis ?' }] },

  // ---------------- GÉRARD ----------------
  { img: '26', desc: 'Gérard derrière les stores de son bureau, observe l’open space', cam: 'push', mood: 'villain', lines: [
    { k: 'say', who: 'GÉRARD', text: 'Un Scrum Master… Hélène s’amuse avec des gadgets.', em: 'méprisant, à lui-même' }] },
  { img: '06', cam: 'push', mood: 'villain', fx: { glint: [{ t: .8, x: .5, y: .36 }], namecard: { t: .4, title: 'GÉRARD BASTION', sub: 'MANAGER — « LE GARDIEN DU GANTT »', col: '#ff6b6b', out: 4 } }, lines: [
    { k: 'say', who: 'GÉRARD', text: 'Bienvenue, Monsieur le Scrum Master. Ici, nous avons un planning validé jusqu’en 2029.', em: 'faussement aimable', at: 1.4 },
    { k: 'say', who: 'GÉRARD', text: 'Vous comprendrez qu’il serait… dommage de le perturber.' }] },
  { img: '07', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.15, x1: .5, y1: .5 }, mood: 'villain', fx: { impact: [{ t: 1.0, text: 'CRAC !', x: .78, y: .22, size: 120, rot: .15, sfx: 'crunch', shake: 9 }] }, lines: [
    { k: 'think', who: 'REN', side: 'l', text: 'Il serre beaucoup trop fort.', at: 1.9 }] },
  { img: '31', desc: 'Très gros plan sur les yeux plissés de Gérard', cam: 'still', mood: 'villain', lines: [
    { k: 'say', who: 'GÉRARD', text: 'Ici, chacun reste à sa place. C’est comme ça que les trains arrivent à l’heure.' }] },
  { img: '29', desc: 'Gros plan de Ren, calme', cam: 'still', mood: 'tension', lines: [
    { k: 'say', who: 'REN', text: 'Les trains, peut-être. Mais vos produits, eux, arrivent avec dix-huit mois de retard.' }] },
  { img: '06b', cam: 'push', mood: 'villain', fx: { glint: [{ t: .6, x: .53, y: .36 }] }, lines: [
    { k: 'say', who: 'GÉRARD', text: 'Nous verrons combien de temps vous tiendrez, Monsieur Takeda.', em: 'froid, souriant' }] },

  // ---------------- CODIR ----------------
  { img: '08', cam: 'push', mood: 'drama', min: 5, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Comité de Direction — 17h00.' }] },
  { img: '27', desc: 'Hélène entre dans la salle du conseil, les directeurs se lèvent', cam: 'push', mood: 'drama', lines: [
    { k: 'say', who: 'HÉLÈNE', text: 'Asseyez-vous. Nous n’avons pas de temps à perdre.' }] },
  { img: '09', cam: { z0: 1.12, x0: .5, y0: .5, z1: 1.0, x1: .5, y1: .5 }, mood: 'drama', fx: { impact: [{ t: .25, text: 'BAM !', x: .2, y: .78, size: 140, rot: -.12, sfx: 'bam', shake: 22, flash: .18 }] }, lines: [
    { k: 'say', who: 'HÉLÈNE', text: 'Nos concurrents livrent en trois semaines. Nous, en dix-huit mois.', em: 'en colère', at: .9 },
    { k: 'say', who: 'HÉLÈNE', text: 'Ça doit changer.', size: 42 }] },
  { img: '08', cam: { z0: 1.4, x0: .3, y0: .6, z1: 1.5, x1: .32, y1: .6 }, mood: 'drama', lines: [
    { k: 'say', who: 'DIRECTEUR FINANCIER', text: 'Notre dernier projet a coûté quatorze millions. Et personne ne l’utilise.' }] },
  { img: '32', desc: 'Hélène, la main sous le menton, pèse deux options', cam: 'still', mood: 'drama', lines: [
    { k: 'say', who: 'HÉLÈNE', text: 'J’ai deux propositions sur la table. Je veux les entendre. Monsieur Takeda ?' }] },
  { img: '10', cam: 'push', mood: 'hope', lines: [
    { k: 'say', who: 'REN', text: 'Commençons petit : une seule équipe pilote, en Scrum.' },
    { k: 'say', who: 'REN', text: 'Elle livre toutes les deux semaines. On apprend des retours des clients. Puis on étend à d’autres équipes.' }] },
  { img: '08', cam: { z0: 1.45, x0: .7, y0: .6, z1: 1.55, x1: .68, y1: .6 }, mood: 'drama', fx: { sfx: [{ t: .3, type: 'murmur' }] }, lines: [
    { k: 'say', who: 'DIRECTEUR', text: 'Une seule équipe ? Pour un groupe de douze mille personnes ?', em: 'sceptique, moqueur' }] },
  { img: '11', cam: 'pull', mood: 'pompous', fx: { sfx: [{ t: .2, type: 'fanfare' }] }, lines: [
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Madame, nous sommes un grand groupe. Il nous faut un framework sérieux : des rôles, des niveaux, de la gouvernance.', at: .9 },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Je propose de piloter personnellement le Release Train.' }] },
  { img: '11b', cam: 'push', mood: 'pompous', fx: { posterLabels: [['PORTEFEUILLE', .5, .2], ['GRANDE SOLUTION', .5, .37], ['RELEASE TRAIN', .5, .54], ['ÉQUIPES', .5, .73]] }, lines: [
    { k: 'off', who: 'GÉRARD', text: 'Quatre niveaux. Six comités de validation. Tout est sous contrôle.' }] },
  { img: '28', desc: 'Les directeurs hochent la tête, rassurés', cam: 'panR', mood: 'pompous', lines: [
    { k: 'say', who: 'DIRECTEUR', text: 'Voilà qui est rassurant.' },
    { k: 'say', who: 'DIRECTRICE', side: 'l', text: 'Enfin du sérieux.' }] },
  { img: '06b', cam: 'still', mood: 'analysis', min: 8.5, fx: {
    scouter: { label: 'VOLONTÉ DE CONTRÔLE', steps: [[1.4, '4 200'], [3.2, '12 000'], [5.0, '18 000']], alert: 5.0, glitch: 6.0, broken: 7.2, target: [.5, .38] } }, lines: [
    { k: 'think', who: 'REN', text: 'Ce n’est pas de l’agilité… c’est du contrôle.', at: 7.8 }] },
  { img: '10', cam: { z0: 1.35, x0: .4, y0: .38, z1: 1.45, x1: .4, y1: .36 }, mood: 'hope', lines: [
    { k: 'say', who: 'REN', text: 'Un framework n’a jamais transformé une entreprise. Ce sont les équipes qui le font, quand on leur fait confiance.' }] },
  { img: '31', desc: 'Les yeux de Gérard, glacials', cam: 'push', mood: 'villain', lines: [
    { k: 'say', who: 'GÉRARD', text: 'Les équipes ont besoin d’être tenues, Monsieur Takeda. Pas d’être laissées libres.' }] },
  { img: '32', desc: 'Hélène, pensive', cam: 'push', mood: 'doubt', lines: [
    { k: 'think', who: 'HÉLÈNE', text: 'Deux visions. Et je n’ai pas le droit de me tromper.' }] },
  { img: '12', cam: 'push', mood: 'drama', lines: [
    { k: 'say', who: 'HÉLÈNE', text: 'Trois mois. Un pilote Scrum contre l’Agile Release Train.' },
    { k: 'say', who: 'HÉLÈNE', text: 'Les résultats décideront.' }] },
  { type: 'vs', left: '13a', right: '13b', mood: 'epic', min: 7 },
  { img: '32', desc: 'Hélène s’adresse à Ren, seule', cam: 'still', mood: 'drama', lines: [
    { k: 'say', who: 'HÉLÈNE', text: 'Monsieur Takeda… ne me décevez pas.' }] },

  // ---------------- FINAL ----------------
  { img: '14', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.1, x1: .52, y1: .45 }, mood: 'silence', tail: 3.4, fx: { heartbeat: [4.5, 9.5], glint: [{ t: 8.6, x: .615, y: .33 }], doors: true }, lines: [
    { k: 'say', who: 'GÉRARD', text: 'Trois mois, c’est long.', at: 1.2, em: 'sans le regarder' },
    { k: 'say', who: 'GÉRARD', text: 'Il peut se passer… beaucoup de choses.', at: 5.0 }] },
  { img: '33', desc: 'Ren sur le toit au coucher du soleil, le vent dans la veste', cam: 'pull', mood: 'hero', lines: [
    { k: 'think', who: 'REN', text: 'Trois mois pour prouver qu’on peut travailler autrement.' },
    { k: 'think', who: 'REN', text: 'Avec une équipe qui ne me fait pas encore confiance… et un manager qui veut me voir échouer.' }] },
  { img: '34', desc: 'Gérard au téléphone dans son bureau sombre, la nuit', cam: 'push', mood: 'night', lines: [
    { k: 'say', who: 'GÉRARD', text: 'C’est moi. Il a trois mois.' },
    { k: 'say', who: 'GÉRARD', text: '…Non. Il ne les tiendra pas. Je m’en occupe personnellement.', em: 'menaçant, calme' }] },
  { img: '35', desc: 'Jo dans la salle des serveurs, devant les caméras de surveillance', cam: 'push', mood: 'night', lines: [
    { k: 'say', who: 'JO', text: 'Tiens, tiens… Un nouveau.', em: 'amusé' },
    { k: 'say', who: 'JO', text: 'Ça va être intéressant.' }] },
  { img: '15', cam: 'push', mood: 'teaser', min: 13, fx: { darken: .35, nextEp: { t: .6, title: 'LE POISON DES RUMEURS' }, gauge: 3.4, logo2: 8.0, fadeOut: 1.4 } },
];
