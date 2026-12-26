// SCRUM FIGHTERS — Épisode 2 « Le poison des rumeurs » — découpage plan par plan
// img : numéro de l'illustration (images/NN_xxx.png ; R01… = images reprises de l'épisode 1).
// Même moteur et mêmes conventions que l'épisode 1 (voir episode-01/shots.js).
window.EP_TITLE = 'Le poison des rumeurs';
window.HOLD = { calme: 3.6, dialogue: 1.4 };  // allonge les plans d'ambiance (cible : plus de 8 min)
window.SHOTS = [
  // ---------------- PRÉ-GÉNÉRIQUE ----------------
  { img: 'R14', cam: { z0: 1.0, x0: .5, y0: .5, z1: 1.12, x1: .52, y1: .46 }, mood: 'silence', fx: { heartbeat: [1.2, 5.5] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Précédemment, dans Scrum Fighters…' },
    { k: 'say', who: 'GÉRARD', text: 'Trois mois, c’est long. Il peut se passer… beaucoup de choses.', em: 'sans le regarder' }] },
  { img: '01', desc: 'Gérard seul à l’aube, ouvre un carnet noir', cam: 'push', mood: 'villain', fx: { sunbeams: { u: .78, v: .05, ang: 2.3, col: '205,222,255', a: .75 }, glint: [{ t: 1.0, x: .47, y: .2 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le lendemain. 6h47.' },
    { k: 'think', who: 'GÉRARD', text: 'Hélène veut des résultats. Très bien.' }] },
  { img: '02', desc: 'Sa main écrit une liste de noms, trois sont entourés', cam: { z0: 1.0, x0: .55, y0: .45, z1: 1.25, x1: .52, y1: .42 }, mood: 'villain', lines: [
    { k: 'off', who: 'GÉRARD', text: 'On ne combat pas une idée de front. On l’entoure.' },
    { k: 'off', who: 'GÉRARD', text: 'Sofia. Marco. Yuki.', em: 'lentement, savourant chaque nom' }] },
  { type: 'black', mood: 'dark', min: 6, lines: [
    { k: 'center', who: 'NARRATEUR', text: 'Dans une entreprise, une rumeur voyage plus vite qu’un projet.' }] },
  { img: 'R01', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'ÉPISODE 2 — LE POISON DES RUMEURS' } } },
  { img: 'R04', cam: 'panL', mood: 'analysis', min: 8, fx: {
    labels: [{ t: 1.0, x: .06, y: .18, text: 'ÉQUIPE PILOTE : 3 PERSONNES + 1 SCRUM MASTER' }, { t: 2.6, x: .4, y: .34, text: 'OBJECTIF : LIVRER EN 2 SEMAINES' }, { t: 4.2, x: .1, y: .5, text: 'ALLIÉS DANS L’ENTREPRISE : 0' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Une semaine après le Codir.', at: 5.4 }] },

  // ---------------- ACTE 1 : LE PILOTE DÉMARRE ----------------
  { img: '03', desc: 'Lundi matin, l’équipe pilote autour du tableau', cam: 'panR', mood: 'hope', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Sprint 1. Jour 1.' },
    { k: 'say', who: 'REN', side: 'l', text: 'Un seul objectif ce sprint : que nos clients retrouvent leurs dossiers en moins de trente secondes.' },
    { k: 'say', who: 'SOFIA', text: 'Trente secondes ? Aujourd’hui, il leur faut trois jours.' },
    { k: 'say', who: 'MARCO', text: 'Trois jours et un fax.', em: 'pince-sans-rire' }] },
  { img: '04', desc: 'Yuki ose proposer une idée', cam: 'push', mood: 'soft', lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Je… j’ai peut-être une idée. Un index de recherche. Je l’ai testé chez moi, le soir.', em: 'timide, qui prend son courage' },
    { k: 'say', who: 'REN', text: 'Montre-nous.' }] },
  { img: '05', desc: 'Ren colle le premier post-it du sprint', cam: 'push', mood: 'hope', lines: [
    { k: 'think', who: 'REN', text: 'Premier post-it. Premier pas.' }] },
  { img: '06', desc: 'L’équipe au travail, petite énergie bleue', cam: 'panL', mood: 'hope', min: 7, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Jour 3.' },
    { k: 'say', who: 'MARCO', text: 'Bon. Ça compile. C’est déjà plus que l’an dernier.' },
    { k: 'say', who: 'SOFIA', side: 'r', text: 'Le client pilote veut voir une démo vendredi.' }] },
  { img: '06', desc: 'Même plan, resserré sur Yuki', cam: { z0: 1.6, x0: .2, y0: .42, z1: 1.7, x1: .2, y1: .42 }, mood: 'soft', lines: [
    { k: 'think', who: 'YUKI', text: 'Pour la première fois… j’ai envie de venir au travail.' }] },

  // ---------------- ACTE 2 : LES RUMEURS ----------------
  { img: '07', desc: 'Gérard traverse l’open space en serrant des mains', cam: 'panR', mood: 'villain', min: 7, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Pendant ce temps…' },
    { k: 'say', who: 'GÉRARD', text: 'Bonjour Martine ! Comment va votre fils ?', em: 'chaleureux, trop chaleureux' },
    { k: 'say', who: 'GÉRARD', text: 'Toujours le meilleur café de l’étage, Patrick !' }] },
  { img: '07', desc: 'Même plan, resserré sur le sourire de Gérard', cam: { z0: 1.9, x0: .48, y0: .36, z1: 2.1, x1: .48, y1: .34 }, mood: 'villain', lines: [
    { k: 'think', who: 'GÉRARD', text: 'Un sourire, une main sur l’épaule… et ils vous donnent leur confiance.' }] },
  { img: '08', desc: 'Machine à café : Gérard chuchote à trois employés', cam: 'push', mood: 'tension', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Rumeur n°1.' },
    { k: 'whisper', who: 'GÉRARD', pos: [.55, .08], text: 'Entre nous… vous saviez que Ren s’est fait virer de sa dernière boîte ?', em: 'chuchoté, complice' },
    { k: 'say', who: 'EMPLOYÉ', side: 'l', text: 'Sérieux ?' },
    { k: 'whisper', who: 'GÉRARD', pos: [.55, .08], text: 'Une équipe entière a démissionné à cause de lui. Mais je n’ai rien dit, hein.' }] },
  { img: '09', desc: 'La rumeur se propage de bureau en bureau', cam: 'panL', mood: 'tension', min: 9, fx: { ripples: { u: .5, v: .55, r: 700, flat: .4, per: 2.6, col: '150,90,200', a: .35, w: 4 },
    scouter: { label: 'CONFIANCE DANS LE PILOTE', steps: [[1.2, '72 %'], [3.0, '41 %'], [4.8, '12 %']], alert: 5.4 } }, lines: [
    { k: 'whisper', who: 'COLLÈGUE', pos: [.06, .14], text: 'Il paraît qu’il s’est fait virer…', at: .8 },
    { k: 'whisper', who: 'COLLÈGUE', pos: [.62, .22], text: 'Une équipe entière a démissionné !', at: 2.4 },
    { k: 'whisper', who: 'COLLÈGUE', pos: [.12, .6], text: 'Moi, je l’ai trouvé bizarre dès le premier jour.', at: 4.2 }] },
  { img: '10', desc: 'Ren passe, les conversations s’arrêtent', cam: 'push', mood: 'doubt', lines: [
    { k: 'think', who: 'REN', text: '…Pourquoi tout le monde se tait quand j’arrive ?' }] },
  { img: '11', desc: 'Bureau de Gérard : tête-à-tête avec Sofia', cam: 'push', mood: 'villain', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Rumeur n°2.' },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Sofia, je vais être honnête avec toi, parce que je t’apprécie.', em: 'paternel, désolé' },
    { k: 'say', who: 'GÉRARD', side: 'r', text: 'Ren m’a dit qu’il te trouvait… trop junior pour être PO.' },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Il a dit ça ?', em: 'blessée, incrédule' }] },
  { img: '12', desc: 'Gros plan Sofia, blessée et en colère', cam: 'still', mood: 'drama', lines: [
    { k: 'think', who: 'SOFIA', text: 'Trop junior… Je travaille ici depuis six ans.' }] },
  { img: '13', desc: 'Gérard tend la main, un train de lumière derrière lui', cam: 'pull', mood: 'pompous', fx: { sfx: [{ t: .3, type: 'fanfare', amp: .6 }] }, lines: [
    { k: 'say', who: 'GÉRARD', text: 'Moi, je crois en toi. Dans mon Train, tu serais Product Manager. Avec une vraie équipe.', em: 'séducteur, généreux' }] },
  { img: '14', desc: 'Gérard regarde Sofia partir, sourire froid dans le reflet', cam: 'push', mood: 'villain', lines: [
    { k: 'think', who: 'GÉRARD', text: 'Et d’une.' }] },
  { img: '15', desc: 'Nuit : un téléphone s’allume sur un bureau', cam: 'push', mood: 'night', min: 7, fx: { glow: { u: .7, v: .45, r: .35, col: '205,228,255', pulse: .5, flick: .08, a: .6 },
    labels: [{ t: 1.6, x: .14, y: .3, text: 'Anonyme : « Le Scrum Master note tout en rétro et l’envoie à la DG. Plan social ? »' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Rumeur n°3. 23h12. Canal de l’équipe pilote.' }] },
  { img: '16', desc: 'L’équipe découvre le message, chacun chez soi', cam: 'still', mood: 'tension', lines: [
    { k: 'think', who: 'SOFIA', text: '…Il nous espionne ?' },
    { k: 'think', who: 'YUKI', text: 'Ce n’est pas vrai… si ?' }] },
  { img: '17', desc: 'Marco lit le message dans sa cuisine', cam: 'push', mood: 'night', lines: [
    { k: 'say', who: 'MARCO', text: 'J’en ai vu passer, des consultants. Mais des mouchards…', em: 'à voix basse, amer' }] },

  // ---------------- ACTE 3 : LE DAILY GLACIAL ----------------
  { img: '18', desc: 'Le Daily : tout le monde évite le regard de Ren', cam: 'panR', mood: 'silence', min: 6, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le lendemain. Daily, 9h30.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Bonjour à tous. On fait le point ? Qui veut commencer ?' }] },
  { img: '19', desc: 'Les auras de Sofia et Marco virent au gris', cam: 'push', mood: 'silence', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Silence.' },
    { k: 'say', who: 'MARCO', text: 'Rien à signaler.', em: 'sec, sans le regarder' }] },
  { img: '20', desc: 'Ren pose sa question, sincère', cam: 'push', mood: 'tension', lines: [
    { k: 'say', who: 'REN', text: 'Qu’est-ce qui vous bloque, en ce moment ?' }] },
  { img: '21', desc: 'Sofia, glaciale', cam: { z0: 1.0, x0: .5, y0: .45, z1: 1.15, x1: .5, y1: .42 }, mood: 'sting', fx: { sfx: [{ t: .2, type: 'sting' }], speed: .2 }, lines: [
    { k: 'say', who: 'SOFIA', text: 'Toi, peut-être ?', size: 40, em: 'glaciale' }] },
  { img: '22', desc: 'Ren touché en plein cœur', cam: { z0: 1.12, x0: .5, y0: .45, z1: 1.0, x1: .5, y1: .5 }, mood: 'drama', min: 6.5, fx: {
    impact: [{ t: .25, text: 'DOKUN !', x: .78, y: .2, size: 120, rot: .12, sfx: 'bam', shake: 18, flash: .15 }],
    gauge: { t: 2.6, from: 1, to: .9, x: 380, y: 640 } } },
  { img: '18', desc: 'Même plan, resserré sur l’équipe', cam: { z0: 1.35, x0: .45, y0: .5, z1: 1.45, x1: .45, y1: .5 }, mood: 'drama', lines: [
    { k: 'say', who: 'SOFIA', text: 'Tu notes tout ce qu’on dit en rétro et tu l’envoies à la direction. Tout le monde le sait.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Je n’ai jamais—' },
    { k: 'say', who: 'MARCO', text: 'Laisse tomber. Le Daily est fini.' }] },
  { img: '23', desc: 'Ren seul devant le tableau, un post-it tombe', cam: 'pull', mood: 'doubt', min: 6.5, lines: [
    { k: 'think', who: 'REN', text: 'Une semaine. Il a suffi d’une semaine pour tout défaire.' }] },
  { img: '24', desc: 'Yuki revient en douce', cam: 'push', mood: 'soft', lines: [
    { k: 'say', who: 'YUKI', text: 'Ren… ?', em: 'à peine audible' }] },
  { img: '25', desc: 'Yuki chuchote son avertissement', cam: 'push', mood: 'soft', lines: [
    { k: 'whisper', who: 'YUKI', pos: [.06, .1], text: 'Je ne crois pas à ce qu’on raconte sur toi.', em: 'chuchoté, inquiète' },
    { k: 'whisper', who: 'YUKI', pos: [.06, .1], text: 'Mais fais attention… Gérard parle à tout le monde.' },
    { k: 'whisper', who: 'YUKI', pos: [.06, .1], text: 'Sauf à toi.' },
    { k: 'say', who: 'REN', text: 'Merci, Yuki.', em: 'touché, doux' }] },

  // ---------------- ACTE 4 : LA CONFRONTATION ----------------
  { img: '26', desc: 'Couloir : Ren bloque le passage de Gérard', cam: 'push', mood: 'tension', lines: [
    { k: 'say', who: 'REN', side: 'l', y: 560, text: 'Gérard. Il faut qu’on parle.' },
    { k: 'say', who: 'GÉRARD', y: 560, text: 'Toujours, Ren. Ma porte est toujours ouverte.' },
    { k: 'say', who: 'REN', side: 'l', y: 560, text: 'Des rumeurs circulent sur moi. Mon ancienne entreprise, des notes envoyées à la direction…' }] },
  { img: '27', desc: 'Gérard, faussement innocent, ombre de serpent', cam: 'push', mood: 'villain', fx: { tunnel: { t: .5, end: 6 }, glint: [{ t: .8, x: .43, y: .3 }] }, lines: [
    { k: 'say', who: 'GÉRARD', text: 'Des rumeurs ? Ici ? Voyons, Ren…', em: 'faussement surpris' },
    { k: 'say', who: 'GÉRARD', text: 'Vous savez, quand une équipe ne vous fait pas confiance, il faut parfois se demander pourquoi.' }] },
  { img: '28', desc: 'Gérard, la main sur l’épaule de Ren', cam: { z0: 1.0, x0: .5, y0: .45, z1: 1.15, x1: .48, y1: .4 }, mood: 'villain', lines: [
    { k: 'whisper', who: 'GÉRARD', pos: [.05, .08], text: 'Un conseil d’ami : on ne gagne rien à jouer les victimes.', em: 'chuchoté, menaçant' },
    { k: 'think', who: 'REN', text: 'Il sait. Il sait exactement ce qui se passe.' }] },
  { img: '29', desc: 'Gérard chez Hélène, l’air préoccupé', cam: 'panR', mood: 'drama', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Bureau de la Présidente.' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Hélène, je ne voudrais pas vous alarmer… mais l’équipe pilote est inquiète.', em: 'faussement préoccupé' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Ambiance tendue, Daily écourté. On parle même de… surveillance.' },
    { k: 'say', who: 'HÉLÈNE', text: 'Des faits, Gérard. Pas des impressions.' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Bien sûr. Je vous en apporterai.' }] },
  { img: '30', desc: 'Hélène à la fenêtre, le doute s’installe', cam: 'push', mood: 'doubt', lines: [
    { k: 'think', who: 'HÉLÈNE', text: 'Trois mois… Ai-je misé sur le mauvais cheval ?' }] },

  // ---------------- FINAL ----------------
  { img: '31', desc: 'Salle des serveurs, Jo voit défiler les logs', cam: 'push', mood: 'night', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Sous-sol. 1h04.' },
    { k: 'say', who: 'JO', text: 'Tiens… un message anonyme sur le canal de l’équipe pilote.', em: 'amusé, curieux' },
    { k: 'say', who: 'JO', text: 'Posté depuis l’étage de la direction. À 23h12.' },
    { k: 'say', who: 'JO', text: 'Anonyme, mon œil.' }] },
  { img: '31', desc: 'Même plan, resserré sur les écrans de Jo', cam: { z0: 1.5, x0: .75, y0: .35, z1: 1.65, x1: .78, y1: .33 }, mood: 'night', min: 6.5, fx: {
    labels: [{ t: .8, x: .08, y: .2, text: 'EXPÉDITEUR : ANONYME' }, { t: 2.0, x: .08, y: .32, text: 'POSTE : DIR-04 — ÉTAGE DIRECTION' }, { t: 3.2, x: .08, y: .44, text: 'HEURE : 23:12:07' }], sfx: [{ t: .8, type: 'beep' }, { t: 2.0, type: 'beep' }, { t: 3.2, type: 'beep' }] }, lines: [
    { k: 'think', who: 'JO', text: 'Je garde ça au chaud.', at: 4.2 }] },
  { img: '32', desc: 'Ren, seul le soir dans l’open space vide', cam: 'pull', mood: 'doubt', fx: { glow: { u: .72, v: .72, r: .3, col: '150,190,255', flick: .2 } }, lines: [
    { k: 'think', who: 'REN', text: 'Je pourrais me défendre. Expliquer. Démentir.' },
    { k: 'think', who: 'REN', text: 'Mais une rumeur… plus on la combat, plus elle grossit.' }] },
  { img: '33', desc: 'Gérard devant un tableau blanc à cinq colonnes', cam: 'push', mood: 'villain', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Bureau de Gérard. 23h58.' },
    { k: 'say', who: 'GÉRARD', text: 'Les rumeurs, c’était l’échauffement.' }] },
  { type: 'black', mood: 'villain', min: 9, lines: [
    { k: 'off', who: 'GÉRARD', text: 'Épuiser. Isoler. Déstabiliser. Humilier. Provoquer.', em: 'calme, comme une liste de courses' }],
    fx: { impact: [{ t: 5.4, text: 'OPÉRATION POINT DE RUPTURE', x: .5, y: .5, size: 72, sfx: 'impact', shake: 10, grad: ['#ffffff', '#ff9090', '#c01010'] }] } },
  { img: '34', desc: 'Gérard rebouche son feutre, lunettes opaques', cam: { z0: 1.0, x0: .5, y0: .4, z1: 1.18, x1: .5, y1: .35 }, mood: 'villain', fx: { glow: { u: .5, v: .26, r: .16, col: '255,255,255', flick: .05, a: .45 }, glint: [{ t: .5, x: .5, y: .25 }], sfx: [{ t: .3, type: 'clunk', amp: .6 }] }, lines: [
    { k: 'say', who: 'GÉRARD', text: 'On ne bat pas un idéaliste en l’attaquant.', at: 1.0 },
    { k: 'say', who: 'GÉRARD', text: 'On le laisse s’user… jusqu’à ce qu’il se brise tout seul.', em: 'murmuré, satisfait' }] },
  { type: 'vs', left: '35', right: '36', labelL: 'REN TAKEDA', labelR: 'GÉRARD BASTION', top: 'ROUND 1', mood: 'epic', min: 7 },
  { img: '32', desc: 'Ren dans l’open space vide, la jauge baisse', cam: 'still', mood: 'drama', min: 7.5, fx: { glow: { u: .72, v: .72, r: .3, col: '150,190,255', flick: .2 }, dim: { t: 1, to: .35 }, darken: .45, gauge: { t: .6, from: .9, to: .8 } }, lines: [
    { k: 'think', who: 'REN', text: 'Tenir. Il faut juste tenir.', at: 3.4 }] },
  { img: 'R15', cam: 'push', mood: 'teaser', min: 12, fx: { darken: .35, nextEp: { t: .6, title: 'L’USURE' }, logo2: 7.0, fadeOut: 1.4 } },
];
