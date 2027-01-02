// SCRUM FIGHTERS — moteur de montage « motion comic » à partir d'illustrations.
// Lit window.SHOTS (shots.js) et window.IMAGES / window.CUTS (images/manifest.js).
'use strict';
const W = 1280, H = 720;  // coordonnées logiques ; la toile peut être plus grande (?hd → 1920×1080)
const cv = document.getElementById('c'), c = cv.getContext('2d'), S = cv.width / W;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
const easeIO = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const easeSine = t => .5 - .5 * Math.cos(Math.PI * clamp(t));
const P = (t, a, b) => clamp((t - a) / (b - a));
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------- images ----------
const IMG = {}, CUT = {}, LAY = {};  // LAY : calques motion design (personnages / décor) de tools/moteur/layers.py
function loadImg(src) { return new Promise(r => { const im = new Image(); im.onload = () => r(im); im.onerror = () => r(null); im.src = src; }); }
window.READY = Promise.all([
  ...Object.entries(window.IMAGES || {}).map(([id, f]) => loadImg('images/' + f).then(im => { if (im) IMG[id] = im; })),
  ...Object.entries(window.CUTS || {}).map(([id, f]) => loadImg('images/' + f).then(im => { if (im) CUT[id] = im; })),
  ...Object.keys(window.LAYERS || {}).map(id => Promise.all([loadImg(`images/layers/${id}_bg.jpg`), loadImg(`images/layers/${id}_fg.png`)]).then(([bg, fg]) => { if (bg && fg) LAY[id] = { bg, fg }; })),
  document.fonts.ready.then(() => Promise.all([...document.fonts].map(f => f.load()))),
]);

// ---------- planning (durées calculées à partir des répliques) ----------
const NAMECOL = { 'AWA': '#b8920a', 'INGRID': '#c0302a', 'TIAGO': '#c0603a', 'CLARA': '#a8862a', 'LÉO': '#c8501e', 'VOYAGEUSE': '#2f6b4a', 'CHEF D’ÉQUIPE': '#4a5568', 'HARUTO': '#3f5f8a', 'MADAME HAYASHI': '#8a2040', 'RÉCEPTIONNISTE': '#5f6b78', 'JEUNE OKABE': '#3f5f80', 'FUMI': '#3d4a8f', 'KENJI': '#b0702a', 'MADAME ONO': '#4d7a3a', 'DIRECTEUR D’USINE': '#8a6a3a', 'OUVRIER': '#5a6a78', 'JEUNE HÉLÈNE': '#7a3fa0', 'ARMAND': '#50606e', 'DELORME': '#6b4a2c', 'ASSISTANT': '#4a6a8a', 'JEUNE GARDIEN': '#5b6b7a', 'PETITE YUKI': '#2e8b57', 'JEUNE YUKI': '#2e8b57', 'HANA': '#d8692f', 'PAPA': '#2b4a7d', 'LENOIR': '#7d4fa0', 'CHAUFFEUSE': '#9a2940', 'SATO': '#5a5f6e', 'MIKA': '#9a5a86', 'AOI': '#c89a10', 'POTIÈRE': '#b0452f', 'JEUNE JO': '#c0601a', 'INÈS': '#12808a', 'BOULANGÈRE': '#a06a30', 'JEUNE MARCO': '#c06a10', 'PÈRE': '#3f6488', 'DELMAS': '#7a4a2c', 'DÉVELOPPEUSE': '#b07a10', 'CHEFFE': '#4f7a66', 'JEUNE CHEF': '#6b7280', 'HOMME AU CARTON': '#6b5a4a', 'MÈRE': '#b0607a', 'CLIENTE': '#4a7a8a', 'CLAIRE': '#2f6b4a', 'JEUNE SOFIA': '#2e8b57', 'VICTOR': '#3a7fc0', 'ROSA': '#c0303a', 'AMIR': '#6b3a6b', 'NOUVELLE PO': '#a07a3a', 'EMPLOYÉ HEGEMON': '#4a4a5a', 'EMPLOYÉ': '#5b6b7a', 'NOUVEAU PO': '#3a7a6a', 'MANAGER': '#6b4a3a', 'JEUNE DAICHI': '#8a1c2b', 'JEUNE REN': '#2f6fd6', 'MEMBRE DU CONSEIL': '#4a4a5a', 'CHEF DE PHÉNIX': '#a0522d', 'NADIA': '#c99a1a', 'LINA': '#9aa3ad', 'DR MOREL': '#3a8a8a', 'OKABE': '#6b5a3a', 'KEVIN': '#4a7ab0', 'REN': '#2f6fd6', 'GÉRARD': '#b3202f', 'HÉLÈNE': '#7a3fa0', 'SOFIA': '#2e8b57', 'YUKI': '#d0508a', 'MARCO': '#c06a10', 'JO': '#5a3fa0', 'NARRATEUR': '#555', 'DAICHI': '#8a1c2b', 'COACH': '#8a1c2b', 'MONSIEUR H.': '#1d1d24', 'DÉV 1': '#5b6b7a', 'DÉV 2': '#7a5b6b' };
// Voix : window.VOICES (voix/voices.js) = { 'E01-023': durée en secondes, … }.
// Une réplique doublée dure exactement le temps de sa voix (+ un court souffle) ;
// sans voix, on garde l'estimation d'après la longueur du texte.
const VOICES = window.VOICES || {};
const EPN = window.EP_NUM || '01', LPRE = window.LINE_PREFIX || `E${EPN}`, lineId = n => `${LPRE}-${String(n).padStart(3, '0')}`;  // saison 2 : S2E01-001
const lineDur = l => VOICES[l.id] ? VOICES[l.id] + .2 : l.d || clamp(1.5 + l.text.length / 14, 2.2, 8.5);
const SCHED = [], EVENTS = [], MOODS = [], SHAKES = [], FLASHES = [], VOICE_CUES = [];
let TT = 0, LN = 0;
for (const [i, s] of window.SHOTS.entries()) {
  let t = s.lead ?? .5; const lines = [];
  for (const l0 of (s.lines || [])) {
    const l = { ...l0, id: lineId(++LN) }, d = lineDur(l), st = l.at ?? t;
    lines.push({ ...l, t0: st, t1: st + d }); t = Math.max(t, st + d + .3);
    if (VOICES[l.id]) VOICE_CUES.push({ id: l.id, t: TT + st, k: l.k, who: l.who || 'NARRATEUR' });
  }
  // HOLD : respiration en plus à la fin des plans (window.HOLD = { calme: s, dialogue: s }) — plus long sur les plans d'ambiance
  const talky = lines.some(l => l.k !== 'narr'), H0 = window.HOLD || {};
  const dur = Math.max(s.min || 4.5, t + (s.tail ?? .8)) + (s.hold ?? (talky ? H0.dialogue || 0 : H0.calme || 0));
  const sh = { ...s, n: i + 1, t0: TT, dur, lines }; SCHED.push(sh);
  const fx = s.fx || {}, at = x => TT + x;
  (fx.lightning || []).forEach(x => { EVENTS.push({ t: at(x), type: 'thunder', amp: .8 }); FLASHES.push([at(x), .4, .55]); });
  (fx.impact || []).forEach(m => { EVENTS.push({ t: at(m.t), type: m.sfx || 'impact', amp: m.amp || 1 }); if (m.shake) SHAKES.push([at(m.t), m.shake, .5]); if (m.flash) FLASHES.push([at(m.t), m.flash, 1]); });
  (fx.sfx || []).forEach(e => EVENTS.push({ t: at(e.t), type: e.type, amp: e.amp || 1 }));
  (fx.glint || []).forEach(g => EVENTS.push({ t: at(g.t), type: 'glint' }));
  if (fx.namecard) EVENTS.push({ t: at(fx.namecard.t), type: 'whoosh', amp: .7 });
  if (fx.logo !== undefined) { EVENTS.push({ t: at(fx.logo), type: 'impact' }); SHAKES.push([at(fx.logo), 16, .6]); FLASHES.push([at(fx.logo), .3, 1]); }
  if (fx.subtitle) EVENTS.push({ t: at(fx.subtitle.t), type: 'whoosh', amp: .8 });
  if (fx.scouter) { const sc = fx.scouter; sc.steps.forEach(([x]) => EVENTS.push({ t: at(x), type: 'beep' })); if (sc.alert && !sc.broken) EVENTS.push({ t: at(sc.alert), type: 'alarm' }); if (sc.glitch) EVENTS.push({ t: at(sc.glitch - .8), type: 'riser' }); if (sc.broken) { EVENTS.push({ t: at(sc.broken), type: 'glass' }); SHAKES.push([at(sc.broken), 12, .5]); FLASHES.push([at(sc.broken), .12, 1]); } }
  if (fx.heartbeat) for (let x = fx.heartbeat[0]; x < fx.heartbeat[1]; x += .85) EVENTS.push({ t: at(x), type: 'heartbeat', amp: .5 + (x - fx.heartbeat[0]) * .08 });
  [].concat(fx.count || []).forEach(G => (G.steps || [0, .25, .5, .75, 1].map(q => [lerp(G.t, G.end, q)])).forEach(([x]) => EVENTS.push({ t: at(x), type: 'beep', amp: .5 })));
  if (fx.swap) EVENTS.push({ t: at(fx.swap.t), type: 'clunk', amp: 1 });
  (fx.cut || []).forEach(x => { EVENTS.push({ t: at(x), type: 'clunk', amp: 1 }, { t: at(x), type: 'bam', amp: .35 }); SHAKES.push([at(x), 14, .3]); });
  (fx.goutte || []).forEach(g => EVENTS.push({ t: at(g.t + (g.d || .8)), type: 'goutte', amp: g.amp || .8 }));
  [].concat(fx.lettres || []).forEach(G => [...G.text].forEach((ch, i) => { if (ch !== ' ') EVENTS.push({ t: at(G.t + i * (G.pas || .09)), type: G.sfx || 'frappe', amp: G.amp || .5 }); }));
  if (fx.doors) EVENTS.push({ t: at(dur - .9), type: 'clunk' });
  if (fx.nextEp) EVENTS.push({ t: at(fx.nextEp.t + .6), type: 'impact', amp: .8 });
  if (s.type === 'vs') { EVENTS.push({ t: at(.2), type: 'impact' }, { t: at(.25), type: 'thunder', amp: .7 }, { t: at(1.7), type: 'whoosh', amp: .6 }); SHAKES.push([at(.2), 20, .6]); FLASHES.push([at(.2), .3, 1]); }
  const last = MOODS[MOODS.length - 1];
  if (last && last[2] === s.mood) last[1] = TT + dur; else MOODS.push([TT, TT + dur, s.mood || 'calm']);
  TT += dur;
}
const DURATION = TT;

