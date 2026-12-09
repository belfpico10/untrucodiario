// Render de una composición HTML a MP4 cuadro a cuadro (método tipo HyperFrames/Remotion).
// Uso: node videos/html/render_html.js <html> <words.json> <audio.mp3> <duracion_s> <salida.mp4>
// El HTML expone window.render(t) y usa los marcadores __WORDS__ y __DUR__.
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const { chromium } = require('playwright');
const [html, wordsPath, audio, durS, out, specPath] = process.argv.slice(2);
const FPS = 30, DUR = parseFloat(durS);
(async () => {
  const words = JSON.parse(fs.readFileSync(wordsPath)).words.filter(w => w.start < DUR);
  const src = fs.readFileSync(html, 'utf8').replace('__WORDS__', JSON.stringify(words)).replace('__DUR__', String(DUR)).replace('__SPEC__', specPath ? fs.readFileSync(specPath, 'utf8') : 'null');
  const tmp = path.join(path.dirname(html), '.tmp_render.html');
  fs.writeFileSync(tmp, src);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(tmp));
  await page.evaluate(() => document.fonts.ready);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-i', audio, '-t', String(DUR), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(DUR * FPS);
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => window.render(t), i / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close(); fs.unlinkSync(tmp);
  console.log(out, DUR + 's');
})();
