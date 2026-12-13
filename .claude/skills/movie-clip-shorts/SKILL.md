---
name: movie-clip-shorts
description: Make vertical 1080x1920 movie-fact Shorts in two proven layouts - the "fact card" (default) or a "reaction" layout with the creator's own green-screen reaction cam (or none) under a justified caption, the clip and a tweet-style comment - or copy ANY other channel's layout from a link (style_tool.py measures it into a style file). First run asks for the profile picture, name, style, cam, music (trending / own song / none), length and shots. Fact card - black background, the creator's round profile picture + name + verified badge + @handle at the top, a yellow ALL-CAPS condensed headline, a white 4-6 line caption that tells a wild behind-the-scenes / hidden-detail / in-story fact, and a 5-second mini-edit of 2-5 shots from the ORIGINAL movie underneath (hard cuts in story order, with the trending song the niche uses - the movie's own score removed so two songs never play at once). Finds the exact moment in the user's movie file (subtitle search, local Whisper, shot detection, contact sheets) or the official studio clip at top resolution, writes the headline and caption in the format of the most-viewed movie-fact Shorts, verifies the facts, renders and checks the MP4, and gives title + description. Use when the user wants a movie Short, a movie fact / "did you know" Short, a behind-the-scenes clip Short, a scene with a caption on top, or a reaction / JustSpoody-style Short with their own cam, wants to copy another channel's Shorts layout, or says "make a short about <movie scene>", "do 5 movie shorts", "set my profile picture for the movie shorts". It remembers every channel the user gives, studies the on-video captions of viral channels (caption_study.py), reads its own channel's views and captions by itself and turns what works, plus anything the user says, into lessons it follows next time (learn.py).
---

# Movie clip Shorts

One Short = one movie moment + one true, surprising fact about it, in a fixed layout:

```
 [avatar] Name ✓        <- the user's profile (profile.json)
          @handle
   YELLOW HEADLINE      <- 1-4 words, Anton, ALL CAPS
 white caption, 4-6     <- 23-40 words: setup -> specific detail -> kicker
 centred lines
 ███ movie shots ███    <- full width, cover-cropped, 5.0 s, 2-5 shots cut together + the song
 (black)                <- platform UI sits here
```

**Three styles** (job `"style"`):
- `"fact"` (default) - the layout above (reference: @Scroll-Spheres).
- `"reaction"` - the @JustSpoody look on pure black: the long caption JUSTIFIED on top, the clip in a box
  under it, a tweet-style comment section under the clip (the user's avatar, name, gold badge, @handle and
  a 1-2 line remark), and the user's own **green-screen reaction cam** at the bottom (keyed, sized and
  placed automatically, cut off by the frame edge). No headline. 60 fps. Same shots, song and sound rules.
  `"cam": "none"` = the same layout without a cam (the block is centred on the screen).
- `"custom"` - **any other channel's look**, copied from a link: see "Any other style" below. The layout
  lives in a style file (`styles/<name>/style.json`), the job points at it with `"style_file"`.

Layout numbers for both: `references/layout-spec.md`. Writing rules + top examples: `references/caption-guide.md`
(read it before writing any caption). Reference data: `references/reference_channel_shorts_by_views.json`.

Run every script with `py -3.12` (Windows) or `python3` (Mac/Linux). Needs ffmpeg + ffprobe on PATH, Pillow,
numpy; yt-dlp for online sources; scenedetect + opencv + faster-whisper for the finder tools. None of these
are bundled - step 00 checks for them and installs them with the user's OK.

## 00. Tools check - the very first time, before the setup questions