// ---------- utilitaires de dessin ----------
function font(sz, fam = 'RC', w = 700, it = '') { c.font = `${it} ${w} ${sz}px ${fam}`; }
function wrap(text, maxW) { const ws = text.split(' '), out = []; let cur = ''; for (const w of ws) { const t = cur ? cur + ' ' + w : w; if (c.measureText(t).width > maxW && cur) { out.push(cur); cur = w; } else cur = t; } if (cur) out.push(cur); return out; }
function typed(lines, p) { let n = Math.floor(lines.reduce((a, l) => a + l.length, 0) * clamp(p)); return lines.map(l => { const s = l.slice(0, Math.max(0, n)); n -= l.length; return s; }); }
function rr(x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
function speedLines(cx, cy, n, col, inner, T, alpha = 1) {
  c.save(); c.globalAlpha = alpha; c.fillStyle = col; const f = Math.floor(T * 12);
  for (let i = 0; i < n; i++) { if (rnd(i * 7.3 + f * .37) < .3) continue; const a = i / n * Math.PI * 2 + rnd(i) * .05, w = .005 + rnd(i + f) * .012, r0 = inner * (.8 + rnd(i * 3 + f) * .6), R = 1700;
    c.beginPath(); c.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0); c.lineTo(cx + Math.cos(a - w) * R, cy + Math.sin(a - w) * R); c.lineTo(cx + Math.cos(a + w) * R, cy + Math.sin(a + w) * R); c.fill(); }
  c.restore();
}
function halftone(bg, dot, cx, cy, maxR = 6, step = 18) { c.fillStyle = bg; c.fillRect(0, 0, W, H); c.fillStyle = dot; for (let y = 0; y < H + step; y += step) for (let x = (y / step % 2) * step / 2; x < W + step; x += step) { const r = clamp(1 - Math.hypot(x - cx, y - cy) / 950) * maxR + .4; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } }
function rain(T, alpha = .3, n = 220) { c.strokeStyle = `rgba(190,205,255,${alpha})`; c.lineWidth = 1.4; c.beginPath(); for (let i = 0; i < n; i++) { const x = (rnd(i) * W * 1.1 + T * 90) % (W * 1.1) - 20, y = (rnd(i + 500) * H + T * 950 * (.8 + rnd(i + 77) * .4)) % (H + 60) - 30; c.moveTo(x, y); c.lineTo(x - 7, y + 28); } c.stroke(); }
function sparkle(x, y, s) { c.save(); c.translate(x, y); c.fillStyle = '#fff'; c.shadowColor = '#cdf'; c.shadowBlur = 24; c.beginPath(); c.moveTo(0, -s); c.quadraticCurveTo(0, 0, s, 0); c.quadraticCurveTo(0, 0, 0, s); c.quadraticCurveTo(0, 0, -s, 0); c.quadraticCurveTo(0, 0, 0, -s); c.fill(); c.restore(); }
// Fusion des auras (fx.auras) : flammes de couleur autour de chaque personnage, puis courants qui
// convergent vers l'aura centrale (hub), qui s'embrase et reste comme une surface d'eau calme.
const hexA = (h, a) => { const n = parseInt(h.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${clamp(a)})`; };
function glowDot(x, y, r, col, a) { if (a <= .004 || !(r > .5) || !isFinite(x + y)) return; const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, hexA(col, a)); g.addColorStop(.45, hexA(col, a * .45)); g.addColorStop(1, hexA(col, 0)); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 6.2832); c.fill(); }
function auras(A, lt, tf) {
  const t = lt - (A.t || 0); if (t < 0) return;
  const [r0] = A.rise || [0], [f0, f1] = A.flow || [3, 6.5], bt = A.burst ?? f1 + .1;
  const on = easeOut(P(t, r0, r0 + 1.2)), fl = easeIO(P(t, f0, f1)), die = 1 - P(t, bt - .3, bt + .5);
  const [hx, hy] = tf.map(A.hub.u, A.hub.v), U = tf.dw;
  c.save(); c.globalCompositeOperation = 'lighter';
  A.src.forEach((s, j) => {
    const [sx, sy] = tf.map(s.u, s.v), hw = (s.w || .07) * U, hh = (s.h || .35) * tf.dh;
    glowDot(sx, sy - hh * .2, hw * 2.2, s.col, .07 * on * (1 - fl * .6) * die * (1 + .25 * Math.sin(t * 5 + j)));
    const cx = lerp(sx, hx, .5), cy = Math.max(sy, hy) + .1 * tf.dh;  // courants en creux, au niveau de la table, sous les visages
    for (let i = 0; i < 80; i++) {
      const sp = .5 + rnd(i * 3.1 + j) * .5, ph = (t * sp + rnd(i * 1.7 + j * 9.3)) % 1;
      const x0 = sx + (rnd(i * 5.3 + j) - .5) * 2 * hw * (1 - ph * .5) + Math.sin(t * 3 + i) * hw * .2 * ph, y0 = sy - ph * hh;
      const q = clamp(fl * 1.7 - rnd(i * 2.9 + j * 4.1) * .7);  // départs échelonnés vers le centre
      let x = x0, y = y0, a = Math.sin(ph * Math.PI);
      if (q > 0) { const u = (t * .9 * sp + rnd(i * 8.7 + j)) % 1, px = (1 - u) * (1 - u) * sx + 2 * (1 - u) * u * cx + u * u * hx, py = (1 - u) * (1 - u) * (sy - hh * .15) + 2 * (1 - u) * u * cy + u * u * hy;
        x = lerp(x0, px, q); y = lerp(y0, py, q); a = lerp(a, Math.sin(u * Math.PI) * .9 + .1, q); }
      glowDot(x, y, hw * (.14 + .22 * (1 - ph)) * (.7 + rnd(i + j * 13) * .6), s.col, .17 * on * die * a);
    }
  });
  // aura centrale : grandit avec les courants, s'embrase, puis reste calme comme un lac
  const grow = easeOut(P(t, f0 + .4, bt)), b = P(t, bt, bt + 1.3), calm = P(t, bt, bt + .6);
  glowDot(hx, hy, U * (.1 + .12 * grow + .015 * Math.sin(t * 2.2)), A.hub.col, .05 + .13 * grow);
  if (b > 0 && b < 1) { glowDot(hx, hy, U * .32, '#cfe8ff', .16 * (1 - P(t, bt, bt + .5)));
    c.strokeStyle = hexA(A.hub.col, (1 - b) * .8); c.lineWidth = U * .012 * (1 - b) + 1; c.beginPath(); c.ellipse(hx, hy, U * (.04 + b * .55), U * (.03 + b * .3), 0, 0, 6.2832); c.stroke(); }
  if (calm > 0) {
    for (let i = 0; i < 60; i++) { const ph = (t * (.18 + rnd(i) * .2) + rnd(i * 4.4)) % 1, x = hx + (rnd(i * 6.1) - .5) * U * .22 + Math.sin(t * 1.3 + i) * U * .01, y = hy + U * .12 - ph * U * .32;
      glowDot(x, y, U * (.006 + rnd(i * 2.2) * .008), A.hub.col, .45 * calm * Math.sin(ph * Math.PI)); }
    for (let k = 0; k < 3; k++) { const r = ((t - bt) * .35 + k / 3) % 1; c.strokeStyle = hexA(A.hub.col, .35 * calm * (1 - r)); c.lineWidth = 2; c.beginPath(); c.ellipse(hx, hy + U * .1, U * (.05 + r * .2), U * (.012 + r * .045), 0, 0, 6.2832); c.stroke(); }
  }
  c.restore();
}
// ---------- effets d'ambiance (ajoutés pour l'épisode 5) ----------
// fx.wave {t, amp} : l'image ondule (crise de panique). fx.tunnel {t, end} : vignette qui se resserre en pulsant.
// fx.sunbeams {u, v, ang, a} : rayons de soleil et poussières. fx.ripples {u, v, r, flat, per, n, a, t} : ondes sur l'eau.
// fx.film : pellicule ancienne (grain, rayures, scintillement). fx.breath {line, x, y} : cercle de respiration calé sur les répliques.
const WB = document.createElement('canvas');
function waveWarp(Wv, lt) {
  const a = (Wv.amp || 8) * easeIO(P(lt, Wv.t || 0, (Wv.t || 0) + 2)); if (a <= .2) return;
  WB.width = cv.width; WB.height = cv.height; WB.getContext('2d').drawImage(cv, 0, 0);
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); const n = 72, hh = cv.height / n;
  for (let i = 0; i < n; i++) { const dx = (Math.sin(i * .33 + lt * 4.2) + .4 * Math.sin(i * .9 - lt * 7)) * a * S; c.drawImage(WB, 0, i * hh, cv.width, hh + 1, dx, i * hh, cv.width, hh + 1); }
  c.restore();
}
function tunnel(Tn, lt) {
  const q = easeIO(P(lt, Tn.t || 0, Tn.end || 6)), pulse = .5 + .5 * Math.sin(lt * (5 + q * 7)), r0 = lerp(H * .8, H * .3, q) * (1 - .05 * pulse);
  const g = c.createRadialGradient(W / 2, H / 2, r0 * .55, W / 2, H / 2, r0 * 1.6); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(12,0,0,${.15 + (Tn.max ?? .8) * q})`);
  c.fillStyle = g; c.fillRect(0, 0, W, H);
}
function sunbeams(Sb, lt, tf) {
  const a = easeOut(P(lt, Sb.t || 0, (Sb.t || 0) + 1.5)) * (Sb.a || .6); if (a <= 0) return; const [x, y] = tf.map(Sb.u, Sb.v), col = Sb.col || '255,238,195', nb = Sb.n ?? 9, sp = Sb.spread ?? .085;
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < nb; i++) {
    const ang = (Sb.ang ?? .6) + (i - (nb - 1) / 2) * sp + Math.sin(lt * .4 + i) * .015, len = 1700, w = .02 + rnd(i) * .03, fl = .6 + .4 * Math.sin(lt * .9 + i * 1.7);
    const g = c.createLinearGradient(x, y, x + Math.cos(ang) * len, y + Math.sin(ang) * len); g.addColorStop(0, `rgba(${col},${.2 * a * fl})`); g.addColorStop(1, `rgba(${col},0)`);
    c.fillStyle = g; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(ang - w) * len, y + Math.sin(ang - w) * len); c.lineTo(x + Math.cos(ang + w) * len, y + Math.sin(ang + w) * len); c.closePath(); c.fill();
  }
  for (let i = 0; i < (Sb.dust ?? 80); i++) {
    const px = ((rnd(i * 3.3) * W + Math.sin(lt * .3 + i) * 30 + lt * 6) % W + W) % W, py = ((rnd(i * 7.1) * H - lt * (4 + rnd(i) * 9)) % H + H) % H, sz = 1 + rnd(i * 1.9) * 2.2, tw = .5 + .5 * Math.sin(lt * 2 + i);
    c.fillStyle = `rgba(255,246,218,${.5 * a * tw})`; c.beginPath(); c.arc(px, py, sz, 0, 7); c.fill();
  }
  c.restore();
}
function ripples(R, lt, tf) {
  const t = lt - (R.t || 0); if (t < 0) return; const [x, y] = tf.map(R.u ?? .5, R.v ?? .5), per = R.per || 1.6, n = R.n || 4, fl = R.flat ?? .35, a0 = (R.a || .6) * easeOut(P(t, 0, .6));
  c.save(); c.globalCompositeOperation = R.dark ? 'source-over' : 'lighter';
  for (let i = 0; i < n; i++) {
    const k = (t / per + i / n) % 1, r = lerp(8, R.r || 420, easeOut(k)), a = a0 * (1 - k) * clamp(k * 6);
    c.lineWidth = R.w || 2.5; c.strokeStyle = `rgba(${R.col || '140,210,255'},${a})`; c.beginPath(); c.ellipse(x, y, r, r * fl, 0, 0, 7); c.stroke();
    c.lineWidth = 1.2; c.strokeStyle = `rgba(225,246,255,${a * .55})`; c.beginPath(); c.ellipse(x, y, r * .95, r * .95 * fl, 0, 0, 7); c.stroke();
  }
  c.restore();
}
function filmAge(F, T) {
  const k = F === true ? 1 : F, f = Math.floor(T * 24);
  c.save(); c.fillStyle = `rgba(255,248,230,${.05 * k * (rnd(f) * .8 + .2)})`; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 900 * k; i++) { c.fillStyle = rnd(i + f * 1.3) > .5 ? 'rgba(255,255,255,0.10)' : 'rgba(0,0,0,0.14)'; c.fillRect(rnd(i * 2.1 + f * .9) * W, rnd(i * 4.3 + f * .31) * H, 1.6, 1.6); }
  for (let i = 0; i < 3; i++) { if (rnd(i * 9.1 + Math.floor(f / 3) * .17) < .45) continue; const x = rnd(i * 3.7 + Math.floor(f / 3)) * W; c.strokeStyle = `rgba(235,235,225,${.2 + rnd(i + f) * .3})`; c.lineWidth = 1 + rnd(i * 5 + f); c.beginPath(); c.moveTo(x, 0); c.lineTo(x + (rnd(i + f * .5) - .5) * 8, H); c.stroke(); }
  if (rnd(f * .77) < .12) { c.fillStyle = 'rgba(20,20,20,0.5)'; c.beginPath(); c.arc(rnd(f * 1.1) * W, rnd(f * 2.2) * H, 2 + rnd(f) * 5, 0, 7); c.fill(); }
  const g = c.createRadialGradient(W / 2, H / 2, H * .3, W / 2, H / 2, H * .85); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${.5 * k})`); c.fillStyle = g; c.fillRect(0, 0, W, H); c.restore();
}
function breathCircle(B, lt, sh) {
  const L = sh.lines, i0 = B.line || 0; if (!L[i0] || !L[i0 + 1]) return;
  const t0 = L[i0].t0, t1 = L[i0 + 1].t0, t2 = L[i0 + 2] ? L[i0 + 2].t0 : t1 + 4; if (lt < t0 - .3) return;
  const q = lt < t1 ? easeSine(P(lt, t0, t1)) : 1 - easeSine(P(lt, t1, t2)), a = clamp((lt - t0 + .3) / .6) * (1 - P(lt, t2 + 1, t2 + 2)); if (a <= 0) return;
  const x = (B.x ?? .72) * W, y = (B.y ?? .55) * H, r = lerp(45, 125, q);
  c.save(); c.globalAlpha = a; c.globalCompositeOperation = 'lighter';
  const g = c.createRadialGradient(x, y, r * .2, x, y, r * 1.5); g.addColorStop(0, 'rgba(120,200,255,0.28)'); g.addColorStop(.7, 'rgba(80,160,255,0.10)'); g.addColorStop(1, 'rgba(80,160,255,0)');
  c.fillStyle = g; c.beginPath(); c.arc(x, y, r * 1.5, 0, 7); c.fill();
  c.globalCompositeOperation = 'source-over'; c.strokeStyle = 'rgba(205,238,255,0.9)'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, r, 0, 7); c.stroke();
  font(26); c.fillStyle = '#eaf6ff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(lt < t1 ? 'INSPIRE' : 'EXPIRE', x, y); c.restore();
}
// fx.glow {u, v, r, col, flick, pulse, a, t} : halo d'un écran ou d'un téléphone qui scintille.
function screenGlow(G, lt, tf) {
  const a0 = easeOut(P(lt, G.t || 0, (G.t || 0) + .4)) * (G.a ?? .5); if (a0 <= 0) return; const [x, y] = tf.map(G.u, G.v), f = Math.floor(lt * 24);
  const k = a0 * (1 - (G.flick ?? .25) * rnd(f * 1.37)) * (G.pulse ? .75 + .25 * Math.sin(lt * G.pulse * 6.283) : 1), r = (G.r || .3) * W;
  c.save(); c.globalCompositeOperation = 'lighter'; const g = c.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, `rgba(${G.col || '120,170,255'},${.45 * k})`); g.addColorStop(.4, `rgba(${G.col || '120,170,255'},${.18 * k})`); g.addColorStop(1, `rgba(${G.col || '120,170,255'},0)`);
  c.fillStyle = g; c.fillRect(0, 0, W, H); c.restore();
}
// fx.scan {a} : lignes de balayage et scintillement d'écrans.
function scanlines(Sc, lt) {
  const a = Sc.a ?? .25, f = Math.floor(lt * 24); c.save(); c.fillStyle = `rgba(0,0,0,${a * .5})`; for (let y = 0; y < H; y += 4) c.fillRect(0, y, W, 1.6);
  const by = ((lt * 140) % (H + 120)) - 60, g = c.createLinearGradient(0, by - 60, 0, by + 60); g.addColorStop(0, 'rgba(180,220,255,0)'); g.addColorStop(.5, `rgba(180,220,255,${a * .35})`); g.addColorStop(1, 'rgba(180,220,255,0)');
  c.globalCompositeOperation = 'lighter'; c.fillStyle = g; c.fillRect(0, by - 60, W, 120); c.fillStyle = `rgba(160,200,255,${a * .12 * rnd(f)})`; c.fillRect(0, 0, W, H); c.restore();
}
// fx.muffle {t, blur, amp} : acouphène, les bords de l'image se brouillent et ondulent légèrement.
function muffle(M, lt) {
  const q = easeIO(P(lt, M.t || 0, (M.t || 0) + 1.2)); if (q <= 0) return; WB.width = cv.width; WB.height = cv.height; WB.getContext('2d').drawImage(cv, 0, 0);
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.filter = `blur(${(M.blur || 7) * q * S}px)`; const dx = Math.sin(lt * 3) * (M.amp || 4) * q * S; c.drawImage(WB, dx, 0); c.filter = 'none';
  c.beginPath(); c.ellipse(cv.width / 2, cv.height * .45, cv.width * lerp(.8, .3, q), cv.height * lerp(.8, .34, q), 0, 0, 7); c.clip(); c.drawImage(WB, 0, 0); c.restore();
  c.save(); const g = c.createRadialGradient(W / 2, H * .45, H * .3, W / 2, H * .45, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${.45 * q})`); c.fillStyle = g; c.fillRect(0, 0, W, H); c.restore();
}
function black(a) { if (a > 0) { c.fillStyle = `rgba(0,0,0,${clamp(a)})`; c.fillRect(0, 0, W, H); } }
function impactText(lt, m) {
  if (lt < m.t || lt > (m.end ?? 99)) return;
  const p = P(lt, m.t, m.t + .16), s = lerp(2.3, 1, easeOut(p)), size = m.size || 100;
  c.save(); c.globalAlpha = Math.min(1, P(lt, m.t, m.t + .05)); c.translate(m.x * W, m.y * H); c.rotate(m.rot || 0); c.scale(s, s);
  c.font = `${size}px Bangers`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.lineWidth = size * .2; c.strokeStyle = '#000'; c.strokeText(m.text, 0, 0);
  const g = c.createLinearGradient(0, -size / 2, 0, size / 2); (m.grad || ['#fff8b0', '#ffc000', '#ff5a00']).forEach((col, i, a) => g.addColorStop(i / (a.length - 1), col)); c.fillStyle = g; c.fillText(m.text, 0, 0);
  c.restore();
}
function logo(cx, cy, s, a = 1) {
  c.save(); c.globalAlpha = a; c.translate(cx, cy); c.scale(s, s); c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  const draw = (t, y, sz) => { c.font = `${sz}px Bangers`; c.lineWidth = sz * .2; c.strokeStyle = '#000'; c.strokeText(t, 0, y); const g = c.createLinearGradient(0, y - sz / 2, 0, y + sz / 2); g.addColorStop(0, '#ffffff'); g.addColorStop(.45, '#7fd0ff'); g.addColorStop(1, '#1f5bff'); c.fillStyle = g; c.fillText(t, 0, y); };
  draw('SCRUM', -60, 130); draw('FIGHTERS', 60, 130); font(30); c.fillStyle = '#ffd400'; c.fillText(window.SEASON_TITLE || 'L\'ÉVEIL DU SPRINT', 0, 145);
  c.restore();
}

