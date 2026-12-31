# Camera, cutting and acting

## Shot sizes (`cam.frame`)
| name | shows | use for |
|---|---|---|
| ECU | eyes to chin | the moment something is understood |
| CU | face and hood | lines that matter |
| MCU | head and scarf | default dialogue |
| MS | to the waist | gestures, held objects |
| MWS | to the knees | entrances, standing threat |
| WS | whole body, two people | one per scene, to re-establish |
| EWS | street, bridge, small figures | travel, loneliness, last shot |
| INSERT | 0.6 m patch around feet, hem, hands or an object | clues, about one shot in four |

`cam.on` picks the target: `"zoya.head"`, `.chest`, `.upper`, `.body`, `.hands`, `.handL`, `.handR`, `.hem`, `.feet`; a list averages several people;
`[x,y,z]` aims at a point in the set. `cam.to` with `frame2` travels to a second target (hem to face is the classic reveal).

## Moves (`cam.move`)
`push` (default) · `pull` · `snap` (fast push for scares) · `orbit` · `truck` · `craneUp` · `craneDown` · `tilt` · `static`.
`amt` scales the strength (0.6 gentle, 1 normal, 1.6 strong). `roll:[from,to]` in degrees; without it each shot gets a slow ±2.6° drift.
`yaw` −35…35 walks around the actor, `pitch` above 0 looks down, below 0 looks up (makes a threat tall). `scale` tightens or loosens the frame.
`dx`,`dy` shift the subject in the frame (women with high hair in MS: `scale` 1.12, `dy` 0.05), `punch` jumps closer on given seconds or on a song's `"beat"`/`"bar"`, `shake` adds handheld nerves (0.35 default, 1–2 for violence).

Recipe for a scene: about two thirds `push`, one in six `pull`, at most one `static` for a dead stop. Pull on loss, push on discovery.

## Patterns that work
- **Rule**: object insert, top-down insert, narrator's face.
- **Scare**: quiet MCU with empty space beside the head → something slides into that space (`pos` → `pos2` behind the actor) → `flash` + `snap`.
- **Interrogation**: CU, reaction ECU, hand insert, CU from the other side (`yaw` sign flipped).
- **Reveal**: INSERT on hem or hands, `to` the face with `frame2`.
- **Final form**: two friendly CUs, `turn` in MS, then 0.9 s CU `snap` of the new face coming at the lens.
- **It is right here**: an empty corridor for 1.5 s in silence → the figure 0.5 m from the lens on the cut, `light.face` 0.25, `sting`.
- **Chase**: feet insert, EWS, hem, lantern, ECU. 0.7–1.2 s each, rolls of 5–9°.
- **Confession**: MCU and CU only, 2–4 s each, slow `push` with `amt` 0.6, no flashes, `mood` tender.
- **Arrival at the door**: `bluedoor` with `setOpts:{"open":true}` and `doorOpen:[0,1]`, the visitor in MWS with `pitch` −8.
- **Crawling**: `pose:"crawl"`, camera `MS`, `pitch` 2–6.
- **Upside down**: `pose:"hang"`, `on:"<who>.head"`.

## Cutting
- Audio decides the length. Split a line over 2 shots with weights (`w`): speaker first, listener on the last words.
- `cut:-0.1…-0.3` on a beat lets the picture change before the sound (urgent); `cut:0.2…0.5` keeps the old face under the new voice (dread).
- `{"hold":true}` as a beat's shot keeps the previous picture running under a second line.
- Leave a real pause (`dur` beat or `gap` 0.6–1.2) only before a reveal. One per 30–40 s.
- Never cut between two almost identical frames: change the size by at least one step or flip `yaw` by 15° or more.
- Lightning: about 2–3 a minute in a long film, on turns only. Thunder is added automatically.

## Acting
One idea per shot: an emotion, a look or a gesture. Change it inside the shot with `emotion2`, `pose2`, `yaw2`, `pos2`; `from`/`to`
(0–1 of the shot) say when. A stare without blinking (`noblink`) plus a slight head `roll` makes an ordinary face wrong.