Run `py -3.12 scripts/setup_check.py` (installs nothing; on Mac/Linux `python3`). It prints every tool,
what this PC has, and the versions **methodmaxxer** (who made this skill) uses. If everything is there,
say so in one line and go on to step 0. If something is missing:
- Tell the user in plain words what is missing and what it is for (ffmpeg = cutting/rendering video,
  yt-dlp = downloading official clips and songs, Pillow/numpy = drawing the text and layout, finder tools =
  finding the scene in a movie file, audio-separator = keeping the movie's voices).
- Ask ONE question (AskUserQuestion, or plain chat): **"methodmaxxer uses these tools - install the same
  ones?"** Options: **Install everything (Recommended)** -> `setup_check.py --install all` /
  **Only the basics** -> `--install core` and `--install online` / **I'll install them myself** -> show the
  commands from the check and wait.
- Never install anything without that yes. After ffmpeg / yt-dlp are installed by winget/brew, a NEW
  terminal is needed before they're on PATH - re-run the check to confirm.
- The score splitter (`"audio": "no_music"`, ~150 MB + torch) is asked separately, only the first time a
  Short has a song: `py -3.12 scripts/split_sound.py --setup` (see 4b).
- No Python at all? Ask them to install Python 3.12 (python.org, or `winget install Python.Python.3.12`,
  tick "Add to PATH"), then restart.

## 0. First-run setup - ASK FIRST, before any topic, source or render

Read `profile.json`. If `"setup_done"` is not true (or the name is still "Your Channel" / the avatar is
empty), stop and walk the user through the questions below before doing anything else.

**How to ask - ONE question at a time, never a list:**
- Use the **AskUserQuestion** tool with **exactly one question per call**: a short question, 2-4 clickable
  options, each with a one-line description. The tool always adds an "Other" box where the user types their
  own answer - never add an "Other" option yourself.
- **The recommended option (first, marked "(Recommended)") is the answer that makes the Short come out
  right first time - NEVER "Skip".** Skip is always the LAST option, only for people who really don't want
  to answer. The profile (picture, name, handle) matters most: get it before the first render, so nothing
  has to be rendered twice with a placeholder.
- Wait for the answer, save it, then ask the next question. Leave out questions that no longer apply
  (no cam question if the style has no cam) and ones
  the user already answered in the chat.
- If the AskUserQuestion tool isn't available (other apps), do the same in plain chat: one short question
  per message with numbered options (recommended first) + "or type your own", then wait.
- Never dump all the questions in one message, and never insist - a skipped answer uses the fallback.

The questions, in this order (options listed with the recommended one first):

1. **Your channel** - "What's your YouTube channel? I'll take your profile picture, name and @handle from it."
   - **Paste my channel link (Recommended)** - they type the link in "Other"; then run
     `py -3.12 scripts/profile_tool.py from-channel <link>` (picture 900 px + name + handle in one go,
     saved to profile.json), and show the result in one line.
   - **I'll give the picture and name myself** - then ask, one at a time: the picture's file path (typed),
     then "Name @handle" (typed).
   - **Skip for now** - grey placeholder avatar and "Your Channel"; remind them the header will be wrong.
   Only ever use the user's OWN channel here.
2. **Verified badge** next to the name?
   - **Yes (Recommended)** - the formats' top Shorts all show it.  - **No**.
3. **Style** - "Which look should your Shorts have?"
   - **Scroll-Spheres fact card (Recommended)** - profile on top, yellow headline, caption, clip.
   - **JustSpoody reaction** - justified caption, clip, comment, your reaction cam at the bottom.
   - **Copy another channel** - they paste the channel or Short link in "Other" -> "Any other style".
   - **Pick per Short** - ask the style each time.
4. **Reaction cam** (only for a style with a cam):
   - **Use my green-screen takes (Recommended)** - they type the folder in "Other". Don't ask what each
     take shows: look yourself (grab a frame from the middle of each file with ffmpeg and view it) and note
     the gesture per file in profile.json `cam_notes`.
   - **I haven't recorded them yet** - explain how (green screen, 1080p+, camera still, face/mask and
     shoulders in frame, ~0.5 s neutral pose first, then one gesture held 6-8 s: hand to chin, looking up,
     pointing up, laughing, shocked; one file per gesture, no talking) and use no cam until they have them.
   - **No reaction** - the same layout without a cam.
5. **Music**:
   - **Trending song (Recommended)** - the song the style's reference channel uses (Scroll-Spheres /
     JustSpoody / the pasted link - no separate competitor question), their part, the drop on the payoff cut.
   - **My own song** - they type a file path or link in "Other"; its drop still lands on the payoff cut.
   - **No music** - only the movie's own sound.
6. **Length of a Short**:
   - **5 seconds (Recommended)** - the length tested here.  - **8-10 seconds**.  - **12-15 seconds**
     (the most-viewed Shorts in the niche run 9-17 s). Typed number in "Other".
7. **Shots**:
   - **Auto (Recommended)** - 2-5 shots, 0.5-3 s each, longest last.
   - **Fixed length** - they type e.g. "about 1 s each".
   - **One shot** - no cuts.
