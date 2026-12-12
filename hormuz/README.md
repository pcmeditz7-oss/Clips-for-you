# Hormuz: 39 किलोमीटर जिसने दुनिया रोक दी

A 10.7-minute Hindi map documentary about the Strait of Hormuz and the 2026 crisis, built with the
`finn-vox-maps` skill (`.claude/skills/finn-vox-maps`). The output is 1920×1080, 30 fps, H.264 + AAC.

| Step | Command | Output |
|---|---|---|
| Script | `script_hormuz.md` (14 segments, 8 chapters, sources at the end) | |
| Narration | Animate Cloud voiceover, voice "Viraj" | `narration/sNN.mp3` + word timings |
| Tighten + pace | `python3 tools/prep_audio.py` | `build/narration_tight/`, `build/timeline_audio.json` |
| Shot list | `python3 tools/build_timeline.py` (every cue anchored to a narration word) | `build/timeline.js` |
| Audio mix | `python3 tools/mix_audio.py` (synth music bed + SFX, ducked, −15 LUFS) | `build/mix.wav` |
| Audit | `node tools/render.js shots build/sheet.jpg 0 135` | contact sheet |
| Render | `node tools/render.js full build/Hormuz_Hindi.mp4 build/mix.wav 3` | MP4 |

`scene.html` is the engine. It has these modes: tilted 3D satellite (Three.js), paper atlas with hillshade, split photo with
word-synced copy, full photo, climax numbers, donut, bars, timeline, and title/chapter cards. Serve it over HTTP; `render.js` does this for you.

Assets: Esri World Imagery / World Shaded Relief tiles (`tools/maps.json`), Natural Earth 50m countries,
Wikimedia Commons photos (`assets/photos/credits.json`), Hind / Anton / Noto Serif Devanagari fonts (OFL).
