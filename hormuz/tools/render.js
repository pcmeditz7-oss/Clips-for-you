#!/usr/bin/env node
// Deterministic renderer for scene.html (adapted from finn-vox-maps/scripts/render_video.mjs to Playwright + parallel chunks).
//   node tools/render.js audit  <out.jpg> t1,t2,...        -> contact sheet (4 columns)
//   node tools/render.js shots  <out.jpg> [from] [to]      -> one frame per shot (mid-point) contact sheet
//   node tools/render.js chunk  <out.mp4> <f0> <f1> [fps]   -> frames [f0,f1) as H.264 (no audio)
//   node tools/render.js full   <out.mp4> <audio.wav> [workers]
const http = require("http"), fs = require("fs"), path = require("path"), { spawn, execFileSync } = require("child_process");
const { chromium } = require("playwright");
const ROOT = path.resolve(__dirname, "..");
const MIME = { ".html": "text/html", ".js": "application/javascript", ".jpg": "image/jpeg", ".png": "image/png", ".ttf": "font/ttf", ".json": "application/json" };

function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, r) => {
      const fp = path.join(ROOT, decodeURIComponent(req.url.split("?")[0]));
      if (fp.startsWith(ROOT) && fs.existsSync(fp) && fs.statSync(fp).isFile()) {
        r.writeHead(200, { "Content-Type": MIME[path.extname(fp).toLowerCase()] || "application/octet-stream" }); fs.createReadStream(fp).pipe(r);
      } else { r.writeHead(404); r.end(); }
    });
    srv.listen(0, "127.0.0.1", () => res({ srv, port: srv.address().port }));
  });
}
async function openPage() {
  const { srv, port } = await serve();
  const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--enable-webgl"] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  page.on("pageerror", e => console.error("PAGEERROR:", e.message));
  page.on("console", m => { if (m.type() === "error") console.error("CONSOLE:", m.text()); });
  await page.goto(`http://127.0.0.1:${port}/scene.html`, { waitUntil: "load" });
  await page.evaluate(() => window.__ASSETS_READY);
  return { srv, browser, page };
}
function sheet(files, out, cols = 4) {
  const rows = Math.ceil(files.length / cols);
  const dir = path.dirname(files[0]);
  execFileSync("ffmpeg", ["-y", "-v", "error", "-framerate", "1", "-i", path.join(dir, "c%03d.jpg"), "-vf", `scale=480:270,tile=${cols}x${rows}:padding=4`, "-frames:v", "1", out]);
}
async function grab(page, t, file) {
  await page.evaluate(tt => window.renderAtTime(tt), t);
  await page.screenshot({ path: file, type: "jpeg", quality: 88 });
}
(async () => {
  const [mode, out, a, b, c] = process.argv.slice(2);
  if (mode === "audit" || mode === "shots") {
    const { srv, browser, page } = await openPage();
    let times;
    if (mode === "audit") times = a.split(",").map(Number);
    else {
      const st = await page.evaluate(() => window.shotTimes());
      const from = Number(a || 0), to = Number(b || 1e9);
      times = st.filter(s => s[0] >= from && s[0] < to).map(s => +(s[0] + (s[1] - s[0]) * .82).toFixed(2));
    }
    const tmp = fs.mkdtempSync(path.join(require("os").tmpdir(), "aud-"));
    const files = [];
    for (let i = 0; i < times.length; i++) { const f = path.join(tmp, `c${String(i).padStart(3, "0")}.jpg`); await grab(page, times[i], f); files.push(f); }
    if (times.length === 1) fs.copyFileSync(files[0], out); else sheet(files, out);
    console.log("SHEET", out, times.join(","));
    await browser.close(); srv.close();
  } else if (mode === "chunk") {
    const f0 = Number(a), f1 = Number(b), fps = Number(c || 30);
    const { srv, browser, page } = await openPage();
    const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", String(fps), "-i", "pipe:0",
      "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], { stdio: ["pipe", "inherit", "inherit"] });
    const t0 = Date.now();
    for (let f = f0; f < f1; f++) {
      await page.evaluate(tt => window.renderAtTime(tt), f / fps);
      const buf = await page.screenshot({ type: "jpeg", quality: 93 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
      if ((f - f0) % 300 === 0) console.log(`[${path.basename(out)}] ${f - f0}/${f1 - f0} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await new Promise(r => ff.on("close", r));
    console.log("CHUNK DONE", out, ((Date.now() - t0) / 1000).toFixed(0) + "s");
    await browser.close(); srv.close();
  } else if (mode === "full") {
    const audio = a, workers = Number(b || 3), fps = 30;
    const tl = fs.readFileSync(path.join(ROOT, "build", "timeline.js"), "utf8");
    const total = JSON.parse(tl.replace(/^window\.TIMELINE\s*=\s*/, "").replace(/;\s*$/, "")).total;
    const frames = Math.round(total * fps);
    const dir = path.join(ROOT, "build", "chunks"); fs.mkdirSync(dir, { recursive: true });
    const nChunks = workers * 4, per = Math.ceil(frames / nChunks);
    const jobs = []; for (let i = 0; i < nChunks; i++) jobs.push([i, i * per, Math.min(frames, (i + 1) * per)]);
    const files = jobs.map(([i]) => path.join(dir, `c${String(i).padStart(2, "0")}.mp4`));
    let next = 0;
    const runOne = () => new Promise(res => {
      const go = () => {
        if (next >= jobs.length) return res();
        const [i, f0, f1] = jobs[next++];
        if (fs.existsSync(files[i]) && fs.statSync(files[i]).size > 1000) return go();
        const p = spawn(process.execPath, [__filename, "chunk", files[i] + ".part.mp4", String(f0), String(f1), String(fps)], { stdio: "inherit" });
        p.on("close", code => { if (code === 0) fs.renameSync(files[i] + ".part.mp4", files[i]); go(); });
      };
      go();
    });
    await Promise.all(Array.from({ length: workers }, runOne));
    const list = path.join(dir, "list.txt"); fs.writeFileSync(list, files.map(f => `file '${f}'`).join("\n"));
    execFileSync("ffmpeg", ["-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", list, "-i", audio, "-map", "0:v", "-map", "1:a",
      "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], { stdio: "inherit" });
    console.log("FULL DONE", out);
  }
})().catch(e => { console.error(e); process.exit(1); });