8. **Movie files**:
   - **Official clips online (Recommended)** - studio clips at top quality, nothing needed from them.
   - **I have my own copies** - they type the folder.
9. **Watermark** (fact style only): **On (Recommended)** - their name faint inside the clip. / **Off**.

When they're done, render one `--still` with their profile and show it before the first video.
Save every channel they named in setup with `learn.py channel add` (0c), and start `learn.py sync` in the background.

Then write the answers to `profile.json` (this skill folder) and set `"setup_done": true`:
```json
{"name": "Your Channel", "handle": "@yourchannel", "avatar": "C:/path/to/picture.png", "verified": true,
 "watermark": true, "style": "fact", "style_file": "", "cams": "", "duration": 5, "shots": "auto",
 "music": "trending", "own_song": "", "reference_channels": ["https://www.youtube.com/@Scroll-Spheres"],
 "competitors": [], "movies_dir": "", "setup_done": true}
```
- `style`: fact / reaction / custom / several. `style_file`: the custom style's file. `cams`: the takes
  folder, or "" for no reaction (a job's `"cam": "Handtomouth.mp4"` is looked up there).
- `shots`: "auto", a number of seconds per shot, or "one". Use it when picking `segments` (step 3).
- `music`: trending / own / none. `own_song`: the file (or link - download it once with
  `music_tools.py get <link>` into `music/`).
- Check the picture before saving: it opens, and it is at least 200 px (the renderer warns if small or very
  non-square - the face may be cut). Then render one `--still` and show it so they see their header.
- `style`, `duration` and `cams` are defaults: a job can still set its own.
- To change anything later ("change my profile picture", "use my own song", "no reaction"), just edit
  `profile.json`. Several channels: several profile files + `--profile other.json`.
- `avatar` empty = neutral grey placeholder; `watermark`: true = faint name inside the clip, a string = that
  text, false = none. Relative paths are relative to profile.json.
- Reaction takes are always the user's own recordings - never source a face cam from anywhere else.
- The renderer prints `! profile not set up` while setup isn't done - if you see it, go back and ask.

## 0b. Any other style - copy a channel's layout from a link

When the user pastes a channel or Short link as the style:
1. `py -3.12 scripts/style_tool.py study <channel or Short link> -o styles/<name> --n 5`
   Downloads their 5 most-viewed Shorts and measures them: the moving box (= where the clip sits), the
   still overlay bands above / below it (text, header, comment...) with their colours, background, fps,
   length. Writes `sheet.jpg` (3 moments of each Short), `frame_<id>.png` (full size), `measure.json` and a
   starter `style.json`.
2. **Look at sheet.jpg and the full frames**, then finish `style.json` by hand. Elements:
   - `{"type": "text", "field": "headline" | "body" | "comment" | "top_text", "font": "<file in
     assets/fonts or full path>", "size": 52, "min_size": 42, "max_lines": 6, "color": "#ffffff",
     "x0": 60, "x1": 1020, "align": "center" | "left" | "right" | "justify", "y": 300,
     "anchor": "top" | "bottom" | "above_clip" | "below_clip", "gap": 26, "pitch": 1.25, "upper": false,
     "squeeze": 1.0, "stroke": 0, "stroke_color": "#000000"}` - one per text block. `squeeze` < 1 makes
     a font narrower (match condensed fonts), `stroke` = outline width for outlined captions.
   - `{"type": "profile", "x": 60, "y": 150, "center": false, "avatar": 100, "name_size": 40,
     "handle_size": 30, "name_font": ..., "handle_font": ..., "name_color": ..., "handle_color": ...,
     "badge": "white" | "gold" | "none", "show_handle": true}` - the user's own avatar/name/handle.
   - `{"type": "cam", "head_top": 1600, "head_w": 175, "x": 0}` - where the reaction cam goes.
   - `{"type": "box", "x0":.., "y0":.., "x1":.., "y1":.., "radius": 30, "color": "#1a1a1a"}` - panels.
   - Top level: `"background"` (hex colour, or an image file next to style.json), `"clip"` {x, y, w, h},
     `"fps"` (their upload rate: 30 or 60), `"watermark"`.
   Delete bands that are the platform UI or the channel's own logo. Match their fonts with the closest
   free font (Google Fonts, OFL) - drop new font files into `assets/fonts` and add the licence.
3. Render the job with `"style": "custom", "style_file": "styles/<name>/style.json"` and `--still`, put it
   side by side with their frame and fix sizes/positions until it matches. Then render the video.
4. Write what the style's text should be like (headline? long caption? comment voice?) into the style's
   `"_notes"` and follow it when writing (step 4). Never copy their logo, avatar, name or text.
   `styles/example-factcard/style.json` is a finished worked example.

## 0c. The skill's memory - it learns from every Short (ALWAYS)

`memory/` (in this skill folder, the user's own data) holds the channels they gave, everything they said
about their Shorts, the rules learned from it, every rendered Short and how it did. `scripts/learn.py`.

**Read it first.** Before step 1 of every new Short (or batch): `py -3.12 scripts/learn.py brief`.
Follow its LESSONS - they beat every default in this file and in caption-guide.md. Use RECENT FEEDBACK
and YOUR CHANNEL - WHAT WORKS (write like their winners, not like their flops). Do what TO DO says
yourself, without asking (e.g. start `learn.py sync` in the background when it is due).

**Save every channel the user names** - in setup, in a request, a link pasted in passing, a list file:
`learn.py channel add <link> --role reference|competitor|style|own|inspiration|music --note "<why>"`.
Studying a style (`style_tool.py`) or captions (`caption_study.py`) saves it by itself.
New competitor / reference channel -> offer to study its captions (0d) once.

**Save every piece of feedback, word for word, the moment it comes** - also when it's buried in a request
("make another, but shorter text this time" = feedback on the caption length):
`learn.py feedback "<their words>" --area caption|headline|comment|topic|fact|cuts|music|sound|layout|cam|source|title|process --short <n>`
Then, if it is something to do differently next time, turn it into ONE short general rule:
`learn.py lesson add "<rule>" --area <area> --why "<their words, short>"`. A rule, not a story: "Captions
max 30 words", "No 'The fact that' openers", "Comment = a joke, not a second fact". If a new rule
contradicts an old one, drop the old one (`lesson drop <n>`) - the newest word of the user wins.
Praise is feedback too: "this one is perfect" -> save it, and note WHAT made it good as a lesson
("Short #7's comment style (a one-line roast of the character) = the target").

**Every render is logged by itself** (make_short.py -> `memory/shorts.jsonl`).

**Their own channel's performance, measured by the skill - never asked:** `py -3.12 scripts/learn.py sync`
(run it in the background when `brief` says it's due, ~1 min per 10 new Shorts) reads the user's own
channel (profile.json `channel_url`): every Short's views + the on-video text (OCR, same as 0d; known
Shorts are not downloaded again), ties them to the logged Shorts, and `brief` then shows what their best
Shorts did differently from their weakest (caption length, headline, openers, emoji, comment...) and
their top and bottom captions. When a difference is clear (several Shorts, not one lucky hit), save it
as a lesson (`--area caption`, `--why "own channel: top quarter ..."`).

## 0d. Study the captions of viral channels

`py -3.12 scripts/caption_study.py study <channel link> --n 50` reads the ON-VIDEO text (the caption on
top, the headline, the one comment under the clip - not the comment section) of the channel's 50
most-viewed recent Shorts with OCR (~10-20 min per channel, run it in the background). Then:
1. LOOK at `memory/studies/<channel>/read_*.jpg` and fix OCR slips in `captions.json` if any matter.
2. `caption_study.py patterns` (numbers across all studied channels) and `caption_study.py show <channel>`
   (the captions, best first) -> read them like a writer: openers, length, the turn, the kicker, the comment's job.
3. Write what you learned into `references/caption-guide.md` (section "Learned from studied channels"),
   as patterns with 1-2 short example shapes - never copy a caption or a topic.
Study again every month or two: trends move.

## 1. Topic and fact

First `py -3.12 scripts/learn.py brief` (0c) - lessons, feedback and the user's best Shorts steer the topic too.

- From the user, or pitch 5 ideas using the winning topic types in `caption-guide.md`
  (behind-the-scenes/stunts/practical effects, "why that happens", skill moments, dark-humour, hidden details).
- **Verify every fact with a web search before writing it** (numbers, names, who did the stunt, budgets).
  Keep the source URL in the job file (`"fact_sources"`). If it can't be verified, don't claim it.
- Never copy a topic or caption from the reference channel.

## 2. Source - always the original film, best quality

In this order:
1. **The user's own movie file** (Blu-ray/4K remux, digital copy). Ask where their movie files are.
   4K HDR is fine - the renderer tone-maps HDR to SDR automatically.
2. **The official upload** (studio channel, Movieclips, Rotten Tomatoes, JoBlo, IGN...) at its top resolution:
   ```
   py -3.12 scripts/get_source.py search "dark knight joker pencil trick scene"
   py -3.12 scripts/get_source.py get <url> --section 0:40-1:10 -o sources
   ```
   `search` lists OFFICIAL channels first and marks re-uploads/edits as `skip?`.
   Good official sources: Movieclips, the studio's own channel (Warner Bros., Universal, Sony, Paramount,
   Lionsgate, A24...), Netflix / Still Watching Netflix, Prime Video, HBO/Max, Rotten Tomatoes, JoBlo, IGN.
   Their clips are 1080p (sometimes 4K) - the same picture as the film. If one scene has several official
   uploads, take the highest resolution. Trailers also work for new releases (often 4K).
   Never use someone else's Short, a fan edit, a reaction, or anything with burned-in text/watermarks.
   **No sign-in needed** with an up-to-date yt-dlp (tested Dec 2026, 1080p): `config.json` ->
   `"cookies_from_browser": ""`. If YouTube's bot check ("Sign in to confirm you're not a bot") comes back,
   don't work around it - ask the user whether yt-dlp may borrow a browser's YouTube sign-in
   (`"cookies_from_browser": "firefox"`; Chrome/Edge/Brave lock their cookies on Windows). Mention that a
   browser with a spare Google account is safer than the one their channel is signed in to.
   **No official upload of the scene?** About half of the reference channel's top 30 scenes have none
   (TV shows on streaming services, Blu-ray extras, older films). Then: (a) the user's own copy,
   (b) a public-domain film (archive.org) if it is one, (c) otherwise the highest-resolution clip upload
   from another channel - check it with `probe`, skip anything with burned-in text, logos or bars.
   The footage belongs to the studio either way; the copyright risk is the same.
   **"Only images are available" / "n challenge" errors** = YouTube changed its player: run
   `winget upgrade yt-dlp.yt-dlp` then `yt-dlp --update-to nightly`, and retry.
   **Netflix / Disney+ / Prime streams can't be used**: they're DRM-protected (screen captures come out
   black, ripping means breaking the protection). Use the service's official YouTube clips instead.
3. Below 1080p: warn the user and keep looking. The renderer warns when it has to upscale >1.6x.

## 3. Cut the 5 seconds - a small edit, not one clip

Follow the profile's `shots` choice: **auto** (the rules below), **a fixed length** (cut every shot to about
that many seconds, the last one may run longer for the payoff), or **one** (a single continuous shot, no
`segments`, just `start`). The Short's total length is the profile's `duration` unless the user asks.

