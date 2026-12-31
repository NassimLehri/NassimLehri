// Rendu de la version longue.
// node render_long.js <dossier_episode> <sortie.mp4>            → vidéo complète + script + liste des voix
// node render_long.js <dossier_episode> --snap <dossier> t1 t2…  → images de contrôle
// node render_long.js <dossier_episode> <sortie.mp4> --hd       → version YouTube 1080p (≈ 6,5 Mbit/s : < 400 Mio pour l'envoi, ne pas commiter)
// node render_long.js <dossier_episode> --audio                   → bande-son seule (audio-long.wav + .m4a)
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), http = require('http');
const MIME = { '.json': 'application/json', '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.wav': 'audio/wav' };
function serve(dir) {
  return new Promise(r => { const srv = http.createServer((q, res) => { const f = path.join(dir, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(dir) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res); }); srv.listen(0, '127.0.0.1', () => r(srv)); });
}

const VOICE_SPEED = 1.08;  // voix accélérées de 8 % (hauteur conservée)
const fmt = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;

// voix/voices.js : durée de chaque voix (lue par montage.js pour caler les répliques).
function writeVoices(dir) {
  const mf = path.join(dir, 'voix', 'manifest.json');
  const man = fs.existsSync(mf) ? JSON.parse(fs.readFileSync(mf, 'utf8')) : [];
  const v = {}; for (const d of man) if (fs.existsSync(path.join(dir, 'voix', d.filename))) v[d.id] = +(d.durationSeconds / VOICE_SPEED).toFixed(3);
  fs.mkdirSync(path.join(dir, 'voix'), { recursive: true });
  fs.writeFileSync(path.join(dir, 'voix', 'voices.js'), '// Généré par tools/render_long.js depuis voix/manifest.json\nwindow.VOICES = ' + JSON.stringify(v, null, 1) + ';\n');
  return Object.keys(v).length;
}

function writeScript(dir, sched, dur, ep, title, sn) {
  const parts = [`# Scrum Fighters — ${sn === 'HS' ? `Hors-série ${+ep.slice(3)}` : sn ? `Saison ${sn}, ${isNaN(ep) ? ep.replace('-0', ' ') : 'épisode ' + +ep}` : `Épisode ${+ep}`} : « ${title} »\n`, `Durée : ${fmt(dur)} — ${sched.length} plans. Généré automatiquement depuis \`shots.js\`.\n`];
  const csv = ['id;minutage;plan;personnage;type;réplique;intention'];
  for (const s of sched) {
    const img = s.img ? `illustration ${s.img}${s.desc ? ' — ' + s.desc : ''}` : s.type === 'vs' ? `écran VS (${s.left} / ${s.right})` : s.type === 'parallax' ? `parallaxe (${s.cut} sur ${s.bg})` : 'fond noir';
    parts.push(`\n### Plan ${s.n} — ${fmt(s.t0)} (${s.dur.toFixed(1)} s) — ${img}\n`);
    for (const l of s.lines) {
      const kind = { say: 'dialogue', think: 'pensée', whisper: 'chuchotement', off: 'voix off', narr: 'récitatif', center: 'narrateur' }[l.k];
      parts.push(`- **${l.who || 'NARRATEUR'}** (${kind}${l.em ? ', ' + l.em : ''}) : ${l.text}  \`${l.id}\``);
      if (l.k !== 'narr' || sn) csv.push([l.id, fmt(s.t0 + l.t0), s.n, l.voice || l.who || 'NARRATEUR', sn && l.k === 'narr' ? 'voix off' : kind, `"${l.text.replace(/"/g, '""')}"`, l.em || ''].join(';'));
    }
  }
  fs.writeFileSync(path.join(dir, `script-episode-${ep}.md`), parts.join('\n') + '\n');
  fs.writeFileSync(path.join(dir, `voix-episode-${ep}.csv`), '\ufeff' + csv.join('\n') + '\n');
}

