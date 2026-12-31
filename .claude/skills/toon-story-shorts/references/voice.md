# Voice

The build reads real audio and moves scenes, captions, mouths and effects to match, so any voice works and nothing needs re-timing by hand. Word times are worked out from the pauses and syllables in each clip, or taken exactly from a words file.

## Two ways to supply it

**One file per scene (best sync, easy fixes).** Name each file after its scene id and point to the folder:
```json
"voice": { "dir": "voice" }
```
The build expects `voice/s01.mp3`, `voice/s02.mp3` … (paths are relative to `story.json`). Silence at each end is trimmed. To redo a line, replace one file.

**One recording for everything (best flow, or the user's own voice).**
```json
"voice": { "file": "narration.mp3", "words": "words.json" }
```
`words` is optional and holds word timings, `[{"w":"hero","s":0.42,"e":0.71}, …]`; `word/start/end` and `text/start/end` also work, so most transcription output drops straight in. Without it, words are spread across the detected speech, which is close but not exact.

## Getting the lines

```bash
node scripts/voice.js story.json --list      # scene id, text, total characters
```
It prints `speak` where present, else `say`.

- **A speech tool or connector in this session** (ElevenLabs or similar): choose a warm storyteller voice in the right language, make one take per scene, and save each as `<scene id>.mp3`. Compare the character count with the remaining credits first. If it would use up most of what is left, ask before spending it.
- **Free and offline (Piper):**
  ```bash
  pip install piper-tts && python3 -m piper.download_voices hi_IN-pratham-medium
  node scripts/voice.js story.json --model hi_IN-pratham-medium.onnx -o voice --pace 0.95
  ```
  Clear but plainer than a paid voice. Each Piper voice has its own licence in its MODEL_CARD, and some forbid commercial use, so check it before the user monetises a video.
- **The user's own voice:** ask for one recording. Give them the `--list` lines to read.

Use a stock voice or the user's own. Do not imitate a real actor or a cartoon's voice artist.

## Direction

Calm, close and a little slower than normal conversation; drop the volume on the sad line instead of adding drama. If the pace feels rushed, raise `"gap"` (seconds between scenes, default 0.14) before slowing the voice.

## No voice

Leave `voice` out. Timing is estimated from the words at `wordsPerSecond` (2.75). Tell the user the video has captions and music but no narration.
