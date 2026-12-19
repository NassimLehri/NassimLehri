// SCRUM FIGHTERS — Épisode 1 : « Deux visions »
// Moteur d'animation déterministe : render(T) dessine l'image à l'instant T (secondes).
'use strict';
const W = 1280, H = 720, DURATION = 132;
const cv = document.getElementById('c'), c = cv.getContext('2d');

// ---------- utilitaires ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
const easeIO = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const P = (t, a, b) => clamp((t - a) / (b - a));
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const inR = (T, a, b) => T >= a && T < b;

// ---------- événements (sons, secousses, flashs) ----------
const EVENTS = [];
const ev = (t, type, amp = 1) => EVENTS.push({ t, type, amp });
const SHAKES = [[7.0, 6, .5], [13.2, 18, .6], [51.0, 9, .45], [58.3, 22, .55], [91.5, 12, .5], [101.3, 20, .6], [120.4, 8, .35], [122.4, 10, .4]];
const FLASHES = [[13.2, .3], [58.3, .18], [101.3, .3], [91.5, .12]];
[
  [7.0, 'impact', .6], [10.5, 'thunder'], [13.2, 'impact'], [14.6, 'whoosh'], [15.4, 'thunder', .8],
  [23.2, 'whoosh'], [29.6, 'beep'], [30.9, 'beep'], [32.2, 'beep'], [33.0, 'alarm'], [34.5, 'sting'],
  [41.3, 'glint'], [51.0, 'crunch'], [58.3, 'bam'], [74.3, 'fanfare'],
  [85.6, 'beep'], [87.4, 'beep'], [89.2, 'beep'], [89.4, 'riser'], [91.5, 'glass'],
  [101.3, 'impact'], [101.35, 'thunder', .7], [103.0, 'whoosh', .6], [116.6, 'glint'], [120.4, 'clunk'],
  [122.4, 'impact', .8]
].forEach(e => ev(...e));
for (let t = 112.6; t < 117.6; t += 0.85) ev(t, 'heartbeat', 0.5 + (t - 112.6) * 0.1);

function shakeAt(T) {
  let dx = 0, dy = 0;
  for (const [t, a, d] of SHAKES) if (T >= t && T < t + d) {
    const k = a * (1 - (T - t) / d);
    dx += (rnd(T * 91.7) - .5) * 2 * k; dy += (rnd(T * 53.3 + 7) - .5) * 2 * k;
  }
  return [dx, dy];
}
function flashAt(T, list) {
  let f = 0;
  for (const [t, d] of list) if (T >= t && T < t + d) f = Math.max(f, 1 - (T - t) / d);
  return f;
}

// ---------- texte ----------
function font(sz, fam = 'RC', w = 700, it = '') { c.font = `${it} ${w} ${sz}px ${fam}`; }
function wrap(text, maxW) {
  const words = text.split(' '), lines = []; let cur = '';
  for (const w of words) { const t = cur ? cur + ' ' + w : w; if (c.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; }
  if (cur) lines.push(cur); return lines;
}
function typed(lines, p) {
  const total = lines.reduce((a, l) => a + l.length, 0); let n = Math.floor(total * clamp(p));
  return lines.map(l => { const s = l.slice(0, Math.max(0, n)); n -= l.length; return s; });
}
function rr(x, y, w, h, r) {
  c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r);
  c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath();
}
// Bulle de dialogue manga (typewriter)
function bubble(T, t0, t1, text, x, y, w, tail, o = {}) {
  if (T < t0 || T > t1) return;
  const ap = easeOut(P(T, t0, t0 + .22)), a = Math.min(ap, 1 - P(T, t1 - .18, t1));
  if (a <= 0) return;
  const sz = o.size || 30, lh = sz * 1.25;
  font(sz, 'RC', o.weight || 700, o.italic ? 'italic' : '');
  const lines = wrap(text, w - 48), h = lines.length * lh + 34;
  c.save(); c.globalAlpha = a;
  const sc = .86 + .14 * ap; c.translate(x + w / 2, y + h / 2); c.scale(sc, sc); c.translate(-(x + w / 2), -(y + h / 2));
  const bg = o.bg || '#fff';
  c.lineJoin = 'round'; c.fillStyle = bg; c.strokeStyle = '#000'; c.lineWidth = 4;
  let bx, by;
  if (tail) {
    bx = clamp(tail[0], x + 50, x + w - 50); by = tail[1] > y + h / 2 ? y + h - 1 : y + 1;
    c.beginPath(); c.moveTo(bx - 20, by); c.lineTo(tail[0], tail[1]); c.lineTo(bx + 20, by); c.closePath(); c.fill(); c.stroke();
  }
  if (o.thought) { // pensée : cadre en pointillés
    rr(x, y, w, h, 30); c.fill(); c.setLineDash([10, 7]); c.stroke(); c.setLineDash([]);
  } else { rr(x, y, w, h, o.square ? 4 : 30); c.fill(); c.stroke(); }
  if (tail) { c.beginPath(); c.moveTo(bx - 16, by); c.lineTo(bx + 16, by); c.lineWidth = 6; c.strokeStyle = bg; c.stroke(); }
  c.fillStyle = o.color || '#111'; c.textBaseline = 'top'; c.textAlign = 'left';
  font(sz, 'RC', o.weight || 700, o.italic ? 'italic' : '');
  typed(lines, P(T, t0 + .1, t0 + .1 + text.length * .032)).forEach((l, i) => c.fillText(l, x + 24, y + 17 + i * lh));
  if (o.name) {
    font(19); const nw = c.measureText(o.name).width + 22;
    c.fillStyle = o.nameBg || '#111'; rr(x + 18, y - 15, nw, 28, 5); c.fill();
    c.fillStyle = '#fff'; c.fillText(o.name, x + 29, y - 10);
  }
  c.restore();
}
// Onomatopée / texte d'impact
function impact(T, t0, t1, text, x, y, size, o = {}) {
  if (T < t0 || T > t1) return;
  const p = P(T, t0, t0 + .16), s = lerp(2.3, 1, easeOut(p)) * (1 + .02 * Math.sin(T * 40) * (1 - p));
  const a = Math.min(1, P(T, t0, t0 + .04)) * (1 - P(T, t1 - .25, t1));
  c.save(); c.globalAlpha = a; c.translate(x, y); c.rotate(o.rot || 0); c.scale(s, s);
  c.font = `${size}px Bangers`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  c.lineWidth = size * .2; c.strokeStyle = o.stroke || '#000'; c.strokeText(text, 0, 0);
  const g = c.createLinearGradient(0, -size / 2, 0, size / 2);
  const cols = o.grad || ['#fff8b0', '#ffc000', '#ff5a00'];
  cols.forEach((col, i) => g.addColorStop(i / (cols.length - 1), col));
  c.fillStyle = g; c.fillText(text, 0, 0);
  c.restore();
}
function centerText(text, y, sz, col, fam = 'RC', w = 700, it = '') {
  font(sz, fam, w, it); c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, W / 2, y); c.textAlign = 'left';
}

// ---------- effets graphiques ----------
function speedLines(cx, cy, n, col, inner, T, alpha = 1) {
  c.save(); c.globalAlpha = alpha; c.fillStyle = col; const f = Math.floor(T * 12);
  for (let i = 0; i < n; i++) {
    if (rnd(i * 7.3 + f * .37) < .3) continue;
    const a = i / n * Math.PI * 2 + rnd(i) * .05, w = .005 + rnd(i + f) * .012, r0 = inner * (.8 + rnd(i * 3 + f) * .6), R = 1700;
    c.beginPath(); c.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
    c.lineTo(cx + Math.cos(a - w) * R, cy + Math.sin(a - w) * R); c.lineTo(cx + Math.cos(a + w) * R, cy + Math.sin(a + w) * R); c.fill();
  }
  c.restore();
}
function halftone(bg, dot, cx, cy, maxR = 7, step = 18) {
  c.fillStyle = bg; c.fillRect(0, 0, W, H); c.fillStyle = dot;
  for (let y = 0; y < H + step; y += step) for (let x = (y / step % 2) * step / 2; x < W + step; x += step) {
    const r = clamp(1 - Math.hypot(x - cx, y - cy) / 950) * maxR + .4;
    c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
  }
}
function vgrad(top, bot) { const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, top); g.addColorStop(1, bot); c.fillStyle = g; c.fillRect(0, 0, W, H); }
function rgrad(inner, outer, cx = W / 2, cy = H / 2, r = 800) { const g = c.createRadialGradient(cx, cy, 0, cx, cy, r); g.addColorStop(0, inner); g.addColorStop(1, outer); c.fillStyle = g; c.fillRect(0, 0, W, H); }
function aura(x, y, s, rgb, T, k = 1) {
  c.save(); c.translate(x, y); c.scale(s, s); c.globalCompositeOperation = 'lighter';
  for (let L = 0; L < 3; L++) {
    c.beginPath(); const n = 48;
    for (let i = 0; i <= n; i++) {
      const a = i / n * Math.PI * 2, base = [300, 255, 215][L];
      const fl = Math.sin(a * 7 + T * 14 + L) * 16 + Math.sin(a * 13 - T * 21) * 10 + rnd(i + Math.floor(T * 16) * 3 + L) * 34;
      const r = base + fl; let px = Math.cos(a) * r * .85, py = Math.sin(a) * r * 1.1;
      if (py < 0) py *= 1.3 + .2 * Math.sin(a * 5 + T * 10);
      i ? c.lineTo(px, py + 60) : c.moveTo(px, py + 60);
    }
    c.closePath(); c.fillStyle = `rgba(${rgb},${(.16 * k).toFixed(3)})`; c.fill();
  }
  c.restore();
}
function sparkle(x, y, s, a = 1) {
  c.save(); c.globalAlpha = a; c.translate(x, y); c.fillStyle = '#fff'; c.shadowColor = '#bde'; c.shadowBlur = 20;
  c.beginPath(); c.moveTo(0, -s); c.quadraticCurveTo(0, 0, s, 0); c.quadraticCurveTo(0, 0, 0, s); c.quadraticCurveTo(0, 0, -s, 0); c.quadraticCurveTo(0, 0, 0, -s); c.fill();
  c.restore();
}
function rain(T, alpha = .35, n = 230) {
  c.strokeStyle = `rgba(180,200,255,${alpha})`; c.lineWidth = 1.5; c.beginPath();
  for (let i = 0; i < n; i++) {
    const x = (rnd(i) * W * 1.1 + T * 90) % (W * 1.1) - 20, y = (rnd(i + 500) * H + T * 950 * (.8 + rnd(i + 77) * .4)) % (H + 60) - 30;
    c.moveTo(x, y); c.lineTo(x - 7, y + 28);
  }
  c.stroke();
}
function lightning(x0, seed, alpha = 1) {
  c.save(); c.globalAlpha = alpha; c.strokeStyle = '#eef3ff'; c.lineWidth = 5; c.shadowColor = '#9bf'; c.shadowBlur = 30;
  c.beginPath(); let x = x0, y = -10; c.moveTo(x, y);
  for (let i = 0; i < 11; i++) { x += (rnd(seed + i) - .5) * 90; y += 42; c.lineTo(x, y); if (i === 4) { c.moveTo(x, y); c.lineTo(x + 60, y + 70); c.moveTo(x, y); } }
  c.stroke(); c.restore();
}
function grainVignette(T) {
  const g = c.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, H * .95);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.55)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  const f = Math.floor(T * 24);
  for (let i = 0; i < 260; i++) { c.fillStyle = rnd(i + f * 3.1) > .5 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.07)'; c.fillRect(rnd(i * 2.3 + f) * W, rnd(i * 5.7 + f * .7) * H, 2, 2); }
}
function black(a) { if (a > 0) { c.fillStyle = `rgba(0,0,0,${clamp(a)})`; c.fillRect(0, 0, W, H); } }
function sceneFade(T, a, b, fin = .35, fout = .35) { black(Math.max(1 - P(T, a, a + fin), P(T, b - fout, b))); }

