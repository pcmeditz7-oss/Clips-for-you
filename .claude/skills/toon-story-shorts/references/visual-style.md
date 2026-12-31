# The look, measured

Numbers come from frame-by-frame study of the reference format. The engine already applies them; use this page when something looks off or the user wants it changed.

| Element | What it does |
|---|---|
| Frame | 9:16, 30 fps, about 3.2 s per scene, 13–17 scenes in 45–55 s |
| Backgrounds | Painted once and held still. Only people, camera and props move. Boiling backgrounds make the text hard to read |
| Paper | Embossed watercolour grain over everything except captions, plus soft bloom and a strong warm vignette |
| Line | Brown ink, never black. Shapes wobble slightly, as if hand-cut |
| Depth | Blurred leaves or books at the bottom edge, moving a little faster than the set |
| Opening | Starts about 1.6× close and pulls out in one second under the title |
| Night | Purple walls, warm lamp pools. Not black |

**Rip (0.95 s).** A white zigzag crack appears near the centre about 0.35 s before the new line, holds for a tenth of a second, then the halves swing apart with white torn edges. The new scene is already alive underneath.

**Slide (0.74 s).** Old and new pictures sit side by side with torn edges and a small gap, and move together. It starts 0.42 s before the new line, so the picture lands as the voice does.

**Captions.** Two or three words in Anton capitals on a torn paper strip at 75.6% height, tilted up to 1.4°. The strip pops from .74 to full size in six frames. The word being spoken is red with a small pop. Captions ride above transitions and never move with the camera. The strip sits clear of the buttons that Reels and Shorts lay over the bottom of the screen.

**Title.** Yellow torn banner and red starburst, scene 1 only. It rips away with the scene.

**Sound.** Voice first at about -14 LUFS, music well underneath and ducked while someone speaks, a paper sound on every transition, and about a second of no music before the line that hurts.

## Changing it

- Softer paper: `"grain": 0.3`. Flat cartoon: `"grain": 0`.
- Channel colour: `highlight` and `titleColor`.
- Longer or calmer: `gap` 0.3, more `push`, fewer rips.
- Exact transition timing lives in `RIP` and `SLIDE` at the top of `engine/timeline.js`; drawing is in `engine/player.js`.