```
py -3.12 scripts/clip_tools.py probe  movie.mkv                       # tracks, HDR, subtitle languages
py -3.12 scripts/clip_tools.py subs   movie.mkv "why so serious"      # quote -> timestamps (embedded or .srt)
py -3.12 scripts/clip_tools.py transcribe movie.mkv --from 1:02:00 --to 1:05:00 --words   # no subtitles
py -3.12 scripts/clip_tools.py sheet  movie.mkv --from 1:02:10 --to 1:02:40 --every 0.5  # LOOK at it
py -3.12 scripts/clip_tools.py shots  movie.mkv --from 1:02:10 --to 1:02:40           # cuts + 5 s windows
py -3.12 scripts/clip_tools.py peaks  movie.mkv --from 1:02:10 --to 1:02:40           # the bang/scream
```
The reference channel doesn't post one raw 5 s window: it **re-edits the scene**. Measured on its top Shorts
(Dec 2026): 3-15 shots per Short, shots 0.5-3 s, hard cuts, the shots in story order so the edit makes
sense on its own (setup -> action -> payoff), the longest shot last = the payoff the caption talks about.
Example (John Wick 2 reload, 11 s): gun close-up 1.9 s -> John fires in the doorway 3.0 s -> grabs the mag
& reloads 6.1 s. Only one top Short (a single continuous take) had no cut - use one shot only when the
fact IS the long take.

