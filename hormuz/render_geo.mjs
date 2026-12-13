#!/usr/bin/env node
/**
 * finn-maps V3 — Zero-Dependency Chrome CDP + FFmpeg 9:16 Vertical Map Renderer
 *
 * Requires: Node 22+ (built-in WebSocket), Google Chrome/Chromium, FFmpeg.
 * (No `npm install` needed!)
 *
 * Usage:
 *   node render_geo.mjs --preview --duration 45
 *   node render_geo.mjs --html geo_studio.html --audio out/mix.wav --duration 45 --fps 30 --out out/final.mp4
 */
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';

const args = process.argv.slice(2);
const hasFlag = (f) => args.includes(f);
const getArg = (f, def = null) => {
  const i = args.indexOf(f);
  return i >= 0 && args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : def;
};

const HTML_PATH = path.resolve(getArg('--html', './geo_studio.html'));
const ROOT = path.dirname(HTML_PATH);
const AUDIO_PATH = getArg('--audio', null) ? path.resolve(getArg('--audio')) : null;
const OUT_PATH = path.resolve(getArg('--out', hasFlag('--preview') ? './check.jpg' : './out/final.mp4'));
const PREVIEW = hasFlag('--preview');
const WIDTH = Number(getArg('--width', '720'));
const HEIGHT = Number(getArg('--height', '1280'));
const FPS = Number(getArg('--fps', '30'));
let DURATION = Number(getArg('--duration', '0'));

if (!DURATION && AUDIO_PATH && fs.existsSync(AUDIO_PATH)) {
  const probe = await new Promise((res, rej) => {
    const p = spawn('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', AUDIO_PATH]);
    let s = '';
    p.stdout.on('data', (d) => (s += d));
    p.on('close', (c) => (c === 0 ? res(parseFloat(s.trim())) : rej(new Error('ffprobe failed'))));
  });
  DURATION = Number.isFinite(probe) && probe > 0 ? probe : 45.0;
}
if (!DURATION) DURATION = 45.0;

fs.mkdirSync(path.dirname(OUT_PATH), { recursive: true });

function findChrome() {
  if (process.env.CHROME_PATH && fs.existsSync(process.env.CHROME_PATH)) return process.env.CHROME_PATH;
  const list = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
    '/usr/bin/google-chrome',
    '/usr/bin/google-chrome-stable',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  ];
  for (const c of list) if (fs.existsSync(c)) return c;
  throw new Error('Chrome/Chromium not found. Set CHROME_PATH=/path/to/chrome');
}

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.png': 'image/png',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2',
};

const server = http.createServer((req, res) => {
  const urlPath = (req.url || '/').split('?')[0];
  if (urlPath === '/favicon.ico') { res.writeHead(204); res.end(); return; }
  const rel = urlPath === '/' ? path.basename(HTML_PATH) : decodeURIComponent(urlPath.replace(/^\/+/, ''));
  const full = path.resolve(ROOT, rel);
  if (!full.startsWith(ROOT) || !fs.existsSync(full) || fs.statSync(full).isDirectory()) {
    res.writeHead(404); res.end('Not found'); return;
  }
  const ext = path.extname(full).toLowerCase();
  res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
  fs.createReadStream(full).pipe(res);
});

await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;
const url = `http://127.0.0.1:${port}/${path.basename(HTML_PATH)}?dur=${DURATION.toFixed(3)}`;

const userDataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'finn-maps-chrome-'));
const chrome = spawn(
  findChrome(),
  [
    '--headless=new',
    '--no-sandbox',
    '--disable-setuid-sandbox',
    '--disable-dev-shm-usage',
    '--enable-webgl',
    '--ignore-gpu-blocklist',
    '--hide-scrollbars',
    '--mute-audio',
    `--user-data-dir=${userDataDir}`,
    `--window-size=${WIDTH},${HEIGHT}`,
    '--remote-debugging-port=0',
    'about:blank',
  ],
  { stdio: ['ignore', 'ignore', 'pipe'] }
);

const wsBrowserUrl = await new Promise((resolve, reject) => {
  let buf = '';
  const timer = setTimeout(() => reject(new Error('Timed out waiting for Chrome DevTools')), 20000);
  chrome.stderr.on('data', (chunk) => {
    buf += chunk.toString();
    const m = buf.match(/DevTools listening on (ws:\/\/[^\s]+)/);
    if (m) { clearTimeout(timer); resolve(m[1]); }
  });
  chrome.on('exit', (code) => { clearTimeout(timer); reject(new Error(`Chrome exited early (${code}): ${buf.slice(-400)}`)); });
});

const debugOrigin = wsBrowserUrl.replace(/^ws:/, 'http:').replace(/\/devtools\/browser\/.*$/, '');

