# रूस बर्फ़ से क्यों नहीं बच सकता — Why Russia Can't Escape the Ice (Hindi, 61s, 9:16)

Built from the finn-maps studio kit (same engine as `../hormuz`). Final render: `out/final.mp4` (720×1280, 30fps).

**Voice:** Animate Cloud `generate_voiceover`, ElevenLabs voice *Viraj – Suspense Stories ka Badshah*
(`K24eC7JpUgk8zMtQYrpV`), model `eleven_v4`, seed 1, one take, 6 credits. Script with delivery tags: `script_tagged.txt`.
`out/words_animate.json` is the raw transcript timing; `words.json` is the same timing in finn-maps format with
Latin-script transcript words (icebreaker, Murmansk, Gulf Stream, Baltic, Bosporus) mapped back to Devanagari.

## Rebuild

```sh
python fetch_tiles.py --region=40,80,20,180 --zoom 4 --name region_wide --broll ""   # Russia / Arctic
python fetch_tiles.py --region=30,72,-5,50  --zoom 5 --name region      --broll ""   # Europe, Baltic, Black Sea
python mix_audio.py --voice out/take.mp3 --cues cues.json --mood tense --duration 61 --out out/mix.wav
node render_geo.mjs --preview --duration 61                                          # -> check.jpg
node render_geo.mjs --html geo_studio.html --audio out/mix.wav --fps 30 --out out/final.mp4
```
Needs a Devanagari font (`fonts-noto-core` → Noto Sans Devanagari) for the captions and labels.

## Structure

| Time | Act | Beats |
|---|---|---|
| 0–9.9s | Hook & scale | Russia glows on the satellite map → coastline counter to 37,653 km → dive to the frozen Arctic coast, snowflake badge "बर्फ़ में क़ैद" → "क्यों?" |
| 9.9–32s | 3D globe | Globe in space: Russia lights up, 50°N line, Arctic Circle, winter sea ice (land-masked) → ice-bound St Petersburg & Vladivostok → icebreaker B-roll → Murmansk + animated Gulf Stream arrow + cameo card |
| 32–44.7s | Mechanism | Baltic / Black Sea / Mediterranean washes → Baltic lanes funnel through the Danish straits → Black Sea lanes through the Bosphorus (Turkey glows) |
| 44.7–61s | Twist & reroute | Red X slams on both straits → "गर्म पानी?" (centuries-long warm-water hunt) → polar globe: old Suez route dims, sea ice melts, Northern Sea Route lights up live → "रूस का नया दरवाज़ा?" |

Figures: Russia's coastline 37,653 km (CIA World Factbook); the Northern Sea Route is up to ~40% shorter than the Suez route between northern Europe and East Asia (commonly cited estimate).
