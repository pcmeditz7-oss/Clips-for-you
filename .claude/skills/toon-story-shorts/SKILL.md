---
name: toon-story-shorts
description: Makes finished vertical cartoon story videos (Reels, Shorts, TikTok) in a hand-painted paper style with moving characters, painted backgrounds, torn-paper rip and slide transitions, word-by-word red-highlight captions, music, sound effects and optional Hindi/Hinglish or English narration. Sixteen switchable worlds, each with its own original cast and backgrounds, cover Marvel-style and DC-style superheroes, shonen fighters, ninja, pirate, demon-hunter, monster-friend, mecha and magic-school anime, Doraemon-style cosy cartoons, Tom-and-Jerry-style chases, undersea, desi village, space, detective and fairy-tale stories. Use this skill whenever the user wants a cartoon short, animated story reel, anime or superhero story video, "Part 2" emotional cartoon explainer, faceless cartoon channel video, or names a cartoon, Marvel, DC or anime and asks for a video in that style, even if they never say "skill" or "animation".
---

# Toon Story Shorts

Turns a story idea into a finished 1080×1920 MP4. Everything is drawn by code (no image or video generator), so a character looks identical in every scene, text is always sharp, and changing one line of the story costs seconds.

You write one file, `story.json`. The engine does the drawing, camera, transitions, captions, music and mix.

## The cast rule

Every world has **its own original characters, names and places**. When someone names a franchise ("make one like Spider-Man", "Naruto wala"), use the world with the matching *feel* from the table below, with that world's own cast and a new plot. Do not redraw, rename-and-copy or rebuild the franchise's characters through `customCast`, and do not retell an episode. Two reasons: those characters belong to someone else, and channels built on them get claimed, demonetised or removed, while an original cast is something the user owns and can grow.

Say it once, plainly, then get on with it. For example: "I'll make this in the hidden-ninja world with Miro and Sayo, its own original characters, so the video is yours to post." If the user brings their **own** character, build it with `customCast` (see `references/characters.md`).

## Characters

**Choose any characters you like.** All 68 characters of the 16 worlds can appear in any scene, on any background: put a ninja in the superhero city, or a detective on the pirate ship. Mix them freely, use as many as the story needs, and add new ones the user has invented (`references/characters.md`). `node scripts/build.js --list` shows everyone.

## Pick the world

| User says something like | World | Cast and feel |
|---|---|---|
| Doraemon, Shin-chan, school and home life | `cozy-home` | Bittu and Ketlu the steam kettle; warm, small lies, big hugs |
| Marvel, Spider-Man, Avengers, Iron Man | `hero-metro` | Patang the kite hero, Gehra, Taari, Doctor Zung; bright, double life |
| DC, Batman, Gotham, vigilante | `night-city` | Kohra the fog-walker, Jugni, Raat Rani; dark, rain, moral choices |
| Dragon Ball, One Punch, tournament, power-up | `power-arena` | Kairo, rival Drav, Nani Vajra, Gorum; auras, training, last punch |
| Naruto, ninja, clan | `shadow-village` | Miro, Sayo, Sensei Golam, the Hollow Monk; bonds and shadows |
| One Piece, pirates, treasure | `sky-pirates` | Captain Tara, Bunk, Pilpil, Admiral Nimbra; crew and dreams |
| Demon Slayer, Jujutsu Kaisen, dark spirits | `lantern-hunters` | Akash, Sena, Baba Dhoop, Koyla; snow, loss, last flame |
| Pokémon, Digimon, pets and creatures | `critter-trail` | Nilo, Pattu, Jhilmil, Dholu, Vexa; trust and friendship |
| Gundam, Evangelion, Transformers, kaiju | `mecha-base` | Ira and BULBUL-9, Commander Rukmi, Kaal-Megh; scale and duty |
| Harry Potter, Little Witch, magic school | `magic-academy` | Zoya, Professor Pankh, Dabbu, Countess Syahi; living ink |
| Tom and Jerry, Oggy, Looney Tunes | `kitchen-chase` | Chef Chutney, Achaar, Constable Honk, Nani Mog; slapstick |
| SpongeBob, Nemo, under the sea | `coral-lane` | Phulla, Dheeru, Shankha Bai, Baron Andhera; silly and sweet |
| Chhota Bheem, Motu Patlu, village | `desi-gaon` | Mannu, Gauri, Pehelwan Dadu, Daaku Dhamaal; fun and clever |
| Star Wars, Ben 10, Rick and Morty, space | `star-courier` | Ziya, Dabba, Gulgul, Lord Shunya; planets and parcels |
| Detective Conan, Sherlock, Scooby-Doo | `mystery-lane` | Detective Mitti, Pandey, Surma, Mr. Dhuan; clues and twists |
| Disney princess, Frozen, Shrek, Ghibli forest | `royal-kingdom` | Princess Ilvira, Sir Jau, Dhuni, Queen Kaanta; thorn-magic |