class CDP {
  constructor(wsUrl) {
    this.wsUrl = wsUrl;
    this.id = 0;
    this.pending = new Map();
    this.listeners = new Map();
  }
  async connect() {
    this.ws = new WebSocket(this.wsUrl);
    await new Promise((res, rej) => {
      this.ws.addEventListener('open', res, { once: true });
      this.ws.addEventListener('error', (e) => rej(new Error('CDP WS error: ' + (e.message || e))), { once: true });
    });
    this.ws.addEventListener('message', (ev) => {
      const msg = JSON.parse(ev.data.toString());
      if (msg.id && this.pending.has(msg.id)) {
        const { res, rej } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) rej(new Error(`${msg.error.message} (${msg.error.code})`));
        else res(msg.result);
      } else if (msg.method && this.listeners.has(msg.method)) {
        for (const fn of this.listeners.get(msg.method)) fn(msg.params);
      }
    });
  }
  on(method, fn) {
    if (!this.listeners.has(method)) this.listeners.set(method, []);
    this.listeners.get(method).push(fn);
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((res, rej) => {
      this.pending.set(id, { res, rej });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  async eval(expression) {
    const r = await this.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) {
      throw new Error('Page JS error: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
    }
    return r.result?.value;
  }
  close() {
    try { this.ws?.close(); } catch {}
  }
}

let cdp;
let jsErrors = 0;
try {
  const targets = await (await fetch(`${debugOrigin}/json/list`)).json();
  const pageTarget = targets.find((t) => t.type === 'page') || targets[0];
  cdp = new CDP(pageTarget.webSocketDebuggerUrl);
  await cdp.connect();

  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  cdp.on('Runtime.exceptionThrown', (e) => {
    jsErrors++;
    console.error('PAGE EXCEPTION:', e.exceptionDetails?.exception?.description || e.exceptionDetails?.text);
  });
  cdp.on('Runtime.consoleAPICalled', (e) => {
    if (e.type === 'error') {
      jsErrors++;
      console.error('CONSOLE ERROR:', e.args.map((a) => a.value || a.description).join(' '));
    }
  });

  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: WIDTH,
    height: HEIGHT,
    deviceScaleFactor: 1,
    mobile: false,
  });

  await cdp.send('Page.navigate', { url });

  // Wait for window.__READY === true
  const t0 = Date.now();
  while (Date.now() - t0 < 25000) {
    const ready = await cdp.eval('Boolean(window.__READY)');
    if (ready) break;
    await new Promise((r) => setTimeout(r, 120));
  }
  if (!(await cdp.eval('Boolean(window.__READY)'))) {
    throw new Error('Scene timed out waiting for window.__READY === true');
  }

  if (PREVIEW) {
    // Capture 12 evenly spaced timestamps into a 4x3 QA strip
    const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'finn-maps-prev-'));
    // Optional: --times 1.2,6.4,9.0 renders exactly those timestamps; --cell 720 sets the tile width
    const customTimes = getArg('--times') ? getArg('--times').split(',').map(Number).filter(Number.isFinite) : null;
    const count = customTimes ? customTimes.length : 12;
    for (let i = 0; i < count; i++) {
      const t = customTimes ? customTimes[i] : (0.02 + (0.96 * i) / (count - 1)) * DURATION;
      await cdp.eval(`window.renderAt(${t.toFixed(4)}, { showStamp: true })`);
      const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 90 });
      fs.writeFileSync(path.join(tmpDir, `f_${String(i).padStart(2, '0')}.jpg`), Buffer.from(data, 'base64'));
    }
    await new Promise((res, rej) => {
      const ff = spawn('ffmpeg', [
        '-v', 'error', '-y',
        '-i', path.join(tmpDir, 'f_%02d.jpg'),
        '-vf', `scale=${getArg('--cell', '270')}:-1,tile=${Math.min(4, count)}x${Math.ceil(count / 4)}:padding=4:color=black`,
        '-q:v', '3',
        OUT_PATH,
      ]);
      ff.on('close', (c) => (c === 0 ? res() : rej(new Error(`ffmpeg tile exited ${c}`))));
    });
    fs.rmSync(tmpDir, { recursive: true, force: true });
    console.log(`Preview strip written -> ${OUT_PATH} (${count} frames across ${DURATION.toFixed(1)}s, jsErrors=${jsErrors})`);
  } else {
    const totalFrames = Math.max(1, Math.round(DURATION * FPS));
    const ffArgs = ['-v', 'error', '-y', '-f', 'image2pipe', '-vcodec', 'mjpeg', '-framerate', String(FPS), '-i', 'pipe:0'];
    if (AUDIO_PATH && fs.existsSync(AUDIO_PATH)) {
      ffArgs.push('-i', AUDIO_PATH, '-map', '0:v:0', '-map', '1:a:0', '-c:a', 'aac', '-b:a', '224k', '-shortest');
    } else {
      ffArgs.push('-map', '0:v:0');
    }
    ffArgs.push('-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT_PATH);

    const ff = spawn('ffmpeg', ffArgs, { stdio: ['pipe', 'inherit', 'inherit'] });
    const startMs = Date.now();
    for (let i = 0; i < totalFrames; i++) {
      const t = i / FPS;
      await cdp.eval(`window.renderAt(${t.toFixed(5)})`);
      const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 94 });
      const buf = Buffer.from(data, 'base64');
      if (!ff.stdin.write(buf)) {
        await new Promise((r) => ff.stdin.once('drain', r));
      }
      if ((i + 1) % Math.max(1, Math.floor(totalFrames / 10)) === 0 || i === totalFrames - 1) {
        const pct = Math.round(((i + 1) / totalFrames) * 100);
        const fpsEff = ((i + 1) / ((Date.now() - startMs) / 1000)).toFixed(1);
        console.log(`Render ${pct}% (${i + 1}/${totalFrames} frames @ ${fpsEff} fps)`);
      }
    }
    ff.stdin.end();
    await new Promise((res, rej) => ff.on('close', (c) => (c === 0 ? res() : rej(new Error(`ffmpeg exited ${c}`)))));
    console.log(`Rendered -> ${OUT_PATH} (${totalFrames} frames, ${DURATION.toFixed(2)}s @ ${FPS}fps, jsErrors=${jsErrors})`);
  }
  if (jsErrors > 0) process.exitCode = 1;
} finally {
  cdp?.close();
  try { chrome.kill('SIGKILL'); } catch {}
  server.close();
  try { fs.rmSync(userDataDir, { recursive: true, force: true, maxRetries: 3, retryDelay: 80 }); } catch {}
}
