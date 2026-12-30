# Optional paid upgrades

The bundled engine finishes a film for free. These add realism where it shows most. Work down the list: the first items give the most for the least money.
Always read the live balance first, quote the cost, and wait for a yes before spending. Tool names and prices change, so list models and voices at the time instead of trusting this page.

## 1. Voices (biggest gain per rupee)
ElevenLabs connector, if present:
1. `account_get_usage` for the remaining characters. Need: all `say` text added up; about 5–6k characters for 8 minutes, 500 for 40 s.
2. `creative_list_voices` with language hi or ur. Cast by role: narrator calm and close, girl fearful, mother soft and older, witch low and raspy, man loud. Four to seven voices.
3. Generate one file per beat with the newest expressive model, using a few inline tags such as [whispering], [trembling], [laughs softly].
4. Save as `voice/<beat id>.mp3`, run `film.py timeline`, then `sheet`, because the timing has changed.

## 2. Faces
One generated portrait per character through `faceTex` (steps in look.md). Prompt:
> front-facing portrait of an invented South Asian village woman, 19, neutral closed mouth, eyes open, hair pulled back under a black cap, even soft light, matte skin, plain background, no jewellery, passport framing

For the witch: "cracked ash-blue skin, sunken black eye sockets". Generate a crying or bruised variant only if a scene needs it and add it as a second cast entry.

## 3. AI video shots instead of the engine
For photoreal cloth and acting. This is the expensive route: the reference needs about 260 shots of about 2 s.
- Make a character sheet per person (front, three-quarter, side, full body, feet, plain grey background) and one wide plate per set. Reuse those same images as references in every request; that is what keeps faces and costumes stable.
- Style line to append to every prompt:
> 3D-rendered South Asian village horror, doll-like people in padded quilted cloth costumes, realistic face like a mask set in a tight padded cap, dupatta with striped trim, single warm lantern against cold teal shadow, rain, very dark, heavy vignette, 35 mm, slow push-in with slight dutch roll
- Still first (cheap), then image-to-video with that still as the first frame. Prompt only the motion: camera move, one gesture, one expression.
- Models have minimum clip lengths, so make one 4–5 s take and cut two shots from it.
- Use `out/sheet.jpg` stills from the engine as composition guides, and the engine's `timeline.json` as the edit list: every clip is trimmed to `t1 − t0`.
- Do not ask the model for subtitles or music; add those from `out/work/mix.wav` and the engine's subtitle style.
- Test one 5-shot scene and show it before buying the rest.

With Higgsfield: `get_memory`, `balance`, `models_explore`, `/character-sheet` preset, `elements_create` for saved characters, `generate_image_batch`, `estimate_video_cost`, `generate_video_batch`, `jobs_wait`.
Kling and other video connectors follow the same still → motion pattern.

## 4. Real music and effects
`music.mp3` and `sfx/<name>.wav` beside `film.json`. Use only audio you have a licence for, or you risk a claim on the upload.
