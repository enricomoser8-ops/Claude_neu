# Shots: shot list, framing, checks

Course: lessons 13-15 and 18 (prompts 17-20, 22, 25). The studio's `quality-rules.md` wins over this file and
completes it: read it before writing shots.

## 0. The shot list (`videos/NN-name/plans.md`)
One line per shot: number, start and end (on the voice's words), the words heard, the place, who is in it, the
action and expressions, the type of shot and the camera move, sound effects. Then `shots.py` follows it shot by
shot (template: `kit/templates/shots_template.py`; each shot is a function, its start is a CUE = the word it starts
on). Read the list like a comic book before coding: is every shot interesting? Three shots in a row with the same
place and framing? Does the first shot hook?

## 1. Cutting
- **Opening in 2 shots**: shot 1 = a fly-over from a bit high that dives / moves fast towards the place of the story
  (just above the roofs if the town is dense, following the axis of a street); shot 2 = **in the same axis**, closer,
  one or more characters showing the rule in action, and we stay a little. Nothing in between. The first sentence is
  said in one breath to give the two shots time. Daylight, clear light, a clear subject.
- **"Except me"**: a fast push-in on the hero's face, from the front.
- Every shot shows an **ACTION with a character**, understandable without sound; never a symbol (an object alone on a
  shelf, a sign, an icon). "He must be looking for the best milk" → dad tasting milks in a dairy.
- **One shot per ≈ 1.2-1.8 s of voice**; no shot under 0.8 s (merge); first shot ≥ 1.7 s; an animation ends inside
  its shot.
- **Cuts offset 0.2-0.6 s from sentence starts** (sometimes before, sometimes after); camera and walks keep going
  through the cut (`no_stop_cut=True`).
- An object the voice names: visible, detailed, in close-up; never closed or blank when the voice talks about what's
  inside (a closed fridge).
- An important word said by a character: written comic-style next to their mouth (`FX.say`); a reward ("+$1") on screen
  ≥ 1.3 s.
- A rule shown in a wide shot: several people side by side, the effect appears on each one after the other.
- A character who appears (a ghost…): well inside the frame, next to the living one, at the same depth.
- Shots that always work: the hero walking with the camera tracking ahead and neighbours reacting; an orbit around a
  skill move; a camera travelling backwards in front of a character running towards it, with a landmark above them;
  a ball dribbled filmed from the front at ground level (camera 0.3 m high, 2.7 m ahead, 24 mm); a passer-by
  walking into a lamp post in the background; a name written wrong on a sign as a running gag.

## 2. Framing
- Subject from the front or three-quarter, face in frame, lit, and **above the subtitles (60 % of the height from
  the top)**: aim 0.4-0.6 m BELOW the face, camera higher than the target. Face + high sign: character close to the
  camera, 14-15 mm.
- Turn characters with `LR(position, camera)` (± 20° for a three-quarter), never a guessed angle. A walking
  character comes TOWARDS the camera. A crowd watching the hero: facing the camera ("team photo") or in an arc
  seen from the side.
- Two characters talking: side by side, three-quarter to the camera or in profile, camera in front of them (never
  behind a shoulder); 24 mm at ≥ 6 m.
- Adult in full: camera ≥ 3.5 m, 22-24 mm. Interior in vertical: ≤ 6 m from the subject. Kneeling kid in close-up:
  camera no higher than their head.
- Readable poses: a gesture is seen from the side or the front, never along the camera axis; kneeling: side only;
  sitting: three-quarter (from the front the soles become white rectangles). A held object: along the body rather
  than at arm's length in front of the face.
- **Nothing in front of the lens**: hide, for that shot only, whatever is near the camera AND on the line camera →
  subject (trees, lamp posts, flags, porch posts, bunting, light beams, garden objects) with `K.hide(…)`; extras
  never between the camera and the subject.
- **Camera never inside a wall**: compare its position with the walls of the place (the back row of houses, window
  sills). Wide street: camera on the sidewalk or the lawn, looking along the street, not in the middle of the road.
- Classroom: camera on the blackboard side. Corridor: the door on the side wall, the hero walks towards the camera.
- Fly-over: dense town to the horizon (parallel streets, packed forest, a landmark); towers only very far (≥ 1 km).
- Text in the image read the right way round (a decal seen from behind is mirrored) and fitting its width.

## 3. Light
- Night = CLEAR night, never a dark dusk.
- A fill light from the camera side in every shot with characters (`K.fill_light`), but it burns fast: night + low camera
  ≤ 250-300 W; close-up ≤ 150 W; never > 200 W less than 1 m from a face; backlight under party lights ≥ 900 W.
- A very lit place (party, hall): lower its lamps in tight shots (≈ 45 %). Glass + strong fill = burnt white: film
  it three-quarter. A lamp never between a window and an object outside: put it INSIDE the room.
- Light grounds (light grey, sky blue); no strong light aimed at a light floor in the foreground.

## 4. Sets
- Houses all different and furnished outside (fence, mailbox, shutters, window boxes, bikes); a poor area really
  run-down; a skyline far away.
- Interiors: see `look.md`; lights 300-700 W.
- A background ring (hills) at ≥ 230 m: never placed on a filming spot.
- Screen or board in a frame: the decal IN FRONT of the frame (≥ 5 cm). Gable decorations in front of the roof
  end. A sign's post BEHIND the sign. Nothing fixed under a porch roof.
- **Never two surfaces at the same height** (≥ 1-2 cm apart, or they flicker); never a fine texture on a huge floor
  (moiré).
- Laundry: sleeves hanging, a hood, flaps over the edge of the pile (otherwise it looks like books).
- Tall furniture (piano, shelves) at the scale of blocky characters, or it hides the faces. Hot tub: camera
  ≥ 2.5 m above the water. A wire fence in front of a face = a milky veil.

## 5. Characters and animation
- **Never frozen** (`K.alive` on everyone): breathing, blinks, eyes that follow the action, weight shifting from one leg to the other,
  anticipation and bounce.
- Complete outfits (back, sides, sleeves), folds, seams, accessories.
- Dust, smoke, steam: spheres ≤ 0.12 m, alpha ≤ 0.4.
- The main effect of the story must be visible: set it strong (houses shaking ± 5-10 %, roll 3°); first settings
  are almost always too subtle.

## 6. Sound and voice (the studio's settings are in `studio.json`)
- **No background ambience, no music** by default (the voice carries the video); the user can ask for them.
- Spot sound effects ≈ 6 dB lower than instinct: hits at -20/-28 dB under the voice, creaks ≈ -30 dB; horns,
  whistles, crowds low. **Never above the voice.** A reward "ka-ching" ≈ at voice level.
- A reward sound goes UNDER the voice (the voice resumes ≈ 0.35 s after its attack), never in a silence; a long
  silence only for real suspense. No voice cut felt at shot changes.
- After every sound that replaces a word: listen to the 0.3-0.9 s after it (a leftover of the word, the next word
  swallowed).
- A pause added in the voice: mute the gap first (it contains breaths).
- Rich shots hard to follow: slow this video down a little (`speed` -0.05 in the video's `voice_edit.json`).
- Trend sound: it starts ≈ 0.2 s after the last word, nothing covers it.

## 7. Checks
**Before the render** (`production.md` § Check): `check_shots.py` → zero unexplained alert; look at its thumbnails
(one per shot) on contact sheets, with the 60 % line.

**After the render**, the video in motion (2 frames per second, sheets of 12 frames ≈ 270 px), shot by shot:
1. understandable without sound? 2. face visible, lit, above the subtitles? 3. nothing in front of the lens,
nothing going through anything? 4. readable pose? 5. text the right way round? 6. a white object without detail?
7. camera overshooting its arrival point, an animation cut short?
Then the whole video (1 frame / 3 s) and one full listen (≈ -15 LUFS, voice above everything).
Goal: nothing obvious. **Every shot redone → a line in `quality-rules.md`** (or a new test in `check_shots.py`).