Rules (total default **5.0 s**, the user's choice; the shots add up to it):
- **2-5 shots** in a 5 s Short (more if the user wants a longer one): 0.7-1.5 s for the build-up shots,
  2-3 s for the payoff shot at the end. Each shot from a different camera angle / moment - never two
  pieces of the same shot back to back (that's a jump cut). The scene's own order, unless a reordered
  setup reads better.
- Every shot must earn its place: show who / where, the action, then exactly what the caption says.
  The payoff must be fully visible, not squeezed into the last 0.3 s.
- Shots can come from different parts of the film (or another official clip of it) when it tells the
  story better, e.g. a close-up of the gun from earlier, then the reload.
- Don't cut in the middle of a word when a line matters (check `transcribe --words`).
- Use `shots` to get the cut points, `sheet --every 0.4` to LOOK at every moment, then pick the shots.
  Check the subject survives the crop in every shot (per-shot `focus_x`).

## 4. Write the text

Follow the LESSONS from `learn.py brief` first, then `references/caption-guide.md` (including "Learned from
studied channels"). In short:
- **What wins most** (400 top Shorts studied): the genuine, unscripted reaction (written as "was supposed
  to ... but ..."), then a hidden detail, a hard number with a consequence, the real life behind the role,
  a mistake kept in the film. Movie or big name in the first 5 words. Never end on an engagement question.
- **Headline**: 1-4 words (2 is best), a label or verdict (SINGLE TAKE, ALL PRACTICAL, PURE DEDICATION,
  NOT INVINCIBLE). Write 5 candidates and pick with the checklist in `caption-guide.md` (all 39 headlines
  of the top 48 Shorts are listed there) - it must name what the viewer is about to SEE; nothing vague.
- **Body**: 23-40 words. Setup (movie/actor/situation) -> the specific detail with numbers/names -> short
  casual kicker. "&" is fine. Optional 💀 glued to the end for dark-funny ones. No hashtags.
- **Title** (YouTube): `<Hook In Title Case> - <Movie> (<Year>)`, 40-70 chars.
- **Description**: 1-2 lines + `#shorts #movies #<movie>` (3-5 tags).
- **Reaction style** has no headline. The caption (job `body`, or `top_text`) is the same fact text,
  5-6 lines on top. Plus `comment`: the creator's remark under the clip, 1-2 lines (8-18 words), casual -
  best when it points at something in the clip to rewatch (a background actor breaking, a straight face,
  a tiny detail), else a roast/reframe of the fact; never repeats the caption, no unchecked new facts. Reference examples of the pattern: "That one stare shook him so much he actually converted after
  filming. Zero acting in that reaction!", "Do my eyes fail me or did I just see ... ? 😱". An emoji at the
  end is fine.

## 4b. Music - one song, never two

Follow the profile's `music` choice: **trending** (below), **own** (use `own_song` as the job's `music`,
then still run `drops` + `music_drop` so its drop lands on the payoff cut), or **none** (leave `music`
out - only the movie's own sound, nothing removed).

The format's top Shorts have a song on top of the edit. By default use the original song the niche uses
(the monetized channels in the format do) rather than platform sound pickers or "safe" music. Music and
footage rights are the user's own responsibility - if they ask for a safer option, offer their own song or none. The one hard rule: **never two
songs at once** - if the movie clip has its own score, it goes. Pick the song like this:
1. **What does the reference / competitor channel use right now?**
   `py -3.12 scripts/music_tools.py sounds https://www.youtube.com/@Channel --top 15`
   ranks their newest Shorts by views and shows the sound YouTube credits. "Original Sound" means the
   creator mixed the song in themselves - then ask the user if they know the song, search candidates
   (`music_tools.py search "song artist"`, Topic channels = official audio, check every version:
   slowed / sped up / remix), download them and confirm by ear-print:
   `py -3.12 scripts/music_tools.py match <short url or file> song1.m4a song2.m4a ...`
   MATCH (~0.2+ vs ~0.04 for wrong songs) also tells which second of the song they used -> `music_start`.
2. **Use the same song if it fits the clip's mood.** If no song fits or nothing could be identified,
   **ask the user which song to use**, and suggest they look at what trending songs successful
   competitor channels in the niche use right now (`sounds` on 2-3 competitors; a song that shows up
   across several of their best recent Shorts is the safe pick).
3. Download it: `py -3.12 scripts/music_tools.py get <url> -o music --name "Artist - Title (Version)"`
   Songs live in `./music` next to the jobs and are never shipped inside the skill.
4. **Use the RIGHT PART of the song** - the part the trend uses, not just any part. Measure it:
   ```
   py -3.12 scripts/music_tools.py part music/Song.m4a --sound <the song's YouTube URL> --channel <reference> <competitors>
   ```
   It pulls the Shorts made with that sound (YouTube's "Shorts using this sound" page) plus the channels'
   newest Shorts, ear-prints the song in each, and prints where in the song each one starts and the
   **MOST-USED PART** (ranked by how many Shorts use it, views only break ties) -> `"music_start"`.
   One channel's single Short is not the trend: always check `--sound` too.
   Example (Dec 2026, 180db): 10 of 28 Shorts start it at 0.0 s (the viral part), the rest are spread
   out; the reference's John Wick Short used 72.2 s - the odd one out.
5. **The drop must hit inside the Short.** Most of these songs open with a build-up and then DROP;
   the Shorts start in the build-up so the drop lands during the video. A 5 s Short is shorter than the
   build-up (180db: the drop is 6.46 s in), so starting at the trend's start second means the drop never
   comes - wrong. Find the drops: `py -3.12 scripts/music_tools.py drops music/Song.m4a`
   (`part` also shows where the drop lands in every Short it checks). In the job:
   `"music": "music/Artist - Title.m4a"`, `"music_drop": 6.46` (or `"auto"`) - the renderer starts the
   song so **the drop lands exactly on the cut to the last (payoff) shot**; `"drop_at": 1.5` puts it
   somewhere else. `"music_start"` alone is only for songs with no drop. Check after the render:
   `music_tools.py drops out/short.mp4` should show the drop at the payoff cut.
6. What happens to the movie's own sound (`"audio"` in the job):
   - `"no_music"` (default when there is a song and the splitter is set up): the film soundtrack is split
     into speech / music / effects (BandIt Plus, Divide-and-Remaster model, `scripts/split_sound.py`) -
     the score is thrown away, **voices AND sound effects stay** (gunshots, punches, footsteps) under the
     song. One-time setup, with the user's OK (it downloads the MIT-licensed model code + 150 MB weights
     into ~/.cache/movie-clip-shorts): `py -3.12 scripts/split_sound.py --setup`.
     Not set up -> falls back to `"auto"` and says so. ~20 s per Short on CPU. Tested Dec 2026 on the
     John Wick museum fight: score -> music stem, gunshots + reload clicks -> effects. After a render
     with loud effects, `drops` can't see the drop any more (the shots fill the highs) - trust the
     printed `song: drop at ... lands ...` line instead.
   - `"auto"`: the renderer splits the movie sound into voices / the rest
     (audio-separator, Kim_Vocal_2 model, ~20 s on CPU). If someone SPEAKS (voice stem loud + Whisper hears
     words) it keeps only the voices, on top of the song; otherwise it drops the movie sound = song only.
     The run prints its choice: `movie sound: mute (voice stem -41 LUFS, heard: nothing) + song`.
   - `"voice"`: force voices only (score + effects removed) - for a line the caption quotes.
   - `"mute"`: song only - what the reference channel does on action scenes (its John Wick Short has
     no movie sound at all, checked with `match`).
   - `"original"`: the full movie sound + the song - only when the clip has NO music of its own.
   Levels are set automatically: song -15.5 leading / speech+effects -17.5 under it (`no_music`), voices -15 / song -20,
   full sound -15 / song -18, song alone -14; then a mastering pass after the limiter puts every Short at
   -14 LUFS with peaks under -2 dB (limiter at 0.75 so gunshots don't clip after AAC encoding).

Known (Dec 2026): the reference channel's recent hits use **Akuran - "180db_ [130] (Intro Slowed)"**
(https://youtu.be/-5-3k0Vgc1U), mixed in as Original Sound. Trend: start in the intro build-up (0.0 s,
10 of 28 Shorts; others start ~2 s in) with the **drop at 6.46 s** (more drops at 78.65 / 116.29 s) ->
for 5 s Shorts use `"music_drop": 6.46`. The original is Aphex Twin's "180db_ [130]"; Akuran's Topic
channel also has Super Slowed / Mega Slowed / Sped Up versions - match the version too.

## 5. Render and check

`job.json` (next to the source or anywhere; paths are relative to the job file):
```json
{
  "source": "sources/The Dark Knight.mkv",
  "segments": [
    {"start": "01:23:40.100", "end": "01:23:41.200"},
    {"start": "01:23:42.000", "end": "01:23:42.900", "focus_x": 0.35},
    {"start": "01:23:44.500", "end": "01:23:47.500"}
  ],
  "music": "music/Akuran - 180db_130 (Intro Slowed).m4a", "music_drop": 6.46,
  "headline": "SINGLE TAKE",
  "body": "A bad take here would have cost ...",
  "output": "out/single_take.mp4",
  "focus_x": 0.5, "focus_y": 0.5, "zoom": 1.0,
  "title": "...", "description": "...", "fact_sources": ["https://..."]
}
```
```
py -3.12 scripts/make_short.py job.json --still      # 1 PNG: layout + a real frame -> look at it
py -3.12 scripts/make_short.py job.json --overwrite  # the MP4 (~10 s to render)
```
- Reaction style keys: `"style": "reaction"`, `"comment": "..."`, `"cam": "cams/Handtomouth.mp4"`,
  `"cam_start": 1.2` (second in the take where the Short starts - land the gesture early),
  optional `cam_head_w` (175 px), `cam_head_top` (y 1600), `cam_x` (shift), `cam_similarity` (key, 0.15),
  `cam_fit_at` (second of the neutral pose used to measure the head, 0.3), `fps_out` (60).
  Pick the take by the mood: hand to chin = impressed / "huh", looking up = "wait, really?",
  pointing up = "fun fact / listen". Check the cam area at full size: no green edges.
- `segments`: the shots in play order (`start` + `end` or `duration`; optional per shot: `source`,
  `focus_x`, `focus_y`, `zoom`, `crop_bars`). Each shot is cut frame-exact with a 6 ms sound fade so cuts
  never click. Without `segments`, `start` + `duration` = one shot.
- `focus_x` / `focus_y` (0-1) move the crop when the subject isn't centred (a 2.39:1 film loses ~40% of
  its width). `zoom` > 1 punches in. Letterbox bars are detected and removed (`"crop_bars": false` to skip).
- The text auto-fits: long captions switch to the small header and smaller type, exactly like the
  reference does. If it warns "caption too long", cut words - don't fight the layout.
- Output: H.264 CRF 16, source frame rate, 1080x1920, AAC 192k, -14 LUFS (5.1 is downmixed with the
  dialogue centre kept). **Every source frame is kept** (timestamps are rebuilt; the fps filter is only
  used when shots come from sources with different frame rates) - web downloads have millisecond-rounded
  timestamps that made the old fps filter repeat/drop ~1 frame in 3 (choppy, "low FPS"). The report's
  `unique_frames` must be ~all of them (119/120); a warning prints when it isn't. The reference channel
  uploads 1080p60 but its motion is the film's 24 fps (repeated frames) - no interpolation needed.
- Letterbox bars are cropped evenly top and bottom even when a clip channel's logo sits inside a bar.
- The script writes `<out>.report.json` (`pass` must be true: 1080x1920, duration within 0.08 s,
  no decode errors, plus the shots, the movie-sound choice and the song) and `<out>.check_a/b/c.jpg` +
  `<out>.check_shot1..N.jpg` (middle of every shot) - **look at them** before delivering: does every shot
  read, does the edit tell the story? With a song: `music_tools.py match out.mp4 song.m4a` should say MATCH.

## 6. Deliver

The MP4, the title, the description, and the fact sources. Several Shorts: one job file each,
`out/01_*.mp4`, `out/02_*.mp4`...

## 7. After delivering - no questions

Never ask the user for feedback, a verdict or their views - the skill measures that itself (0c: `learn.py
sync` reads their channel). Just deliver. If they DO say something about a Short, save it (0c) and use it.

## Notes
- Never present the fact sources as anything they aren't.
- Voice separation (`auto` / `voice`) needs `py -3.12 -m pip install "audio-separator[cpu]" audioread`
  (model downloads once to ~/.cache/audio-separator-models). Without it use `"audio": "mute"`.
- Score removal with effects kept (`no_music`) needs `split_sound.py --setup` (see 4b); the model and
  code are ZFTurbo/Music-Source-Separation-Training (MIT) + BandIt Plus weights, loaded weights-only.
- Fonts: Anton (OFL), Inter / Inter Display (OFL), Source Sans 3 (OFL, reaction style), Fira Sans (OFL, spare), emoji: Twemoji (CC-BY 4.0) - licences in assets/ and THIRD_PARTY_NOTICES.md.
- Made by methodmaxxer (MIT licence, see LICENSE).
- Missing emoji are downloaded once from the Twemoji CDN and cached in assets/emoji.
