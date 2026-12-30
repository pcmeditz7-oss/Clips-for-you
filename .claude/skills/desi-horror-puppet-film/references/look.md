# Look: cast, costumes, sets, props, light

Pictures of everything named here: `look_cast.jpg` (presets and emotions), `look_poses.jpg` (poses), `look_sets.jpg` (sets and props).
Open them before casting; names are easier to pick by eye.

## Cast presets (`cast.<id>.preset`)
| preset | reads as | default voice |
|---|---|---|
| girl | young woman, padded cap, trimmed dupatta | bright, close |
| mother | older woman, blind milky eyes, nose ring, backward feet | slow, warm |
| lady | stern woman in her forties | firm |
| sister | hooded girl | high, urgent |
| witch | cracked blue-grey skin, black eyes, fangs, long hair, very long arms | low rasp |
| man | villager in scarf and coat | loud |
| elder | older man, moustache, karakul cap | deep |

Presets are starting points. Give every character their own colour, because inserts identify people by hem and sleeve:
`{"preset":"girl","color":"#123f56","trim":"#c07a24","border":"#c07a24","skin":"#c98f69"}`.
Keys: `color` cloth · `trim` dupatta edge and cuffs · `border` hem · `skin` · `eye` (hex, `"blind"` or `"witch"`) · `age` 0–1 (wrinkles) ·
`feet` `forward|reversed` · `nosering` `anklet` `moustache` `fangs` `bite` (true) · `cap` `"karakul"` · `hem` metres from floor · `voice`.
Keep cloth colours dark (value under about 45%); lamps lift them a lot.

A monster in disguise = two cast entries, a human one and a witch, swapped on a lightning flash.

## Emotions
neutral calm fear shock sad cry angry smile grin suspicious closed. Add `"tears":true`. Change within a shot with `emotion2`.
Custom: `[brow raise, inner-brow tilt, eye opening, smile, mouth gap]`, for example `[0.7,0.8,1,-0.35,0.16]` is fear.

## Poses
idle pray plead wide lift reachL reachR reachFwd pointR offer hideEyes torch push bent hunch crawl hang.
Combine as a list, `["bent","offer"]`, or pass a raw pose: `{"rh":[-0.12,1.12,0.5]}` (wrist target in metres: x to the actor's left,
y up, z forward; shoulders at 1.25). `lift` raises the skirt hem to show the feet. `step` in a raw pose makes the feet walk on the spot (steps per second).

## Sets
| set | place | notes |
|---|---|---|
| house | red wood interior, shelves of pots, two lanterns | dry; rain heard outside |
| courtyard | cobbles, red door, barred windows, hand pump | rain |
| bluedoor | blue double door, garland | `setOpts:{"open":true}` shows dark trees and rain behind |
| bridge | plank bridge, rope rail, lanterns | rain, river sound |
| underbridge | low water, boulders, beams | actors stand at `pos` y 0.2 |
| alley | long village street | rain; best in EWS |
| dawn | bridge at sunrise, village on the horizon | birds; endings |

The acting area is a circle of about 1 m around the origin, wall at z −1.7, camera on the +z side. Two people: x ±0.34, `face` ±25–50 toward each other.
Doors: `rattle` 0.5–2 shakes the leaves, `doorOpen:[0,1]` swings them during the shot (use on an open `bluedoor`).

## Props
`{"type":…,"pos":[x,y,z],"rot":[x,y,z] degrees,"scale":1}`
lantern pot torch shoe basin trunk bundle charpai well puddle · `chain` (`from`,`to`) · `trail` footprints (`from`,`to`,`n`,`rev` for backward prints).
Held: `{"type":"torch","held":"baba"}` (right hand; `"hand":"L"` for left, `off` nudges it). `pos2` moves a prop during the shot.

## Light
Each set is lit already: lamp key, cold rim, face light on the camera. Per shot: `"light":{"key":0.5,"face":0.6,"rim":1.5,"hemi":0.8}` multiplies them.
- Terror: lower `face` and `key`, raise `rim`.
- Flashback: `"grade":"saturate(1) sepia(.25) contrast(1.1) brightness(.85)"` on those shots.
- Whole film: top-level `exposure` (default 0.80) and `grade` (a CSS filter).
Target a mean brightness of 29–49 of 255; `qa` prints it.

## Painted or AI faces (biggest single upgrade)
The reference film's faces look like realistic masks. Any front-facing portrait you have the right to use can be projected on the sculpted head:
1. Portrait: straight to camera, neutral closed mouth, flat light, no hair over the face. Use an invented face, never a real person's without their consent.
2. `python3 scripts/face_fit.py portrait.png textures/zoya.png --eyes 412,520,611,518 --mouth 512,742` (pixel positions of both pupils and the mouth centre).
3. `"faceTex":"textures/zoya.png"` in the cast entry (put `textures/` beside `film.json`).
Eyes, lids, lips and jaw still move, because those are geometry on top of the picture.
