# Dance reels: a song, one chudail, a whole village behind her

## From a song to a film in one command
```bash
python3 <skill>/scripts/beats.py song.mp3                      # beat, bpm, strong hits, silences
python3 <skill>/scripts/beats.py song.mp3 --write reel/film.json --lead khala --crew noor,rehan,nani,chaiwala,masterji,chowkidar --set bhootmahal --dance mehfil
python3 <skill>/scripts/film.py sheet reel/film.json           # look, then: film.py all reel/film.json
```
Default is 9:16; add `--wide` for 16:9. The user supplies the song and is responsible for the right to use it; say so once. To take the song out of a
video: `ffmpeg -i clip.mp4 -vn song.wav`. Copy the *type* of dance from a reference reel, never its people, captions or handle.
Play the first beat against the picture mentally: if the measured beat is a half beat off (first strong hit not on a whole beat), shift `song.beat[0]` by half a beat.

## In film.json
```jsonc
"song": {"file":"song.mp3", "beat":[0.271,0.6666],   // time of beat 0, seconds per beat
         "words":[[0.0,0.8],[0.9,1.2]],               // optional: when words are sung, for the lead's lips
         "dark":[10.28,10.93]},                       // optional: lights die in the song's silence
"beats": [
 {"id":"a","set":"bhootmahal","until":4,              // this scene lasts until beat 4 of the song
  "shots":[{"cast":[{"who":"khala","dance":"mehfil"}],
            "crew":{"who":["noor","rehan","nani"],"dance":"mehfil"},
            "cam":{"frame":"WS","on":"khala.body","dy":0.07,"yaw":-8,"pitch":7,"punch":"bar"}}]}]
```
- Dances run on the song's clock, so the choreography continues across cuts. Cut on beats, every 2–4 beats.
- `dance` can be `{"name":"bhangra","start":8,"amount":0.8}` (begins on beat 8). The first dancer in `cast` is the lead and looks at the lens; `"lead":false` stops that.
- `crew` places up to nine people so nobody hides anybody, wider apart in a 16:9 film. Own places: `"places":[[x,z],…]`. They come in a few hundredths late, like real people.
- `punch`: `"beat"`, `"bar"` (every second beat) or a list of seconds: the camera jumps a little closer.
- `bhootmahal` has steps, `moonvillage` a square. Other wide places: mela, sadak, kabristan.

## Ready dances (`engine/dances.json`)
| name | beats | feel |
|---|---|---|
| mehfil | 36 | filmi: skirt swings, thumka, spins, crouch at 15, jump at 16 |
| swag | 12, loops | attitude: shoulder brush, snaps, backs turned, sudden turn at 9; for the leather jacket |
| bhangra | 8, loops | arms up, shoulder shakes, small kicks |
| jacket_on | 12, solo | bent old khala_jacket spins in smoke and the jacket appears; put `swag` after it with `"start":12` |

Men get their own arms where the women hold skirts. **Everybody really dances**; a crowd that only claps is what the user of this style complains about first.

## Your own dance
```jsonc
"dances": {"mine": {"len":8, "loop":true,
  "steps": [[0,["rest","hipL","thumb",{"hipX":0.06,"chTilt":-6,"hr":-8}],0.24],   // beat, poses, seconds to get there
            [1,["rest","up"],0.25], [7,["rest","swag",{"turn":360}],0.5]],
  "grooves": [[0,8,"thumka",0.6],[0,8,"steps",0.6]],                              // from beat, to beat, name, strength
  "men": {"steps":[[0,["rest","up"]]],"grooves":[[0,8,"pump",0.9]]}}}
```
Start a step with `"rest"` to clear the last pose; without it the new values add to the old ones.
Hands: hipL/R collarL/R upL/R outL/R snapL/R chestL/R pointL/R lowL/R thumb. Both: hips collar up out fold snaps chest low skirt heart crown veil swoon claws crouch swag hunch.
Body numbers: `hipX hipY hipZ` metres · `hipTw chTw chTilt chLean` degrees · head `hy hp hr` degrees · `emo` · `turn` degrees (added up).
Grooves ride on top: bounce nod sway thumka shoulders shimmy pump pumpBoth wave strut steps swish side turn roll kick tremble.
A bar that works: pose change on every beat, two grooves on top, a head tilt against the hip.

## Exact control
Any actor can have `keys` instead of `pose`: `"keys":[[0,["rest",{"px":0,"pz":0.1,"emo":"smirk"}]],[0.8,["claws",{"face":20}],0.25]]`, seconds from the start of the shot.
Cameras too: `"cam":{"keys":[[0,{"at":[0,1.2,0],"h":2.4,"yaw":-8,"pitch":4,"roll":0,"fov":46}],[2,{"at":[0,1.5,0],"h":0.8}]],"quake":[[1.2,0.8]]}` (`h` = metres of picture height).
