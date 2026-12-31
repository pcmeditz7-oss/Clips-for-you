# story.json

- [Top level](#top-level) · [Scene](#scene) · [Cast item](#cast-item) · [Beats and cues](#beats-and-cues) · [Props, inserts, shouts, fx, sfx](#props-inserts-shouts-fx-sfx) · [Names you can use](#names-you-can-use)

```json
{
  "title": "Patang Kyun Gira?", "part": 1, "handle": "@yourchannel",
  "world": "hero-metro", "music": "heroic", "voice": { "dir": "voice" },
  "scenes": [
    { "id": "s01", "set": "rooftop", "time": "sunset", "camera": "open",
      "say": "Jo hero kabhi gira nahi, wo ek din neeche aaya.",
      "speak": "जो हीरो कभी गिरा नहीं, वो एक दिन नीचे आया।",
      "cast": [ { "id": "patang", "x": 0.5, "pose": "hips", "face": "smug",
                  "beats": [ { "at": "neeche", "pose": "scared", "face": "shock" } ] } ] }
  ]
}
```

`--check` reports every unknown name with a suggestion, and every cue word that is not in its scene.

## Top level

| Field | Meaning | Default |
|---|---|---|
| `world` | world id; a scene can override it | required |
| `title`, `part` | yellow banner and red badge on scene 1. Keep the title under about 22 letters | none |
| `handle` | faint drifting watermark | none |
| `time` | default time of day | world's own |
| `voice` | `{dir}` or `{file, words}`, see `voice.md` | none |
| `music` | `tender heroic dark epic comic mystery`, `none`, or a path to a music file the user may use | world's mood |
| `levels` | `{"music": 1, "sfx": 1}` multipliers | 1 |
| `captions` | `false` turns them off | on |
| `captionWords`, `captionChars`, `captionY`, `highlight` | words per card, letters per card, height 0–1, active word colour | 3, 17, .756, red |
| `titleColor`, `grain` | banner colour, paper texture strength 0–1 | yellow, .46 |
| `gap`, `leadIn`, `tail`, `wordsPerSecond`, `fadeOut` | pacing in seconds; words per second is used only without a voice | .14, .1, –, 2.75, on |
| `customCast`, `customSetsFile` | see `characters.md` | none |

## Scene

| Field | Meaning |
|---|---|
| `id` | also the voice file name |
| `set` | one of the world's sets, or `insert-dark`, `insert-table`, `insert-sky` (these need an `insert`) |
| `time` | `day sunset night storm dawn` |
| `say` / `speak` | caption text / same words spelled for the voice engine |
| `transition` | into this scene: `rip slide-left slide-right slide-up slide-down flash cut`. Omitted: chosen for you |
| `camera` | `hold push pull open punch close pan-left pan-right tilt-up tilt-down`, or `{"move":"punch","at":"word","on":"castId","zoom":1.4,"x":.5,"y":.5,"shake":.5}` |
| `cast`, `props`, `fx`, `sfx`, `shout`, `insert` | below |
| `silence` | `true`: music drops out just before this scene and returns after |
| `pause`, `hold` | extra seconds before the line, and after it |
| `dur` | length for a scene with no `say` |
| `noAmbient` | `true` hides the set's own snow, leaves, dust |

`open` suits scene 1 (starts close, pulls out). `push` is for feeling, `pull` for endings and loneliness, `punch` for one hit on one word. With several people in the scene the camera frames all of them; add `"on": "castId"` to go in on one.

## Cast item

`id` (any character from any world, or your own from `customCast`), `x` 0–1 across the frame, `y` vertical offset (negative is up, `-0.15` floats), `scale`, `facing` (1 right, -1 left), `pose`, `face`, `talk` (mouth moves with the voice), `look`/`lookY` (eyes), `hold` + `holdArgs` + `holdScale` (a prop in the hand), `aura` (`true` or a colour), `enter` (`left right drop pop fade`), `exit` (`left right up pop fade`) with `exitAt` seconds, `beats`.

Placement that works: one person at `.5`; two at `.28` and `.74` facing each other; three at `.18 .48 .80`. Wide characters (wings, `big`, `giant`) need more room. Later items are drawn in front.

## Beats and cues

A beat changes a character part-way through a scene: `{ "at": "suit", "pose": "gasp", "face": "shock" }`. It can set `pose face x y scale facing hold holdArgs talk aura`, take `dur`, and `then` (a pose to settle into). `"hold": null` empties the hand.

`at` accepts a spoken word from that scene's `say` (`"dor"`, or `"dor#2"` for the second one), a share of the scene (`"60%"`), or seconds from its start (`1.4`). Prefer words; they stay right when the voice changes.

## Props, inserts, shouts, fx, sfx

- **props** `{ "id": "kite", "x": .5, "y": .34, "s": 1.8, "rot": 0, "at": "word", "out": "word", "anim": "float|fall|spin", "front": true, "args": {} }`
- **insert** `{ "prop": "letter", "args": {}, "from": "10%", "to": "80%", "tool": "pencil|pen|eraser" }`: a close-up; writing appears between `from` and `to`.
- **shout** `{ "text": "Udo!", "at": "phir", "x": .42, "y": .3, "color": "#fbf0bf" }`
- **fx** a name, or `{ "fx": "impact", "at": "word", "out": "word", "x": .5, "y": .5, "color": "#fff" }`. Big ones bring their own sound and camera shake.
- **sfx** `{ "name": "thunder", "at": "word", "gain": 1 }`. Rips, slides, pops and impacts already have sounds.

Prop args: `paper {title, mark, rows, tick: "x|v|none"}` · `letter {lines[], sign, color, ink}` · `phone {msgs[]}` · `photo {who[], caption, torn}` · `scroll {text}` · `mask {color, torn}` · `gear {color}`. Most coloured props accept `color`.

## Names you can use

`node scripts/build.js --list` is always current.

- **poses** stand explain present point pointUp wave call cheer shrug cross hips think gasp sob hold show read carry raise slump bow sit sitSad lie sleep kneel crouch walk run sneak jump fly hover land guard punch kick power cast block scared hurt facepalm laugh hug reach write dance
- **faces** neutral happy grin laugh sad cry wail tearsmile angry rage shock scared worried smug determined sleepy asleep calm evil love hurt dead
- **props** paper letter phone photo envelope map scroll book key lantern lamp sword staff wand orb crystal potion badge medal trophy mask gear coin sweets tiffin fruit flower kite umbrella box tool torch magnifier gavel slingshot spoon helmet pendant watch
- **fx** rain snow petals leaves embers bubbles dust sparkles speed focus lightning impact smoke hearts confetti fog flash portal
- **sfx** rip slide whoosh pop tick boom thunder puff chime magic scribble heartbeat slap

See them drawn: `node scripts/build.js --sheet poses|faces|props --world <id> -o sheet.jpg`.