(async () => {
  const dir = path.resolve(process.argv[2]);
  execFileSync('python3', [path.join(dir, 'tools', 'prepare_images.py'), dir], { stdio: 'inherit' });
  console.log('voix :', writeVoices(dir));
  const HD = process.argv.includes('--hd'), [VW, VH] = HD ? [1920, 1080] : [1280, 720];
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: VW, height: VH } });
  p.on('pageerror', e => { console.error('ERR', e.message); process.exit(1); });
  const EP = path.basename(dir).match(/\d+/)[0].padStart(2, '0');
  const SN = (path.basename(path.dirname(dir)).match(/^saison-(\d+)$/) || [])[1];  // saison 2+ : répliques S2E01-NNN
  const HS = /^hs-/.test(path.basename(dir));  // hors-série : répliques HS01-NNN
  await p.addInitScript(`window.EP_NUM = '${EP}';window.LINE_PREFIX = '${HS ? 'HS' + EP : `S${SN}E${EP}`}';`);
  const srv = await serve(dir);
  await p.goto(`http://127.0.0.1:${srv.address().port}/montage.html?export${HD ? '&hd' : ''}`);
  await p.evaluate(() => window.READY);
  const info = await p.evaluate(() => ({ dur: DURATION, events: EVENTS, moods: MOODS, voices: VOICE_CUES, sched: SCHED.map(s => ({ n: s.n, t0: s.t0, dur: s.dur, img: s.img, desc: s.desc, type: s.type, cut: s.cut, bg: s.bg, left: s.left, right: s.right, lines: s.lines })) }));
  if (process.env.SCHED) info.sched.forEach(s => console.log(s.n, s.t0.toFixed(1), s.img || s.type, s.desc || ''));
  console.log('durée :', fmt(info.dur), '—', info.sched.length, 'plans');

  if (process.argv[3] === '--snap') {
    const out = process.argv[4]; fs.mkdirSync(out, { recursive: true });
    for (const t of process.argv.slice(5).filter(x => x !== '--hd')) {
      const d = await p.evaluate(t => { render(+t); return document.getElementById('c').toDataURL('image/jpeg', .85); }, t);
      fs.writeFileSync(path.join(out, `s_${t}.jpg`), Buffer.from(d.split(',')[1], 'base64'));
    }
    await b.close(); srv.close(); return;
  }
  writeScript(dir, info.sched, info.dur, (HS ? 'hs-' : '') + EP, await p.evaluate(() => window.EP_TITLE || ''), HS ? 'HS' : SN);
  if (process.argv[3] === '--texte') { await b.close(); srv.close(); return; }  // script et liste des voix seulement
  const tl = path.join(dir, 'tools', 'timeline.json'), wav = path.join(dir, 'audio-long.wav');
  fs.writeFileSync(tl, JSON.stringify({ duration: info.dur, moods: info.moods, events: info.events, voices: info.voices, voiceDir: path.join(dir, 'voix'), voiceSpeed: VOICE_SPEED }));
  execFileSync('python3', [path.join(dir, 'tools', 'audio_long.py'), tl, wav], { stdio: 'inherit' });
  // version compressée pour le lecteur de montage.html
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', wav, '-c:a', 'aac', '-b:a', '160k', path.join(dir, 'audio-long.m4a')]);
  if (process.argv[3] === '--audio') { await b.close(); srv.close(); return; }
  const HDK = Math.min(6100, Math.floor((380 * 8 * 1048576 / info.dur - 384000) / 1000));  // 1080p : < 380 Mio quelle que soit la durée
  const outFile = path.resolve(process.argv[3]), fps = 30;  // 30 i/s : mouvements de caméra plus fluides
  const CLIP = (process.env.CLIP || '').split(',').map(Number), c0 = CLIP.length === 2 ? CLIP[0] : 0;  // CLIP=début,fin : extrait seulement
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-', ...(c0 ? ['-ss', String(c0)] : []), '-i', wav,
    ...(HD ? ['-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-b:v', HDK + 'k', '-maxrate', '9M', '-bufsize', '14M', '-g', '12', '-bf', '2', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '384k', '-ar', '48000']
      : ['-c:v', 'libx264', '-preset', 'slow', '-b:v', '1350k', '-maxrate', '2500k', '-bufsize', '5000k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k']),  // 720p : < 100 Mo pour GitHub
    '-shortest', '-movflags', '+faststart', outFile], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round((CLIP.length === 2 ? CLIP[1] : info.dur) * fps);
  for (let i = Math.round(c0 * fps); i < total; i++) {
    const d = await p.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', .92); }, i / fps);
    if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 1440 === 0) console.log(`image ${i}/${total}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); srv.close();
  console.log('vidéo :', outFile);
})();