// ---------- bulles ----------
function bubble(lt, l, sh) {
  if (lt < l.t0 || lt > l.t1) return;
  const ap = easeOut(P(lt, l.t0, l.t0 + .22)), a = Math.min(ap, 1 - P(lt, l.t1 - .18, l.t1)); if (a <= 0) return;
  const k = l.k, typeP = P(lt, l.t0 + .1, l.t0 + .1 + l.text.length * .03);
  c.save(); c.globalAlpha = a; c.textBaseline = 'top'; c.textAlign = 'left';
  if (k === 'center') { c.restore(); return; }
  if (k === 'off' || k === 'narr') {
    const sz = k === 'off' ? 30 : 28; font(sz, 'RC', k === 'off' ? 700 : 400, 'italic');
    const w = k === 'off' ? 900 : Math.min(760, c.measureText(l.text).width + 60), lines = wrap(l.text, w - 48), h = lines.length * sz * 1.25 + 30;
    const x = k === 'off' ? (W - w) / 2 : l.pos ? l.pos[0] * W : 40, y = k === 'off' ? (l.y ?? H - h - 40) : l.pos ? l.pos[1] * H : 36;  // l.y : boîte off plus haute (écrans VS)
    c.fillStyle = k === 'off' ? 'rgba(8,10,18,0.78)' : '#f3e3a0'; rr(x, y, w, h, 6); c.fill(); c.strokeStyle = k === 'off' ? 'rgba(255,255,255,0.25)' : '#000'; c.lineWidth = 3; c.stroke();
    c.fillStyle = k === 'off' ? '#f1f4ff' : '#1a1408'; typed(lines, typeP).forEach((s, i) => c.fillText(s, x + 24, y + 15 + i * sz * 1.25));
    if (k === 'off' && l.who) { font(18); const nw = c.measureText(l.who).width + 20; c.fillStyle = NAMECOL[l.who] || '#444'; rr(x + 18, y - 14, nw, 26, 5); c.fill(); c.fillStyle = '#fff'; c.fillText(l.who + ' (off)', x + 28, y - 10); }
    c.restore(); return;
  }
  const whisper = k === 'whisper', sz = l.size || (whisper ? 24 : 29); font(sz, 'RC', whisper ? 400 : 700, (k === 'think' || whisper) ? 'italic' : '');
  const w = l.w || (whisper ? 330 : 540), lines = wrap(l.text, w - 46), h = lines.length * sz * 1.25 + 32;
  const side = l.side || sh.side || 'r';
  const x = l.pos ? l.pos[0] * W : side === 'l' ? 40 : W - 40 - w, y = l.pos ? l.pos[1] * H : (l.y ?? 40);
  const sc = .86 + .14 * ap; c.translate(x + w / 2, y + h / 2); c.scale(sc, sc); c.translate(-(x + w / 2), -(y + h / 2));
  c.fillStyle = whisper ? 'rgba(235,235,240,0.92)' : '#fff'; c.strokeStyle = '#000'; c.lineWidth = whisper ? 2 : 3.5;
  rr(x, y, w, h, 28); c.fill(); if (k === 'think' || whisper) c.setLineDash([9, 6]); c.stroke(); c.setLineDash([]);
  c.fillStyle = '#111'; font(sz, 'RC', whisper ? 400 : 700, (k === 'think' || whisper) ? 'italic' : '');
  typed(lines, typeP).forEach((s, i) => c.fillText(s, x + 23, y + 16 + i * sz * 1.25));
  if (l.who && !whisper) { font(18); const label = k === 'think' ? l.who + ' (pensée)' : l.who; const nw = c.measureText(label).width + 20; c.fillStyle = NAMECOL[l.who] || '#333'; rr(x + 18, y - 14, nw, 26, 5); c.fill(); c.fillStyle = '#fff'; c.fillText(label, x + 28, y - 10); }
  c.restore();
}

