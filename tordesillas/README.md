# Map story reference code

One finished example: "How America bought Alaska" (1920x1080, 30 fps, about 44 s).
Everything is drawn in code with Python 3, numpy, opencv-python, Pillow and FFmpeg.

## Files
| File | What it does | Change it for a new story? |
|---|---|---|
| timing.py | speech spans (from ffmpeg silencedetect) -> word frames in timing.json | yes: SPANS and BEATS |
| atlas.py | draws the engraved map once from Natural Earth data, caches it with mip levels | yes: lon/lat window, featured region, borders, cities, labels |
| figures.py | code-drawn props and characters (king, crown, money bag, flag, clock, coin, gold pan, derrick, documents...) | add what the story needs |
| lib.py | palette, paper texture, halftone cut-outs, marker ink, ransom letters, type | normally no |
| scene.py | timing loader, cue(), sheets, tags, clippings | normally no |
| mapscene.py | camera keyframes and every element of every beat | yes: this is the story |
| render.py | parallel render, SFX mix, mux to out/map-story.mp4 | no |
| sheet.py | QC contact sheet: `python3 sheet.py 60,200,400 out.png` | no |

## Setup
Put the voiceover in this folder as `vo.mp3`, then fetch fonts and map data:

```bash
mkdir -p fonts && cd fonts && B=https://raw.githubusercontent.com/google/fonts/main
curl -sfL -o caslon.ttf "$B/ofl/librecaslontext/LibreCaslonText%5Bwght%5D.ttf"
curl -sfL -o caslon_i.ttf "$B/ofl/librecaslontext/LibreCaslonText-Italic%5Bwght%5D.ttf"
curl -sfL -o marker.ttf "$B/apache/permanentmarker/PermanentMarker-Regular.ttf"
curl -sfL -o elite.ttf "$B/apache/specialelite/SpecialElite-Regular.ttf"
curl -sfL -o anton.ttf "$B/ofl/anton/Anton-Regular.ttf"
cd .. && mkdir -p geo && cd geo && B=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
for f in ne_50m_land ne_50m_admin_0_countries ne_50m_admin_0_boundary_lines_land; do curl -sfL -o $f.geojson "$B/$f.geojson"; done
```

## Build loop
1. `python3 timing.py`
2. Edit atlas.py / figures.py / mapscene.py. Delete `atlas_cache/` whenever the map changes.
3. `python3 sheet.py <frames> sheet.png` and look at it. Fix, repeat.
4. `python3 render.py` -> `out/map-story.mp4`

Coastlines: Natural Earth (public domain), simplified at this scale.
