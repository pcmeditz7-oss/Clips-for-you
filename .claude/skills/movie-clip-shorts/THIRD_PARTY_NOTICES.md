# Third-party notices

The skill's own code and docs are MIT-licensed by methodmaxxer (see `LICENSE`). These parts are by others.

## Bundled in this folder
| What | Where | Licence |
|---|---|---|
| Anton font | `assets/fonts/Anton-Regular.ttf` | SIL OFL 1.1 (`assets/fonts/Anton-OFL.txt`) |
| Inter / Inter Display fonts | `assets/fonts/Inter*.ttf` | SIL OFL 1.1 (`assets/fonts/Inter-OFL.txt`) |
| Fira Sans / Fira Sans Condensed fonts | `assets/fonts/FiraSans*.ttf` | SIL OFL 1.1 (`assets/fonts/OFL-FiraSans.txt`) |
| Source Sans 3 font | `assets/fonts/SourceSans3-*.ttf` | SIL OFL 1.1 (`assets/fonts/OFL-SourceSans3.txt`) |
| Twemoji graphics | `assets/emoji/*.png` | CC-BY 4.0, Copyright Twitter, Inc and other contributors |

## Not bundled - installed on your PC only when you say yes (`scripts/setup_check.py`)
| What | Used for | Licence |
|---|---|---|
| FFmpeg | cutting and rendering video | LGPL/GPL (ffmpeg.org) |
| yt-dlp | downloading official clips, songs, channel info | Unlicense |
| Pillow, numpy | drawing the layout | HPND / BSD |
| PySceneDetect, OpenCV | finding shot cuts | BSD-3 / Apache-2.0 |
| RapidOCR (rapidocr_onnxruntime) | reading the on-video captions of channels you study | Apache-2.0 |
| faster-whisper | finding quotes in a movie | MIT |
| audio-separator (+ its downloaded models) | keeping the movie's voices | MIT (models: their own terms) |
| ZFTurbo/Music-Source-Separation-Training + BandIt Plus (Divide-and-Remaster) weights | removing the score, keeping sound effects (`split_sound.py --setup`) | MIT (code); weights from the same project's releases |

## Your content
Movie clips, songs and channel layouts you use with this skill belong to their owners. Using them is
your own responsibility. The skill never ships any footage or music.
