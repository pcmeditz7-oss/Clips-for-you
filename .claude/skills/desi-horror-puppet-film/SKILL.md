---
name: desi-horror-puppet-film
description: Makes complete animated South Asian village-horror films in the "cloth puppet" 3D style - doll-like characters in padded shalwar/dupatta costumes, churail/daayan witches, lantern-lit night sets, rain, push-in camera, very fast cuts, Hindi/Urdu character voices, Roman Urdu subtitles, drone score and thunder - from a one-line idea to a finished MP4, with free local tools. Use this skill whenever the user wants a horror kahani, chudail/bhoot/jinn story, "video like that puppet horror one", a desi animated short, a scary Urdu/Hindi story for YouTube, Shorts or Reels, or asks for the characters, backgrounds, camera angles, voices, pacing or cuts of that style, even if they never say "skill" or "puppet". Also use it to edit or extend a film.json made with it.
---

# Desi horror puppet film

Turns a story into a finished film: 3D puppets, sets, camera, lip movement, voices, score, effects, subtitles, master.
Everything is described in one file, `film.json`, and built by one command. The style targets were measured from a real 8½-minute
film of this genre, so pacing and camera are numbers you can check, not guesses.

**The engine is free and offline** apart from first-time downloads. Paid AI voices, faces or video are optional upgrades
(`references/ai_upgrade.md`); never spend the user's credits without quoting the cost and getting a yes.

## What makes the style work
1. **It starts on the threat.** First words at 0.0 s. No title, no greeting.
2. **It never stops talking or moving.** 3–6 word lines, 0.2 s apart; a new shot every 1.4–2.6 s; almost every shot pushes in and rolls slightly.
3. **Fear is fast, love is slow.** Chases cut near 1.4 s, confessions near 2.5 s with the bass gone.
4. **It is dark with one lamp.** Warm lantern against cold teal, one colour per character.
5. **Details carry the story.** Feet, hems, hands and objects fill about a quarter of the shots.
6. **Something turns every 20–30 s**, and the last line changes the first scene.

## Workflow

### 0. Agree on the film
If the request leaves things open, choose and say so instead of interviewing the user: 45–90 s, 16:9, Hindi/Urdu voices with Roman subtitles.
Make a new story. If the user points to an existing film, copy its *style*, not its plot, names or lines.

### 1. Set up (once per project)
```bash
bash <skill>/scripts/setup.sh my-film
```

### 2. Story
Read `references/story.md`. Write the beat sheet (speaker | line | what we see | mood) and check that it has a rule, a test, a reversal and a
sting. For anything over 90 s, show the user the beat sheet before building.

### 3. film.json
Read `references/film_json.md` for the format and `references/camera.md` for shot choices; look at `references/look_cast.jpg`,
`look_poses.jpg` and `look_sets.jpg` with `references/look.md` for names. Copy the shape of `examples/do-awaazein/film.json`.

Each beat is one spoken line (or a timed silence) with one to three shots. Every line has `sub` (Roman, on screen) **and** `say`
(the same words in Devanagari or Urdu script), because the free voices cannot read Roman letters.
Write long films in chunks of about 30 beats, then join them.

### 4. Voices and contact sheet
```bash
cd my-film && python3 <skill>/scripts/film.py sheet film.json
```
Makes the voices, times the film from them and writes `out/sheet.jpg`, one frame per shot. **Open the sheet and look at every frame**: cut-off heads,
a hidden face, an empty frame, two near-identical neighbours, a subtitle over the mouth. Fix `film.json` and repeat; this costs seconds, a full render costs minutes.

### 5. Build
```bash
python3 <skill>/scripts/film.py all film.json
```
On 4 CPU cores 720p renders at about 6–7 frames a second, so one minute of film takes about 5 minutes and eight minutes about 40. Run it in the background and tell the user.
An interrupted render continues where it stopped. Draft: `--scale 0.5`. Steps can run alone: `voices timeline sheet sound render mux qa`.
Changing only audio? `sound` then `mux`. Changing a line or its length? Everything from `timeline`.

### 6. Check before delivering
`qa` compares the film with the reference numbers and prints `LOOK` where it is out of range. A deliberate choice is fine; an accident is not.
Then check the things numbers miss:
- pull frames from the finished MP4 around each scare and each talking close-up;
- if a speech recogniser is available, transcribe `out/work/mix.wav` and compare it with the script: words it cannot find are words viewers cannot hear;
- read all subtitles once for spelling.

Deliver `out/film.mp4`, and say plainly what was not checked and that free voices sound less human than paid ones.

## Reference files
| file | read it when |
|---|---|
| `references/breakdown.md` | the user asks how the style works, or you want a target number |
| `references/reference_shots.csv` | you need real cut lengths for a kind of scene |
| `references/story.md` | writing or fixing the story |
| `references/film_json.md` | writing `film.json` |
| `references/camera.md` | choosing frames, moves, cuts, acting |
| `references/look.md` | casting, costumes, sets, props, light, painted faces |
| `references/sound.md` | voices, moods, effects, mix |
| `references/ai_upgrade.md` | the user wants more realism or has credits |

## Extending the engine
New set: add a function to `SETS` in `engine/sets.js` (wall at z −1.7, acting area at the origin, return lights). New prop: `PROPS` in the same file.
New pose or preset: `POSES`, `PRESETS` in `engine/puppet.js`. New effect: `SFX` in `scripts/synth.py`. Check each with a one-shot `film.json` and `film.py sheet`.

## If something fails
| message | fix |
|---|---|
| `three not found` | run `setup.sh` on the project folder and start commands from there |
| `need "say" in Devanagari` | add the line in Devanagari or Urdu script |
| `unknown set/pose/prop/move` | the message lists the valid names |
| `camera looks at "x" who is not in the shot` | add x to the shot's `cast`, or aim at `[x,y,z]` |
| voice download blocked | allow huggingface.co, or supply `voice/<id>.mp3` files |
| picture too dark or flat | raise `exposure` a little, or `light.face` on that shot |