// ---------- caméra ----------
const CAMS = { push: [1.03, .5, .5, 1.15, .5, .5], pull: [1.15, .5, .5, 1.03, .5, .5], panR: [1.18, .42, .5, 1.18, .58, .5], panL: [1.18, .58, .5, 1.18, .42, .5], up: [1.25, .5, .68, 1.12, .5, .38], down: [1.2, .5, .38, 1.2, .5, .62], still: [1.04, .5, .5, 1.08, .5, .5] };
function camAt(cam, p) {
  const a = typeof cam === 'object' ? [cam.z0, cam.x0, cam.y0, cam.z1, cam.x1, cam.y1] : (CAMS[cam] || CAMS.still), e = .3 * easeSine(p) + .7 * clamp(p);  // mouvement continu : pas d'arrêt à chaque coupe
  return [lerp(a[0], a[3], e), lerp(a[1], a[4], e), lerp(a[2], a[5], e)];
}
function drawImg(im, cam, p, sh, T, lt) { // renvoie la transformation image → écran
  const [z, cx, cy] = camAt(cam, p), s = Math.max(W / im.width, H / im.height) * z, dw = im.width * s, dh = im.height * s;
  const x = clamp(W / 2 - cx * dw, W - dw, 0), y = clamp(H / 2 - cy * dh, H - dh, 0);
  const L = sh && !sh.flat && LAY[sh.img];
  if (!L) { c.drawImage(im, x, y, dw, dh); return { x, y, dw, dh, map: (u, v) => [x + u * dw, y + v * dh] }; }
  // Motion design : décor et personnages sur deux calques.
  c.drawImage(L.bg, x, y, dw, dh);  // décor reconstruit sans les personnages
  const [z0, cx0, cy0] = camAt(cam, 0);
  // parallaxe : les personnages, plus proches, bougent davantage que le décor
  const fs = 1.003 + (z - z0) * .15, fw = dw * fs, fh0 = dh * fs;
  // respiration lente, et léger élan quand le personnage parle (réplique doublée en cours)
  const talking = (sh.lines || []).some(l => VOICES[l.id] && l.k !== 'narr' && l.k !== 'center' && lt >= l.t0 && lt < l.t1 - .2);
  const breath = .003 * Math.sin(2 * Math.PI * T / 3.4) + (talking ? .002 * Math.max(0, Math.sin(2 * Math.PI * 2.3 * T)) : 0);
  const fh = fh0 * (1 + breath), rot = .0012 * Math.sin(2 * Math.PI * T / 5.3);
  const fx = x + (dw - fw) / 2 - (cx - cx0) * dw * .15, fy = y + dh - fh - (cy - cy0) * dh * .15;
  c.save(); c.translate(fx + fw / 2, fy + fh); c.rotate(rot); c.drawImage(L.fg, -fw / 2, -fh, fw, fh); c.restore();
  return { x, y, dw, dh, map: (u, v) => [x + u * dw, y + v * dh] };
}
function placeholder(sh, lt) {
  const g = c.createLinearGradient(0, 0, W, H); g.addColorStop(0, '#141826'); g.addColorStop(1, '#262b3d'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  c.strokeStyle = 'rgba(255,255,255,0.18)'; c.lineWidth = 2; c.setLineDash([14, 10]); c.strokeRect(60, 60, W - 120, H - 120); c.setLineDash([]);
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '86px Bangers'; c.fillStyle = 'rgba(255,255,255,0.22)'; c.fillText('PLAN ' + sh.img, W / 2, H / 2 - 40);
  font(26, 'RC', 400, 'italic'); c.fillStyle = 'rgba(255,255,255,0.45)'; c.fillText('Illustration à venir — ' + (sh.desc || ''), W / 2, H / 2 + 30); c.textAlign = 'left';
  return { map: (u, v) => [u * W, v * H] };
}
function scouterHUD(T, lt, sc, tf) {
  const broken = sc.broken && lt >= sc.broken, alert = sc.alert && lt >= sc.alert;
  let val = '…'; for (const [x, v] of sc.steps) if (lt >= x) val = v;
  if (sc.glitch && lt >= sc.glitch && !broken) val = String(20000 + (rnd(Math.floor(lt * 20)) * 80000 | 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
  if (broken) val = 'ERREUR';
  const col = alert ? 'rgba(255,90,90,0.95)' : 'rgba(90,255,160,0.95)';
  c.save(); c.fillStyle = alert ? 'rgba(255,40,40,0.14)' : 'rgba(0,255,120,0.14)'; c.fillRect(0, 0, W, H);
  c.fillStyle = 'rgba(0,0,0,0.16)'; for (let y = (T * 60) % 4; y < H; y += 4) c.fillRect(0, y, W, 1);
  const [tx, ty] = sc.target ? tf.map(...sc.target) : [W / 2 + Math.sin(T * 1.5) * 140, H * .5];
  c.strokeStyle = col; c.fillStyle = col; c.lineWidth = 3; const r = 95 + Math.sin(T * 6) * 6;
  c.beginPath(); c.arc(tx, ty, r, 0, 7); c.stroke(); c.lineWidth = 6; c.beginPath(); c.arc(tx, ty, r * .62, T * 3, T * 3 + 4); c.stroke(); c.lineWidth = 2;
  c.beginPath(); c.moveTo(tx - r - 40, ty); c.lineTo(tx - r + 20, ty); c.moveTo(tx + r - 20, ty); c.lineTo(tx + r + 40, ty); c.moveTo(tx, ty - r - 40); c.lineTo(tx, ty - r + 20); c.moveTo(tx, ty + r - 20); c.lineTo(tx, ty + r + 40); c.stroke();
  c.lineWidth = 4; for (const [x, y, dx, dy] of [[30, 30, 1, 1], [W - 30, 30, -1, 1], [30, H - 30, 1, -1], [W - 30, H - 30, -1, -1]]) { c.beginPath(); c.moveTo(x, y + dy * 60); c.lineTo(x, y); c.lineTo(x + dx * 60, y); c.stroke(); }
  font(24); c.textBaseline = 'top'; c.fillText('ANALYSE EN COURS' + '.'.repeat(1 + Math.floor(T * 3) % 3), 60, 56);
  c.fillStyle = 'rgba(0,0,0,0.6)'; c.fillRect(50, H - 150, 640, 104); c.strokeRect(50, H - 150, 640, 104); c.fillStyle = col;
  font(24); c.fillText(sc.label, 70, H - 140); c.font = '56px Bangers'; c.fillText(val, 70, H - 108);
  if (alert && !broken && Math.floor(T * 4) % 2 === 0) { c.font = '44px Bangers'; c.textAlign = 'center'; c.fillStyle = '#ff4a4a'; c.fillText(sc.label.includes('AGILIT') ? 'ALERTE : AGILITÉ CRITIQUE' : 'ALERTE : NIVEAU ANORMAL', W / 2, 110); c.textAlign = 'left'; }
  if (broken) { const p = easeOut(P(lt, sc.broken, sc.broken + .3)); c.strokeStyle = 'rgba(255,255,255,0.9)'; c.lineWidth = 2.5;
    for (let i = 0; i < 12; i++) { let x = tx, y = ty; const a = i / 12 * Math.PI * 2 + rnd(i) * .4; c.beginPath(); c.moveTo(x, y); for (let k = 0; k < 6 * p; k++) { x += Math.cos(a + (rnd(i * 9 + k) - .5) * .8) * 70; y += Math.sin(a + (rnd(i * 7 + k) - .5) * .8) * 70; c.lineTo(x, y); } c.stroke(); } }
  c.restore();
}
// fx.snow {a, n, wind, box [u0, v0, u1, v1]} : neige qui tombe, partout ou seulement derrière une vitre
function snow(N, T, tf) {
  c.save(); if (N.box) { const [x0, y0] = tf.map(N.box[0], N.box[1]), [x1, y1] = tf.map(N.box[2], N.box[3]); c.beginPath(); c.rect(x0, y0, x1 - x0, y1 - y0); c.clip(); }
  const n = N.n || 160, w = N.wind ?? 26; c.fillStyle = '#fff';
  for (let i = 0; i < n; i++) { const d = .35 + .65 * rnd(i + 9), x = ((rnd(i) * (W + 60) + T * w * d + Math.sin(T * .9 + i) * 16) % (W + 60) + W + 60) % (W + 60) - 30, y = (rnd(i + 300) * (H + 30) + T * 78 * d) % (H + 30) - 15; c.globalAlpha = (N.a ?? .7) * d; c.beginPath(); c.arc(x, y, (N.box ? 1.7 : 3.4) * d, 0, 7); c.fill(); }
  c.restore();
}
// fx.tag {u, v, text, size, rot, sy, t} : inscription qui suit l'image (« C'EST FAIT » sur le bouton)
function tag(G, lt, tf) {
  const a = easeOut(P(lt, G.t || 0, (G.t || 0) + .25)); if (a <= 0) return; const [x, y] = tf.map(G.u, G.v), sz = G.size * tf.dw, ls = G.text.split('|');
  c.save(); c.globalAlpha = a; c.translate(x, y); c.rotate(G.rot || 0); c.scale(1, G.sy || 1); c.font = `${sz}px Bangers`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.lineWidth = sz * .14; c.strokeStyle = G.edge || 'rgba(6,70,28,.85)'; c.fillStyle = G.col || '#fff'; if (G.lw) c.lineWidth = sz * G.lw;
  ls.forEach((s, i) => { const yy = (i - (ls.length - 1) / 2) * sz * 1.02; c.strokeText(s, 0, yy); c.fillText(s, 0, yy); }); c.restore();
}
// fx.count {t, end, from, to, x, y, label, col, steps} : compteur animé (steps : une valeur par palier)
function count(G, lt) {
  if (lt < G.t) return; const q = P(lt, G.t, G.end), n = G.steps ? G.steps.filter(([t]) => lt >= t).pop()?.[1] ?? G.from : String(Math.round(lerp(G.from, G.to, easeIO(q)))).replace(/(\d)(?=(\d{3})+$)/g, '$1 ');
  c.save(); c.globalAlpha = P(lt, G.t, G.t + .3); c.translate(G.x * W, G.y * H); c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  c.font = '96px Bangers'; c.lineWidth = 16; c.strokeStyle = '#000'; c.strokeText(n, 0, 0); c.fillStyle = G.col || '#ffd400'; c.fillText(n, 0, 0);
  const lab = G.steps?.filter(([t, , l]) => lt >= t && l).pop()?.[2] ?? G.label;  // libellé propre à une étape
  if (lab) { font(24); const w = c.measureText(lab).width + 26; c.fillStyle = 'rgba(0,0,0,.8)'; rr(-w / 2, 54, w, 36, 6); c.fill(); c.fillStyle = '#fff'; c.fillText(lab, 0, 73); } c.restore();
}
// fx.grille {t, n, a} : les barres d'un planning tombent du haut de l'écran et deviennent les barreaux d'une grille
function grille(G, lt) {
  const n = G.n || 11, cols = ['#5b86b8', '#d8a848', '#6fa873', '#c56068'];
  for (let i = 0; i < n; i++) { const t0 = G.t + ((i * 5) % n) * .1, q = P(lt, t0, t0 + .32); if (q <= 0) continue; const w = 34, x = (i + .5) * W / n - w / 2, h = H * q * q; c.save(); c.globalAlpha = G.a ?? .5; c.fillStyle = cols[i % 4]; c.strokeStyle = '#000'; c.lineWidth = 5; c.fillRect(x, -10, w, h + 20); c.strokeRect(x, -10, w, h + 20); c.fillStyle = 'rgba(255,255,255,.22)'; c.fillRect(x + 5, -10, 6, h + 20); c.restore(); }
}
// fx.pivot {t, d, n} : un tableau à roulettes pivote (devant blanc : trois cartes ; dos gris foncé : n cartes)
function pivot(G, lt) {
  const q = easeIO(P(lt, G.t, G.t + (G.d || 1.6))), co = Math.cos(q * Math.PI), k = Math.max(.02, Math.abs(co)), back = co < 0, bw = 900, bh = 430, sk = Math.sin(q * Math.PI) * .12;
  c.save(); c.globalAlpha = easeOut(P(lt, .1, .5)); c.translate(W / 2, H / 2 - 20); c.strokeStyle = '#8b929c'; c.lineWidth = 12;
  c.beginPath(); c.moveTo(-bw * .54 * k, -70); c.lineTo(-bw * .54 * k, 330); c.moveTo(bw * .54 * k, -70); c.lineTo(bw * .54 * k, 330); c.stroke();
  c.transform(k, back ? sk : -sk, 0, 1, 0, 0); c.fillStyle = back ? '#33363c' : '#f2f4f6'; c.fillRect(-bw / 2, -bh / 2, bw, bh); c.strokeStyle = '#a7aeb8'; c.lineWidth = 14; c.strokeRect(-bw / 2, -bh / 2, bw, bh);
  const card = (x, y, col) => { c.fillStyle = 'rgba(0,0,0,.3)'; c.fillRect(x + 5, y + 6, 84, 84); c.fillStyle = col; c.fillRect(x, y, 84, 84); };
  if (!back) for (let i = 0; i < 3; i++) card(-190 + i * 148, -50, '#f3cf4a');
  else for (let i = 0; i < (G.n || 14); i++) card(-bw / 2 + 48 + (i % 7) * 120, i < 7 ? -140 : 40, '#cfd3d9');
  c.restore();
}
// fx.confetti {t, n} : confettis qui retombent
function confetti(G, lt) {
  const t = lt - G.t; if (t < 0) return; const cols = ['#ffd24a', '#4ab8ff', '#ff5f6d', '#7dff9f', '#ffffff'];
  c.save(); for (let i = 0; i < (G.n || 90); i++) { const v = 150 + rnd(i * 2.3) * 150, y = -40 - rnd(i * 5.1) * 420 + t * v, x = rnd(i * 3.7) * W + Math.sin(t * 2 + i) * 26; if (y > H + 20) continue; c.save(); c.translate(x, y); c.rotate(t * (2 + rnd(i) * 4) + i); c.scale(1, Math.cos(t * 5 + i)); c.globalAlpha = .9; c.fillStyle = cols[i % 5]; c.fillRect(-7, -4, 14, 8); c.restore(); } c.restore();
}
// fx.chute {t, n, cols, w, h, v, wind, a, box} : pétales, feuilles ou post-its qui tombent en tournoyant
function chute(G, T, lt, tf) {
  const a = (G.a ?? .9) * easeOut(P(lt, G.t || 0, (G.t || 0) + .8)); if (a <= 0) return; const cols = G.cols || ['#ffc9dc', '#ffe3ee', '#f7a9c4'], sz = G.w || 11, hh = G.h || sz * .62;
  c.save(); for (let i = 0; i < (G.n || 26); i++) {
    const d = .5 + .5 * rnd(i + 5), v = (G.v || 70) * d, w = (G.wind ?? 34) * d, x = ((rnd(i * 3.1) * (W + 120) + T * w + Math.sin(T * 1.1 + i) * 30) % (W + 120) + W + 120) % (W + 120) - 60, y = (rnd(i * 7.7) * (H + 80) + T * v) % (H + 80) - 40;
    c.save(); c.translate(x, y); c.rotate(Math.sin(T * .9 + i * 2) * 1.2 + i); c.scale(1, .35 + .65 * Math.abs(Math.cos(T * 1.6 + i * 1.3))); c.globalAlpha = a * (.55 + .45 * d); c.fillStyle = cols[i % cols.length];
    if (G.carre) c.fillRect(-sz * d, -sz * d, 2 * sz * d, 2 * sz * d); else { c.beginPath(); c.ellipse(0, 0, sz * d, hh * d, 0, 0, 7); c.fill(); }
    c.restore();
  } c.restore();
}
// fx.horloges {t, a, list [{x, y, r, col, h, v, v2, t2}]} : horloges rondes sans chiffre (h : heure de départ, v : tours d'aiguille par seconde, v2 : vitesse à partir de t2)
function horloges(G, lt) {
  const a = (G.a ?? 1) * easeOut(P(lt, G.t || 0, (G.t || 0) + .5)) * (1 - P(lt, (G.end || 99) - .5, G.end || 99)); if (a <= 0) return;
  G.list.forEach(k => {
    const t2 = k.t2 ?? 99, tr = k.h / 12 + ((k.v || 0) * Math.min(lt, t2) + (k.v2 ?? 0) * Math.max(0, lt - t2)) / 12, x = k.x * W, y = k.y * H, r = k.r;
    c.save(); c.globalAlpha = a; c.translate(x, y); c.fillStyle = k.col; c.strokeStyle = '#0a0a0a'; c.lineWidth = 6; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill(); c.stroke();
    c.fillStyle = '#f5f2e8'; c.lineWidth = 3; c.beginPath(); c.arc(0, 0, r * .82, 0, 7); c.fill(); c.stroke(); c.lineCap = 'round';
    for (let i = 0; i < 12; i++) { c.save(); c.rotate(i * Math.PI / 6); c.lineWidth = i % 3 ? 3 : 6; c.beginPath(); c.moveTo(0, -r * .74); c.lineTo(0, -r * (i % 3 ? .66 : .6)); c.stroke(); c.restore(); }
    c.save(); c.rotate(tr * 2 * Math.PI); c.lineWidth = r * .07; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -r * .4); c.stroke(); c.restore();
    c.save(); c.rotate(tr * 24 * Math.PI); c.lineWidth = r * .045; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -r * .62); c.stroke(); c.restore();
    c.fillStyle = '#0a0a0a'; c.beginPath(); c.arc(0, 0, r * .05, 0, 7); c.fill(); c.restore();
  });
}
// fx.vapeur {u, v, r, h, a} : vapeur qui monte d'une tasse
function vapeur(G, lt, tf) {
  const [x, y] = tf.map(G.u, G.v), r = (G.r || .02) * tf.dw, h = (G.h || .22) * tf.dh, a = (G.a || .16) * easeOut(P(lt, G.t || 0, (G.t || 0) + 1.2)); if (a <= 0) return;
  for (let i = 0; i < 22; i++) { const ph = (lt * .16 + rnd(i * 1.9)) % 1; glowDot(x + Math.sin(ph * 5 + lt * .8 + i) * r * (.3 + ph * 1.3), y - ph * h, r * (.7 + ph * 1.6), '#ffffff', a * Math.sin(ph * Math.PI)); }
}
// fx.cut [t…] : coupe au montage (clac, écran noir d'un dixième de seconde, secousse)
// fx.viewfinder {t, time, focus} : viseur de caméra (cadre, REC clignotant, durée filmée ; focus : durée d'une mise au point hésitante)
function viewfinder(V, lt) {
  const t = lt - (V.t || 0); if (t < 0) return; const m = 44, L = 70; c.save(); c.strokeStyle = 'rgba(255,255,255,.85)'; c.lineWidth = 4;
  for (const [x, y, dx, dy] of [[m, m, 1, 1], [W - m, m, -1, 1], [m, H - m, 1, -1], [W - m, H - m, -1, -1]]) { c.beginPath(); c.moveTo(x, y + dy * L); c.lineTo(x, y); c.lineTo(x + dx * L, y); c.stroke(); }
  c.lineWidth = 2; c.globalAlpha = .6; c.beginPath(); c.moveTo(W / 2 - 16, H / 2); c.lineTo(W / 2 + 16, H / 2); c.moveTo(W / 2, H / 2 - 16); c.lineTo(W / 2, H / 2 + 16); c.stroke(); c.globalAlpha = 1;
  if (V.focus && t < V.focus + .8) { const ok = t > V.focus, r = 150 + (ok ? 0 : 26 * Math.sin(t * 7)); c.strokeStyle = ok ? 'rgba(110,255,150,.95)' : 'rgba(255,255,255,.7)'; c.lineWidth = 3; c.strokeRect(W / 2 - r, H * .4 - r * .8, 2 * r, 1.6 * r); }
  if (t % 1 < .6) { c.fillStyle = '#ff2222'; c.shadowColor = '#ff2222'; c.shadowBlur = 18; c.beginPath(); c.arc(m + 34, m + 36, 11, 0, 7); c.fill(); c.shadowBlur = 0; }
  font(30); c.textBaseline = 'middle'; c.fillStyle = '#fff'; c.strokeStyle = 'rgba(0,0,0,.7)'; c.lineWidth = 5; c.lineJoin = 'round'; c.strokeText('REC', m + 56, m + 37); c.fillText('REC', m + 56, m + 37);
  const n = Math.floor((V.time || 0) + t), tc = [n / 3600, n / 60 % 60, n % 60].map(x => String(Math.floor(x)).padStart(2, '0')).join(':'); c.textAlign = 'right'; c.strokeText(tc, W - m - 22, m + 37); c.fillText(tc, W - m - 22, m + 37); c.restore();
}
// fx.wash {from, a, t, end} : la couleur s'éteint. fx.rainBox [u0, v0, u1, v1] : pluie derrière une vitre seulement.
function wash(G, lt) { const a = (typeof G === 'number' ? G : lerp(G.from || 0, G.a, easeIO(P(lt, G.t || 0, G.end || 2)))); c.save(); c.globalCompositeOperation = 'saturation'; c.globalAlpha = a; c.fillStyle = '#808080'; c.fillRect(0, 0, W, H); c.restore(); }
function gauge(x, y, fill, a, warn, col = '#2ee86b', label = 'RÉSISTANCE DE REN') {
  c.save(); c.globalAlpha = a; c.fillStyle = 'rgba(10,12,22,.72)'; rr(x - 18, y - 62, 672, 92, 10); c.fill(); font(26); c.fillStyle = '#fff'; c.textBaseline = 'middle'; c.fillText(label, x, y - 40);
  for (let i = 0; i < 10; i++) { const on = i < Math.round(fill * 10); c.fillStyle = on ? (warn ? '#ffb02e' : col) : '#222'; c.strokeStyle = '#000'; c.lineWidth = 3; c.fillRect(x + i * 52, y - 18, 46, 36); c.strokeRect(x + i * 52, y - 18, 46, 36); }
  c.font = '48px Bangers'; c.fillStyle = col; c.fillText(Math.round(fill * 100) + ' %', x + 540, y + 2); c.restore();
}

// ---------- effets ajoutés pour le hors-série 10 ----------
// fx.gris {from, a, t, end} : l'usine passe au gris-bleu, seul le jaune (la corde) garde sa couleur. fx.vif {from, a, t, end} : les couleurs s'avivent.
const GRISC = {};
function grisJaune(id) {
  if (GRISC[id]) return GRISC[id]; const im = IMG[id], k = document.createElement('canvas'); k.width = im.width; k.height = im.height; const g = k.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0);
  const D = g.getImageData(0, 0, k.width, k.height), d = D.data;
  for (let i = 0; i < d.length; i += 4) {
    const r = d[i], v = d[i + 1], b = d[i + 2], mx = Math.max(r, v, b), mn = Math.min(r, v, b), sat = mx ? (mx - mn) / mx : 0, h = r >= v && v >= b && mx > mn ? 60 * (v - b) / (mx - mn) : 0;
    const q = clamp((h - 34) / 6) * clamp((sat - .34) / .14) * clamp((mx - 95) / 40), l = .3 * r + .59 * v + .11 * b;  // q : part de jaune de la corde
    d[i] = lerp(l * .9, r, q); d[i + 1] = lerp(l * .98, v, q); d[i + 2] = lerp(Math.min(255, l * 1.1 + 4), b, q);
  }
  g.putImageData(D, 0, 0); return GRISC[id] = k;
}
const niveau = (G, lt) => typeof G === 'number' ? G : lerp(G.from || 0, G.a, easeIO(P(lt, G.t || 0, G.end || 2)));
function vif(G, lt) { const a = niveau(G, lt); if (a <= .01) return; WB.width = cv.width; WB.height = cv.height; WB.getContext('2d').drawImage(cv, 0, 0); c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.filter = `saturate(${1 + a}) brightness(${1 + a * .08})`; c.drawImage(WB, 0, 0); c.restore(); }
// fx.goutte [{t, u, v0, v1, d, r, s, w}] : une goutte se forme, tombe de v0 à v1 et fait des ondes
function goutte(G, lt, tf) {
  const t = lt - G.t, d = G.d || .8; if (t < -.6) return; const [x, y0] = tf.map(G.u, G.v0), y1 = tf.map(G.u, G.v1)[1], s = G.s || 9;
  c.save(); if (t < d) { const q = t < 0 ? 0 : (t / d) ** 2, y = lerp(y0, y1, q), k = t < 0 ? 1 + t / .6 : 1, e = 1 + q * .8;
    c.translate(x, y); c.scale(k, k * e); c.shadowColor = '#cfeaff'; c.shadowBlur = 16; c.fillStyle = 'rgba(214,240,255,.95)'; c.beginPath(); c.moveTo(0, -s * 2); c.quadraticCurveTo(s, -s * .2, s * .85, s * .3); c.arc(0, s * .3, s * .85, 0, Math.PI); c.quadraticCurveTo(-s, -s * .2, 0, -s * 2); c.fill();
    c.fillStyle = '#fff'; c.beginPath(); c.arc(-s * .25, s * .1, s * .2, 0, 7); c.fill(); }
  else { const u = t - d; c.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 4; i++) { const q = (u - i * .28) / 1.9; if (q <= 0 || q >= 1) continue; const r = (G.r || 200) * easeOut(q); c.strokeStyle = `rgba(${G.col || '190,232,255'},${(1 - q) * .8})`; c.lineWidth = 3.5 * (1 - q) + 1; c.beginPath(); c.ellipse(x, y1, r, r * (G.flat ?? .32), 0, 0, 7); c.stroke(); }
    if (u < .6) for (let i = 0; i < 9; i++) { const a = -Math.PI * (.12 + .76 * i / 8), v = (150 + rnd(i) * 90) * (G.r || 200) / 200; c.fillStyle = `rgba(225,244,255,${1 - u / .6})`; c.beginPath(); c.arc(x + Math.cos(a) * v * u * .7, y1 + Math.sin(a) * v * u + 420 * u * u, s * .3, 0, 7); c.fill(); } }
  c.restore();
}
// fx.oiseaux {t, u, v, n, col} : des oiseaux s'envolent
function oiseaux(G, lt, tf) {
  const t = lt - (G.t || 0); if (t < 0 || t > 6) return; const [x0, y0] = tf.map(G.u, G.v); c.save(); c.lineCap = 'round'; c.strokeStyle = G.col || '#2f3a33'; c.lineJoin = 'round';
  for (let i = 0; i < (G.n || 7); i++) { const d = t - i * .09; if (d < 0) continue; const dir = G.dir || 1, sp = 120 + rnd(i) * 110, x = x0 + dir * (d * sp + d * d * 22) + (rnd(i * 3) - .5) * 60, y = y0 - d * (70 + rnd(i * 5) * 70) - d * d * 12 + (rnd(i * 7) - .5) * 50, s = (9 + rnd(i * 2) * 7) * (1 + d * .1), w = Math.sin(d * 17 + i * 2) * s * .8;
    c.globalAlpha = clamp(1.3 - d / 4); c.lineWidth = s * .28; c.beginPath(); c.moveTo(x - s, y - w); c.quadraticCurveTo(x - s * .4, y - w * .2, x, y); c.quadraticCurveTo(x + s * .4, y - w * .2, x + s, y - w); c.stroke(); }
  c.restore();
}
// fx.jet {u, v, a, v0, n, w} : gerbe d'eau
function jet(G, lt, tf) {
  const t = lt - (G.t || 0); if (t < 0) return; const [x, y] = tf.map(G.u, G.v), ground = tf.map(0, G.sol ?? .97)[1], sc = tf.dw / 1280; c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < (G.n || 90); i++) { const life = .9, q = ((t + rnd(i) * life) % life) / life, u = q * life, a = (G.ang ?? 2.5) + (rnd(i * 3) - .5) * (G.w || .5), v = (G.v0 || 190) * (.7 + rnd(i * 7) * .6) * sc, px = x + Math.cos(a) * v * u, py = y + Math.sin(a) * v * u + 430 * sc * u * u; if (py > ground) continue;
    c.fillStyle = `rgba(215,242,255,${.7 * (1 - q * .7)})`; c.beginPath(); c.arc(px, py, (1.5 + rnd(i * 5) * 3) * sc, 0, 7); c.fill(); }
  c.restore();
}
// fx.onde {t, u, v, col, d} : une grande onde de couleur traverse l'image
function onde(G, lt, tf) {
  const [x, y] = tf.map(G.u, G.v); [].concat(G.t).forEach(t0 => { for (let i = 0; i < 3; i++) { const q = (lt - t0 - i * .22) / (G.d || 1.6); if (q <= 0 || q >= 1) continue; const r = 1500 * easeOut(q) * (G.k || 1);
    c.save(); c.globalCompositeOperation = 'lighter'; const g = c.createRadialGradient(x, y, Math.max(0, r - 150), x, y, r + 20); g.addColorStop(0, `rgba(${G.col},0)`); g.addColorStop(.75, `rgba(${G.col},${(G.a || .6) * (1 - q)})`); g.addColorStop(1, `rgba(${G.col},0)`); c.fillStyle = g; c.fillRect(0, 0, W, H); c.restore(); } });
}
// fx.file {a} : le monde file à l'horizontale autour d'un personnage immobile (u0 à u1)
function file(G, lt, T) {
  const a = (G.a || .5) * P(lt, G.t || 0, (G.t || 0) + 1); if (a <= 0) return; const f = Math.floor(T * 20); c.save();
  for (let i = 0; i < 46; i++) { const y = H * (.2 + .75 * rnd(i * 3.3)), L = 180 + rnd(i * 7) * 420, v = 1500 + rnd(i * 5) * 1800, dir = i % 2 ? 1 : -1, X = ((rnd(i) * 2600 + lt * v) % (W + 2 * L)) - L, x = dir > 0 ? X : W - X, m = clamp((Math.abs(x - W / 2) - 130) / 160);
    const g = c.createLinearGradient(x - L / 2, 0, x + L / 2, 0); g.addColorStop(0, 'rgba(225,235,245,0)'); g.addColorStop(.5, `rgba(225,235,245,${a * m * (.5 + .5 * rnd(i + f))})`); g.addColorStop(1, 'rgba(225,235,245,0)'); c.fillStyle = g; c.fillRect(x - L / 2, y, L, 2 + rnd(i) * 6); }
  c.restore();
}

