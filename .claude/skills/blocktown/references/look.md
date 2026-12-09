# The look: style, characters, worlds

Course: lessons 10-13 (prompts 13-16) and the Style Bible Template. The studio's `style-bible.md` wins over this
file: it holds the user's hero, colours and moods.

## Base rules of the blocky style
- Characters made of blocks, like a classic R6 avatar: rectangular head, torso, two arms, two legs. **Each part is a
  rigid block that rotates at its joint and never bends.**
- **Faces are flat 2D images** on the front of the head (one image per expression), never small 3D blocks.
- **Simple shapes, painted details**: pockets, seams, folds, logos, bricks, siding, windows are textures drawn in
  Python (PIL), stuck on the faces of the blocks. 3D relief only for the silhouette: hair locks, caps, roofs, deep
  window frames, handles, railings, vehicles.
- Simple, bright plastic materials, slightly glossy, softly bevelled edges.
- Blender, Eevee, **Standard** colour management (not AgX/Filmic: colours must stay saturated), 1080×1920, 30 fps.
- Each character is defined once (colour sheet + texture files) and reused exactly the same in every shot.

## A new place every video
- **A new PLACE every story, not an exotic universe.** Familiar places work best: a green suburb with varied houses,
  gardens and sidewalks, a lakeside town, a snowy village, a candy-coloured Victorian street, a seaside resort… Each
  with its own layout, landmarks and mood. A desert, a castle or another planet only if the story needs it.
- One world = one fixed palette + 2-3 **landmarks** that come back (a water tower, a bridge, a giant sign) so the
  viewer always knows where they are.
- A Part 2 or a translated version keeps the same place.

## Light and mood
- Strong sky light: **shadows light blue-grey, never black**. Soft sun (angle ≈ 3°).
- **Haze in the distance**: far things melt into the sky colour. Gradient sky + **round clouds**; day = clear blue
  → very pale horizon.
- **The video always opens in daylight**, in clear light. Night can come later if the story needs it, and then a
  CLEAR night (deep blue sky, strong moon, street lamps, lit porches and windows), never a dark dusk.
- Each story has its own mood, designed to be beautiful and to serve the story (a pink evening, a snowy morning, a
  golden afternoon). Never change a mood the user approved without being asked.
- Grade the big moments (red alarm, blue screen glow), soft glow on lights, a light vignette.
- Close-ups: blurred background (lens ≥ 34 mm).

## Materials
- Everything rounded (smooth bevel) and slightly glossy.
- Surfaces never flat-coloured: siding on houses, shingles on roofs, slabs on sidewalks, planks, bricks, grain on
  grass and asphalt — **big enough not to flicker** when the camera moves. Simple, bold patterns, strong colours:
  ultra-fine textures look busy and shimmer.
- Reference colours (sunny suburb): grass ≈ #4FC23A, sidewalk ≈ #D9DDE3, road ≈ #3C4250 with a dashed yellow centre
  line and white edge lines, windows bright blue ≈ #2F6FE0 in thick white frames, red mailboxes.
- Light floors and snow never pure white (#C2CADC + grain).

## Characters
- **A colour sheet per character** (exact hex colours), the same settings in every shot.
- **The hero**: a kid ("I" in the script). Keep the same hero from one video to the next if the studio has one
  (`style-bible.md`): people come back for them. A story-specific hero only if the story needs it.
- **Extras are new every video**: varied outfits, skins, hair, ages; a generator with a seed (`make_extra` in the
  starter kit shows how) plus a few hand-made ones for the characters the voice talks about.
- Details that make the difference: hair in pointed 3D locks of several tones; clothes with pockets, seams,
  drawstrings, ribbed cuffs, straps (front, back, sides AND sleeves); sneakers with a sole; small eyes with a white
  glint; thick eyebrows for emotions; open-mouth smile (teeth + tongue). Glasses = the frame only. No black
  sunglasses on extras (a black band across the face).
- Useful expressions: neutral, smile, scared, shock, sad, worried, determined, laughing, shouting, + whatever the
  story needs (disgusted, proud, suspicious). An expression missing from a character's set = an empty face: check.
- Monsters: not humanoid (hunched beast, weight on the ground, long neck), parts that move in jerks, many eyes with a
  few red ones.
- Texture sizes (metres on the block): torso 0.74 × 0.74 (front, back), side and sleeve 0.37 × 0.74, leg 0.36 ×
  0.62, face 0.44 × 0.36; ≥ 512 px per visible face for close-ups.

## Worlds
- **Dense**: picket fences, mailboxes, flower pots, street lamps, benches, fire hydrants, bins, traffic lights,
  striped awnings, lit signs, parked cars, round lumpy trees, leaves and small litter on the ground. Never big
  empty areas: hills, forest or a skyline all the way to the horizon.
- Houses all different (1 or 2 floors, gabled or flat roofs, porches, shutters, window boxes, bikes, driveways),
  coloured shop fronts with readable signs, a downtown of varied towers far away (≥ 1 km).
- **Beautiful, fairly simple, with many elements.** Nothing that looks like cardboard.
- Interiors = film sets: ≥ 14 × 12 m, 4 m high, built far from the town (x = 300-400 m), the wall on the camera
  side removed, ALWAYS a ceiling (mid colour), light blue-grey walls, warm wood floors, two-tone rounded furniture,
  posters, shelves.
- Text in the scenery: readable, useful to the story (screens, signs), never mirrored.
- Effort: a world is ≈ 800-1,000 lines of Python (`tools/blender/lib/<world>.py`), with its own textures file.
  The starter town in the kit is the minimum level, not the target.

## Camera
- Wide low-angle shot to introduce a place, telephoto for faces, **always moving** (dolly, rise, dive, orbit, a
  light handheld shake), never stopped at the cut.
- Hook from the first frame: no title card, the voice starts at 0 s.
- Framing and cutting rules: `shots.md`.