Anything not listed: pick the nearest genre, not the nearest name. A scene can use another world's backgrounds with `"world"` on that scene. `node scripts/build.js --list` prints every cast id, role and set. Render `--sheet cast --world <id>` and look at it before writing, so you cast the right person in the right role (Nani Vajra is a tiny grandmother-master, not the bruiser).

## Workflow

Run commands from this skill's folder. Work in the user's project folder for `story.json`, voice files and output.

1. **Settle the brief.** World, idea, language, length (30–55 s is the sweet spot), channel handle. Take what the user gave and choose sensible defaults for the rest: Hinglish captions if they write Hindi or Hinglish, their language otherwise. Do not interrogate them.
2. **Write the script first**, one short sentence per scene. Read `references/story.md`; the hook, turn and last line matter more than any effect.
3. **Write `story.json`.** Read `references/story-format.md` for every field. The closest file in `examples/` is a good starting shape: `patang-kyun-gira` (hero, full length), `ketlu-ki-garmi` (emotional, home), `aakhri-ghoonsa` (fight).
4. **Make the voice** (`references/voice.md`). Timing follows the voice, so do this before fine-tuning. With no voice available the video still works with captions, music and estimated timing; tell the user it has no narration.
5. **Check, look, fix:**
   ```bash
   node scripts/build.js story.json --check                    # wrong names and cues, timing table
   node scripts/build.js story.json --stills -o stills.jpg     # one frame per scene: open it and look
   node scripts/build.js story.json --draft -o draft.mp4       # fast low-size render
   ```
   Look at the stills yourself. Check that faces are not covered by a hand, prop or another character, that people face each other when they talk, that nobody is cut off at the edge, and that the face matches the words.
6. **Render:** `node scripts/build.js story.json -o final.mp4`. Then check a few frames around two transitions and the audio level before handing it over.
7. **Deliver** the MP4, and say which world and voice were used. Offer the next part only if the story leaves a real question open.

Fix one scene without re-rendering everything: `--range 12-17 --draft`.

## Requirements

Node 18+, `ffmpeg`, and Playwright with Chromium (`npm i playwright && npx playwright install chromium`; set `CHROMIUM_PATH` to use an existing browser). Fonts are bundled. No API keys. Piper is optional, for the free voice.

## What makes it look right

The look comes from restraint, so keep these unless the user asks otherwise (`references/visual-style.md` has the measured numbers and the reasons):

- A new picture every 2.5–4 s. If a line runs longer, add beats or split it.
- `rip` for a jump in time, place or fortune (3–5 per video). `slide-left` for the next moment. `slide-up` for rising or falling. Using rips everywhere makes them mean nothing.
- One insert (a close-up of a letter, a test paper, a phone) roughly every fourth scene. It is where the story's proof lives.
- Something changes on the word that matters: put `beats`, `fx` and `shout` on a spoken word (`"at": "gira"`), not on guessed seconds.
- `"silence": true` on the scene with the most painful line. The music drops out just before it.
- One `shout`, one `punch` camera. More than that and the video starts yelling.

## Reference files

- `references/story-format.md` – every field, with allowed values. Read before writing a story.
- `references/story.md` – structure, Hinglish line writing, series and part numbers.
- `references/voice.md` – Piper, any TTS or the user's own recording, lip-sync and word timing.
- `references/visual-style.md` – measured timings of the format, and how to change the look.
- `references/characters.md` – the user's own characters, new sets, new worlds.
