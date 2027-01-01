// SCRUM FIGHTERS — Épisode 3 « L'usure » — découpage plan par plan
// img : numéro de l'illustration (images/NN_xxx.png). R01, R04 = reprises de l'épisode 1.
window.EP_TITLE = 'L’usure';
window.HOLD = { calme: 3.6, dialogue: 1.4 };  // allonge les plans d'ambiance (cible : plus de 8 min)
window.SHOTS = [
  // ---------------- PRÉ-GÉNÉRIQUE ----------------
  { img: '01', desc: 'Gérard coche « Phase 1 : Épuiser » au feutre rouge', cam: { z0: 1.0, x0: .55, y0: .45, z1: 1.18, x1: .6, y1: .42 }, mood: 'villain', min: 7, fx: {
    glint: [{ t: .8, x: .08, y: .2 }], sfx: [{ t: 1.6, type: 'crunch', amp: .5 }],
    labels: [{ t: 1.2, x: .34, y: .16, text: 'OPÉRATION POINT DE RUPTURE' }, { t: 2.2, x: .34, y: .26, text: 'PHASE 1 : ÉPUISER' }] }, lines: [
    { k: 'off', who: 'GÉRARD', text: 'On ne casse pas un homme en un jour.', at: 3.2, em: 'calme, presque tendre' },
    { k: 'off', who: 'GÉRARD', text: 'On lui retire ses nuits. Une par une.' }] },
  { img: '02', desc: 'Réveil dans le noir', cam: 'push', mood: 'night', min: 6, fx: { glow: { u: .4, v: .62, r: .32, col: '255,60,40', pulse: .5, flick: .05, a: .55 }, tunnel: { t: 0, end: 5, max: .5 },
    labels: [{ t: .5, x: .38, y: .58, text: '05:12' }], sfx: [{ t: .4, type: 'alarm', amp: .5 }, { t: 1.4, type: 'alarm', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Lundi. 5h12. Le réveil n’a pas encore sonné. Ren est déjà debout.', at: 2.2 }] },
  { img: 'R01', cam: 'still', mood: 'epic', min: 6.5, fx: { darken: .45, logo: .1, subtitle: { t: 1.4, text: 'ÉPISODE 3 — L’USURE' } } },

  // ---------------- LUNDI : LA RÉUNION FANTÔME ----------------
  { img: '03', desc: 'Ren court dans le hall, 7h58', cam: 'panR', mood: 'tension', fx: {
    speed: .3, labels: [{ t: .4, x: .06, y: .12, text: 'LUNDI — 07:58' }, { t: 1.4, x: .06, y: .22, text: 'Réunion 8h00 — salle 12 — organisateur : G. Bastion' }] }, lines: [
    { k: 'think', who: 'REN', text: 'Deux minutes. Il a posé la réunion hier à 22h. Deux minutes.', at: 2.2 }] },
  { img: '04', desc: 'Salle de réunion vide, Ren attend seul', cam: 'pull', mood: 'silence', min: 8, fx: {
    labels: [{ t: .6, x: .72, y: .1, text: '08:05' }, { t: 2.8, x: .72, y: .18, text: '08:15' }, { t: 5.0, x: .72, y: .26, text: '08:24' }],
    sfx: [{ t: .6, type: 'clunk', amp: .3 }, { t: 2.8, type: 'clunk', amp: .3 }, { t: 5.0, type: 'clunk', amp: .3 }] }, lines: [
    { k: 'think', who: 'REN', text: 'Il va venir. Il a forcément une raison.', at: 1.4 },
    { k: 'think', who: 'REN', text: '…Il a forcément une raison.', at: 5.6 }] },
  { img: '05', desc: 'Gérard entre à 8h25, tasse à la main, détendu', cam: 'push', mood: 'villain', lines: [
    { k: 'say', who: 'GÉRARD', text: 'Ah, Ren ! Toujours le premier. J’admire.', em: 'jovial, pas pressé' },
    { k: 'say', who: 'GÉRARD', text: 'Petit imprévu, on décale à demain. Même heure. Ça ne vous dérange pas, j’espère ?' },
    { k: 'say', who: 'REN', side: 'l', text: '…Non. Bien sûr.' }] },
  { img: '04', desc: 'Même plan, resserré sur Ren', cam: { z0: 1.6, x0: .3, y0: .42, z1: 1.7, x1: .3, y1: .4 }, mood: 'doubt', fx: {
    gauge: { t: 1.2, from: .8, to: .76, x: 380, y: 640 } }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Le lendemain, la réunion sera décalée encore. Puis annulée.', at: 2.4 }] },

  // ---------------- MARDI : LE REPORTING ----------------
  { img: '06', desc: 'Open space : Gérard exige le reporting devant tout le monde', cam: 'push', mood: 'pompous', min: 7, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Mardi.' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'À partir d’aujourd’hui, Ren, vous m’envoyez votre emploi du temps. Heure par heure.', em: 'fort, pour que tout l’étage entende' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Pour la transparence. Vous aimez la transparence, non ? C’est agile, la transparence.' },
    { k: 'say', who: 'REN', side: 'r', text: 'Personne d’autre ne fait de reporting horaire.' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Personne d’autre n’a besoin d’être surveillé.' }] },
  { img: '07', desc: 'Les collègues regardent Ren, gênés ou amusés', cam: 'panR', mood: 'tension', lines: [
    { k: 'whisper', who: 'COLLÈGUE', pos: [.05, .08], text: 'Heure par heure… sérieux ?', at: .8 },
    { k: 'whisper', who: 'COLLÈGUE', pos: [.6, .08], text: 'S’il le surveille, c’est qu’il y a une raison.' }] },
  { img: '06', desc: 'Même plan, resserré sur Ren', cam: { z0: 1.6, x0: .7, y0: .45, z1: 1.7, x1: .7, y1: .43 }, mood: 'doubt', fx: {
    gauge: { t: 1.6, from: .76, to: .72, x: 380, y: 640 } }, lines: [
    { k: 'think', who: 'REN', text: 'Ne réagis pas. C’est exactement ce qu’il veut.' }] },

  // ---------------- MERCREDI : LE BADGE ----------------
  { img: '08', desc: 'Portique : le badge de Ren clignote rouge', cam: { z0: 1.0, x0: .55, y0: .5, z1: 1.2, x1: .6, y1: .48 }, mood: 'sting', min: 5, fx: {
    sfx: [{ t: .4, type: 'alarm', amp: .6 }, { t: 1.4, type: 'alarm', amp: .6 }], labels: [{ t: .5, x: .1, y: .14, text: 'ACCÈS REFUSÉ' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Mercredi.', at: 1.8 }] },
  { img: '09', desc: 'Ren attend 40 minutes à l’accueil, regards des collègues', cam: 'pull', mood: 'silence', min: 8, fx: {
    labels: [{ t: .6, x: .72, y: .1, text: '08:52' }, { t: 4.0, x: .72, y: .18, text: '09:34' }] }, lines: [
    { k: 'say', who: 'GARDIEN', side: 'l', text: 'Un souci informatique, monsieur. Votre badge a été désactivé. Ça arrive.', em: 'indifférent' },
    { k: 'think', who: 'REN', text: 'Désactivé. Le jour du point d’avancement avec la direction. Comme par hasard.' }] },

  // ---------------- JEUDI : LE MESSAGE DE 23H47 ----------------
  { img: '10', desc: 'Le visage de Ren éclairé par son téléphone, dans le noir', cam: 'push', mood: 'night', min: 7.5, fx: { glow: { u: .7, v: .35, r: .35, col: '140,180,255', flick: .3, a: .55 },
    sfx: [{ t: .4, type: 'beep' }], labels: [{ t: .6, x: .06, y: .12, text: 'JEUDI — 23:47' }, { t: 1.6, x: .06, y: .22, text: 'G. Bastion : « Roadmap complète revue pour demain 9h. Toutes les équipes. Merci. »' }] }, lines: [
    { k: 'think', who: 'REN', text: 'Toutes les équipes… Pour demain neuf heures.', at: 3.4 },
    { k: 'think', who: 'REN', text: 'Ça prend une semaine, ce travail.' }] },
  { img: '11', desc: 'Ren retravaille la roadmap toute la nuit', cam: 'panL', mood: 'night', min: 8, fx: {
    labels: [{ t: .6, x: .06, y: .12, text: '01:30' }, { t: 2.6, x: .06, y: .12, text: '03:10' }, { t: 4.6, x: .06, y: .12, text: '04:55' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Il ne dormira pas. Pas une minute.', at: 1.6 },
    { k: 'think', who: 'REN', text: 'Encore une slide. Juste une. Et après, je dors une heure.' }] },

  // ---------------- VENDREDI : « JE NE VOUS AI JAMAIS DEMANDÉ ÇA » ----------------
  { img: '12', desc: 'Ren présente la roadmap revue', cam: 'push', mood: 'tension', min: 7, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Vendredi. 9h00.' },
    { k: 'say', who: 'REN', side: 'l', text: 'Voici la roadmap revue, équipe par équipe, avec les dépendances, comme demandé cette nuit.', em: 'voix enrouée, il tient bon' }] },
  { img: '13', desc: 'Gérard, faussement inquiet', cam: { z0: 1.0, x0: .5, y0: .45, z1: 1.15, x1: .5, y1: .42 }, mood: 'villain', min: 7.5, fx: {
    glint: [{ t: .6, x: .55, y: .38 }] }, lines: [
    { k: 'say', who: 'GÉRARD', text: 'Comme demandé ? Mais… je ne vous ai jamais demandé ça, Ren.', em: 'surpris, désolé, parfait' },
    { k: 'say', who: 'GÉRARD', text: 'Vous avez l’air fatigué. Vous dormez bien, en ce moment ?' }] },
  { img: '14', desc: 'Vue subjective : la pièce se met à tourner', cam: { z0: 1.05, x0: .5, y0: .5, z1: 1.3, x1: .52, y1: .5 }, mood: 'drama', min: 7, fx: { wave: { t: .4, amp: 6 }, tunnel: { t: .3, end: 6, max: .45 },
    heartbeat: [.2, 6.5], impact: [{ t: .3, text: 'DOKUN !', x: .78, y: .18, size: 110, rot: .12, sfx: 'bam', shake: 14, flash: .1 }],
    gauge: { t: 3.0, from: .72, to: .65, x: 380, y: 640 } }, lines: [
    { k: 'whisper', who: 'DIRECTEUR', pos: [.05, .08], text: 'Il a inventé la demande ?', at: 1.4 },
    { k: 'whisper', who: 'DIRECTEUR FINANCIER', pos: [.55, .08], text: 'Il n’a pas l’air bien…' }] },
  { img: '15', desc: 'Ren fouille son téléphone : le message a disparu', cam: 'push', mood: 'drama', min: 7, fx: {
    labels: [{ t: 1.0, x: .06, y: .14, text: 'G. Bastion — Ce message a été supprimé.' }] }, lines: [
    { k: 'think', who: 'REN', text: 'Il était là. 23h47. Je l’ai lu dix fois.', at: 2.0 },
    { k: 'think', who: 'REN', text: '…Est-ce que je suis en train de devenir fou ?' }] },

  // ---------------- LES SIGNES ----------------
  { type: 'black', mood: 'silence', min: 4.5, lines: [
    { k: 'center', who: 'NARRATEUR', text: 'L’usure ne fait pas de bruit.' }] },
  { img: '16', desc: 'Ren saute le déjeuner, seul à son bureau', cam: 'push', mood: 'doubt', lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Elle commence par un repas qu’on oublie.' },
    { k: 'whisper', who: 'COLLÈGUE', pos: [.62, .1], text: 'On va manger ? …Non, pas lui.' }] },
  { img: '17', desc: 'Gros plan : sa main tremble sur la tasse de café', cam: 'still', mood: 'silence', min: 6, fx: { ripples: { u: .69, v: .32, r: 90, flat: .35, per: 1.1, col: '210,180,140', a: .5, w: 2 },
    heartbeat: [.5, 5.5] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Puis par une main qui ne tient plus tout à fait droite.', at: 1.4 }] },
  { img: '18', desc: 'Ren dans le miroir des toilettes, cernes creusés', cam: 'push', mood: 'drama', min: 7, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Et un matin, un inconnu dans le miroir.' },
    { k: 'think', who: 'REN', text: 'Tiens bon. Encore un sprint. Après, ils verront les résultats.' }] },

  // ---------------- MARCO ACHETÉ ----------------
  { img: '19', desc: 'Gérard propose à Marco le poste de RTE', cam: 'push', mood: 'villain', min: 7, fx: {
    glint: [{ t: .6, x: .48, y: .66 }], sfx: [{ t: .6, type: 'glint' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Pendant ce temps, dans un couloir.' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'Release Train Engineer, Marco. Un vrai titre. Une vraie prime.', em: 'chaleureux, la main sur son épaule' },
    { k: 'say', who: 'GÉRARD', side: 'l', text: 'En échange… pas de zèle sur les tests du pilote. Rien d’illégal. Juste… pas de zèle.' }] },
  { img: '20', desc: 'Marco seul, l’enveloppe à la main, conflit intérieur', cam: 'push', mood: 'doubt', min: 7, lines: [
    { k: 'think', who: 'MARCO', text: 'Des années que je teste des logiciels que personne ne regarde.' },
    { k: 'think', who: 'MARCO', text: 'Pour une fois, quelqu’un me remarque. Pourquoi ça a ce goût-là ?' }] },
  { img: '21', desc: 'Marco repousse discrètement les tests du pilote', cam: 'push', mood: 'tension', min: 7, fx: {
    labels: [{ t: 1.0, x: .06, y: .14, text: 'TESTS PILOTE → « SPRINT SUIVANT »' }], sfx: [{ t: 1.0, type: 'clunk', amp: .4 }, { t: 2.4, type: 'clunk', amp: .4 }] }, lines: [
    { k: 'think', who: 'MARCO', text: 'Juste celui-là. Et celui-là. Ça ne change rien.', at: 2.6 }] },

  // ---------------- LA SPRINT REVIEW ET HÉLÈNE ----------------
  { img: '22', desc: 'Sprint Review : une seule story livrée, l’équipe abattue', cam: 'panR', mood: 'drama', min: 8, fx: {
    labels: [{ t: 1.0, x: .06, y: .14, text: 'SPRINT 3 — LIVRÉ : 1 / 7' }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Sprint Review.', at: .4 },
    { k: 'say', who: 'SOFIA', side: 'l', text: 'Une story sur sept. Les tests n’ont jamais été faits.', em: 'amère' },
    { k: 'say', who: 'REN', side: 'r', text: 'Marco, qu’est-ce qui s’est passé ?' },
    { k: 'say', who: 'MARCO', text: 'Manque de temps.', em: 'sans le regarder' }] },
  { img: '23', desc: 'Courbe de burndown à l’écran', cam: 'push', mood: 'sting', min: 5.5, fx: {
    sfx: [{ t: .3, type: 'sting' }], scouter: { label: 'CONFIANCE DE LA DIRECTION', steps: [[.8, '64 %'], [2.2, '38 %'], [3.6, '17 %']], alert: 4.2 } } },
  { img: '24', desc: 'Hélène convoque Ren dans son bureau', cam: 'push', mood: 'tension', min: 7, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Bureau de la Présidente. 18h.' },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Une story sur sept, Ren.' },
    { k: 'say', who: 'HÉLÈNE', side: 'l', text: 'Et on me rapporte certaines choses. Des réunions manquées. Des demandes inventées. Une équipe qui s’inquiète.' }] },
  { img: '26', desc: 'Gros plan Ren : « Ces choses viennent de qui ? »', cam: { z0: 1.0, x0: .5, y0: .45, z1: 1.15, x1: .5, y1: .42 }, mood: 'drama', lines: [
    { k: 'say', who: 'REN', text: 'Ces choses… elles viennent de qui ?', em: 'mâchoire serrée, il se retient' }] },
  { img: '25', desc: 'Gros plan Hélène : « Les résultats parleront »', cam: 'push', mood: 'drama', min: 7.5, fx: {
    gauge: { t: 3.6, from: .65, to: .58, x: 380, y: 640 } }, lines: [
    { k: 'say', who: 'HÉLÈNE', text: 'Peu importe d’où elles viennent.', em: 'froide' },
    { k: 'say', who: 'HÉLÈNE', text: 'Je vous ai donné trois mois. Il en reste deux. Les résultats parleront.' }] },

  // ---------------- YUKI ET LE TOIT ----------------
  { img: '27', desc: 'Yuki : « Tu as dormi combien d’heures ? »', cam: 'push', mood: 'soft', lines: [
    { k: 'say', who: 'YUKI', side: 'l', text: 'Tiens. Tu as dormi combien d’heures, cette nuit ?', em: 'inquiète, douce' },
    { k: 'say', who: 'REN', side: 'r', text: 'Assez.' },
    { k: 'say', who: 'YUKI', side: 'l', text: 'Ren. Combien ?' }] },
  { img: '28', desc: 'Ren, sourire forcé, regard vide', cam: { z0: 1.0, x0: .5, y0: .45, z1: 1.12, x1: .5, y1: .42 }, mood: 'doubt', lines: [
    { k: 'say', who: 'REN', text: 'Ça va, Yuki. Vraiment. Je gère.', em: 'sourire forcé' },
    { k: 'think', who: 'YUKI', text: 'Tu mens tellement mal, Ren.' }] },
  { img: '29', desc: 'Toit, nuit, pluie : Ren à genoux, post-its trempés', cam: 'pull', mood: 'drama', min: 9, fx: {
    rain: .45, lightning: [1.0] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Vendredi soir. Le toit de la Tour Monolithe.', at: .8 },
    { k: 'think', who: 'REN', text: 'Les post-its de la première rétro. « On veut être fiers de ce qu’on livre. »' },
    { k: 'think', who: 'REN', text: 'Je les ai laissés tomber. Tous.' }] },
  { img: '29', desc: 'Même plan, resserré : une voix derrière Ren', cam: { z0: 1.5, x0: .5, y0: .45, z1: 1.6, x1: .5, y1: .43 }, mood: 'night', min: 7, fx: { rain: .45 }, lines: [
    { k: 'off', who: 'JO', text: 'Il pleut, Scrum Master. Même les héros rentrent quand il pleut.', em: 'calme, amusé' },
    { k: 'say', who: 'REN', text: 'Qui… qui êtes-vous ?' }] },
  { img: '30', desc: 'Jo apparaît sous un auvent, cigarette électronique à la main', cam: 'push', mood: 'night', min: 9, fx: {
    rain: true, labels: [{ t: 4.6, x: .06, y: .14, text: 'MSG 23:47 — G. BASTION → R. TAKEDA — SUPPRIMÉ 08:58' }], sfx: [{ t: 4.6, type: 'beep' }] }, lines: [
    { k: 'say', who: 'JO', side: 'r', text: 'Jo. Sous-sol. Les serveurs. Personne ne me voit, et je vois tout.', em: 'calme' },
    { k: 'say', who: 'JO', side: 'r', text: 'Ton message de 23h47 ? Effacé de ta boîte.' },
    { k: 'say', who: 'JO', side: 'r', text: 'Pas de mes serveurs.' }] },
  { img: '29', desc: 'Retour au toit', cam: { z0: 1.2, x0: .5, y0: .5, z1: 1.1, x1: .5, y1: .5 }, mood: 'hope', min: 6.5, fx: { rain: .45 }, lines: [
    { k: 'say', who: 'REN', text: 'Alors je ne suis pas fou.', em: 'souffle coupé' },
    { k: 'off', who: 'JO', text: 'Non. Tu es fatigué. Ce n’est pas pareil.' }] },
  { img: '31', desc: 'Gros plan sur Jo sous la pluie', cam: { z0: 1.0, x0: .45, y0: .45, z1: 1.15, x1: .45, y1: .42 }, mood: 'hope', min: 7, fx: { rain: true }, lines: [
    { k: 'say', who: 'JO', side: 'r', text: 'Les fantômes laissent des traces, Ren. Il suffit de savoir où regarder.', at: .8 }] },

  // ---------------- CLIFFHANGER ----------------
  { img: 'R04', desc: 'Lundi : l’open space, une note de service', cam: 'panL', mood: 'tension', min: 7, fx: {
    darken: .3, labels: [{ t: 1.0, x: .06, y: .14, text: 'NOTE DE SERVICE — EFFET IMMÉDIAT' }, { t: 2.2, x: .06, y: .24, text: 'Yuki (équipe pilote) : réaffectée à la maintenance Paie (bât. B).' }, { t: 3.4, x: .06, y: .34, text: 'Signé : G. Bastion' }],
    sfx: [{ t: 1.0, type: 'fax', amp: .5 }] }, lines: [
    { k: 'narr', who: 'NARRATEUR', text: 'Lundi matin.', at: .2 }] },
  { img: '32', desc: 'Yuki vide son bureau dans un carton, en larmes', cam: 'push', mood: 'drama', min: 7, lines: [
    { k: 'whisper', who: 'YUKI', pos: [.06, .1], text: 'Il a dit que j’étais « trop proche du Scrum Master ».', em: 'la voix qui tremble', at: 1.2 }] },
  { img: '33', desc: 'Ren arrive trop tard, Yuki s’éloigne dans le couloir', cam: 'pull', mood: 'drama', min: 7, lines: [
    { k: 'say', who: 'REN', side: 'l', text: 'Yuki ! Attends !', em: 'trop tard' },
    { k: 'say', who: 'YUKI', side: 'r', text: 'Ce n’est pas ta faute, Ren. Ne le laisse pas te faire croire ça.' }] },
  { img: '34', desc: 'Gérard observe la scène derrière ses stores', cam: 'push', mood: 'villain', min: 6.5, fx: {
    glint: [{ t: .8, x: .5, y: .35 }] }, lines: [
    { k: 'think', who: 'GÉRARD', text: 'Isoler, ce sera pour la semaine prochaine.', at: 1.2 },
    { k: 'think', who: 'GÉRARD', text: 'Mais on peut prendre un peu d’avance.' }] },
  { type: 'black', mood: 'villain', min: 6, fx: {
    impact: [{ t: 1.2, text: 'PHASE 1 : ÉPUISER ✔', x: .5, y: .42, size: 64, sfx: 'impact', shake: 8, grad: ['#ffffff', '#ff9090', '#c01010'] },
      { t: 3.2, text: 'PHASE 2 : ISOLER', x: .5, y: .6, size: 64, sfx: 'impact', shake: 8, grad: ['#ffffff', '#ff9090', '#c01010'] }] } },
  { type: 'vs', left: '35', right: '36', labelL: 'REN TAKEDA', labelR: 'GÉRARD BASTION', top: 'ROUND 2', mood: 'epic', min: 7 },
  { img: '28', desc: 'Ren épuisé, la jauge descend à 50 % et clignote', cam: 'still', mood: 'drama', min: 8, fx: {
    darken: .5, gauge: { t: .6, from: .58, to: .5 } }, lines: [
    { k: 'think', who: 'REN', text: 'La moitié. Il m’en reste la moitié.', at: 3.6 }] },
  { img: 'R01', cam: 'push', mood: 'teaser', min: 12, fx: { darken: .35, nextEp: { t: .6, title: 'LE CRAQUAGE' }, logo2: 7.0, fadeOut: 1.4 } },
];

// ---------- compléments d'effets : un effet visuel et un bruitage par plan (les plans calmes restent discrets) ----------
(() => {
  const R = (u, v, ang, a = .32, col) => ({ sunbeams: { u, v, ang, a, n: 7, dust: 45, ...(col ? { col } : {}) } });          // rayons
  const L = (u, v, r, col = '150,195,255', pulse = .25, a = .4) => ({ glow: { u, v, r, col, pulse, flick: .12, a } });       // halo
  const T = (max = .35, end = 3, t = 0) => ({ tunnel: { t, end, max } });                                                    // vignette
  const H = (a = .4, b = 5) => ({ heartbeat: [a, b] });
  const S = (...l) => ({ sfx: l.map(([type, t, amp]) => ({ type, t, amp })) });
  const D = d => ({ darken: d });
  const CHAUD = '255,214,150', ROUGE = '255,70,55', FROID = '190,212,245';
  const PLUS = {
    3: [S(['whoosh', .2, .4])], 4: [S(['whoosh', .2, .5], ['clunk', .8, .3], ['clunk', 1.2, .3], ['clunk', 1.6, .3])], 5: [R(.1, .25, .7, .25, FROID)],
    6: [L(.33, .4, .28, CHAUD, .1), S(['clunk', .3, .6])], 7: [T(.4, 3), H(.5, 4.5)], 8: [T(.35, 2), S(['sting', .3, .4], ['murmur', .6, .3])],
    9: [{ glint: [{ t: 1.6, x: .42, y: .33 }] }, S(['murmur', .3, .5], ['glint', 1.6, .4])], 10: [D(.15), H(.3, 4.5)], 11: [L(.53, .5, .22, ROUGE, 1.2, .5)],
    12: [R(.55, .03, 1.3, .32), S(['clunk', .8, .2], ['clunk', 1.8, .2], ['clunk', 2.8, .2], ['clunk', 3.8, .2])], 14: [L(.86, .66, .32), S(['clunk', 1, .25], ['heartbeat', 2.5, .4])],
    15: [L(.56, .32, .28, '220,232,255'), S(['clunk', .4, .3], ['murmur', 1, .25])], 16: [S(['glint', .8, .4])], 18: [L(.33, .35, .28), S(['sting', .4, .45], ['heartbeat', 1.6, .5])],
    20: [R(.3, .1, .9, .22, FROID), S(['murmur', .4, .4])], 22: [D(.15), H(.8, 5)], 24: [T(.35, 4), S(['heartbeat', 1, .5], ['heartbeat', 3.2, .5])],
    25: [L(.82, .4, .26)], 26: [D(.14), S(['clunk', .6, .3], ['heartbeat', 2, .35])], 28: [L(.55, .28, .4, '150,180,255', .15, .25), S(['clunk', .3, .45])],
    29: [T(.45, 2.5), H(.3, 4.5)], 30: [R(.95, .05, 2.3, .22, FROID), S(['glint', .8, .25])], 31: [L(.46, .58, .24, CHAUD, .2, .35), S(['glint', .8, .25])],
    32: [D(.1), H(.8, 4.5)], 33: [S(['thunder', 1.4, .5])], 34: [S(['thunder', .6, .25])], 36: [S(['thunder', 2, .2])], 37: [S(['thunder', .8, .3])],
    39: [R(.9, .1, 2.4, .24), S(['clunk', .6, .4], ['clunk', 2.2, .3])], 40: [T(.45, 3, .6), S(['whoosh', .4, .5], ['heartbeat', 2.6, .5])], 41: [S(['clunk', .6, .35], ['glint', .8, .4])],
    44: [H(.5, 5)], 45: [S(['whoosh', .3, .4])]
  };
  for (const [n, L_] of Object.entries(PLUS)) { const sh = window.SHOTS[n - 1], f = sh.fx = sh.fx || {};
    for (const e of L_) for (const [k, v] of Object.entries(e)) if (k === 'sfx') f.sfx = (f.sfx || []).concat(v.filter(s => !(s.type === 'glint' && f.glint || s.type === 'thunder' && f.lightning || f.logo !== undefined || f.nextEp)));  // ces effets ont déjà leur son
      else if (f[k] === undefined) f[k] = v; }
})();
