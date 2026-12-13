# movie-clip-shorts - a free Claude Code skill by methodmaxxer

Makes vertical 1080x1920 movie-fact Shorts: your profile on top, a yellow headline, a caption with a
true behind-the-scenes fact, and a 5-second mini-edit of the original movie scene with the trending song.
There's also a reaction layout (your own green-screen cam), and it can copy any other channel's layout from a link.

## Install
1. Unzip. You get a folder called `movie-clip-shorts`.
2. Move that folder into your Claude skills folder:
   - Windows: `C:\Users\<you>\.claude\skills\movie-clip-shorts`
   - Mac / Linux: `~/.claude/skills/movie-clip-shorts`
3. Open Claude Code (the app or the terminal) and say: **"make a movie short"**.

## First run
Claude checks your tools first (`scripts/setup_check.py`). If ffmpeg, yt-dlp or the Python packages are
missing, it tells you what each one is for and asks before installing the same ones methodmaxxer uses.
Nothing gets installed without your yes. Then it asks a few setup questions, one at a time: your channel
(picture, name, @handle), style, music, length. Your answers are saved in `profile.json`, and you can
change any of them later.

Needs Python 3.10+ (3.12 recommended). Any Windows, Mac or Linux PC works, no GPU needed.

## It gets better the more you use it
- Every channel you give it is saved, and it can study the on-video captions of any viral channel
  ("study the captions of <channel link>").
- It reads your own channel's views and captions by itself, finds what your best Shorts do differently,
  and writes that down as lessons for the next Shorts. It never asks you how a Short did.
- Anything you tell it ("shorter captions", "that comment was perfect") is remembered too.
All of this stays on your PC in the skill's `memory` folder.

## More skills and help
Join the community: https://www.skool.com/shorts-method-5082/about

## Licence
Code and docs: MIT, (c) 2026 methodmaxxer (see `LICENSE`). Fonts and emoji have their own free licences
(see `THIRD_PARTY_NOTICES.md`). Movie clips and songs belong to their owners, and you're responsible for
how you use them.
