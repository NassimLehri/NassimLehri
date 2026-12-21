// Rendu de la version longue.
// node render_long.js <dossier_episode> <sortie.mp4>            → vidéo complète + script + liste des voix
// node render_long.js <dossier_episode> --snap <dossier> t1 t2…  → images de contrôle
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), http = require('http');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.wav': 'audio/wav' };
function serve(dir) {
  return new Promise(r => { const srv = http.createServer((q, res) => { const f = path.join(dir, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(dir) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res); }); srv.listen(0, '127.0.0.1', () => r(srv)); });
}

const fmt = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;

function writeScript(dir, sched, dur, ep, title) {
  const parts = [`# Scrum Fighters — Épisode ${+ep} : « ${title} »\n`, `Durée : ${fmt(dur)} — ${sched.length} plans. Généré automatiquement depuis \`shots.js\`.\n`];
  const csv = ['id;minutage;plan;personnage;type;réplique;intention'];
  let n = 0;
  for (const s of sched) {
    const img = s.img ? `illustration ${s.img}${s.desc ? ' — ' + s.desc : ''}` : s.type === 'vs' ? 'écran VS (13a / 13b)' : s.type === 'parallax' ? `parallaxe (${s.cut} sur ${s.bg})` : 'fond noir';
    parts.push(`\n### Plan ${s.n} — ${fmt(s.t0)} (${s.dur.toFixed(1)} s) — ${img}\n`);
    for (const l of s.lines) {
      n++; const id = `E${ep}-${String(n).padStart(3, '0')}`;
      const kind = { say: 'dialogue', think: 'pensée', whisper: 'chuchotement', off: 'voix off', narr: 'récitatif', center: 'narrateur' }[l.k];
      parts.push(`- **${l.who || 'NARRATEUR'}** (${kind}${l.em ? ', ' + l.em : ''}) : ${l.text}  \`${id}\``);
      if (l.k !== 'narr') csv.push([id, fmt(s.t0 + l.t0), s.n, l.who || 'NARRATEUR', kind, `"${l.text.replace(/"/g, '""')}"`, l.em || ''].join(';'));
    }
  }
  fs.writeFileSync(path.join(dir, `script-episode-${ep}.md`), parts.join('\n') + '\n');
  fs.writeFileSync(path.join(dir, `voix-episode-${ep}.csv`), '\ufeff' + csv.join('\n') + '\n');
}

(async () => {
  const dir = path.resolve(process.argv[2]);
  execFileSync('python3', [path.join(dir, 'tools', 'prepare_images.py'), dir], { stdio: 'inherit' });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  p.on('pageerror', e => { console.error('ERR', e.message); process.exit(1); });
  const srv = await serve(dir);
  await p.goto(`http://127.0.0.1:${srv.address().port}/montage.html?export`);
  await p.evaluate(() => window.READY);
  const info = await p.evaluate(() => ({ dur: DURATION, events: EVENTS, moods: MOODS, sched: SCHED.map(s => ({ n: s.n, t0: s.t0, dur: s.dur, img: s.img, desc: s.desc, type: s.type, cut: s.cut, bg: s.bg, lines: s.lines })) }));
  console.log('durée :', fmt(info.dur), '—', info.sched.length, 'plans');
  if (process.env.SCHED) info.sched.forEach(s => console.log(s.n, s.t0.toFixed(1), s.img || s.type, s.desc || ''));

  if (process.argv[3] === '--snap') {
    const out = process.argv[4]; fs.mkdirSync(out, { recursive: true });
    for (const t of process.argv.slice(5)) {
      const d = await p.evaluate(t => { render(+t); return document.getElementById('c').toDataURL('image/jpeg', .85); }, t);
      fs.writeFileSync(path.join(out, `s_${t}.jpg`), Buffer.from(d.split(',')[1], 'base64'));
    }
    await b.close(); srv.close(); return;
  }
  const outFile = path.resolve(process.argv[3]), fps = 24;
  writeScript(dir, info.sched, info.dur, path.basename(dir).match(/\d+/)[0].padStart(2, '0'), await p.evaluate(() => window.EP_TITLE || ''));
  const tl = path.join(dir, 'tools', 'timeline.json'), wav = path.join(dir, 'audio-long.wav');
  fs.writeFileSync(tl, JSON.stringify({ duration: info.dur, moods: info.moods, events: info.events }));
  execFileSync('python3', [path.join(dir, 'tools', 'audio_long.py'), tl, wav], { stdio: 'inherit' });
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-', '-i', wav,
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', outFile], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(info.dur * fps);
  for (let i = 0; i < total; i++) {
    const d = await p.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', .92); }, i / fps);
    if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 1440 === 0) console.log(`image ${i}/${total}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); srv.close();
  console.log('vidéo :', outFile);
})();
