#!/usr/bin/env node
// Narration helper: one audio file per scene.
//   node voice.js story.json --list                         print the line each scene needs (use these with any TTS)
//   node voice.js story.json --model voice.onnx [-o voice]  speak them with Piper (free, offline)  [--pace 1.0]
// Reads "speak" (the pronunciation text) and falls back to "say". Needs `pip install piper-tts`; set PIPER_PYTHON to use a venv.
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const a = process.argv.slice(2), val = k => { const i = a.indexOf(k); return i < 0 ? null : a[i + 1]; }, file = a[0]; if (!file || file.startsWith('-')) { console.error('usage: voice.js story.json --list | --model voice.onnx [-o dir] [--pace 1.0]'); process.exit(1); }
const story = JSON.parse(fs.readFileSync(file, 'utf8')), lines = story.scenes.map((s, i) => ({ id: s.id || 's' + (i + 1), text: s.speak || s.say })).filter(q => q.text);
if (a.includes('--list')) { lines.forEach(q => console.log(`${q.id}\t${q.text}`)); console.log(`\n${lines.length} lines, ${lines.reduce((n, q) => n + q.text.length, 0)} characters`); process.exit(0); }
const model = val('--model'); if (!model || !fs.existsSync(model)) { console.error(`voice model not found: ${model}. Get one with: python3 -m piper.download_voices hi_IN-pratham-medium`); process.exit(1); }
const dir = path.resolve(val('-o') || path.join(path.dirname(file), 'voice')), py = process.env.PIPER_PYTHON || 'python3'; fs.mkdirSync(dir, { recursive: true });
for (const q of lines) { const wav = path.join(dir, q.id + '.wav'), mp3 = path.join(dir, q.id + '.mp3'); execFileSync(py, ['-m', 'piper', '-m', model, '-f', wav, '--length-scale', String(1 / (+val('--pace') || 1))], { input: q.text + '\n', stdio: ['pipe', 'ignore', 'inherit'] }); execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', wav, '-b:a', '160k', mp3]); fs.unlinkSync(wav); }
console.log(`✓ ${lines.length} files in ${dir}\nAdd to the story: "voice": { "dir": "${path.relative(path.dirname(path.resolve(file)), dir) || '.'}" }`);
