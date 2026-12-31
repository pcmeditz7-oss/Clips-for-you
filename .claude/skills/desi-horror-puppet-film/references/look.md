# Look: characters, costumes, places, props, light

Pictures of everything named here: `look_cast.jpg` (characters), `look_places.jpg` (the 14 newer places), `look_sets.jpg` (the first 7 sets and the
props), `look_poses.jpg` (poses). Open them before casting; names are easier to pick by eye.

Contents: characters · final forms · changing a character · emotions and poses · places · props · light · painted faces

## Characters (`cast.<id>.preset`)
A name brings the whole person: face, hair, dress, height, voice. The specs are in `engine/cast.json`.

| ordinary people | reads as | at home in |
|---|---|---|
| noor | young woman, mustard dress, maroon dupatta | sadak |
| rehan | young man, leather jacket, jeans | sadak |
| ammi | mother in her forties, olive dupatta over the head | house |
| nani | grandmother, glasses, grey bun | haveli |
| chaiwala | tea seller, cap, checked gamcha | dhaba |
| masterji | teacher, waistcoat, shawl, karakul cap | school |
| chowkidar | night guard, turban, big moustache | station |

| horror | reads as | at home in |
|---|---|---|
| khala | the dancing chudail: grey skin, burning eyes, wine-red dress | bhootmahal |
| khala_jacket | the same in a black leather jacket | moonvillage |
| jinn | horned fire jinn in a dark robe | kabristan |
| pishach | starving ghoul with a huge mouth | kamra |
| dadi | hook-nosed old witch, white hair | jungle |
| kathputli | wooden string puppet, button eyes | mela |
| murda | walking corpse in a torn kurta | aspataal |
| kaalasaya | black shadow, only the eyes shine | aspataal |

### Beautiful, then horrible: six women with a final form
| preset | final form | the change looks like | at home in |
|---|---|---|---|
| dulhan, bride in red and gold | dulhan2, dead bride | petals | haveli |
| naagin, green and gold | naagin2, cobra hood and fangs | scales | jungle |
| jal, teal and pearls | jal2, drowned | water | baoli |
| saya, in white | saya2, black eyes, hair over the face | ash | station |
| rani, violet and silver | rani2, thorn crown | violet sparks | jheel |
| gudiya, porcelain doll | gudiya2, cracked doll | shards | mela |

`"turn": true` on the actor makes the change happen in the shot (see film_json.md). Anyone can turn into anyone: `"turn":{"into":"khala"}`.
Let the audience like the first face for a few shots, use the change **once**, and give the new face a close-up straight after.

Simple extras for crowds (older, plainer dolls): girl mother lady sister witch man villager elder.

## Changing a character
Everything in the preset can be overridden in `film.json`; nested keys merge, so give only what changes:
`"zoya":{"preset":"noor","color":"#14455e","dupatta":"#8a4214","border":"#c58a34","trim":"#c58a34"}`

| key | what it does |
|---|---|
| `color` `dupatta` `trim` `border` | dress, veil, edges. Keep cloth dark (value under about 45%); lamps lift it a lot |
| `skin` `hand` `nails` `eye` | hex colours |
| `height` | 1 = 1.70 m; `build` 0–1 fuller body; `flare` width of the skirt; `hem` metres from the floor |
| `hair` | black brown salt grey white ash wet ink weed; `hairdo` part, bun (women), quiff side short messy slick bald (men) |
| `age` 0–1, `tache`, `beard` (metres), `glasses:{"color"}` | |
| `face` | −1…2, 0 = average: wide jaw chin cheek bone hollow jowl eye droop ridge noseW noseL hump hook lip mouthW |
| `look` | `brow` thickness, `stubble`, `bags`, `blush`, `lips` colour |
| `jewel` | `metal` gold silver copper old black rose · `gem` · `neck` simple pearls choker · `crown` snake pearl moon thorn gajra bow · `tikka` `nath` `ears` `chains` `belt` `flowers` false to remove |
| `drape` | dupatta: `head`, `over` or none; `motif` plain buti check rib |
| `old` | `{"dirt":"#1c140c","amount":.4,"torn":.7}` makes any clothes ancient |
| `wear` (men) | `top` kurta tee coat robe · `waistcoat` `shawl` `gamcha` `belt` `over` each `{"color"}` · `legs.kind` shalwar pyjama jeans · `shoes.kind` jutti chappal shoes boots bare · `rolled` sleeves · `belly` |
| `eyeFx` | white black snake fire hungry violet ghost glass red button; `glowK` strength |
| `jacket` | `{"back":"KHALA"}` leather jacket with a name on the back |

Give every character an own colour, because inserts identify people by hem and sleeve. A monster in disguise is two cast entries with the same
preset (`ammi` and `nakli`), so nobody can tell them apart until one turns.
Men and women both look best with small changes. After changing `face`, check a close-up **and** a side view.