// ---------- effets ajoutés pour la saison 3 ----------
// fx.flammes [{u, v, w, h, col, a, t, end, flick}] : aura de flammes qui monte derrière un personnage (v : les pieds ; flick : part du temps où elle grésille)
function flammes(G, lt, tf) {
  const t0 = G.t || 0, e = G.end ?? 999, on = easeOut(P(lt, t0, t0 + .8)) * (1 - P(lt, e - .35, e)); if (on <= .01) return;
  let k = on * (G.a ?? 1); if (G.flick) k *= rnd(Math.floor(lt * 14) * 1.7) < G.flick ? .1 : 1;
  const [x, y] = tf.map(G.u, G.v), hw = (G.w || .08) * tf.dw, hh = (G.h || .6) * tf.dh; c.save(); c.globalCompositeOperation = 'lighter';
  glowDot(x, y - hh * .5, hw * 2.6, G.col, .16 * k * (1 + .2 * Math.sin(lt * 4)));
  for (let i = 0; i < (G.n || 90); i++) { const ph = (lt * (.45 + rnd(i * 3.1) * .5) + rnd(i * 1.7)) % 1, cote = i % 2 ? 1 : -1, x1 = x + cote * hw * (.55 + .5 * rnd(i * 5.3)) * (1 - ph * .55) + Math.sin(lt * 3 + i) * hw * .16 * ph;
    glowDot(x1, y - ph * hh * 1.05, hw * (.16 + .26 * (1 - ph)) * (.7 + rnd(i * 2.3) * .6), G.col, .2 * k * Math.sin(ph * Math.PI)); }
  c.restore();
}
// fx.sepia a : souvenir, teinte brun doré et bords assombris
function sepia(a, lt) { const k = a * easeOut(P(lt, 0, .5)); c.save(); c.globalCompositeOperation = 'color'; c.globalAlpha = k; c.fillStyle = '#b48a4e'; c.fillRect(0, 0, W, H); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; const g = c.createRadialGradient(W / 2, H * .48, H * .42, W / 2, H * .48, H * 1.02); g.addColorStop(0, 'rgba(30,18,6,0)'); g.addColorStop(1, `rgba(30,18,6,${.75 * k})`); c.fillStyle = g; c.fillRect(0, 0, W, H); c.restore(); }
// fx.carte {t, end, x, y, s, n} : carte de France, n entreprises s'allument ; une seule est bleue
const FR = [[.5, 0], [.62, .07], [.78, .15], [.98, .25], [.9, .42], [.83, .52], [.92, .66], [.93, .8], [.74, .86], [.62, .97], [.36, .9], [.27, .84], [.31, .62], [.24, .48], [.0, .33], [.03, .25], [.22, .27], [.2, .13], [.3, .2], [.42, .12]];
const dansFR = (x, y) => { let k = false; for (let i = 0, j = FR.length - 1; i < FR.length; j = i++) { const [a, b] = FR[i], [d, e] = FR[j]; if ((b > y) !== (e > y) && x < (d - a) * (y - b) / (e - b) + a) k = !k; } return k; };
const VILLES = []; for (let i = 0; VILLES.length < 400 && i < 4000; i++) { const x = rnd(i * 1.37), y = rnd(i * 2.91 + 5); if (dansFR(x, y)) VILLES.push([x, y]); }
function carte(G, lt) {
  const a = easeOut(P(lt, G.t, G.t + .8)); if (a <= 0) return; const X = G.x * W, Y = G.y * H, s = G.s || 480, nb = Math.floor(400 * easeIO(P(lt, G.t + .6, G.end))); c.save(); c.globalAlpha = a;
  c.beginPath(); FR.forEach(([x, y], i) => c[i ? 'lineTo' : 'moveTo'](X + x * s, Y + y * s)); c.closePath(); c.fillStyle = 'rgba(20,34,62,.55)'; c.fill(); c.strokeStyle = 'rgba(150,185,235,.75)'; c.lineWidth = 2.5; c.lineJoin = 'round'; c.stroke(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < nb; i++) { const [x, y] = VILLES[i], tw = .55 + .45 * Math.sin(lt * (2 + rnd(i) * 3) + i); glowDot(X + x * s, Y + y * s, 8, '#ffb648', .75 * tw * a); }
  glowDot(X + .52 * s, Y + .2 * s, 34, '#4ab0ff', .9 * a * (.7 + .3 * Math.sin(lt * 5))); glowDot(X + .52 * s, Y + .2 * s, 9, '#e8f6ff', a); c.restore();
}
// fx.lettres {t, text, x, y, size, pas, grad, out, sortie} : lettres frappées une à une (out : elles s'effacent une à une à partir de cet instant)
function lettres(G, lt) {
  const sz = G.size || 110, pas = G.pas || .09; c.save(); c.font = `${sz}px Bangers`; c.textBaseline = 'middle'; c.textAlign = 'center'; c.lineJoin = 'round'; c.lineWidth = sz * .18; c.strokeStyle = '#000';
  const L = [...G.text], ws = L.map(ch => c.measureText(ch).width * 1.03); let x = G.x * W - ws.reduce((a, b) => a + b, 0) / 2;
  const g = c.createLinearGradient(0, -sz / 2, 0, sz / 2); (G.grad || ['#fffbe6', '#ffd45a', '#b87a10']).forEach((col, i, a) => g.addColorStop(i / (a.length - 1), col));
  L.forEach((ch, i) => { const t0 = G.t + i * pas, q = P(lt, t0, t0 + .16), o = G.out === undefined ? 1 : 1 - P(lt, G.out + i * (G.sortie || .1), G.out + i * (G.sortie || .1) + .6); if (q > 0 && o > 0 && ch !== ' ') { const e = lerp(1.9, 1, easeOut(q)); c.save(); c.globalAlpha = q * o; c.translate(x + ws[i] / 2, G.y * H - (1 - o) * 18); c.scale(e, e); c.strokeText(ch, 0, 0); c.fillStyle = g; c.fillText(ch, 0, 0); c.restore(); } x += ws[i]; });
  c.restore();
}

