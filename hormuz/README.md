# Strait of Hormuz — The World's Most Critical Oil Chokepoint (60s, 9:16)

Built from the finn-maps `studio/` kit. Final render: `out/final.mp4` (720×1280, 30fps, H.264 + AAC).

## Rebuild

```sh
python -m pip install -r requirements.txt

# Esri imagery: global base + 4 stacked regional layers (coarse -> fine)
python fetch_tiles.py --region=-40,45,-20,125   --zoom 4  --name region_wide   --broll ""
python fetch_tiles.py --region=8,42,40,67       --zoom 6  --name region        --broll ""
python fetch_tiles.py --region=21,31.5,52.5,60.5 --zoom 8 --name region_strait --broll ""
python fetch_tiles.py --region=25.1,28.3,55.4,57.4 --zoom 10 --name region_zoom --broll ""

# Voice (edge-tts en-GB-RyanNeural, +17%) -> out/take.mp3 + words.json, then music/SFX mix
python mix_audio.py --script script.txt --tts-rate +17% --cues cues.json --mood upbeat --duration 60 --out out/mix.wav
#   (re-mix without re-synthesising the voice:)
python mix_audio.py --voice out/take.mp3 --cues cues.json --mood upbeat --duration 60 --out out/mix.wav

# QA sheet, then final render (set CHROME_PATH if Chrome isn't auto-detected)
node render_geo.mjs --preview --duration 60            # -> check.jpg
node render_geo.mjs --preview --duration 60 --times 6.8,24.2 --cell 360 --out frames.jpg
node render_geo.mjs --html geo_studio.html --audio out/mix.wav --fps 30 --out out/final.mp4
```

## Structure (4 acts)

| Time | Act | Beats |
|---|---|---|
| 0–11.9s | Hook & scale | Esri satellite dive → pulsing oil-drop danger badge → strait bridge → `21 mi` dimension arrow (Larak Is. ↔ Quoin Is.) → two 2-mile traffic lanes |
| 11.9–29.1s | 3D globe | Three.js globe in space, equator / Tropic of Cancer / 24–31°N latitude bands → dive onto the Gulf, producers glow one by one → tanker B-roll cut-in with live barrel counter → "1 in 5" stat + EIA source card |
| 29.1–39.7s | Mechanism | Land-masked ocean washes (Persian Gulf / Gulf of Oman / Arabian Sea) → Iran vs Arabia glowing coastlines → tanker lanes + funnel arrows squeezing through the strait |
| 39.7–60s | Twist & reroute | `?` badge → 7-branch tanker network to China/India/Japan/Korea/Europe → red X slam → live reroute via the Saudi East-West (Yanbu) and UAE (Fujairah) bypass pipelines → "~2.6M of 20M bbl/day" → trapped tankers + price spike → back to the 21-mile gap |

Figures: ~20M barrels/day ≈ 20% of global oil consumption, and ~2.6M b/d of unused bypass pipeline capacity, are U.S. EIA estimates.

## Changes vs. the stock kit
- `fetch_tiles.py`: `--name` option to write several regional layers.
- `mix_audio.py`: honours `SSL_CERT_FILE` for edge-tts (needed behind a TLS-inspecting proxy).
- `render_geo.mjs`: `--times` / `--cell` options for targeted QA frames.
- `geo_studio.html`: multi-layer feathered map compositing, high-res composited globe texture, `globe.project()` for HUD overlays on the 3D sphere, new primitives (`tssLanes`, `pipeline`, `tankerCutIn`, `priceSpike`, `pill`, oil-drop badge icon).
