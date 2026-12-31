# 32 दिसंबर – 2D film

Canvas-2D horror film (402 shots, 24 fps, 1920×1080, 15:47) on the sound mix in `../audio`.

- `engine/people3.js`, `back3.js` – characters, back views, arm poses, party guests
- `engine/places3.js`, `props3.js` – places and objects
- `engine/kit3.js` – helpers for the shots (crowd, fireworks, pages, torch, lift doors, mirrors …)
- `src/s1.js s2.js s3.js` – the 402 shots, scene by scene; joined into `engine/shots3.js`
- `mkfilm.py` – makes `engine/film3.js` (camera, light, captions) from the older film's `film.js`
- `bake.sh` draws the backgrounds, `still.sh .5 0 1 2…` makes a contact sheet, `chk.js` checks the timing, `all.sh` renders all shots, `join.sh` adds the sound

`film.js people.js places.js props.js` are the same files as in `../../aakhri_pehra/film2d/engine`.
Not included: the drawing engine of the purchased "Laalten" skill (`draw.js face.js hair.js body.js cast.js scenes.js`), fonts, `data/` and rendered files.

Teaser and thumbnails: `times.js` writes the start time of each shot, `teaser.sh` builds the 41 s teaser (`teaser_plan.py` = order of the pieces, `teaser_mix.py` = sound), `node thumb.js outdir` draws the three film thumbnails, `node teaser_thumb.js outdir` the two for the teaser. `node scary_thumb.js outdir ap1 ap2 d1 d2 t1 t2` draws the very dark set for all 2D videos (ap = Aakhri Pehra, d = 32 December, t = teaser; `scary_thumbs_in_page.js` holds the faces, blood, threads and titles).

`teaser_vertical.sh` draws the same teaser again as 1080x1920 for Instagram (after `teaser.sh`; framing and big captions are in `teaser_vertical_in_page.js`).

Instagram parts: `parts_plan.py`, `parts_cards.js`, `node run_follow.js v vf 401`, then `parts.sh 1 2 … 13` cut the finished film into 13 parts (16:9) with a label at the start and a question card at the end.