// ---------- rendu d'un plan ----------
function drawShot(sh, T) {
  const lt = T - sh.t0, p = lt / sh.dur, fx = sh.fx || {};
  if (fx.film) { const f = Math.floor(T * 24); c.translate((rnd(f * 1.7) - .5) * 2.5, (rnd(f * 2.9) - .5) * 2.5); }
  let tf = { map: (u, v) => [u * W, v * H], dw: W, dh: H };
  if (sh.type === 'black') { c.fillStyle = '#000'; c.fillRect(0, 0, W, H); for (let i = 0; i < 50; i++) { c.fillStyle = `rgba(120,150,255,${.12 + rnd(i) * .25})`; c.beginPath(); c.arc((rnd(i * 3) * W + T * 8) % W, (rnd(i * 5) * H - T * 12 * rnd(i + 1) + H) % H, 1 + rnd(i * 7) * 2, 0, 7); c.fill(); } }
  else if (sh.type === 'parallax') {
    const bg = IMG[sh.bg]; if (bg) { c.save(); c.filter = 'blur(4px) brightness(0.55)'; drawImg(bg, 'panR', p); c.restore(); }
    const cut = CUT[sh.cut]; if (cut) { const s = H * 1.05 / cut.height, dw = cut.width * s; c.drawImage(cut, lerp(-360, -40, easeOut(P(lt, 0, 2.2))) + W / 2 - dw / 2 + 120, H - cut.height * s + 30, dw, cut.height * s); }
  }
  else if (sh.type === 'vs') {
    const q = easeOut(P(lt, .2, .6));
    c.save(); c.beginPath(); c.moveTo(0, 0); c.lineTo(W * .58, 0); c.lineTo(W * .42, H); c.lineTo(0, H); c.closePath(); c.clip();
    halftone('#06142e', '#123a7a', 300, 300); speedLines(300, 340, 80, 'rgba(200,220,255,0.2)', 200, T);
    const L = CUT[sh.left]; if (L) { const s = H * 1.08 / L.height, dw = L.width * s; c.drawImage(L, lerp(-900, -330, q), H - L.height * s + 20, dw, L.height * s); } c.restore();
    c.save(); c.beginPath(); c.moveTo(W * .58, 0); c.lineTo(W, 0); c.lineTo(W, H); c.lineTo(W * .42, H); c.closePath(); c.clip();
    halftone(...(sh.bgR || ['#1c0508', '#4a0d16']), 980, 300); speedLines(980, 340, 80, sh.ligneR || 'rgba(255,200,200,0.14)', 200, T);
    const R = CUT[sh.right]; if (R) { const s = H * 1.08 / R.height, dw = R.width * s; c.drawImage(R, lerp(W + 300, 310, q), H - R.height * s + 20, dw, R.height * s); } c.restore();
    c.save(); c.strokeStyle = '#eef3ff'; c.lineWidth = 5; c.shadowColor = '#9bf'; c.shadowBlur = 30; c.beginPath(); let x = W * .58, y = 0; c.moveTo(x, y); for (let i = 0; i < 12; i++) { x = lerp(W * .58, W * .42, (i + 1) / 12) + (rnd(i + Math.floor(T * 12)) - .5) * 40; y = (i + 1) / 12 * H; c.lineTo(x, y); } c.stroke(); c.restore();
    if (sh.avance) { const q2 = easeIO(P(lt, sh.avance.t, sh.avance.end)), x1 = lerp(W * 1.05, W * (sh.avance.x ?? .3), q2), g = c.createLinearGradient(x1, 0, W, 0); g.addColorStop(0, `rgba(${sh.avance.col},0)`); g.addColorStop(.45, `rgba(${sh.avance.col},${.3 * q2})`); g.addColorStop(1, `rgba(${sh.avance.col},${.42 * q2})`); c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = g; c.fillRect(0, 0, W, H); c.restore(); }
    impactText(lt, { t: .2, text: 'VS', x: .5, y: .5, size: 200 });
    if (lt > .9) { c.save(); c.globalAlpha = easeOut(P(lt, .9, 1.3)); c.font = '44px Bangers'; c.fillStyle = '#fff'; c.strokeStyle = '#000'; c.lineWidth = 8; c.lineJoin = 'round'; const lL = sh.labelL ?? 'PILOTE SCRUM', lR = sh.labelR ?? 'AGILE RELEASE TRAIN'; c.strokeText(lL, 60, 680); c.fillText(lL, 60, 680); c.textAlign = 'right'; c.strokeText(lR, W - 60, 680); c.fillText(lR, W - 60, 680); c.restore(); }
    impactText(lt, { t: 1.7, text: sh.top ?? '3 MOIS', x: .5, y: sh.topY ?? .13, size: sh.topSize || 80, grad: ['#ffffff', '#ff9090', '#ff2020'] });
  }
  else { const im = IMG[sh.img]; tf = im ? drawImg(im, sh.cam || 'still', p, sh, T, lt) : placeholder(sh, lt); }

  if (fx.viewfinder?.focus && lt < fx.viewfinder.focus) { c.save(); c.setTransform(1, 0, 0, 1, 0, 0); WB.width = cv.width; WB.height = cv.height; WB.getContext('2d').drawImage(cv, 0, 0); c.filter = `blur(${(3 + 4 * Math.abs(Math.sin(lt * 2.4))) * (1 - .6 * lt / fx.viewfinder.focus) * S}px)`; c.drawImage(WB, 0, 0); c.restore(); }
  // effets
  if (fx.gris && IMG[sh.img]) { const a = niveau(fx.gris, lt); if (a > .01) { c.save(); c.globalAlpha = a; drawImg(grisJaune(sh.img), sh.cam || 'still', p, null, T, lt); c.restore(); } }
  if (fx.vif) vif(fx.vif, lt);
  if (fx.sepia) sepia(fx.sepia, lt);
  // fx.swap {t, img, d} : fondu vers une variante de la même image (la lampe change de couleur), même cadrage
  if (fx.swap && lt > fx.swap.t && IMG[fx.swap.img]) { c.save(); c.globalAlpha = P(lt, fx.swap.t, fx.swap.t + (fx.swap.d ?? .12)); drawImg(IMG[fx.swap.img], sh.cam || 'still', p, null, T, lt); c.restore(); }
  if (fx.wave) waveWarp(fx.wave, lt);
  if (fx.tunnel) tunnel(fx.tunnel, lt);
  if (fx.heartbeat && lt >= fx.heartbeat[0] && lt < fx.heartbeat[1] + .6) {  // battement de cœur : les bords s'assombrissent à chaque coup
    const q = (lt - fx.heartbeat[0]) % .85, a = .34 * (Math.exp(-q * 9) + .6 * (q > .18 ? Math.exp(-(q - .18) * 9) : 0));
    const g = c.createRadialGradient(W / 2, H / 2, H * .42, W / 2, H / 2, H * 1.05); g.addColorStop(0, 'rgba(40,0,0,0)'); g.addColorStop(1, `rgba(40,0,0,${Math.min(.5, a)})`); c.fillStyle = g; c.fillRect(0, 0, W, H);
  }
  if (fx.darken) black(fx.darken);
  if (fx.muffle) muffle(fx.muffle, lt);
  if (fx.dim) black(lerp(fx.dim.from || 0, fx.dim.to, easeIO(P(lt, fx.dim.t || 0, fx.dim.end || sh.dur))));
  [].concat(fx.glow || []).forEach(G => screenGlow(G, lt, tf));
  if (fx.scan) scanlines(fx.scan, lt);
  if (fx.speed) speedLines(W / 2, H / 2, 110, 'rgba(255,255,255,0.5)', 300, T, fx.speed);
  if (fx.rain) rain(T, fx.rain);
  if (fx.rainBox) { c.save(); c.beginPath(); (Array.isArray(fx.rainBox[0]) ? fx.rainBox : [fx.rainBox]).forEach(B => { const [x0, y0] = tf.map(B[0], B[1]), [x1, y1] = tf.map(B[2], B[3]); c.rect(x0, y0, x1 - x0, y1 - y0); }); c.clip(); rain(T, .32); c.restore(); }
  if (fx.grille) grille(fx.grille, lt);
  if (fx.pivot) pivot(fx.pivot, lt);
  [].concat(fx.vapeur || []).forEach(G => vapeur(G, lt, tf));
  if (fx.snow) snow(fx.snow, T, tf);
  [].concat(fx.tag || []).forEach(G => tag(G, lt, tf));
  if (fx.wash) wash(fx.wash, lt);
  [].concat(fx.sunbeams || []).forEach(B => sunbeams(B, lt, tf));
  [].concat(fx.ripples || []).forEach(R => ripples(R, lt, tf));
  if (fx.film) filmAge(fx.film, T);
  if (fx.breath) breathCircle(fx.breath, lt, sh);
  if (fx.viewfinder) viewfinder(fx.viewfinder, lt);
  (fx.cut || []).forEach(t => { if (lt >= t && lt < t + .1) black(1); else if (lt >= t + .1 && lt < t + .16) { c.fillStyle = 'rgba(255,255,255,.35)'; c.fillRect(0, 0, W, H); } });
  if (fx.scouter) scouterHUD(T, lt, fx.scouter, tf);
  (fx.labels || []).forEach(L => { if (lt < L.t) return; c.save(); c.globalAlpha = easeOut(P(lt, L.t, L.t + .2)); font(22); const w = c.measureText(L.text).width + 26, x = L.x * W, y = L.y * H; c.fillStyle = 'rgba(0,0,0,0.65)'; c.fillRect(x, y, w, 40); c.strokeStyle = 'rgba(90,255,160,0.95)'; c.lineWidth = 2; c.strokeRect(x, y, w, 40); c.fillStyle = 'rgba(120,255,170,1)'; c.textBaseline = 'middle'; c.fillText(L.text, x + 13, y + 21); c.restore(); });
  (fx.posterLabels || []).forEach(([t, u, v, tt], i) => { const t0 = tt ?? .6 + i * .5, a = easeOut(P(lt, t0, t0 + .3)); if (a <= 0) return; const [x, y] = tf.map(u, v); c.save(); c.globalAlpha = a; font(24); c.textAlign = 'center'; c.textBaseline = 'middle'; const w = c.measureText(t).width + 24; c.fillStyle = 'rgba(20,20,30,0.85)'; rr(x - w / 2, y - 18, w, 36, 6); c.fill(); c.fillStyle = '#fff'; c.fillText(t, x, y); c.restore(); });
  if (fx.board) { const b = fx.board, [x0, y0] = tf.map(b.u0, b.v0), [x1, y1] = tf.map(b.u1, b.v1); c.save(); c.fillStyle = '#f4f6f4'; c.fillRect(x0, y0, x1 - x0, y1 - y0); font(b.size || 30, 'RC', 700, 'italic'); c.fillStyle = '#1b2a6b'; c.textAlign = 'center'; c.textBaseline = 'middle'; const ls = wrap(b.text, x1 - x0 - 24); typed(ls, P(lt, b.t, b.t + b.text.length * .05)).forEach((l, i) => c.fillText(l, (x0 + x1) / 2, (y0 + y1) / 2 + (i - (ls.length - 1) / 2) * (b.size || 30) * 1.25)); c.restore(); }
  if (fx.file) file(fx.file, lt, T);
  if (fx.jet) jet(fx.jet, lt, tf);
  if (fx.oiseaux) oiseaux(fx.oiseaux, lt, tf);
  [].concat(fx.onde || []).forEach(G => onde(G, lt, tf));
  (fx.goutte || []).forEach(G => goutte(G, lt, tf));
  if (fx.auras) auras(fx.auras, lt, tf);
  [].concat(fx.flammes || []).forEach(G => flammes(G, lt, tf));
  if (fx.carte) carte(fx.carte, lt);
  [].concat(fx.lettres || []).forEach(G => lettres(G, lt));
  if (fx.confetti) confetti(fx.confetti, lt);
  if (fx.horloges) horloges(fx.horloges, lt);
  [].concat(fx.chute || []).forEach(G => chute(G, T, lt, tf));
  (fx.glint || []).forEach(g => { const q = P(lt, g.t, g.t + .6); if (q > 0 && q < 1) { const [x, y] = tf.map(g.x, g.y); sparkle(x, y, (g.s || 50) * Math.sin(q * Math.PI)); } });
  (fx.impact || []).forEach(m => impactText(lt, m));
  if (fx.namecard) { const n = fx.namecard, q = easeOut(P(lt, n.t, n.t + .5)) * (1 - P(lt, (n.out || 99) - .4, n.out || 99)); if (q > 0) { c.save(); c.translate(lerp(W + 50, 0, q), 0); c.fillStyle = 'rgba(0,0,0,0.88)'; c.beginPath(); c.moveTo(760, 500); c.lineTo(W, 480); c.lineTo(W, 640); c.lineTo(720, 660); c.closePath(); c.fill(); c.font = '68px Bangers'; c.fillStyle = '#fff'; c.textBaseline = 'alphabetic'; c.fillText(n.title, 790, 570); font(24); c.fillStyle = n.col; c.fillText(n.sub, 796, 614); c.restore(); } }
  if (fx.logo !== undefined && lt > fx.logo) { const s = lerp(1.8, 1, easeOut(P(lt, fx.logo, fx.logo + .25))); speedLines(W / 2, H / 2 - 20, 90, 'rgba(255,255,255,0.18)', 260, T); logo(W / 2, H / 2 - 30, s * .95); }
  if (fx.subtitle && lt > fx.subtitle.t) { c.save(); c.globalAlpha = easeOut(P(lt, fx.subtitle.t, fx.subtitle.t + .5)); c.fillStyle = 'rgba(0,0,0,0.75)'; const sy = fx.subtitle.y ?? 590; c.fillRect(0, sy, W, 64); font(38); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(fx.subtitle.text, W / 2, sy + 32); c.restore(); }
  if (fx.nextEp && lt > fx.nextEp.t) { c.save(); c.globalAlpha = P(lt, fx.nextEp.t, fx.nextEp.t + .5); font(34); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('PROCHAIN ÉPISODE', W / 2, 150); c.restore(); impactText(lt, { t: fx.nextEp.t + .6, text: fx.nextEp.title, x: .5, y: .35, size: 96, grad: ['#f0e0ff', '#a070d0', '#4a2070'] }); }
  if (fx.gauge !== undefined) { const g = typeof fx.gauge === 'number' ? { t: fx.gauge, from: 0, to: 1 } : fx.gauge; if (lt > g.t) { c.save(); c.scale(g.s || 1, g.s || 1); gauge(g.x || 260, g.y || 470, lerp(g.from, g.to, easeIO(P(lt, g.t + .5, g.t + 2.2))), P(lt, g.t, g.t + .4), g.to < g.from && lt > g.t + 2.2 && Math.floor(lt * 3) % 2 === 0, g.col, g.label); c.restore(); } }
  [].concat(fx.count || []).forEach(G => count(G, lt));
  if (fx.logo2 && lt > fx.logo2) logo(W / 2, fx.logo2y ?? 640, fx.logo2y ? .5 : .34, P(lt, fx.logo2, fx.logo2 + .5));
  if (fx.doors) { const d = easeIO(P(lt, sh.dur - 3.2, sh.dur - .9)) * W / 2; if (d > 0) for (const s of [-1, 1]) { const x0 = s < 0 ? 0 : W - d, g = c.createLinearGradient(x0, 0, x0 + d, 0); g.addColorStop(0, '#8a9099'); g.addColorStop(.5, '#c9ced6'); g.addColorStop(1, '#7b818a'); c.fillStyle = g; c.fillRect(x0, 0, d, H); c.strokeStyle = '#222'; c.lineWidth = 4; c.strokeRect(x0, 0, d, H); } if (lt > sh.dur - .9) black(1); }
  // textes centrés (narrateur sur fond noir)
  let ci = 0;
  for (const l of sh.lines) if (l.k === 'center') { if (lt >= l.t0) { font(36, 'RC', 400, 'italic'); c.fillStyle = '#e6ebff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(l.text.slice(0, Math.floor(l.text.length * P(lt, l.t0, l.t0 + l.text.length * .045))), W / 2, 290 + ci * 60); c.textAlign = 'left'; } ci++; }
  for (const l of sh.lines) bubble(lt, l, sh);
  // fondus
  const fin = sh.fadeIn ?? (sh.type === 'black' || SCHED[sh.n - 2]?.type === 'black' ? .4 : XFADING ? 0 : .18);
  black(1 - P(lt, 0, fin));
  if (fx.fadeOut) black(P(lt, sh.dur - fx.fadeOut, sh.dur));
}

const XF = .35, BUF = document.createElement('canvas'); BUF.width = cv.width; BUF.height = cv.height; let XFADING = false;
function shakeAt(T) { let dx = 0, dy = 0; for (const [t, a, d] of SHAKES) if (T >= t && T < t + d) { const k = a * (1 - (T - t) / d); dx += (rnd(T * 91.7) - .5) * 2 * k; dy += (rnd(T * 53.3 + 7) - .5) * 2 * k; } return [dx, dy]; }
function render(T) {
  c.setTransform(S, 0, 0, S, 0, 0); c.globalAlpha = 1; c.imageSmoothingQuality = 'high'; c.filter = 'none'; c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
  const sh = SCHED.find(s => T >= s.t0 && T < s.t0 + s.dur) || SCHED[SCHED.length - 1];
  const [dx, dy] = shakeAt(T), lay = s => { c.save(); c.translate(dx, dy); c.scale(1.02, 1.02); c.translate(-W * .01, -H * .01); drawShot(s, T); c.restore(); };
  const prev = SCHED[sh.n - 2], q = (T - sh.t0) / XF;
  XFADING = !!(prev && q < 1 && sh.fadeIn == null && prev.type !== 'black' && sh.type !== 'black' && !(prev.fx || {}).fadeOut);
  if (XFADING) {  // fondu enchaîné : plan précédent (qui continue de bouger) par-dessus, de plus en plus transparent
    lay(prev); const bc = BUF.getContext('2d'); bc.setTransform(1, 0, 0, 1, 0, 0); bc.globalAlpha = 1; bc.drawImage(cv, 0, 0);
    c.setTransform(S, 0, 0, S, 0, 0); c.fillStyle = '#000'; c.fillRect(0, 0, W, H); lay(sh);
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1 - easeSine(q); c.drawImage(BUF, 0, 0); c.restore();
  } else lay(sh);
  for (const [t, d, k] of FLASHES) if (T >= t && T < t + d) { c.fillStyle = `rgba(255,255,255,${k * (1 - (T - t) / d)})`; c.fillRect(0, 0, W, H); }
  const g = c.createRadialGradient(W / 2, H / 2, H * .4, W / 2, H / 2, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.4)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  const f = Math.floor(T * 24); for (let i = 0; i < 200; i++) { c.fillStyle = rnd(i + f * 3.1) > .5 ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.06)'; c.fillRect(rnd(i * 2.3 + f) * W, rnd(i * 5.7 + f * .7) * H, 2, 2); }
}
window.render = render; window.DURATION = DURATION; window.EVENTS = EVENTS; window.MOODS = MOODS; window.SCHED = SCHED; window.VOICE_CUES = VOICE_CUES;
