# Breakdown of the reference film

The numbers below were measured from an 8:34 Roman-Urdu horror short (398×224 upload, 30 fps, stereo). Use them as targets.
They describe the *craft* of the genre. Every new film needs its own plot, characters and lines: do not reuse the reference's
story (a girl with straight feet hidden among backward-footed witches).

Contents: 1 What it is · 2 Pacing · 3 Camera · 4 Cuts and transitions · 5 Look · 6 Characters · 7 Voices · 8 Sound · 9 Text on screen · 10 Story by the clock

Shot-by-shot data (266 rows: start, length, scene, move, zoom, roll): `reference_shots.csv`.

## 1. What it is
A real-time-style 3D film with doll-like villagers in padded cloth costumes, realistic faces set into the cloth like masks,
six small night sets, nonstop short dialogue, a push-in on almost every shot, and rain. It is not live action and not drawn 2D.

## 2. Pacing
| | measured |
|---|---|
| segments between cuts | 266 (about 261 true shots, the rest are lightning flashes inside a shot) |
| shot length | mean 1.85 s · median 1.67 · shortest tenth under 0.77 · longest tenth over 3.1 · max 5.8 |
| spoken lines | 231 lines, 1,054 words · median 4 words · max 12 |
| gap between lines | median 0.23 s · three quarters under 0.5 s |
| speech cover | about 460 of 514 s · longest wordless stretch 6.2 s (the climax) |
| delivery | 2.3–2.85 words per second, narration fastest |

Average shot by minute: 1.59 · 1.64 · **1.37** (chase) · 2.03 · 2.34 · 2.48 (confession) · 2.12 · **2.62** (reconciliation) · 2.01.
So the cutting rate is an emotional dial: fear about 1.4 s, love and guilt about 2.5 s.

There is no logo, title card or "hello friends". Second 0.0 is a close-up of feet and a whispered prayer; the threat is stated by second 7.

## 3. Camera
- 64% of shots push in, 15% pull out, 21% barely zoom. Only 7 of 266 shots are truly locked off.
- Speed: roughly 10% scale change per second. Eased, never a crash zoom, except on scares.
- Nearly every shot also rolls a little: median 2.7°, a quarter over 5.5°, a tenth over 9° (dutch tilt for wrongness).
- Sideways drift is tiny (about 2% of width).
- Framing pattern: face-on chest-up singles with the same wall behind; hands, feet, hems and objects as inserts (about a quarter
  of all shots); one two-shot wide per scene to re-establish; top-down for footprints; floor level for anything that crawls;
  upside-down for the witch in a doorway; tilt from face to feet for reveals.

## 4. Cuts and transitions
- Hard cuts only. No dissolves, no wipes, no fades between scenes.
- 21 lightning flashes (white-blue, 0.2–0.5 s decay) sit exactly on scares and turns, never as decoration.
- Lines run across two cuts: start on the speaker, land on the listener. The listener's reaction is usually the more useful shot.
- Cloth passing the lens hides a cut now and then.
- About 38% of low booms land within a few frames of a cut.

## 5. Look
Very dark: mean brightness 29–49 out of 255. One warm source (lantern, torch) against cold blue-teal shadow, heavy vignette, light grain.

| set | main colours |
|---|---|
| house | #0f0608 #40140c #782815 #163240 #a2542d |
| courtyard | #090b14 #152030 #254255 #514d57 #596475 |
| blue door | #0a284f #0b090d #321d1f #70311e #c99778 |
| bridge | #03142d #070c19 #192531 #1e424b |
| under the bridge | #080d16 #13202e #2d1c17 #62361f |
| flashback (warmer, darker, tighter vignette) | #0a0403 #290d07 #4f200f #723b1d |
| dawn | #272b2b #1b1a1a #3f3632 #694e42 |

Rain falls in most exteriors, and a lantern is visible in almost every frame, which keeps a bright anchor in a dark picture.

## 6. Characters
Each person owns one colour, so a hem or a sleeve identifies them in an insert: heroine deep red with an orange striped trim;
adoptive mother bottle green, milky blind eyes, nose ring; witch black with gold cuffs, cracked blue-grey skin, black eyes with a
pin of light; birth mother purple; sister mustard hood; village men blue and olive, with torches.
Shared: padded cap, thick bunched scarf, pleated skirt, ribbed gold cuffs, pale hands.
Acting is small: eyes and brows change, the head tilts, hands do one clear gesture per shot. Bodies rarely walk on camera;
travel is told through feet, footprints and a new background.

## 7. Voices
Approximate, because music plays underneath.

| role | pitch | delivery |
|---|---|---|
| narrator (heroine, thinking) | 188–212 Hz | close, calm, first person, past tense |
| heroine (speaking) | 232–277 Hz | frightened, breathy |
| adoptive mother | 174–196 Hz | slow, warm, never shouts |
| witch | about 147 Hz | raspy, half whispered, amused |
| birth mother | 168–214 Hz | firm, breaking later |
| sister | 254–316 Hz | young, urgent |
| village man | 148–164 Hz | loud |

## 8. Sound
- Programme loudness −14.2 LUFS, range only 2.9 LU, almost mono.
- Bed: drone around D, a thin high tone near D7, a heartbeat about every 1.1 s, rain. In tense scenes it sits only 2–3 dB under the voice.
- **The low end disappears for the whole confession (4:00–5:20) and returns with the witch at 5:30.** That absence makes the scene feel safe and the return feel dangerous.
- Effects: rain, thunder, water, chain, torch crackle, cloth, knocks, whooshes, low booms.

## 9. Text on screen
- Every line is subtitled in Roman Urdu: condensed heavy white type, soft black shadow, one line, centred at about 90% of the height, 3–4% tall, fades of about 0.1 s.
- Four time or place labels, top left: small white capitals, gold bar on the left, dark translucent strip ("12 SAAL PEHLE", "USSI RAAT").

## 10. Story by the clock
| time | job of the section |
|---|---|
| 0:00 | hook: a secret and what happens if it is found |
| 0:07 | the rule of this world, in three short lines |
| 0:15 | small clues that will matter later |
| 0:24 | the mistake that starts everything |
| 0:29 | set piece: the monster inspects, a hand signal saves them |
| 1:08 | first reversal, a warm one |
| 1:23 | threat with a deadline ("by morning") |
| 1:33 | plan and a mysterious object |
| 1:57 | escape |
| 2:12 | second reversal: the refuge accuses the protector |
| 2:40 | rescue set piece, heroine uses her weakness as bait |
| 3:33 | third reversal: the protector is guilty |
| 4:05 | flashback confession, slow and quiet |
| 5:15 | farewell |
| 5:30 | monster returns, the guilty one sacrifices herself |
| 6:38 | the crowd becomes the threat |
| 7:20 | emotional resolution, slowest cutting |
| 8:17 | dawn, calm, then one last line that turns everything |