// ---------- personnages (style seinen : proportions réalistes, cel-shading, lumière de contour) ----------
const CH = {
  ren: { skin: '#e8c19d', skinS: '#bf8d6a', skinD: '#9a6a4e', hair: '#121a30', hairM: '#1f2c4f', hairH: '#5a7cc0', hairType: 'spiky', iris: '#3d7fe0', suit: '#1c2536', shirt: '#cfd5de', jaw: [58, 45, 66, 13, 100], browType: 'hero', openCollar: true },
  gerard: { skin: '#dcb898', skinS: '#b2876a', skinD: '#8c654e', hair: '#6f737b', hairM: '#8d9199', hairH: '#c9ccd2', hairType: 'slick', iris: '#4a525e', suit: '#474c56', shirt: '#e9ecf0', tie: '#5e0d1a', glasses: true, jaw: [64, 57, 72, 24, 102], browType: 'cold', age: true },
  helene: { skin: '#eac2a2', skinS: '#c39273', skinD: '#9d6d54', hair: '#3d1c12', hairM: '#5a2a1a', hairH: '#9a5636', hairType: 'bob', iris: '#4f8a52', suit: '#181d2a', shirt: '#d3d9e5', jaw: [56, 40, 64, 10, 98], browType: 'stern', necklace: true, lips: '#a85a5a' },
};
const INK = '#1a110e';
function shade(hex, k = .75) {
  const n = parseInt(hex.slice(1), 16);
  return `rgb(${Math.min(255, ((n >> 16) & 255) * k) | 0},${Math.min(255, ((n >> 8) & 255) * k) | 0},${Math.min(255, (n & 255) * k) | 0})`;
}
function facePath(j) {
  const [cw, jw, jy, chw, chy] = j;
  c.beginPath(); c.moveTo(-cw, -40);
  c.bezierCurveTo(-cw - 2, -6, -cw + 1, 18, -cw + 5, 34); c.lineTo(-jw, jy); c.lineTo(-chw, chy);
  c.quadraticCurveTo(0, chy + 5, chw, chy); c.lineTo(jw, jy); c.lineTo(cw - 5, 34);
  c.bezierCurveTo(cw - 1, 18, cw + 2, -6, cw, -40); c.bezierCurveTo(cw + 2, -132, -cw - 2, -132, -cw, -40);
  c.closePath();
}
function eye(sx, o, ch, lw) {
  c.save(); c.translate(sx * 27, 0); c.scale(sx, 1); // +x = vers l'extérieur
  const type = o.eyes || 'open', k = type === 'narrow' ? .45 : type === 'wide' ? 1.3 : 1, h = 10.5 * k;
  if (type === 'closed') {
    c.strokeStyle = INK; c.lineWidth = 3 * lw; c.beginPath(); c.moveTo(-15, 1); c.quadraticCurveTo(3, 7, 20, -2); c.stroke();
  } else {
    c.beginPath(); c.moveTo(-15, 2); c.bezierCurveTo(-8, -h, 10, -h - 1, 19, -3); c.bezierCurveTo(10, h * .65, -6, h * .75, -15, 2); c.closePath();
    c.fillStyle = '#f3efe9'; c.fill(); c.save(); c.clip();
    c.fillStyle = 'rgba(120,100,110,0.35)'; c.fillRect(-20, -h - 4, 44, 6); // ombre de la paupière
    const ix = (o.look || 0) * sx * 6 + 2, rx = type === 'wide' ? 4.5 : 8, ry = type === 'wide' ? 5 : 10;
    const g = c.createLinearGradient(0, -ry, 0, ry); g.addColorStop(0, '#07070d'); g.addColorStop(.45, o.irisCol || ch.iris); g.addColorStop(1, shade(o.irisCol || ch.iris, 1.4));
    c.fillStyle = g; c.beginPath(); c.ellipse(ix, 1, rx, ry, 0, 0, 7); c.fill();
    c.fillStyle = '#050508'; c.beginPath(); c.ellipse(ix, 1, rx * .38, ry * .5, 0, 0, 7); c.fill();
    c.fillStyle = 'rgba(255,255,255,0.9)'; c.fillRect(ix - rx * .6, -ry * .45, rx * .45, ry * .3);
    c.fillStyle = 'rgba(255,255,255,0.45)'; c.beginPath(); c.arc(ix + rx * .4, ry * .5, rx * .18, 0, 7); c.fill();
    c.restore();
    c.fillStyle = INK; c.beginPath(); c.moveTo(-16, 3); c.bezierCurveTo(-8, -h - 2.5, 10, -h - 3.5, 20, -4); c.lineTo(25, -7); c.lineTo(21, -1);
    c.bezierCurveTo(10, -h + 1, -8, -h + 1, -14, 3.5); c.closePath(); c.fill();
    c.strokeStyle = INK; c.lineWidth = 1.4 * lw; c.beginPath(); c.moveTo(1, h * .7); c.quadraticCurveTo(12, h * .5, 19, 0); c.stroke();
    c.strokeStyle = ch.skinD; c.lineWidth = 1.2 * lw; c.beginPath(); c.moveTo(-9, -h - 6); c.quadraticCurveTo(6, -h - 9, 18, -h - 4); c.stroke();
    if (ch.age) { c.beginPath(); c.moveTo(-6, h + 6); c.quadraticCurveTo(6, h + 9, 16, h + 3); c.stroke(); }
  }
  const bt = o.brow || ch.browType;
  const B = { hero: [-18, -29], angry: [-11, -31], cold: [-20, -22], worried: [-27, -18], stern: [-18, -25] }[bt] || [-19, -24];
  c.fillStyle = shade(ch.hair, .8); c.beginPath(); c.moveTo(-14, B[0] - 3.5);
  c.quadraticCurveTo(5, (B[0] + B[1]) / 2 - 6, 25, B[1]); c.quadraticCurveTo(5, (B[0] + B[1]) / 2 - 1, -14, B[0] + 3.5); c.closePath(); c.fill();
  c.restore();
}
function hairShapes(ch, T, wind) {
  const w = i => wind ? Math.sin(T * 9 + i * 1.7) * 2.5 : 0;
  if (ch.hairType === 'spiky') return {
    back: [[-64, -20], [-92, -58], [-72, -70], [-104, -116], [-58, -112], [-70, -166], [-26, -134], [-8, -190], [20, -138], [58, -176], [54, -112], [106, -120], [76, -68], [96, -46], [64, -20], [62, -64], [0, -100], [-62, -64]].map(([x, y], i) => [x + w(i) + (y < -100 ? wind * 4 : 0), y + w(i + 2)]),
    front: [[-66, -64], [-70, 6], [-56, -34], [-46, -10], [-36, -46], [-20, -16], [-10, -50], [3, -4], [12, -54], [27, -18], [34, -50], [50, -14], [56, -46], [68, 6], [66, -64], [40, -102], [0, -110], [-40, -102]].map(([x, y], i) => [x + w(i + 5), y + (y > -30 ? w(i) : 0)]),
    shadow: [[-58, -40], [-46, -2], [-36, -36], [-20, -6], [-10, -40], [3, 6], [12, -44], [27, -8], [34, -40], [50, -4], [58, -40]],
  };
  if (ch.hairType === 'slick') return {
    back: [[-64, -24], [-70, -80], [-40, -122], [10, -130], [56, -112], [70, -70], [64, -24], [58, -52], [40, -80], [16, -84], [-12, -78], [-34, -82], [-56, -54]],
    front: null, shadow: [[-56, -50], [-34, -74], [-12, -70], [16, -76], [40, -72], [58, -46]],
  };
  return {
    back: [[-84, 74], [-96, -20], [-76, -104], [-20, -134], [40, -130], [86, -92], [94, -10], [84, 70], [62, 74], [62, 0], [52, -40], [-50, -40], [-60, 10], [-62, 74]],
    front: [[-62, -40], [-58, -90], [-20, -118], [30, -116], [64, -80], [70, -16], [56, 10], [48, -30], [30, -54], [0, -66], [-28, -76], [-46, -60], [-56, -10]],
    shadow: [[-58, -6], [-46, -50], [-28, -66], [0, -56], [30, -44], [48, -20], [58, 14]],
  };
}
function poly(pts) { c.beginPath(); pts.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); }
function drawHair(ch, o, T, lw, layer) {
  const S = hairShapes(ch, T, o.wind || 0), pts = layer === 'back' ? S.back : S.front;
  if (!pts) return;
  poly(pts);
  const g = c.createLinearGradient(-60, -180, 60, 40); g.addColorStop(0, o.sil ? '#05070d' : ch.hairM); g.addColorStop(1, o.sil ? '#05070d' : ch.hair);
  c.fillStyle = g; c.fill();
  if (!o.sil) {
    c.save(); poly(pts); c.clip();
    c.strokeStyle = ch.hairH; c.globalAlpha = .55; c.lineWidth = 7;
    c.beginPath(); c.ellipse(-6, -78, 50, 22, -.15, Math.PI * 1.1, Math.PI * 1.9); c.stroke(); // bande de reflet
    c.globalAlpha = .35; c.lineWidth = 1.2 * lw; c.strokeStyle = shade(ch.hair, .5);
    for (let i = 0; i < 14; i++) { const x = -60 + i * 9; c.beginPath(); c.moveTo(x * .5, -120); c.quadraticCurveTo(x, -60, x * 1.05 + 4, 0); c.stroke(); }
    c.globalAlpha = 1; c.fillStyle = 'rgba(0,0,0,0.25)'; c.fillRect(10, -220, 140, 320); // côté ombré
    c.restore();
  }
  poly(pts); c.strokeStyle = INK; c.lineWidth = 2.6 * lw; c.stroke();
}
function bodyDraw(ch, o, lw) {
  c.strokeStyle = INK; c.lineJoin = 'round';
  // cou
  c.fillStyle = ch.skin; c.beginPath(); c.moveTo(-28, 50); c.lineTo(-33, 150); c.lineTo(33, 150); c.lineTo(28, 50); c.closePath(); c.fill();
  c.fillStyle = ch.skinS; c.beginPath(); c.moveTo(8, 60); c.lineTo(33, 150); c.lineTo(10, 150); c.closePath(); c.fill();
  c.lineWidth = 2.2 * lw; c.beginPath(); c.moveTo(-28, 50); c.lineTo(-33, 150); c.moveTo(28, 50); c.lineTo(33, 150); c.stroke();
  c.lineWidth = 1.2 * lw; c.beginPath(); c.moveTo(-16, 110); c.quadraticCurveTo(-8, 126, -4, 140); c.moveTo(16, 110); c.quadraticCurveTo(8, 126, 4, 140); c.stroke();
  // veste
  const jk = () => { c.beginPath(); c.moveTo(-250, 490); c.lineTo(-236, 236); c.quadraticCurveTo(-230, 176, -166, 162); c.lineTo(-44, 136); c.lineTo(44, 136); c.lineTo(166, 162); c.quadraticCurveTo(230, 176, 236, 236); c.lineTo(250, 490); c.closePath(); };
  jk(); const g = c.createLinearGradient(-240, 0, 240, 0); g.addColorStop(0, shade(ch.suit, 1.25)); g.addColorStop(.5, ch.suit); g.addColorStop(1, shade(ch.suit, .6)); c.fillStyle = g; c.fill();
  // chemise
  c.fillStyle = ch.shirt; c.beginPath(); c.moveTo(-44, 136); c.lineTo(0, ch.openCollar ? 232 : 262); c.lineTo(44, 136); c.closePath(); c.fill();
  c.fillStyle = shade(ch.shirt, .82); c.beginPath(); c.moveTo(0, 150); c.lineTo(44, 136); c.lineTo(0, 262); c.closePath(); c.fill();
  if (ch.openCollar) { c.fillStyle = ch.skin; c.beginPath(); c.moveTo(-22, 140); c.lineTo(0, 196); c.lineTo(22, 140); c.closePath(); c.fill(); c.fillStyle = ch.skinS; c.beginPath(); c.moveTo(0, 150); c.lineTo(22, 140); c.lineTo(0, 196); c.fill(); }
  if (ch.necklace) { c.strokeStyle = '#d9c07a'; c.lineWidth = 1.6 * lw; c.beginPath(); c.moveTo(-24, 140); c.quadraticCurveTo(0, 182, 24, 140); c.stroke(); c.fillStyle = '#e8d48a'; c.beginPath(); c.arc(0, 168, 3.5, 0, 7); c.fill(); c.strokeStyle = INK; }
  if (ch.tie) {
    c.fillStyle = ch.tie; c.beginPath(); c.moveTo(-10, 146); c.lineTo(10, 146); c.lineTo(7, 166); c.lineTo(-7, 166); c.closePath(); c.fill(); c.lineWidth = 1.8 * lw; c.stroke();
    c.beginPath(); c.moveTo(-7, 166); c.lineTo(7, 166); c.lineTo(15, 262); c.lineTo(0, 284); c.lineTo(-15, 262); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = 'rgba(0,0,0,0.3)'; c.beginPath(); c.moveTo(1, 166); c.lineTo(7, 166); c.lineTo(15, 262); c.lineTo(0, 284); c.closePath(); c.fill();
  }
  // col de chemise
  c.fillStyle = ch.shirt; c.lineWidth = 1.8 * lw;
  for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 30, 128); c.lineTo(s * 6, 150); c.lineTo(s * 22, 184); c.lineTo(s * 46, 146); c.closePath(); c.fill(); c.stroke(); }
  // revers crantés
  for (const s of [-1, 1]) {
    c.beginPath(); c.moveTo(s * 46, 136); c.lineTo(s * 80, 200); c.lineTo(s * 66, 206); c.lineTo(s * 92, 248); c.lineTo(s * 10, ch.openCollar ? 310 : 300); c.lineTo(s * 26, 186); c.closePath();
    c.fillStyle = shade(ch.suit, s < 0 ? 1.05 : .55); c.fill(); c.lineWidth = 2 * lw; c.stroke();
  }
  // plis
  c.strokeStyle = 'rgba(0,0,0,0.35)'; c.lineWidth = 2 * lw;
  c.beginPath(); c.moveTo(-160, 250); c.quadraticCurveTo(-140, 320, -156, 420); c.moveTo(160, 250); c.quadraticCurveTo(142, 330, 158, 420); c.moveTo(-200, 200); c.quadraticCurveTo(-170, 210, -150, 236); c.stroke();
  c.fillStyle = shade(ch.suit, .5); c.beginPath(); c.arc(-30, 370, 5, 0, 7); c.arc(-30, 430, 5, 0, 7); c.fill();
  jk(); c.strokeStyle = INK; c.lineWidth = 2.8 * lw; c.stroke();
}
// Buste : (x,y) = centre du visage (ligne des yeux à y≈0)
function bust(name, x, y, s, o = {}, T = 0) {
  const ch = CH[name], j = ch.jaw, lw = 1 / Math.sqrt(s), rim = o.rim || 'rgba(170,205,255,0.9)';
  c.save(); c.translate(x, y); c.scale(o.flip ? -s : s, s); c.lineJoin = 'round'; c.lineCap = 'round';
  if (ch.hairType === 'bob') drawHair(ch, o, T, lw, 'back');
  bodyDraw(ch, o, lw);
  // ombre portée de la mâchoire sur le cou
  c.fillStyle = ch.skinD; c.globalAlpha = .55; c.beginPath(); c.moveTo(-j[1] + 6, j[2]); c.lineTo(-j[3], j[4] + 16); c.quadraticCurveTo(0, j[4] + 22, j[3], j[4] + 16); c.lineTo(j[1] - 6, j[2]); c.closePath(); c.fill(); c.globalAlpha = 1;
  // oreilles
  for (const sx of [-1, 1]) {
    c.fillStyle = sx > 0 ? ch.skinS : ch.skin; c.beginPath(); c.moveTo(sx * (j[0] - 2), -14); c.quadraticCurveTo(sx * (j[0] + 14), -20, sx * (j[0] + 12), 4); c.quadraticCurveTo(sx * (j[0] + 10), 26, sx * (j[0] - 1), 30); c.closePath(); c.fill();
    c.strokeStyle = INK; c.lineWidth = 2 * lw; c.stroke(); c.lineWidth = 1.2 * lw; c.beginPath(); c.moveTo(sx * (j[0] + 2), -6); c.quadraticCurveTo(sx * (j[0] + 8), 4, sx * (j[0] + 2), 16); c.stroke();
  }
  if (ch.hairType === 'spiky') drawHair(ch, o, T, lw, 'back');
  // visage
  facePath(j); c.fillStyle = ch.skin; c.fill();
  c.save(); facePath(j); c.clip();
  c.fillStyle = ch.skinS; c.beginPath(); c.moveTo(j[0] * .3, -140); c.quadraticCurveTo(j[0] * .62, -40, j[0] * .5, 8); c.quadraticCurveTo(j[0] * .22, 40, j[0] * .4, 60); c.quadraticCurveTo(14, 84, 6, 120); c.lineTo(200, 120); c.lineTo(200, -140); c.fill();
  
  const sh = hairShapes(ch, T, o.wind || 0).shadow; // ombre de la frange sur le front
  c.fillStyle = ch.skinD; c.globalAlpha = .45; c.beginPath(); c.moveTo(-80, -140); sh.forEach(([a, b]) => c.lineTo(a, b + 8)); c.lineTo(80, -140); c.closePath(); c.fill(); c.globalAlpha = 1;
  if (o.dark) { c.fillStyle = `rgba(6,8,22,${.8 * o.dark})`; c.beginPath(); c.moveTo(-4, -160); c.lineTo(200, -160); c.lineTo(200, 160); c.lineTo(2, 160); c.fill(); }
  c.restore();
  facePath(j); c.strokeStyle = INK; c.lineWidth = 2.8 * lw; c.stroke();
  c.save(); c.beginPath(); c.rect(-200, -200, 200 - j[0] * .55, 400); c.clip(); c.translate(-1.5, 0); facePath(j); c.strokeStyle = rim; c.lineWidth = 2.2 * lw; c.stroke(); c.restore();
  // traits
  eye(-1, o, ch, lw); eye(1, o, ch, lw);
  c.fillStyle = ch.skinD; c.beginPath(); c.moveTo(3, 4); c.quadraticCurveTo(9, 26, 11, 36); c.lineTo(3, 40); c.closePath(); c.globalAlpha = .7; c.fill(); c.globalAlpha = 1;
  c.strokeStyle = INK; c.lineWidth = 1.6 * lw; c.beginPath(); c.moveTo(-7, 39); c.lineTo(-3, 41); c.moveTo(4, 41); c.lineTo(9, 38); c.stroke();
  if (ch.age) { c.strokeStyle = ch.skinD; c.lineWidth = 1.5 * lw; c.beginPath(); c.moveTo(-14, 42); c.quadraticCurveTo(-22, 54, -19, 66); c.moveTo(14, 42); c.quadraticCurveTo(22, 54, 19, 66); c.moveTo(-26, -58); c.lineTo(22, -60); c.moveTo(-20, -66); c.lineTo(16, -68); c.stroke(); }
  const m = o.mouth || 0, my = 62; c.strokeStyle = shade(ch.lips || '#8a4a40', .7); c.lineWidth = 2.3 * lw;
  if (m > .05) {
    c.fillStyle = '#2e0e0e'; c.beginPath(); c.moveTo(-13, my); c.quadraticCurveTo(0, my - 2, 13, my); c.quadraticCurveTo(8, my + 4 + 9 * m, 0, my + 4 + 9 * m); c.quadraticCurveTo(-8, my + 4 + 9 * m, -13, my); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = '#eee'; c.fillRect(-9, my, 18, 2.5);
  } else if (o.smirk) { c.beginPath(); c.moveTo(-13, my + 1); c.quadraticCurveTo(4, my + 3, 15, my - 6); c.stroke(); c.lineWidth = 1.2 * lw; c.beginPath(); c.moveTo(16, my - 9); c.lineTo(17, my - 3); c.stroke(); }
  else if (o.frown) { c.beginPath(); c.moveTo(-13, my + 2); c.quadraticCurveTo(0, my - 3, 13, my + 2); c.stroke(); }
  else if (o.grit) { c.fillStyle = '#eee'; c.beginPath(); c.moveTo(-14, my - 2); c.lineTo(14, my - 2); c.lineTo(12, my + 7); c.lineTo(-12, my + 7); c.closePath(); c.fill(); c.strokeStyle = INK; c.lineWidth = 1.6 * lw; c.stroke(); c.beginPath(); c.moveTo(-13, my + 2.5); c.lineTo(13, my + 2.5); for (let i = -8; i <= 8; i += 8) { c.moveTo(i, my - 2); c.lineTo(i, my + 7); } c.stroke(); }
  else { c.beginPath(); c.moveTo(-12, my); c.quadraticCurveTo(0, my + 1.5, 12, my - .5); c.stroke(); }
  c.strokeStyle = ch.skinD; c.lineWidth = 1.4 * lw; c.beginPath(); c.moveTo(-5, my + 8); c.lineTo(5, my + 8); c.stroke();
  if (ch.glasses) {
    for (const sx of [-1, 1]) {
      c.save(); c.translate(sx * 27, 0);
      rr(-22, -14, 46, 27, 4); c.fillStyle = o.glare ? `rgba(225,240,255,${.3 + .7 * o.glare})` : 'rgba(190,215,240,0.16)'; c.fill();
      c.strokeStyle = '#2a2d33'; c.lineWidth = 2.2 * lw; c.stroke();
      if (o.glint > 0 && o.glint < 1) { c.save(); rr(-22, -14, 46, 27, 4); c.clip(); const gx = lerp(-50, 50, o.glint); c.fillStyle = 'rgba(255,255,255,0.95)'; c.beginPath(); c.moveTo(gx - 4, -18); c.lineTo(gx + 8, -18); c.lineTo(gx - 8, 18); c.lineTo(gx - 20, 18); c.fill(); c.restore(); }
      c.restore();
    }
    c.strokeStyle = '#2a2d33'; c.lineWidth = 2 * lw; c.beginPath(); c.moveTo(-5, -4); c.quadraticCurveTo(0, -8, 5, -4); c.moveTo(-49, -6); c.lineTo(-j[0], -4); c.moveTo(49, -6); c.lineTo(j[0], -4); c.stroke();
  }
  if (ch.hairType === 'slick') drawHair(ch, o, T, lw, 'back'); else drawHair(ch, o, T, lw, 'front');
  if (o.sweat > 0 && o.sweat < 1) {
    const sy = -40 + 70 * o.sweat; c.fillStyle = 'rgba(190,225,255,0.9)'; c.strokeStyle = INK; c.lineWidth = 1.6 * lw;
    c.beginPath(); c.moveTo(j[0] + 4, sy - 18); c.quadraticCurveTo(j[0] + 15, sy, j[0] + 4, sy + 5); c.quadraticCurveTo(j[0] - 7, sy, j[0] + 4, sy - 18); c.fill(); c.stroke();
  }
  if (o.vein) { c.strokeStyle = '#a0001f'; c.lineWidth = 3 * lw; c.beginPath(); c.moveTo(30, -62); c.lineTo(40, -52); c.moveTo(50, -64); c.lineTo(40, -54); c.moveTo(32, -42); c.lineTo(40, -52); c.moveTo(50, -42); c.lineTo(40, -52); c.stroke(); }
  c.restore();
}
const talk = (T, a, b) => inR(T, a, b - .25) ? .2 + .8 * Math.abs(Math.sin(T * 15 + Math.sin(T * 4.3) * 2)) : 0;

