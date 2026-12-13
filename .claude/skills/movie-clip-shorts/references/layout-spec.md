# Layout spec (measured pixel by pixel from the reference's top Shorts, 1080x1920)

Measured by drawing the playing video into a canvas and scanning rows for non-black pixels,
across 9 top Shorts. All numbers in 1080x1920 pixels.

| Element | Reference measurement | Skill default |
|---|---|---|
| Background | pure black #000000 | same |
| Header (avatar + name/handle) | big: y 168-294, avatar 126 px; small: y 180-270, avatar 90 px; centred as a group | big, shrinks to small when the text is long |
| Name | bold white sans, verified badge (white scalloped rosette, black tick) right after it | Inter Display Bold, size 0.40 x avatar |
| Handle | regular grey (176-183), under the name | Inter Display Regular, #B4B4B4 |
| Headline | Anton-style condensed, yellow (248-255, 240-247, 0), cap height 78-126, top at y 324-378, max width ~905 | Anton, #FFF000, cap 120 max, fit to 905 px |
| Headline -> body gap | 45-81 | 68 (tightens when long) |
| Body | white, centred, semi-bold/bold sans, glyph extent 42-60, line pitch 63-78, widest line 51-1026 | Inter Display Bold 56 -> 42, pitch 1.22-1.26 x size, wrap 970 |
| Clip box | full width 1080, top y 816-858, bottom y 1527-1542, cover-cropped | top = after the text (815-862), bottom 1535 |
| Below the clip | black (platform UI: title, channel, buttons) | same |
| Watermark | faint channel name bottom-left inside the clip | profile name, white 22% opacity |
| Text over the whole video | static, no animation, no word-by-word captions | same |
| Duration | top 14: 4.5-18.8 s (most 9-17 s) | 5.0 s (the user's choice), job `duration` changes it |
| Editing | 3-15 shots per Short, 0.5-3 s each, hard cuts in story order, longest shot last (only 1 of 7 measured had no cut) | 2-5 shots in 5 s via job `segments`, payoff shot 2-3 s last |
| Audio | original movie audio + a song mixed in ("Original Sound"; Dec 2026: Akuran - 180db_ [130] Intro Slowed) | one song only, the trend's part with its DROP landing on the payoff cut (180db: drop 6.46 s): movie score removed, speech + effects kept (no_music), mastered to -14 LUFS |

An older variant (Alien 3 Short) used a dark galaxy background with the card in the middle - not used.

# Style 2: "reaction" (`"style": "reaction"`, reference: youtube.com/@JustSpoody, measured Dec 2026)

Measured on 5 top Shorts (6.4-15.6 s, 1080x1920, 60 fps). Their galaxy background is replaced by pure
black (a cleaner look); their card is pure black too, so on black it simply disappears.

| Element | Reference measurement | Skill default |
|---|---|---|
| Background | animated galaxy, card = black rounded rect x 42-1038 | pure black |
| Caption (top) | white, semi-condensed humanist semibold (Myriad-like), JUSTIFIED x 80-1009, last line centred, glyph extent ~52, line pitch 77.5, 5-7 lines, block ends ~16 px above the clip | Source Sans 3 SemiBold 55 squeezed to 85 % width, pitch 77.5, bottom-aligned to the clip; smaller (52/49/46) past 6 lines |
| Clip box | x 42-1038 (996 wide), 586 tall, top y 721-751 | 996x586 at x 42, top 735 |
| Comment section (under the clip) | avatar ~110 px at x 74-189; bold white name (cap top +45 px under the clip), gold badge (217,184,68); grey #959595 @handle; 1-3 lines regular white ~42 px, pitch 52, left x 73 | avatar 108, Source Sans 3 Bold 38 / Regular 28 / Regular 42, same positions |
| Reaction cam | the creator (masked) on green screen, head ~170 px wide, head top y ~1580-1640, centred, cut by the bottom edge | `cam` file keyed automatically (key colour sampled from the corners), head measured on the neutral first frame and scaled to 175 px, head top y 1600 |
| Frame rate | 60 fps (film motion stays 24 fps) | 60 fps out, every film frame kept |
| No headline, no watermark | - | - |