## Emotions
neutral calm fear shock sad cry angry smile grin suspicious closed smirk hot. Add `"tears":true`. Change within a shot with `emotion2`.
Custom: `[brow raise, inner-brow tilt, eye opening, smile, mouth gap]`; `[0.9,0.2,0.95,-0.55,0.42]` is a real gasp of fear.

## Poses
Acting: idle pray plead wide lift reachL reachR reachFwd pointR offer hideEyes torch push bent hunch crawl hang. (`crawl` suits open hair; a veil worn over the head falls into the face.)
Also usable: hips hipL hipR chest chestL chestR fold up upL upR low out crown heart veil swoon claws crouch skirt swag pointL snaps collar.
Combine as a list, `["hipL","veil"]`, or pass a raw pose: `{"rh":[-0.12,1.12,0.5]}` (wrist target in metres: x to the actor's left,
y up, z forward; shoulders at 1.25). `lift` raises the hem to show the feet. `step` makes the feet walk on the spot (steps per second).

## Places (`set`)
| real materials, wide-screen ready | |
|---|---|
| haveli | ruined mansion hall: staircase, grandfather clock, candles, portraits that watch |
| kamra | bedroom: iron bed, mirror, peeling wallpaper |
| aspataal | hospital corridor, dying tube lights, wheelchair, a figure at the end |
| school | empty classroom |
| baoli | stepwell with green water |
| station | railway platform "Bhootpur", fog |
| jungle | dead trees, hanging dolls, eyes in the dark |
| jheel | lake with a wooden pier |
| kabristan | graveyard with an iron gate |
| mela | abandoned fairground |
| dhaba | roadside tea stall at dusk |
| sadak | broken forest road, one street lamp, a covered car |
| moonvillage | blue village square under a full moon, fairy lights; made for dancing |
| bhootmahal | green ghost palace with three steps for a crowd; made for dancing |

| story sets with a working door or rain | |
|---|---|
| house | red room, shelves of pots, two lanterns; knocks on the door behind |
| courtyard | cobbles, red door, hand pump, rain |
| bluedoor | blue double door; `setOpts:{"open":true}` shows the night behind |
| bridge · underbridge · alley · dawn | plank bridge in rain · low water (actors at `pos` y 0.2) · long street, best in EWS · sunrise for endings |

The acting area is a circle of about 1 m around the origin, camera on the +z side. Two people: x ±0.34, `face` ±25–50 toward each other.
Doors (house, courtyard, bluedoor): `rattle` 0.5–2 shakes the leaves, `doorOpen:[0,1]` swings an open `bluedoor`.
The story sets are warm and red. If faces look orange, use `"grade":"saturate(.72) contrast(1.05) brightness(1.0)"`.

## Props
`{"type":…,"pos":[x,y,z],"rot":[x,y,z] degrees,"scale":1}`
lantern pot torch shoe basin trunk bundle charpai puddle · `well` (dark water: a face can look up from under it, see beat b01 of the example) · `chain` (`from`,`to`) · `trail` footprints (`from`,`to`,`n`,`rev` for backward prints).
Timed: `bats` and `smoke` (`t0` seconds into the shot, `at` [x,y,z]) · `burst` (`kind` ember petal water scale shard ash violet ink, `t0`, `dur`, `at`; added for you by `turn`).
Held: `{"type":"torch","held":"baba"}` (right hand; `"hand":"L"` for left, `off` nudges it). `pos2` moves a prop during the shot.

## Light
Each set is lit already: lamp key, cold rim, face light on the camera. Per shot: `"light":{"key":0.5,"face":0.6,"rim":1.5,"hemi":0.8}` multiplies them.
- Terror: lower `face` and `key`, raise `rim`. Final-form close-up: `face` 1.2.
- Flashback: `"grade":"saturate(1) sepia(.25) contrast(1.1) brightness(.85)"` on those shots.
- Whole film: top-level `exposure` (default 0.80) and `grade` (a CSS filter).
Target a mean brightness of 29–49 of 255; `qa` prints it. Dance reels may be brighter.

## Painted or AI faces
Any front-facing portrait you have the right to use can be projected on the simple extras' sculpted head:
1. Portrait: straight to camera, neutral closed mouth, flat light, no hair over the face. Use an invented face, never a real person's without their consent.
2. `python3 scripts/face_fit.py portrait.png textures/zoya.png --eyes 412,520,611,518 --mouth 512,742` (pixel positions of both pupils and the mouth centre).
3. `"faceTex":"textures/zoya.png"` in a cast entry with one of the simple presets (put `textures/` beside `film.json`).
This is the older, rounder head; a named character with changed `face` and `look` values usually looks better. Half-real, half-doll is the target.
