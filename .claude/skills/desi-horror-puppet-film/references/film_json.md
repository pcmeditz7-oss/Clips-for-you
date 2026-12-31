# film.json reference

One file describes the whole film. Audio comes first: a beat lasts as long as its line plus `gap`, and its shots share that time.

```jsonc
{
 "title": "…", "fps": 24, "size": [1920,1080],   // [1080,1920] for a vertical short; 30 fps for dances
 "tail": 0.8,                                   // seconds held after the last beat
 "exposure": 0.8, "grade": "…", "subtitles": true, "mix": {"music": -3},   // all optional
 "cast": { "zoya": {"preset":"noor","color":"#14455e"} },          // names and keys: look.md
 "beats": [ … ]
}
```

## Beat
| key | meaning |
|---|---|
| `id` | unique; also the file name for a supplied voice (`voice/<id>.mp3`) |
| `line` | `{"who","sub","say","vo","behind","whisper","pitch","speed","rasp"}`. `sub` = Roman subtitle, `say` = same words in Devanagari or Urdu script |
| `dur` | seconds; required when there is no line, a minimum when there is |
| `until` | instead of `dur` in a dance: the scene ends on this beat of the `song` |
| `pre` | silence before the line starts (room for a knock or a look) |
| `gap` | silence after the line, default 0.23 |
| `cut` | shift this beat's first cut against the sound: −0.1…−0.3 early, 0.2…0.5 late |
| `mood` | score: dread suspense chase tender sorrow silence none; stays until changed |
| `set`, `setOpts` | place; inherited by later beats until changed |
| `label`, `labelDur` | time or place caption, top left |
| `sfx` | list of names or `{"name","at","gain","args"}` |
| `shots` | at least one; `{"hold":true}` continues the previous picture |

## Shot
| key | meaning |
|---|---|
| `w` | share of the beat, default 1 |
| `cast` | list of actors in frame, `[]` for an empty set |
| `crew` | dancers behind the lead (dance.md) |
| `cam` | `{"frame","on","to","frame2","move","amt","yaw","pitch","roll","scale","dx","dy","shake","fov","punch"}` (see camera.md) |
| `props` | see look.md |
| `flash` | lightning times: 0–1 = fraction of the shot, above 1 = seconds |
| `boom` | true: low hit on the cut |
| `light`, `grade`, `rattle`, `doorOpen`, `beds` | see look.md and sound.md |

## Actor inside a shot
`{"who":"zoya","pos":[x,0,z],"face":deg,"emotion":"fear","pose":"pray","yaw":deg,"pitch":deg,"roll":deg,"gaze":[x,y],"tears":true,"noblink":true}`
- `face` turns the body (0 = to camera, 180 = away), `yaw`/`pitch`/`roll` the head, `gaze` only the eyes (−1…1; x>0 = picture right, y>0 = up).
- Add `pos2 face2 yaw2 pitch2 pose2 emotion2` to move there during the shot, with `from`/`to` (0–1) for when.
- Two copies of one character: give each `"as":"a"`, `"as":"b"` and aim the camera at those names.
- Lips move by themselves when the current line belongs to this actor and is not `vo` or `behind`. `mute:true` stops that.

## Turning into something else
`{"who":"dulhan","turn":true}`: the body burns away from the face down while the final form grows out of it, with sparks, wind and a hit in the sound.
`{"who":"nakli","turn":{"into":"daayan","at":0.12,"dur":0.85,"burst":"ash","glow":"#ff5a1c"}}`
- `into`: a cast id or a preset; not needed for the six women who have a final form. `at`: when (0–1 of the shot, above 1 = seconds). `sound:false` switches the effects off.
- The line of that beat may belong to either of them; the lips follow.
- Give the shot at least 1.8 s, frame MS or MCU, `on` the head, and move the hands with `pose2` (`claws`, `up`, `reachFwd`).
- In later shots cast the new character: its id is `into`, or `<who>_final` when you wrote `true`.
```json
{"id":"b20","dur":2.1,"mood":"dread","shots":[
  {"cast":[{"who":"dulhan","turn":true,"emotion":"calm","emotion2":"grin","pose":"chest","pose2":"claws"}],"cam":{"frame":"MS","on":"dulhan.head"}}]},
{"id":"b21","dur":0.9,"sfx":["shriek"],"shots":[
  {"cast":[{"who":"dulhan_final","pose":"reachFwd","emotion":"grin","pos":[0,0,-0.25],"pos2":[0,0,0.35],"from":0,"to":0.3}],"cam":{"frame":"CU","move":"snap","shake":1.5},"light":{"face":1.25}}]}
```

## Example beat
```json
{"id":"b12","mood":"dread","gap":0.3,"sfx":[{"name":"knock","at":0,"gain":-4}],"pre":0.7,
 "line":{"who":"ammi","behind":true,"sub":"Zoya! Beta, darwaza kholo!","say":"ज़ोया! बेटा, दरवाज़ा खोलो!"},
 "shots":[
  {"w":0.7,"flash":[0.02],"cast":[{"who":"zoya","emotion":"fear","yaw":25,"yaw2":-18}],"cam":{"frame":"MCU","move":"snap"}},
  {"rattle":1,"cast":[],"cam":{"frame":"MS","on":[0,1.05,-1.6],"roll":[3,-4]}},
  {"w":0.8,"cast":[{"who":"zoya","emotion":"shock"}],"cam":{"frame":"ECU","yaw":-6}}]}
```
Full film: `examples/do-awaazein/film.json`.
