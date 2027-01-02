# Khala Aa Gayi

Five-episode horror series with cloth puppets, rendered in Blender. The same nine looks (eight people, Khala has two faces) are used in every episode.

- `script.md`: all five episodes
- `cast/cast.py`: the characters. Copy these entries into every episode, do not change them between episodes
- `engine/`: files that replace or extend the engine of the `desi-horror-puppet-film` skill (long hair, plait, comb, padded cap, crooked teeth, pin-light eyes, new wall portrait)
- `blender/`: export of the 3D data, Blender render, colour, joining
- `scripts/film.py`: the skill's film script with this series' sound beds, music cue and paper cards
- `trial/make.py`: a trial of three short moments
- `ep1/`: Episode 1, "Khala Aa Gayi". `gen.py` writes `film.json` (311 shots, 10 minutes), `script.py` has every line, `mksfx.py` and `vfx.py` finish the sounds and voices
- `pictures/`: character sheet and four scenes

## Make a film

```bash
bash setup.sh                 # once; creates work/
cd work/trial && python3 make.py && cd ..
venv/bin/python run.py trial/film.json trial/out --spp 6
```

`run.py` makes voices, sound, every shot and `trial/out/film.mp4`. Run the same command again to continue after a stop. `--only 3 7` renders single shots, `--join` only joins. For a long film `parts.py OUT` joins in parts: after a change only the parts with new shots are made again. `gain` in the film file gives a scene more or less light in this last step.

## Episode 1

The voices and most sounds were made with ElevenLabs and are not in this repository (`ep1/voice/*.wav`, `ep1/sfx/*.wav`; put them back from the audio ZIP before you render).

```bash
cd work/ep1 && python3 gen.py && cd ..
venv/bin/python run.py ep1/film.json ep1/out --size 1280x720 --spp 2 --jobs 2 --threads 2
```

`ep1/one.sh NAME ID…` shows quick previews of single shots, `ep1/blpv.py SHOT…` one real Blender picture per shot, `ep1/clip.py OUT SHOT` the finished pictures of a rendered shot, `ep1/scene.py OUT.mp4 FIRST LAST` a run of shots with sound, `ep1/many.py OUT.jpg FIRST LAST` one picture of every shot, `ep1/wait.py FIRST LAST` waits until these shots are rendered. `ep1/speck.py` looks in every frame that was made between two others for torn places (lips, blinking eyes, sleeves in front of a wall), `ep1/speckpic.py` shows them large and `ep1/redo.py` lets Blender render just these frames. `ep1/flick.py FILM` looks for single frames that jump out of the joined film, and `ep1/deliver.sh` makes the files to send (1080p and a small 720p for the phone) and measures length, loudness and black pictures.

## The episode as 9:16 parts

`bash ep1/insta.sh` makes ten upright parts (1080x1920, 50 to 80 seconds) with large subtitles, a part label, a card for the next part and a cover picture each.

`ep1/heads.cjs` writes down where every head and hand is in each frame, `ep1/vpath.py` lets a 9:16 window follow the person who speaks, and `ep1/vfix.json` holds the corrections by hand (`"shot": x`, `"shot": [from, to]`, 0 to 1). Shots that need the whole width (door, table, house, photo, Khala with her chain) have their own camera in `ep1/vcam.py` and are rendered again in Blender as upright pictures; `ep1/vtest.sh SHOT:FRAME` shows one of them. `ep1/vert.py` makes the picture (`ep1/vpiece.sh K FRAME` only the start of a part again), `ep1/vsound.py K --join` the sound of a part and the finished file, `ep1/vcover.py K:FRAME` a cover. To check: `ep1/vsheet.py OUT.jpg SHOT...` (the windows, after `ep1/vthumb.py`), `ep1/vlook.py K` (pictures of a finished part), `ep1/vcheck.py K` (size, length, loudness, black pictures).

The same film also comes as five longer parts (1:01, 2:09, 2:43, 2:07, 2:30) in `ep1/v/long`: `ep1/vlong.py` copies the finished short parts and makes only the joints, labels and end cards again. `PLAN=long` in front of `vsound.py`, `vcheck.py`, `vlook.py`, `vcover.py` and `vert.py` works on these parts.

## YouTube thumbnails

Three 16:9 pictures (1920x1080) with their own scenes, not pictures out of the film. `ep1/yscene.py` holds the scenes, `ep1/ydraw.sh RES SPP SHOT...` draws quick drafts, `ep1/yfinal.sh SHOT SPP THREADS` the full size, `ep1/ythumb.py [--draft] [1|2|3]` adds colour and letters. The corner at the bottom right stays free for the length YouTube writes there.

## The characters of the reference video

`"orig": true` on a cast entry gives the clothes of the reference video: stuffed cap, striped dupatta, gold cords, thick scarf, hair in strips, blue rolled turban for the man, straw hair and ring eyes for Khala (`engine/orig.js`). `reference/sheet.py` holds the six entries (red, green, purple, yellow, man, Khala) and a test film with near and whole pictures.

The faces come out of the video itself and are not in this repository. To make them again, put the video as `ref.mp4` into an empty folder and run there, in this order:

1. `find.py` and `pick.py`: find every face and sort them by the colour of the clothes
2. `fuse.py NAME`: lay many frames of one person over each other on one face mesh
3. `enh.py STRENGTH NAME` (needs image model weights in `AI_MODELS`): only the fine pores are used, because the model changes the face. For the man, who is 50 pixels high in the video, the shapes are used as well, after `man.py`
4. `own.py NAME` from the work folder with `REF=folder`: even light, lids, skin to the edge, moving mesh in `web/engine/faces/`

`cmp.py` puts a frame of the video beside the new picture.

## Episode 1 with the characters of the reference video

`bash naya.sh` (after `setup.sh`) makes the folder `work/rl`: the same episode, sound and story, with the people of the reference video and its way of moving.

- `naya/ep1/new.py` turns the episode into the new film: who wears what (`naya/cast/cast.py`), light for every place, 30 pictures a second, hard cuts
- `engine/life.js` is the movement: heads that never stand still, a push with every stressed syllable, eyes that jump, blinks, brows, a camera that floats. The amounts are measured in the reference video (`naya/movement/`: head turn and nod in degrees a second, jaw, gaze, blinks)
- `naya/ep1/blpv.py SHOT...` makes one small picture per shot, `naya/ep1/sheet.py` puts them on one sheet, `naya/oldnew.py` shows old and new side by side
- `naya/cast/ph.py` and `naya/photo.py` make the family photographs on the walls again

Here `smart.py`, `mid.py` and `exact.py` are newer than in the main folder: coarse cloth gets more points, so an edge of a dupatta that goes behind the cap stays whole in the frames between, and those frames are as sharp as their neighbours.

## How it saves time

`plan.py` reads in the 3D data which frames lie evenly between two others and Blender renders the rest. `mid.py` makes the frames between from the motion of the picture. `exact.py` then looks up in the 3D data
where the chain, the hands and the faces have to be: a frame where one of them is missing is made again from the true 3D movement, and if that is not good enough either, Blender renders it after all.
Flying hair is rendered at least every second frame. `bl.py` uses white-noise sampling (`TABULATED_SOBOL`): with Blender's default pattern the denoiser draws worm-like marks on walls at 2 samples.

A beat whose id contains `wet` gets dripping hems and a puddle that mirrors light.
