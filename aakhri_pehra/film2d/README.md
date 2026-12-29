# आख़िरी पहरा – 2D version

Canvas-2D remake of the film (257 shots, 24 fps, 1920×1080) using the same sound mix.

- `engine/people.js`, `places.js`, `props.js` – characters, places, objects
- `engine/film.js` – camera, light, captions, title
- `engine/shots.js` – table of all 257 shots
- `run.js bake i…` draws the backgrounds, `run.js v v 0 1 2…` renders shots, `stills.sh a b` makes contact sheets, `join.sh` adds the sound

Not included: the drawing engine of the purchased "Laalten" skill (`draw.js face.js hair.js body.js cast.js scenes.js`), fonts, `data/` and rendered files.
