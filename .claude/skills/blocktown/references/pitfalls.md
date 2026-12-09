# Code pitfalls (Blender, textures, kit)

Each line cost a re-render once. Read before the first render of a new world, and when something looks wrong.
When you hit a new one in the user's studio, add it to their `quality-rules.md`.

## Blender and Eevee
- **Seeds**: never `hash()` (it changes between processes, so a shot rendered twice differs) → `sum(map(ord, name))`
  or `random.Random(k * 13 + 5)`.
- **Each shot reopens the .blend**: `render_shot.py` reloads the file before every shot. Keep no list of objects or
  materials from one shot to the next; caches are cleared for you.
- **Visibility**: use `C.key_visible(obj, f, bool)`. An object that got a visibility key at build time ignores
  `hide_render` → no visibility keys in `build()`; set the static state there and put the keys in the shots.
- An effect that started BEFORE the shot (frame ≤ 0, e.g. a puff from a sound that began in the previous shot):
  `key_visible(o, 0, False)` then `key_visible(o, f<0, True)` hides it for the whole shot → show it from frame 1.
- **Volumetric fog on the world = black scene in Eevee**: never. Light beams = transparent emissive cones. Haze =
  the Mist pass (already in the kit's mood).
- `K.smoke` is cyclic and visible from the first frame: never for an impact → `K.motes`.
- Black and white or other video-wide settings: in `POST_ENGINE(sc, quality)` of `shots.py`, not in a shot.
- **Camera**: with `K.cam_path(…, ease=True)`, a key reached at 70 % then held makes Blender's curve overshoot and
  come back: put the arrival on the last frame, or `ease=False`. Shake the camera's TARGET, never its rotation.
- **Orientation**: rot θ looks along (sin θ, -cos θ); a camera looking at -Y has +X on the LEFT of the image.
  `LR(a, b)` / `look_rot` take 2D points (x, y) only. Houses: the front faces local -Y (a house south of an east-west
  street → 180°).
- **Decals**: visible face -Y; a 180° rotation or a turned parent shows them MIRRORED (fix it, or put them on a +X
  flank with `rot=(0, 0, D(90))`); upside down → scale z -1. A screen seen from both sides needs two decals.
- Roof prisms: gable decorations IN FRONT of the roof end. An interior's roof: the slopes make an A, not a V.
- Two coplanar surfaces flicker: keep ≥ 1-2 cm between any two surfaces, decals 1-3 cm in front of their support.

## Characters
- **Empty face**: create the character with an expression from its own set, then `set_face(f, expr)`; an expression
  that doesn't exist for that character = blank face. Check with `ls assets/textures/face_<prefix>_*`; `rig.face(ch, f, expr)` falls back to the closest one.
- `K.turn(ch, f0, f1, rz0, rz1)` puts the character back at its creation position: always pass `loc=`.
- Sitting: `K.sit` then `idle()` = it stands up or sinks (idle resets the hips) → no `idle` on a seated character,
  or reset the hips to `seat_h + 0.02·S`. A startle starts from the normal height.
- `K.crouch` puts the legs horizontal: in a tight shot the soles become a black block in front of the lens → lean
  the torso only (`key(ch.hips, f, rot=(D(14), 0, 0))`).
- **Held objects** (`hold`) turn with the arm → counter-rotate at each pose; in the arm's frame, -Y = up when the arm
  is horizontal. Drinking: arm -100…-110°, Z 40-50°. Running while brandishing: one arm key per frame.
- Arms: forward = negative X (-90 horizontal, -165 raised); positive Z on the right arm = inwards. Arm "L" is on the
  +X side.

## Textures (PIL)
- Semi-transparent drawing on an RGB image: `ImageDraw.Draw(im, "RGBA")` (on an RGBA image, PIL replaces pixels).
- Texture scripts are slow on small computers (≈ 1-3 min for 100 images): run them in the background.
- One prefix per video (`w12_`, `snow_`…) so nothing overwrites an older video's images.

## Mock check (`mock_check.py`, no Blender)
- It sees code errors (names, arguments, missing files), not framing, light or 3D orientation: always follow it with
  stills.
- No `matrix_world` or `location.x` in the fake Blender: use `location[0]` and the kit's position helpers.
- A position given with 2 numbers where 3 are needed passes the mock and fails in Blender: always 3 numbers for
  furniture and props.

## Rendering
- On a pod with dozens of cores, always `BT=4 W=<cores/4>` (Blender threads × workers); without it, a frame can take
  ×30 longer.
- Never `pkill -f` (it kills your own ssh): `pkill -x blender`. Launch long jobs with `setsid nohup … &`.
- A pod without `nvidia-smi` has no usable GPU: take another one. Eevee needs EGL: `setup.sh` checks it.
- Several pods and re-renders: delete the redone shots' clips on EVERY pod before bringing anything back, or an old
  clip overwrites the new one.
- Whisper invents sentences on a track without a voice, and places shouted / cut words 0.1-0.35 s late: check the
  end of every transcription, and re-time a key word on the sound's energy if a cut lands wrong.
