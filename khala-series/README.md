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

`run.py` makes voices, sound, every shot and `trial/out/film.mp4`. Run the same command again to continue after a stop. `--only 3 7` renders single shots, `--join` only joins.

## Episode 1

The voices and most sounds were made with ElevenLabs and are not in this repository (`ep1/voice/*.wav`, `ep1/sfx/*.wav`; put them back from the audio ZIP before you render).

```bash
cd work/ep1 && python3 gen.py && cd ..
venv/bin/python run.py ep1/film.json ep1/out --size 1280x720 --spp 2 --jobs 2 --threads 2
```

`ep1/one.sh NAME ID…` shows quick previews of single shots, `ep1/blpv.py SHOT…` one real Blender picture per shot, `ep1/clip.py OUT SHOT` the finished pictures of a rendered shot.

## How it saves time

`plan.py` reads in the 3D data which frames lie evenly between two others. Blender renders only the rest, `mid.py` makes the frames between from the motion of the picture, and
frames where something is too fast (the chain, a quick hand) are rendered after all. Checked against 399 frames of a finished film: 64 % had to be rendered in a film with a lot of action, 30 % in calm shots.

A beat whose id contains `wet` gets dripping hems and a puddle that mirrors light.