// ---------- décors ----------
function stormSky(T, flash) {
  vgrad('#080b18', '#283050');
  for (let i = 0; i < 16; i++) {
    const x = (rnd(i) * W * 1.4 + T * 14 * (.5 + rnd(i + 9))) % (W * 1.4) - W * .2, y = rnd(i + 3) * 280;
    const l = 22 + flash * 140; c.fillStyle = `rgba(${l},${l + 4},${l + 24},0.85)`;
    c.beginPath(); c.ellipse(x, y, 190 + rnd(i + 5) * 170, 50 + rnd(i + 7) * 40, 0, 0, 7); c.fill();
  }
  if (flash > 0) { c.fillStyle = `rgba(200,215,255,${flash * .45})`; c.fillRect(0, 0, W, H); }
}
function tower(cx, baseY, topY, wBase, wTop, flash) {
  c.fillStyle = '#04050a'; c.beginPath(); c.moveTo(cx - wBase, baseY); c.lineTo(cx - wTop, topY); c.lineTo(cx + wTop, topY); c.lineTo(cx + wBase, baseY); c.closePath(); c.fill();
  const rows = 28;
  for (let r = 0; r < rows; r++) {
    const t = r / rows, yy = lerp(baseY, topY, t), half = lerp(wBase, wTop, t), cols = 10, hgt = (baseY - topY) / rows * .55;
    for (let k = 0; k < cols; k++) {
      const xx = cx - half + (k + .2) / cols * 2 * half, lit = rnd(r * 31 + k * 7) > .84;
      c.fillStyle = lit ? 'rgba(255,214,130,0.85)' : `rgba(60,80,130,${.22 + flash * .45})`;
      c.fillRect(xx, yy - hgt - 4, 2 * half / cols * .6, hgt);
    }
  }
  c.strokeStyle = `rgba(140,170,255,${.3 + flash * .6})`; c.lineWidth = 3;
  c.beginPath(); c.moveTo(cx + wTop, topY); c.lineTo(cx + wBase, baseY); c.moveTo(cx - wTop, topY); c.lineTo(cx - wBase, baseY); c.stroke();
}
function walker(x, y, s, T) {
  c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = '#06080f'; const ph = Math.sin(T * 6);
  c.beginPath(); c.moveTo(-14, 0); c.lineTo(-22 + ph * 10, 92); c.lineTo(-8 + ph * 10, 92); c.lineTo(0, 12); c.lineTo(8 - ph * 10, 92); c.lineTo(22 - ph * 10, 92); c.lineTo(14, 0); c.fill();
  c.beginPath(); c.moveTo(-36, -92); c.lineTo(36, -92); c.lineTo(32, 12); c.lineTo(-32, 12); c.fill();
  c.beginPath(); c.moveTo(-32, -20); c.lineTo(-50 - Math.sin(T * 9) * 7, 24); c.lineTo(-30, 16); c.fill();
  c.beginPath(); c.moveTo(32, -20); c.lineTo(48 + Math.sin(T * 9 + 1) * 7, 22); c.lineTo(30, 16); c.fill();
  c.beginPath(); c.arc(0, -114, 22, 0, 7); c.fill();
  const sp = [[-24, -110], [-38, -130], [-20, -128], [-24, -152], [-6, -136], [0, -162], [8, -136], [24, -154], [20, -128], [38, -134], [24, -110]];
  c.beginPath(); sp.forEach(([a, b], i) => i ? c.lineTo(a, b) : c.moveTo(a, b)); c.fill();
  c.restore();
}
function desk(x, y, s, seed) {
  c.save(); c.translate(x, y); c.scale(s, s);
  c.fillStyle = '#2b2e34'; c.fillRect(-72, 0, 144, 14); c.fillRect(-66, 14, 8, 62); c.fillRect(58, 14, 8, 62);
  c.fillStyle = '#1a1c20'; c.fillRect(-30, -56, 60, 42); c.fillStyle = 'rgba(120,160,200,0.35)'; c.fillRect(-26, -52, 52, 34); c.fillStyle = '#1a1c20'; c.fillRect(-4, -14, 8, 14);
  const n = 2 + Math.floor(rnd(seed) * 9);
  for (let i = 0; i < n; i++) { c.fillStyle = i % 2 ? '#e9e6dc' : '#d6d2c6'; c.fillRect(36, -6 - i * 6, 30, 6); }
  if (rnd(seed + 3) > .35) { c.fillStyle = '#22252b'; c.beginPath(); c.arc(-52, -34, 16, 0, 7); c.fill(); c.fillRect(-68, -20, 32, 22); }
  c.restore();
}
function openSpace(T, pan) {
  c.save(); c.translate(-pan, 0);
  c.fillStyle = '#4b5059'; c.fillRect(-50, 0, W + 200, H); c.fillStyle = '#383c44'; c.fillRect(-50, 410, W + 200, 320);
  for (let i = 0; i < 7; i++) { c.fillStyle = 'rgba(255,255,230,0.45)'; c.fillRect(60 + i * 210, 30, 140, 10); }
  c.fillStyle = '#2e3138'; c.fillRect(1040, 150, 160, 200); // armoire à classeurs
  for (let i = 0; i < 4; i++) { c.fillStyle = '#c9c3b2'; c.fillRect(1052, 162 + i * 46, 136, 36); c.fillStyle = '#555'; c.fillRect(1110, 176 + i * 46, 20, 6); }
  c.fillStyle = '#d8d3c4'; c.fillRect(120, 300, 70, 40); c.fillStyle = '#222'; c.fillRect(130, 292, 50, 10); // fax
  for (let row = 0; row < 3; row++) { const y = 340 + row * 115, sc = .62 + row * .26; for (let k = 0; k < 8; k++) desk(40 + k * 175 + (row % 2) * 70, y, sc, row * 10 + k); }
  c.restore();
}
function headSil(x, y, s) {
  c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = '#0b0c12'; c.strokeStyle = 'rgba(110,140,220,0.5)'; c.lineWidth = 3;
  c.beginPath(); c.arc(0, -72, 30, 0, 7); c.fill(); c.stroke();
  c.beginPath(); c.moveTo(-62, 40); c.quadraticCurveTo(-56, -32, 0, -36); c.quadraticCurveTo(56, -32, 62, 40); c.fill(); c.stroke();
  c.restore();
}
function codirRoom(T, glow = 0) {
  c.fillStyle = '#07080d'; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 8; i++) {
    const x = i * 170 - 20; c.fillStyle = '#0e1220'; c.fillRect(x, 40, 160, 330);
    for (let j = 0; j < 16; j++) if (rnd(i * 17 + j) > .45) { c.fillStyle = 'rgba(255,200,120,0.45)'; c.fillRect(x + 10 + rnd(j + i) * 130, 190 + rnd(j * 3 + i) * 170, 4, 4); }
    c.strokeStyle = '#1f2638'; c.lineWidth = 5; c.strokeRect(x, 40, 160, 330);
  }
  c.fillStyle = '#15171e'; c.beginPath(); c.moveTo(W / 2 - 120, 380); c.lineTo(W / 2 + 120, 380); c.lineTo(W / 2 + 580, H); c.lineTo(W / 2 - 580, H); c.closePath(); c.fill();
  c.strokeStyle = `rgba(120,140,210,${.35 + glow})`; c.lineWidth = 2; c.stroke();
  headSil(W / 2, 372, .42);
  for (let i = 0; i < 4; i++) { const t = i / 4; for (const sx of [-1, 1]) headSil(W / 2 + sx * lerp(170, 540, t), lerp(400, 640, t), lerp(.36, .92, t)); }
}
function gantt(T, alpha) {
  c.save(); c.globalAlpha = alpha;
  c.strokeStyle = 'rgba(150,160,190,0.25)'; c.lineWidth = 1;
  for (let x = 0; x < W; x += 64) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); }
  const cols = ['#7a1020', '#4a5470', '#8a6d2a', '#3f5d4a'];
  for (let r = 0; r < 18; r++) { const y = 20 + r * 38, x = 40 + rnd(r) * 500 + Math.sin(T * .5 + r) * 4, w = 160 + rnd(r + 9) * 520; c.fillStyle = cols[r % 4]; c.fillRect(x, y, w, 20); }
  c.restore();
}
function poster(x, y, w, h, un) {
  const hh = h * un; c.save();
  c.fillStyle = '#f4f0e4'; c.fillRect(x, y, w, hh); c.strokeStyle = '#111'; c.lineWidth = 5; c.strokeRect(x, y, w, hh);
  c.beginPath(); c.rect(x, y, w, hh); c.clip();
  c.font = '38px Bangers'; c.fillStyle = '#111'; c.textAlign = 'center'; c.fillText('BIG PICTURE : AGILE À L\'ÉCHELLE', x + w / 2, y + 48);
  const lv = [['PORTEFEUILLE', '#b03a2e'], ['GRANDE SOLUTION', '#7d3c98'], ['RELEASE TRAIN', '#2471a3'], ['ÉQUIPES', '#1e8449']];
  const rh = (h - 100) / 4;
  lv.forEach(([l, col], i) => {
    const yy = y + 76 + i * rh; c.fillStyle = col; c.fillRect(x + 18, yy, 150, rh - 14);
    font(17); c.fillStyle = '#fff'; c.textAlign = 'center'; c.fillText(l, x + 93, yy + rh / 2 - 2);
    for (let k = 0; k < 4; k++) { c.fillStyle = shade(col.replace('#', '#'), 1.25 > 1 ? 1 : 1); c.globalAlpha = .25 + .15 * k; c.fillRect(x + 190 + k * 78, yy + 8, 64, rh - 30); c.globalAlpha = 1; c.strokeStyle = col; c.lineWidth = 2; c.strokeRect(x + 190 + k * 78, yy + 8, 64, rh - 30); }
    if (i < 3) { c.strokeStyle = '#111'; c.lineWidth = 3; c.beginPath(); c.moveTo(x + 93, yy + rh - 14); c.lineTo(x + 93, yy + rh); c.stroke(); }
    if (l === 'RELEASE TRAIN') { // petite locomotive
      c.fillStyle = '#111'; const tx = x + w - 70, ty = yy + rh / 2 - 6; c.fillRect(tx - 26, ty - 10, 44, 22); c.fillRect(tx + 6, ty - 24, 12, 14);
      c.beginPath(); c.arc(tx - 16, ty + 14, 6, 0, 7); c.arc(tx + 8, ty + 14, 6, 0, 7); c.fill();
    }
  });
  c.restore(); c.textAlign = 'left';
  c.fillStyle = '#d9d2bf'; c.strokeStyle = '#111'; c.lineWidth = 4; rr(x - 10, y + hh - 12, w + 20, 24, 10); c.fill(); c.stroke();
}
function logo(cx, cy, s, a = 1) {
  c.save(); c.globalAlpha = a; c.translate(cx, cy); c.scale(s, s); c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  c.fillStyle = '#ffd400'; c.strokeStyle = '#000'; c.lineWidth = 6;
  c.beginPath(); c.moveTo(20, -150); c.lineTo(-40, 10); c.lineTo(5, 10); c.lineTo(-25, 150); c.lineTo(60, -20); c.lineTo(15, -20); c.lineTo(45, -150); c.closePath(); c.fill(); c.stroke();
  const draw = (t, y, sz) => { c.font = `${sz}px Bangers`; c.lineWidth = sz * .2; c.strokeStyle = '#000'; c.strokeText(t, 0, y); const g = c.createLinearGradient(0, y - sz / 2, 0, y + sz / 2); g.addColorStop(0, '#ffffff'); g.addColorStop(.45, '#7fd0ff'); g.addColorStop(1, '#1f5bff'); c.fillStyle = g; c.fillText(t, 0, y); };
  draw('SCRUM', -60, 130); draw('FIGHTERS', 60, 130);
  c.font = '34px RC'; c.font = '700 30px RC'; c.fillStyle = '#ffd400'; c.fillText('L\'ÉVEIL DU SPRINT', 0, 145);
  c.restore();
}
function scouterHUD(T, tx, ty, label, value, alert) {
  c.save();
  c.fillStyle = alert ? 'rgba(255,40,40,0.12)' : 'rgba(0,255,120,0.12)'; c.fillRect(0, 0, W, H);
  c.fillStyle = 'rgba(0,0,0,0.16)'; for (let y = (T * 60) % 4; y < H; y += 4) c.fillRect(0, y, W, 1);
  const col = alert ? 'rgba(255,90,90,0.95)' : 'rgba(90,255,160,0.95)';
  c.strokeStyle = col; c.fillStyle = col; c.lineWidth = 3;
  const r = 95 + Math.sin(T * 6) * 6;
  c.beginPath(); c.arc(tx, ty, r, 0, 7); c.stroke(); c.lineWidth = 6; c.beginPath(); c.arc(tx, ty, r * .62, T * 3, T * 3 + 4); c.stroke(); c.lineWidth = 2;
  c.beginPath(); c.moveTo(tx - r - 40, ty); c.lineTo(tx - r + 20, ty); c.moveTo(tx + r - 20, ty); c.lineTo(tx + r + 40, ty); c.moveTo(tx, ty - r - 40); c.lineTo(tx, ty - r + 20); c.moveTo(tx, ty + r - 20); c.lineTo(tx, ty + r + 40); c.stroke();
  c.lineWidth = 4; for (const [x, y, dx, dy] of [[30, 30, 1, 1], [W - 30, 30, -1, 1], [30, H - 30, 1, -1], [W - 30, H - 30, -1, -1]]) { c.beginPath(); c.moveTo(x, y + dy * 60); c.lineTo(x, y); c.lineTo(x + dx * 60, y); c.stroke(); }
  font(24); c.textBaseline = 'top'; c.fillText('ANALYSE EN COURS' + '.'.repeat(1 + Math.floor(T * 3) % 3), 60, 56);
  for (let i = 0; i < 6; i++) { font(14, 'RC', 400); c.fillText((rnd(Math.floor(T * 8) + i) * 1e6 | 0).toString(16).toUpperCase(), W - 170, 60 + i * 18); }
  c.fillStyle = 'rgba(0,0,0,0.55)'; c.fillRect(50, H - 150, 640, 104); c.strokeRect(50, H - 150, 640, 104); c.fillStyle = col;
  font(24); c.fillText(label, 70, H - 140); c.font = '56px Bangers'; c.fillText(value, 70, H - 108);
  c.restore();
}
function crack(cx, cy, p) {
  c.save(); c.strokeStyle = 'rgba(255,255,255,0.9)'; c.lineWidth = 2.5;
  for (let i = 0; i < 12; i++) {
    let x = cx, y = cy; const a = i / 12 * Math.PI * 2 + rnd(i) * .4; c.beginPath(); c.moveTo(x, y);
    for (let k = 0; k < 6 * p; k++) { x += Math.cos(a + (rnd(i * 9 + k) - .5) * .8) * 70; y += Math.sin(a + (rnd(i * 7 + k) - .5) * .8) * 70; c.lineTo(x, y); }
    c.stroke();
  }
  c.beginPath(); for (let r = 1; r < 4; r++) { c.moveTo(cx + 40 * r, cy); for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; c.lineTo(cx + Math.cos(a) * 40 * r * (.85 + rnd(i + r) * .3), cy + Math.sin(a) * 40 * r * (.85 + rnd(i * r) * .3)); } } c.globalAlpha = p; c.stroke();
  c.restore();
}
function tube(pts, w, col, shadow) {
  const path = () => { c.beginPath(); c.moveTo(...pts[0]); if (pts.length === 3) c.quadraticCurveTo(...pts[1], ...pts[2]); else c.bezierCurveTo(...pts[1], ...pts[2], ...pts[3]); };
  c.lineCap = 'round'; path(); c.strokeStyle = INK; c.lineWidth = w + 6; c.stroke();
  path(); c.strokeStyle = col; c.lineWidth = w; c.stroke();
  c.save(); c.translate(w * .18, w * .22); path(); c.strokeStyle = shadow; c.lineWidth = w * .35; c.stroke(); c.restore();
}
function handshake(T, sq) {
  c.save(); c.translate(W / 2, H / 2 + 40); const k = 1.15 - .03 * sq; c.scale(k, k); c.lineJoin = 'round';
  const rs = `rgb(${lerp(232, 246, sq) | 0},${lerp(193, 228, sq) | 0},${lerp(157, 214, sq) | 0})`, rsS = `rgb(${lerp(191, 214, sq) | 0},${lerp(141, 186, sq) | 0},${lerp(106, 170, sq) | 0})`;
  const gs = '#dcb898', gsS = '#a87e62';
  // manches
  const sleeve = (pts, col) => { poly(pts); const g = c.createLinearGradient(0, -200, 0, 300); g.addColorStop(0, shade(col, 1.3)); g.addColorStop(1, shade(col, .6)); c.fillStyle = g; c.fill(); c.strokeStyle = INK; c.lineWidth = 4; c.stroke(); };
  sleeve([[-760, 150], [-230, 40], [-205, 170], [-760, 330]], '#1c2536');
  c.fillStyle = '#cfd5de'; poly([[-236, 44], [-184, 34], [-160, 158], [-210, 172]]); c.fill(); c.stroke();
  sleeve([[760, 20], [230, -70], [210, 70], [760, 210]], '#474c56');
  c.fillStyle = '#e9ecf0'; poly([[236, -66], [180, -76], [160, 60], [214, 70]]); c.fill(); c.stroke();
  c.fillStyle = '#c9a54a'; c.beginPath(); c.arc(198, -4, 9, 0, 7); c.fill(); c.stroke();
  // paume de Ren (dessous)
  c.fillStyle = rs; c.beginPath(); c.moveTo(-190, 46); c.bezierCurveTo(-120, 10, -40, 20, 20, 60); c.bezierCurveTo(40, 110, -40, 150, -170, 160); c.closePath(); c.fill(); c.strokeStyle = INK; c.lineWidth = 4; c.stroke();
  c.fillStyle = rsS; c.beginPath(); c.moveTo(-170, 160); c.bezierCurveTo(-60, 150, 30, 120, 26, 84); c.bezierCurveTo(-20, 120, -100, 130, -170, 130); c.closePath(); c.fill();
  // dos de la main de Gérard
  c.beginPath(); c.moveTo(190, -64); c.bezierCurveTo(120, -96, 30, -86, -24, -50); c.bezierCurveTo(-36, 0, -10, 50, 30, 70); c.bezierCurveTo(100, 76, 160, 70, 180, 64); c.closePath();
  const gg = c.createLinearGradient(0, -90, 0, 70); gg.addColorStop(0, '#ecc9aa'); gg.addColorStop(1, gsS); c.fillStyle = gg; c.fill(); c.strokeStyle = INK; c.lineWidth = 4; c.stroke();
  c.strokeStyle = 'rgba(110,70,80,0.55)'; c.lineWidth = 2.5; // veines (crispation)
  c.beginPath(); c.moveTo(170, -40); c.quadraticCurveTo(100, -40, 40, -56); c.moveTo(150, -10); c.quadraticCurveTo(90, -20, 20, -30); c.moveTo(130, 20); c.quadraticCurveTo(80, 10, 30, 0); c.stroke();
  // doigts de Gérard qui enserrent
  for (let i = 0; i < 4; i++) { const kx = -20 + i * 6, ky = -44 + i * 30; tube([[kx, ky], [kx - 60 - i * 4, ky - 6], [kx - 80, ky + 36], [kx - 62 - i * 6, ky + 62]], 30 - i * 2, gs, gsS); }
  c.strokeStyle = 'rgba(70,40,30,0.6)'; c.lineWidth = 2; for (let i = 0; i < 4; i++) { const kx = -46 - i * 2, ky = -40 + i * 30; c.beginPath(); c.arc(kx, ky, 7, Math.PI * .9, Math.PI * 1.6); c.stroke(); }
  // pouce de Ren par-dessus
  tube([[-170, 50], [-110, -10], [-40, -60], [20, -66]], 34, rs, rsS);
  c.fillStyle = '#f4e6dc'; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.ellipse(16, -66, 12, 9, -.1, 0, 7); c.fill(); c.stroke(); // ongle
  // lignes de tension
  if (sq > .05) {
    c.strokeStyle = `rgba(255,255,255,${.8 * sq})`; c.lineWidth = 3;
    for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(-150 + i * 30, 70); c.quadraticCurveTo(-140 + i * 30, 80, -150 + i * 30, 96); c.stroke(); }
    c.strokeStyle = `rgba(200,20,40,${sq})`; c.lineWidth = 3;
    for (let i = 0; i < 7; i++) { const a = -Math.PI * .95 + i * .3; c.beginPath(); c.moveTo(-40 + Math.cos(a) * 240, 30 + Math.sin(a) * 150); c.lineTo(-40 + Math.cos(a) * 290, 30 + Math.sin(a) * 185); c.stroke(); }
  }
  c.restore();
}
function smoke(T, a) {
  c.save(); c.globalAlpha = a; c.lineCap = 'round';
  for (let i = 0; i < 6; i++) {
    c.strokeStyle = `rgba(${90 + i * 8},${70 + i * 5},${110 + i * 6},0.5)`; c.lineWidth = 16 - i * 1.5; c.beginPath();
    for (let x = -40; x <= W + 40; x += 20) { const y = H * .5 + Math.sin(x * .008 + T * 1.3 + i * 1.7) * (80 + i * 22) + Math.sin(x * .02 - T * 2 + i) * 18 + (i - 2.5) * 30; x === -40 ? c.moveTo(x, y) : c.lineTo(x, y); }
    c.stroke();
  }
  c.restore();
}
function gauge(x, y, fill, label, a = 1) {
  c.save(); c.globalAlpha = a; font(26); c.fillStyle = '#fff'; c.textBaseline = 'middle'; c.fillText(label, x, y - 40);
  for (let i = 0; i < 10; i++) { const on = i < Math.round(fill * 10); c.fillStyle = on ? '#2ee86b' : '#222'; c.strokeStyle = '#000'; c.lineWidth = 3; c.fillRect(x + i * 52, y - 18, 46, 36); c.strokeRect(x + i * 52, y - 18, 46, 36); if (on) { c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(x + i * 52 + 4, y - 14, 38, 8); } }
  c.font = '48px Bangers'; c.fillStyle = '#2ee86b'; c.fillText(Math.round(fill * 100) + ' %', x + 540, y + 2);
  c.restore();
}

