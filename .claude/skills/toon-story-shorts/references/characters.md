# Characters, sets and worlds

## The user's own character

Add it to the story and use its id like any other:

```json
"customCast": {
  "chai": {
    "name": "Chai Bhaiya", "role": "midnight tea seller", "build": "adult",
    "skin": "#b97a4d", "hair": { "style": "messy", "color": "#2a2026" },
    "eyes": { "style": "tall", "color": "#5a3a1f" }, "moustache": true, "beardColor": "#2a2026",
    "top": { "style": "apron", "color": "#f0e2c4", "trim": "#c8503a" },
    "bottom": { "style": "pants", "color": "#4a5a6b" }, "shoes": "#5a3a2c", "scarf": "#c8503a"
  }
}
```

This is for characters the user invented: a mascot, a friend who said yes, their channel host. If a description adds up to an existing cartoon or comic character (same costume, colours, emblem and hair, even with a new name), design something new with the same *job* in the story instead, and say so. Change the silhouette first, then the colours, then the power.

A strong original character is one odd shape, two main colours and one habit. Patang is a kite, orange and teal, and always checks the wind.

### Fields

- `build`: tiny kid teen adult hero big slim elder giant. `size` multiplies it. `prop: {sh, aw, lw, th}` fine-tunes shoulder, arm, leg and torso.
- `head`: human kettle box mech cat fox bear raccoon hedgehog owl goose parrot tortoise puffer turtle angler ogre ember alien dragon bird basket. Non-human heads use `skin`, `trim`, `inner`, `muzzle`.
- `hair {style,color}`: bowl curly spiky swept messy slick bob long bun topknot pony twin braid braids mohawk afro tuft sides wild
- `eyes {style,color}`: round tall sharp dot big soft; `brows: "thick"`, `browColor`, `lashes`
- Face: `nose`, `face {freckles, wrinkles, scar}`, `glasses {style,color,tint}`, `monocle`, `patch`, `goggles`, `jewel`, `beard`, `moustache`, `beardColor`, `mask` (domino lower cowl) + `maskColor`
- `hat {style,color,trim}`: cap capBack bandana headcloth turban straw cone witch top crown captain peaked helmet bubble hood flower phones leaf
- `top {style,color,trim,sleeve,…}`: tee hoodie kurta dungaree suit coat jacket shirt uniform robe gi dress gown apron; `sleeve` long short none wide; extras `plate panel stripes belly shell sash belt buckle collar inner emblem emblemColor`
- `emblem`: kite drop zig mountain sun flower star moon lamp gear dial leaf swirl heart num9 key feather
- `bottom {style,color}`: shorts pants baggy suit skirt none; `socks shoes boots gloves cuff limb`, `feet: "claw"`
- Extras: `scarf`, `cape {color,len}`, `wings {style,color,trim}` (`style: "kite"` or omit), `tail {style,color,w,rings}` (`"bushy"` or omit), `pack`, `shellBack`, `pauldrons`, `aura`

Check it with stills in two poses and two faces before writing a whole story around it.

## A new background

Create a file next to the story and set `"customSetsFile": "sets.js"`:

```js
window.CUSTOM_SETS = {
  chaistall: {
    far(p, e)  { T.K.sky(p, e.time); T.K.skyline(p, 720, e.night ? '#3a4378' : '#c9a08a', 'cs', { lo: 90, hi: 240, on: e.night ? .5 : .1 }); },
    main(p, e) { T.K.houses(p, T.FLOOR, 'cs'); T.K.streetLamp(p, 620, 760, e); T.K.crate(p, 90, 760, 110); T.K.floor(p, T.FLOOR, 'stone', '#b9a692'); },
    front(p)   { T.K.plant(p, 20, 1240, 2.2); },
    fx: ['dust']
  }
};
```

The canvas is 720×1280. The floor line is `T.FLOOR` (760) and feet stand at 880; leave the middle clear and keep detail above 760 and away from the caption at 970. `e.night` and `e.time` let one set serve all hours; the engine tints it for you. `T.K` holds sky, clouds, hills, peaks, skyline, houses, tree, pine, bush, bamboo, floor, wall, window, curtain, door, shelf, desk, clock, poster, plant, board, rug, hangLantern, streetLamp, crate, barrel, console, screen, pillar, gate, steps, flag, coral, planet and glow; arguments are in `engine/kit.js`. For free drawing use the pen: `p.rc(x,y,w,h,{fill,r})`, `p.el(x,y,rx,ry,{fill})`, `p.pl(points,{fill})`, `p.bl(points,{fill})` (soft blob), `p.ln(points,{lw})`, `p.d(svgPath,{fill})`.

Colour gives a world its identity more than detail does: choose one wall colour, one floor colour and one light, and repeat them in all its sets.

## A new world

Copy any file in `worlds/`, change the id, label, genre, music, cast and sets, and save it there. It appears in `--list` at once. Four characters are enough: someone who wants something, a friend, a guide and an opponent. Three sets are enough: home, outside, and where it goes wrong. Render `--sheet cast` and `--sheet sets`, and fix what looks odd before using it.
