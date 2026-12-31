---
name: desi-horror-puppet-film
description: Makes complete animated South Asian village-horror films and dance reels in a "cloth puppet" 3D style - 27 ready characters (chudail, daayan, naagin, dead bride, jinn, chaiwala, Nani and more), beautiful women who turn into monsters on screen, 21 haunted places, push-in camera, fast cuts, Hindi/Urdu voices, Roman subtitles, drone score, or choreography locked to the beat of a song - from a one-line idea or an audio file to a finished MP4, with free local tools. Use this skill whenever the user wants a horror kahani, chudail/bhoot/jinn story, "video like that puppet horror one", a chudail dance reel, "iss song pe banao", a desi animated short or long episode, a scary Urdu/Hindi story for YouTube, Shorts or Reels, or asks for the characters, places, camera angles, dance steps, voices, pacing or cuts of that style, even if they never say "skill" or "puppet". Also use it to edit or extend a film.json made with it.
---

# Desi horror puppet film

Turns a story, or a song, into a finished film: 3D puppets, sets, camera, lip movement, dance, voices, score, effects, subtitles, master.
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
**A song came with the request?** It is a dance reel: 9:16, song length. Do step 1, then follow `references/dance.md` instead of steps 2–4.
**A long film (3 minutes or more)?** Agree on story and length first, build it in parts of about a minute, and show the first part before the rest.
Make a new story. If the user points to an existing film, copy its *style*, not its plot, names or lines.

### 1. Set up (once per project)
```bash
bash <skill>/scripts/setup.sh my-film
```

### 2. Story
Read `references/story.md`. Write the beat sheet (speaker | line | what we see | mood) and check that it has a rule, a test, a reversal and a
sting. For anything over 90 s, show the user the beat sheet before building.

### 3. film.json
Read `references/film_json.md` for the format and `references/camera.md` for shot choices. Read `references/look.md` and open its pictures
(`look_cast.jpg`, `look_places.jpg`, `look_sets.jpg`, `look_poses.jpg`) to choose characters and places. Copy the shape of `examples/do-awaazein/film.json`.
Cast by preset name (`{"preset":"noor"}`) and give the villain a disguise when the story allows it: a likeable face that turns on screen is this style's best moment.

Each beat is one spoken line (or a timed silence) with one to three shots. Every line has `sub` (Roman, on screen) **and** `say`
(the same words in Devanagari or Urdu script), because the free voices cannot read Roman letters.
Write long films in chunks of about 30 beats, then join them.

### 4. Voices and contact sheet
```bash
cd my-film && python3 <skill>/scripts/film.py sheet film.json
```
Makes the voices, times the film from them and writes `out/sheet.jpg`, one frame per shot (long films continue on `sheet-2.jpg` …). **Open the sheet and look at every frame**: cut-off heads,
a hidden face, an empty frame, two near-identical neighbours, a subtitle over the mouth. Fix `film.json` and repeat; a sheet costs a minute or two, a full render much more.

### 5. Build
```bash
python3 <skill>/scripts/film.py all film.json
```
On 4 CPU cores one minute of film (24 fps, one or two people in the picture) takes about 15 minutes at 720p and 20 at 1080p (`--workers 4`); a dance with seven people about
twice as long. So a 4-minute film at 1080p is well over an hour: say this before you start.
Run it in the background and tell the user. An interrupted render continues where it stopped, and after an edit only the parts that changed are made again,
so fixing one shot in a long film takes a minute or two. Draft: `--scale 0.5`. Steps can run alone: `voices timeline sheet sound render mux qa`.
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
| `references/look.md` | casting, final forms, costumes, places, props, light, painted faces |
| `references/dance.md` | there is a song, or anybody dances |
| `references/sound.md` | voices, moods, effects, mix |
| `references/ai_upgrade.md` | the user wants more realism or has credits |

## Extending the engine
New character: a copy of an entry in `engine/cast.json` with other values. New dance: `engine/dances.json`, or `dances` in the film.
New set: add a function to `SETS` in `engine/sets.js` (wall at z −1.7, acting area at the origin, return lights). New prop: `PROPS` in the same file.
New pose: `POSES` in `engine/puppet.js`. New effect: `SFX` in `scripts/synth.py`. Check each with a one-shot `film.json` and `film.py sheet`.

## What users of this style asked for
Learned from many rounds of feedback, so start here instead of finding it again:
- Not a cartoon, and not photoreal either: doll faces with real cloth, hair and stone. Smooth shiny surfaces read as "plastic"; use `old` clothes and the scanned places.
- The chudail is frightening **and** feminine: long hair, jewellery, nails, graceful hands, a covered dress.
- Background people are characters, not furniture. They dance the same steps, react, and look as good as the lead; check the men as carefully as the women.
- A new place and a new dress for every new film.

## If something fails
| message | fix |
|---|---|
| `three not found` | run `setup.sh` on the project folder and start commands from there |
| `need "say" in Devanagari` | add the line in Devanagari or Urdu script |
| `unknown set/pose/prop/move/dance` | the message lists the valid names |
| `camera looks at "x" who is not in the shot` | add x to the shot's `cast`, or aim at `[x,y,z]` |
| voice download blocked | allow huggingface.co, or supply `voice/<id>.mp3` files |
| first picture takes 10–25 s | normal: the scanned materials load once per process |
| faces too orange | the `grade` in look.md, Places |
| picture too dark or flat | raise `exposure` a little, or `light.face` on that shot |