// ---------- SCÈNES ----------
const SCENES = [
  // 1. Ouverture : narrateur
  [0, 9, T => {
    c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
    for (let i = 0; i < 60; i++) { c.fillStyle = `rgba(120,150,255,${.15 + rnd(i) * .3})`; c.beginPath(); c.arc((rnd(i * 3) * W + T * 10 * (rnd(i) - .5)) % W, (rnd(i * 5) * H - T * 14 * rnd(i + 1) + H) % H, 1 + rnd(i * 7) * 2, 0, 7); c.fill(); }
    font(36, 'RC', 400, 'italic'); c.fillStyle = '#e6ebff'; c.textAlign = 'center';
    const l1 = 'Dans un monde où les projets durent plus longtemps que les CDD…', l2 = '…un homme va oser poser une question interdite.';
    c.fillText(l1.slice(0, Math.floor(l1.length * P(T, .6, 3.8))), W / 2, 270);
    c.fillText(l2.slice(0, Math.floor(l2.length * P(T, 4.4, 6.4))), W / 2, 330); c.textAlign = 'left';
    impact(T, 7.0, 9, '« ET SI ON LIVRAIT TOUTES LES DEUX SEMAINES ? »', W / 2, 470, 50);
    black(P(T, 8.4, 9));
  }],
  // 2. La Tour Monolithe + titre
  [9, 19, T => {
    const fl = flashAt(T, [[10.5, .45], [15.4, .4]]) * (rnd(Math.floor(T * 30)) > .3 ? 1 : .4);
    const tilt = lerp(120, 0, easeIO(P(T, 9, 13)));
    stormSky(T, fl); c.save(); c.translate(0, tilt); tower(W / 2, H + 60, -60, 330, 120, fl); c.restore();
    if (fl > .4) lightning(T < 13 ? 950 : 260, T < 13 ? 3 : 17, fl);
    rain(T, .35);
    if (T > 13.2) { black(.45 * P(T, 13.2, 13.5)); const s = lerp(1.8, 1, easeOut(P(T, 13.2, 13.45))); speedLines(W / 2, H / 2 - 20, 90, 'rgba(255,255,255,0.18)', 260, T); logo(W / 2, H / 2 - 30, s * .95); }
    if (T > 14.6) { const p = easeOut(P(T, 14.6, 15.1)); c.save(); c.globalAlpha = p; c.fillStyle = 'rgba(0,0,0,0.75)'; c.fillRect(0, 590, W, 64); centerText('ÉPISODE 1 — DEUX VISIONS', 622, 38, '#fff'); c.restore(); }
    sceneFade(T, 9, 19, .8, .3);
  }],
  // 3. Arrivée de Ren
  [19, 28, T => {
    if (T < 23.2) {
      const p = P(T, 19, 23.2);
      stormSky(T, 0); tower(W / 2, H - 40, -400, 520, 230, 0);
      c.fillStyle = '#10131c'; c.fillRect(0, H - 120, W, 120); c.fillStyle = 'rgba(120,140,200,0.15)'; for (let i = 0; i < 12; i++) c.fillRect(0, H - 118 + i * 10, W, 1);
      // hall d'entrée éclairé (contre-jour pour la silhouette)
      const lg = c.createRadialGradient(W / 2 + 30, H - 160, 20, W / 2 + 30, H - 160, 420); lg.addColorStop(0, 'rgba(255,236,190,0.95)'); lg.addColorStop(.35, 'rgba(255,200,120,0.45)'); lg.addColorStop(1, 'rgba(255,180,90,0)');
      c.fillStyle = lg; c.fillRect(0, 0, W, H);
      c.fillStyle = '#fff3d6'; c.fillRect(W / 2 - 110, H - 330, 280, 210); c.fillStyle = '#04050a'; c.fillRect(W / 2 + 26, H - 330, 8, 210); c.fillRect(W / 2 - 110, H - 340, 280, 14);
      walker(W / 2 + 30, lerp(700, 560, p), lerp(1.7, .95, p), T);
      rain(T, .25, 160);
      bubble(T, 19.4, 23.1, 'Lundi, 8h57. Premier jour.', 40, 40, 380, null, { bg: '#f6e7a1', square: true, italic: true, weight: 400, size: 28 });
    } else {
      halftone('#070f22', '#13274f', 470, 300, 5); speedLines(470, 300, 110, 'rgba(200,220,255,0.18)', 260, T);
      aura(470, 360, 1.05, '80,170,255', T, .55);
      bust('ren', 470, 360, 1.05, { wind: 1, mouth: talk(T, 25.0, 27.8), look: .3 }, T);
      const p = easeOut(P(T, 23.5, 24.1));
      c.save(); c.translate(lerp(W + 50, 0, p), 0); c.fillStyle = '#000'; c.beginPath(); c.moveTo(780, 470); c.lineTo(W, 450); c.lineTo(W, 610); c.lineTo(740, 630); c.closePath(); c.fill();
      c.font = '78px Bangers'; c.fillStyle = '#fff'; c.fillText('REN TAKEDA', 810, 545); font(28); c.fillStyle = '#5fb0ff'; c.fillText('SCRUM MASTER', 816, 590); c.restore();
      bubble(T, 25.0, 28, 'Bon. Voyons ce qu\'on peut faire ici.', 760, 90, 440, [600, 330], { name: 'REN' });
    }
    sceneFade(T, 19, 28, .25, .15);
  }],
  // 4. Le scouter : niveau d'agilité
  [28, 40, T => {
    if (T < 34.5) {
      openSpace(T, lerp(0, 60, P(T, 28, 34.5)));
      const val = T < 29.6 ? '…' : T < 30.9 ? '3' : T < 32.2 ? '2' : '0,5';
      const alert = T > 33;
      if (T > 30.0) { c.save(); c.strokeStyle = 'rgba(90,255,160,0.95)'; c.fillStyle = 'rgba(0,0,0,0.6)'; c.lineWidth = 2; c.beginPath(); c.moveTo(150, 300); c.lineTo(260, 220); c.stroke(); c.fillRect(260, 196, 260, 40); c.strokeRect(260, 196, 260, 40); font(22); c.fillStyle = 'rgba(90,255,160,1)'; c.fillText('FAX : OPÉRATIONNEL (?!)', 272, 224); c.restore(); }
      if (T > 31.5) { c.save(); c.strokeStyle = 'rgba(90,255,160,0.95)'; c.fillStyle = 'rgba(0,0,0,0.6)'; c.lineWidth = 2; c.beginPath(); c.moveTo(1060, 200); c.lineTo(860, 130); c.stroke(); c.fillRect(560, 110, 300, 40); c.strokeRect(560, 110, 300, 40); font(22); c.fillStyle = 'rgba(90,255,160,1)'; c.fillText('CYCLE EN V DÉTECTÉ : 18 MOIS', 572, 138); c.restore(); }
      scouterHUD(T, 640 + Math.sin(T * 1.5) * 120, 380, 'NIVEAU D\'AGILITÉ', val, alert);
      if (alert && Math.floor(T * 4) % 2 === 0) { c.font = '44px Bangers'; c.fillStyle = '#ff4a4a'; c.textAlign = 'center'; c.fillText('ALERTE : AGILITÉ CRITIQUE', W / 2, 130); c.textAlign = 'left'; }
    } else {
      rgrad('#0b1a3d', '#020510'); speedLines(640, 380, 120, 'rgba(255,255,255,0.4)', 330, T);
      const s = 3.3; bust('ren', 640, H / 2 + 40 - 4 * s, s, { eyes: 'wide', brow: 'worried', sweat: P(T, 35, 39) }, T);
      bubble(T, 35.2, 40, 'Impossible… Ce niveau est presque nul !', 330, 540, 620, [640, 520], { name: 'REN' });
    }
  }],
  // 5. Gérard
  [40, 54, T => {
    if (T < 49) {
      vgrad('#0c0d14', '#1c1f2b'); gantt(T, .55); rgrad('rgba(0,0,0,0)', 'rgba(0,0,0,0.75)', 640, 360, 700);
      const g = P(T, 41.3, 41.9), glare = P(T, 47.6, 48.2);
      bust('gerard', 640, 370, 1.1, { dark: .9, smirk: T > 46.4, glint: g, glare, mouth: talk(T, 42.2, 46.3) + talk(T, 46.6, 48.9) }, T);
      if (g > .3 && g < 1) sparkle(640 + 34 * 1.1 + 18, 370 - 8, 46 * Math.sin(g * Math.PI), 1);
      const p = easeOut(P(T, 40.3, 40.9)) * (1 - P(T, 43.6, 44));
      if (p > 0) { c.save(); c.globalAlpha = p; c.fillStyle = 'rgba(0,0,0,0.85)'; c.fillRect(0, 600, 560, 90); c.font = '46px Bangers'; c.fillStyle = '#d6dbe6'; c.fillText('GÉRARD BASTION', 30, 645); font(22); c.fillStyle = '#ff6b6b'; c.fillText('MANAGER — « LE GARDIEN DU GANTT »', 32, 676); c.restore(); }
      bubble(T, 42.2, 46.4, 'Bienvenue, Monsieur le Scrum Master. Ici, nous avons un planning validé jusqu\'en 2029.', 790, 70, 460, [720, 430], { name: 'GÉRARD' });
      bubble(T, 46.6, 49, 'Vous comprendrez qu\'il serait… dommage de le perturber.', 790, 90, 460, [720, 430], { name: 'GÉRARD' });
    } else {
      halftone('#16060a', '#3a0d16', W / 2, H / 2, 6); speedLines(W / 2, H / 2 + 40, 90, 'rgba(255,255,255,0.25)', 200, T);
      handshake(T, P(T, 50.6, 51.2));
      impact(T, 51.0, 54, 'CRAC !', 960, 190, 120, { rot: .15 });
      bubble(T, 51.8, 54, '(…Il serre beaucoup trop fort.)', 60, 60, 470, null, { thought: true, italic: true, weight: 400, size: 28 });
    }
  }],
  // 6. Codir : Hélène
  [54, 66, T => {
    if (T < 58) {
      c.save(); const z = lerp(1, 1.07, P(T, 54, 58)); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2); codirRoom(T); c.restore();
      bubble(T, 54.4, 57.9, 'Comité de Direction — Groupe Monolithe', 40, 40, 520, null, { bg: '#f6e7a1', square: true, italic: true, weight: 400, size: 28 });
    } else {
      halftone('#0c101c', '#1a2340', 640, 300, 5);
      if (T < 59.5) speedLines(640, 640, 100, 'rgba(255,220,120,0.5)', 120, T);
      bust('helene', 640, 380, 1.1, { brow: T < 62.6 ? 'angry' : 'stern', mouth: talk(T, 58.6, 62.5) + talk(T, 62.8, 65.8) }, T);
      impact(T, 58.3, 60.4, 'BAM !', 240, 560, 150, { rot: -.12 });
      bubble(T, 58.6, 62.6, 'Nos concurrents livrent en 3 semaines. Nous, en 18 mois.', 770, 80, 460, [700, 440], { name: 'HÉLÈNE VASSEUR — DG' });
      bubble(T, 62.8, 66, 'Ça doit changer.', 800, 120, 380, [700, 440], { name: 'HÉLÈNE', size: 44 });
    }
  }],
  // 7. Deux visions
  [66, 84, T => {
    if (T < 74) {
      vgrad('#1d3c78', '#0b1530');
      c.save(); c.globalCompositeOperation = 'lighter'; for (let i = 0; i < 7; i++) { c.fillStyle = 'rgba(120,180,255,0.06)'; c.beginPath(); c.moveTo(0, 0); c.lineTo(500 + i * 120 + Math.sin(T + i) * 20, H); c.lineTo(400 + i * 120, H); c.fill(); } c.restore();
      bust('ren', 400, 380, 1.05, { mouth: talk(T, 66.6, 73.8), look: .4 }, T);
      bubble(T, 66.4, 74, 'Commençons petit : une équipe pilote en Scrum. On apprend, on livre, puis on étend.', 650, 100, 560, [480, 440], { name: 'REN' });
    } else {
      vgrad('#3a2a08', '#120c02'); speedLines(900, 300, 80, 'rgba(255,210,90,0.22)', 220, T);
      poster(110, 60, 540, 560, easeOut(P(T, 74.3, 75.6)));
      bust('gerard', 940, 400, 1.0, { smirk: true, mouth: talk(T, 75.9, 79.6) + talk(T, 80.0, 83.8) }, T);
      bubble(T, 75.8, 79.8, 'Madame, nous sommes un grand groupe. Il nous faut un framework sérieux : des rôles, de la gouvernance.', 690, 50, 560, [900, 330], { name: 'GÉRARD' });
      bubble(T, 80.0, 84, 'Je propose de piloter personnellement le Release Train.', 690, 70, 560, [900, 330], { name: 'GÉRARD' });
    }
  }],
  // 8. Scouter sur Gérard
  [84, 95, T => {
    vgrad('#0c0d14', '#1c1f2b'); gantt(T, .4);
    bust('gerard', 640, 370, 1.1, { glare: P(T, 88.6, 89.2), smirk: true }, T);
    let val = T < 85.6 ? '…' : T < 87.4 ? '4 200' : T < 89.2 ? '12 000' : '18 000';
    if (T > 90.4 && T < 91.5) val = String(20000 + (rnd(Math.floor(T * 20)) * 80000 | 0)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
    const broken = T >= 91.5;
    scouterHUD(T, 640, 330, 'VOLONTÉ DE CONTRÔLE', broken ? 'ERREUR' : val, T > 89.2);
    if (broken) { crack(700, 300, easeOut(P(T, 91.5, 91.8))); }
    bubble(T, 92.2, 95, 'Ce n\'est pas de l\'agilité… c\'est du contrôle.', 720, 470, 500, [1280, 720], { name: 'REN (voix intérieure)', italic: true });
  }],
  // 9. Le verdict + VS
  [95, 106, T => {
    if (T < 101.3) {
      c.save(); c.globalAlpha = .5; codirRoom(T); c.restore(); black(.35);
      bust('helene', 640, 390, 1.05, { brow: 'stern', mouth: talk(T, 95.4, 98.5) + talk(T, 98.8, 101) }, T);
      bubble(T, 95.4, 98.6, 'Trois mois. Un pilote Scrum contre l\'Agile Release Train.', 780, 80, 450, [700, 450], { name: 'HÉLÈNE' });
      bubble(T, 98.8, 101.3, 'Les résultats décideront.', 790, 110, 420, [700, 450], { name: 'HÉLÈNE', size: 36 });
    } else {
      const p = easeOut(P(T, 101.3, 101.7));
      c.save(); c.beginPath(); c.moveTo(0, 0); c.lineTo(W * .58, 0); c.lineTo(W * .42, H); c.lineTo(0, H); c.closePath(); c.clip();
      halftone('#06142e', '#123a7a', 300, 300, 5); speedLines(300, 320, 80, 'rgba(200,220,255,0.2)', 200, T); aura(330, 380, .95, '80,170,255', T, .8);
      bust('ren', lerp(-200, 330, p), 380, .95, { brow: 'hero', wind: 1, grit: true, look: .5 }, T); c.restore();
      c.save(); c.beginPath(); c.moveTo(W * .58, 0); c.lineTo(W, 0); c.lineTo(W, H); c.lineTo(W * .42, H); c.closePath(); c.clip();
      halftone('#1c0508', '#4a0d16', 980, 300, 5); speedLines(980, 320, 80, 'rgba(255,200,200,0.14)', 200, T); aura(960, 380, .95, '255,70,70', T, .6);
      bust('gerard', lerp(W + 200, 960, p), 380, .95, { glare: 1, smirk: true }, T); c.restore();
      lightning(W * .5 + Math.sin(T * 30) * 10, Math.floor(T * 10), .9);
      impact(T, 101.3, 106, 'VS', W / 2, H / 2, 200);
      const q = easeOut(P(T, 102, 102.5)); c.save(); c.globalAlpha = q; c.font = '44px Bangers'; c.fillStyle = '#fff'; c.strokeStyle = '#000'; c.lineWidth = 8; c.lineJoin = 'round';
      c.strokeText('PILOTE SCRUM', 60, 680); c.fillText('PILOTE SCRUM', 60, 680); c.textAlign = 'right'; c.strokeText('AGILE RELEASE TRAIN', W - 60, 680); c.fillText('AGILE RELEASE TRAIN', W - 60, 680); c.textAlign = 'left'; c.restore();
      impact(T, 103.0, 106, '3 MOIS', W / 2, 90, 80, { grad: ['#ffffff', '#ff9090', '#ff2020'] });
    }
  }],
  // 10. L'ascenseur
  [106, 121, T => {
    vgrad('#3a3f48', '#16181d');
    c.fillStyle = 'rgba(255,255,255,0.05)'; for (let i = 0; i < 9; i++) c.fillRect(i * 150, 0, 3, H);
    c.fillStyle = '#0a0a0a'; rr(560, 24, 160, 56, 8); c.fill(); c.font = '44px Bangers'; c.fillStyle = '#ff3b30'; c.textAlign = 'center';
    c.fillText(String(Math.max(0, 12 - Math.floor(P(T, 106, 118) * 12))), 640, 68); c.textAlign = 'left';
    bust('ren', 400, 410, .95, { look: T > 108 ? 1 : 0, sweat: P(T, 113, 117), eyes: T > 117 ? 'narrow' : 'open', brow: T > 113 ? 'worried' : 'hero' }, T);
    bust('gerard', 880, 400, 1.0, { smirk: T > 117, glint: P(T, 116.6, 117.2), mouth: talk(T, 108.2, 112.3) + talk(T, 112.8, 117.3) }, T);
    const g = P(T, 116.6, 117.2); if (g > .3 && g < 1) sparkle(880 + 34 + 18, 400 - 6, 44 * Math.sin(g * Math.PI));
    bubble(T, 108.2, 112.4, 'Trois mois, c\'est long.', 830, 100, 400, [900, 330], { name: 'GÉRARD (sans le regarder)' });
    bubble(T, 112.8, 117.6, 'Il peut se passer… beaucoup de choses.', 800, 90, 440, [900, 330], { name: 'GÉRARD' });
    const d = easeIO(P(T, 117.8, 120.4)) * W / 2;
    if (d > 0) {
      for (const s of [-1, 1]) {
        const x0 = s < 0 ? 0 : W - d; const g2 = c.createLinearGradient(x0, 0, x0 + d, 0); g2.addColorStop(0, '#8a9099'); g2.addColorStop(.5, '#c9ced6'); g2.addColorStop(1, '#7b818a');
        c.fillStyle = g2; c.fillRect(x0, 0, d, H); c.strokeStyle = '#222'; c.lineWidth = 4; c.strokeRect(x0, 0, d, H);
      }
    }
    if (T > 120.4) black(1);
  }],
  // 11. Teaser
  [121, 132, T => {
    c.fillStyle = '#050307'; c.fillRect(0, 0, W, H);
    smoke(T, P(T, 121.3, 123));
    if (T > 121.6) centerText('PROCHAIN ÉPISODE', 150, 34, `rgba(255,255,255,${P(T, 121.6, 122.1)})`);
    impact(T, 122.4, 132, 'LE POISON DES RUMEURS', W / 2, 250, 96, { grad: ['#f0e0ff', '#a070d0', '#4a2070'] });
    if (T > 124.2) gauge(260, 440, P(T, 124.6, 126.4), 'RÉSISTANCE DE REN', P(T, 124.2, 124.6));
    if (T > 127.6) logo(W / 2, 620, .38, P(T, 127.6, 128.2));
    black(P(T, 130.6, 132));
  }],
];

function render(T) {
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
  c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
  const [dx, dy] = shakeAt(T); c.save(); c.translate(dx, dy);
  for (const [a, b, fn] of SCENES) if (T >= a && T < b) { c.save(); fn(T); c.restore(); break; }
  c.restore();
  const f = flashAt(T, FLASHES); if (f > 0) { c.fillStyle = `rgba(255,255,255,${f})`; c.fillRect(0, 0, W, H); }
  c.globalCompositeOperation = 'soft-light'; const gr = c.createLinearGradient(0, 0, W, H); gr.addColorStop(0, 'rgba(40,90,120,0.45)'); gr.addColorStop(1, 'rgba(180,110,60,0.35)'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
  c.globalCompositeOperation = 'source-over';
  grainVignette(T);
}
window.render = render; window.EVENTS = EVENTS; window.DURATION = DURATION;
