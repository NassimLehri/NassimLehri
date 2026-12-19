// Rendu vidéo : capture chaque image de l'animation et l'envoie à ffmpeg.
// Usage : node render.js <dossier_episode> <sortie.mp4> [fps]
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');

(async () => {
  const dir = path.resolve(process.argv[2]), out = path.resolve(process.argv[3]), fps = +(process.argv[4] || 24);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  p.on('pageerror', e => { console.error('ERR', e.message); process.exit(1); });
  await p.goto('file://' + dir + '/index.html?export');
  await p.evaluate(() => Promise.all([...document.fonts].map(f => f.load())));
  const { events, dur } = await p.evaluate(() => ({ events: window.EVENTS, dur: window.DURATION }));
  fs.writeFileSync(path.join(dir, 'tools', 'events.json'), JSON.stringify(events));
  execFileSync('python3', [path.join(dir, 'tools', 'audio.py'), path.join(dir, 'tools', 'events.json'), path.join(dir, 'audio.wav')], { stdio: 'inherit' });

  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-i', path.join(dir, 'audio.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = Math.round(dur * fps);
  for (let i = 0; i < total; i++) {
    const d = await p.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', 0.93); }, i / fps);
    const buf = Buffer.from(d.split(',')[1], 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 240 === 0) console.log(`image ${i}/${total}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
  console.log('vidéo :', out);
})();
