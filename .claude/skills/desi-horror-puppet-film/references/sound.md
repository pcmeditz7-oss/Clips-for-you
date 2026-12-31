# Voices, score and effects

## Voices
### Free route (default): Piper, on this machine
Downloaded on first use to `~/.cache/puppet-film/voices` (about 60 MB each, from huggingface.co). Give each line a `say` text in the script the voice reads:
Devanagari for `hi_IN-*`, Urdu script for `ur_PK-*`. The subtitle `sub` stays Roman. Commas and danda (।) create the pauses.

`cast.<id>.voice` is a role name (`"mother"`) or `{"role":"witch","model":"ur_PK-aegis_female-medium","pitch":-5,"speed":0.9,"rasp":0.5}`.
Every named character brings a voice. Roles: girl narrator sister mother lady witch man young elder. `pitch` is semitones, `rasp` 0–1 adds breath, growl and a low double.
Models: hi_IN-priyamvada-medium (f) · hi_IN-pratham-medium (m) · hi_IN-rohan-medium (m) · ur_PK-aegis_female-medium (f) · ur_PK-fasih-medium (m).
A `girl` speaking with `"vo":true` automatically gets the calmer narrator treatment.

Per line: `vo` (thought or narration, lips closed) · `behind` (heard through a door) · `whisper` · `pitch`, `speed`, `rasp` tweaks.
These voices are clear but not great actors. Help them with short lines, punctuation, and reaction shots.

### Better actors: ElevenLabs or your own recordings
Put one file per spoken beat in `voice/<beat id>.mp3` (or .wav, .m4a) beside `film.json`. Files found there replace the free voice, and the timeline re-times itself.
See `ai_upgrade.md` for voices, tags and cost. Never clone a real person's voice without their permission.

## Score: `mood` on a beat (stays until changed)
| mood | what plays |
|---|---|
| dread | D drone, sub rumble, slow heartbeat at 54, thin high tone |
| suspense | less drone, more high tone |
| chase | drone, heartbeat at 104 with drums |
| tender | **no low end**, warm chords and plucked strings |
| sorrow | mostly chords, a trace of drone |
| silence | almost nothing: use for one beat before a hit |
| none | no score |

Entering dread or chase adds a low boom at the cut. The strongest musical event in the reference is the bass *vanishing* for the confession and coming back
with the monster, so keep at least one tender stretch in anything over 90 s. Your own `music.wav` or `.mp3` beside `film.json` replaces the score.

## Effects: `"sfx":[{"name":"knock","at":0.2,"gain":-6,"args":{"n":4}}]` (`at` seconds into the beat, `gain` in dB, −3 loud, −14 subtle)
thunder boom whoosh knock(n,gap) anklet chain drip(n,gap) splash cloth step(n,gap) creak growl shriek riser sting bell gasp · for ghosts: hiss burn glass ghostwind musicbox been(notes,d) train.
`sfx/<name>.wav` beside `film.json` overrides or adds a sound. Rain, river, wind, crickets, birds, dying tube light and torch crackle follow the set automatically (rain rain_inside fire wind water morning crickets hum); change them with
`"beds":[["rain",0.4]]` on a shot. Thunder follows every `flash`.
Use sparingly: one effect per beat, tied to something seen. Anklets, a drip, or a chain heard *before* the source is seen is the cheapest scare there is.

## Songs
With top-level `song` the score and weather stop, the song plays untouched, and effects and lines sit on top (dance.md).

## Mix
`sound` ducks the bed under speech and masters to −14 LUFS. Balance with top-level `"mix":{"voice":0,"music":-3,"bed":0,"sfx":0}` (dB). The reference keeps its bed
very close to the voice; the default here is a little cleaner so synthetic voices stay understandable. Stems are in `out/work/stem_*.wav`.
