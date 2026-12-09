# Code API of the kit (read this INSTEAD of the library files)

Paths are relative to the studio root once the kit is installed (`tools/` = `kit/`). Open a library file only to
check ONE detail: `grep -n "def name" -A15 tools/blender/lib/<file>.py`. Complete, working examples:
`kit/templates/shots_template.py` (3 shots with every pattern) and `tools/blender/lib/starter_town.py` +
`starter_people.py` (a world and its characters).

## ⚠️ These are TOOLS, not a universe
Every video = **a new world** (a new `tools/blender/lib/<world>.py`: new place, layout, mood, landmarks), **new
characters** (clothes and faces drawn in a new `tools/textures/make_textures_<world>.py` with its own prefix),
**new story props**. The starter town and starter people are an example of the minimum level, never a set to
reuse. Reuse only generic bricks (cars, lamps, trees, effects, gestures, camera). The studio's recurring hero (if
any) lives in its own module (e.g. `tools/blender/lib/hero.py`) and is reused exactly.

## Conventions
- Characters and buildings face **-Y** at `rot_z = 0`. `C.look_rot(src, dst)` (alias `LR`) = the rot_z for something
  at src to face dst (2D points). Façade (local -Y) facing +X: `D(90)`; facing -X: `D(-90)`.
- Scale: adult S ≈ 1.05-1.2 (≈ 2.3 m), kid 0.75-0.86, toddler 0.52. Hand at z = -0.74·S below the shoulder.
- Places = collections `LOC_xxx`; `K.only("LOC_town")` hides the others. Interiors far from town (x = 300-400).
- Ground at z = 0; never two surfaces at the same height (≥ 1 cm); decals 1-3 cm in front of their support.
- `decal()` = a plane facing -Y; on the ground: `rot=(D(-90), 0, angle)`; facing +X: `rot=(0, 0, D(90))`.
- Seeds: `random.Random(k * 13 + 5)` or `sum(map(ord, name))`, never `hash()`.
- Light: sun strength 3-4.5; a wall facing a low sun gets much more light than the ground. Light colours never pure
  white: add `noise`.

## lib/core.py (C) — basic bricks
- Shapes: `box(name, size, loc, material, parent=None, rot=(0,0,0), bevel=0.06, coll=None)`, `cylinder(name,
  radius, depth, loc, material, parent, rot, verts=24, coll)`, `cone(name, radius, depth, loc, material, parent, rot,
  verts=4, coll)` (tip +Z), `sphere(name, radius, loc, material, parent, coll, segs=24)`, `text(name, body, size,
  loc, material, parent, rot, extrude, align, coll)` (3D text), `empty(name, loc, parent, coll)`, `star_mesh`,
  `collection(name, parent)`.
- Materials (cached): `mat(color, rough, metal, emit, emit_strength, name, alpha, spec, pattern, noise, pscale,
  mortar, glow)`; patterns: siding, shingles, tiles, smalltiles, planks, bricks, curtain, punched, floors.
  `emissive(color, strength)`, `flat(color, alpha, strength)` (unlit: screens), `key_flat`, `key_emission`, `hexcol`.
- Lights: `sun(name, strength, color, rot, angle)`, `point(name, loc, power, color, radius, shadow, parent)`,
  `spot(name, loc, rot, power, color, size_deg, blend)`, `area(name, loc, rot, power, color, size)`,
  `key_light_energy(light, f, energy)`.
- Animation: `key(obj, f, loc=, rot=, scale=)`, `linear(obj)`, `smooth(obj)`, `constant(obj)`,
  `key_visible(obj, f, bool)` (sets the opposite state at frame 0 by itself).
- Camera: `camera(name, lens, loc, target)` → (cam, target) with Track To (shake the TARGET); background blur by
  itself when lens ≥ 34. `cam_move`, `cam_shake`.
- Scene: `set_engine(sc, quality, engine)`, `reset_scene`, `world_night`, `rain`, `puddle`, `font_path()`.

## lib/kit.py (K) — shots
- Setup in `shots.py`: `V = K.Video(HERE)`, `Ctx = K.ctx_class(V)`, `SHOTS = K.bind(V, [s01, …], no_stop_cut=True)`
  (nothing stops at the cut: walks extended, camera without final slow-down).
- In a shot `x`: `x.n` (frames), `x.f(0.4)` (frame at 40 %), `x.fw("word", d=fallback, off=s, occ=1)` (frame where
  the word is heard), `x.fm(k=0, sound="NAME")` (frames of the k-th inserted sound, from `marks.json`),
  `x.shot(loc0, tgt0, lens0, loc1, tgt1, lens1)` (simple 2-key camera).
- **Shot helpers**: `K.cam_path(x, [(frame|fraction, loc, target, lens), …], ease=True)` (several keys; `ease=False`
  = constant speed for fly-ins and push-ins), `K.alive(chs, f0, f1, seed, look, blink, idle)` (breathing, glances,
  weight shifts, blinks: call it on everyone), `K.hide(*names)` (hide objects for this shot: what's in front of the
  lens), `K.fill_light(name, src, dst, power, color, size)` (fill on the camera side; ≤ 150-400 W in sun).
- Sky and mood: `K.sky(sc)` in `build()`; `K.mood(MOODS, name)` with dicts of `ground, horizon, zenith, strength,
  sun, sun_col, sun_rot=(elevation, azimuth), fill, fill_col, haze=(start, depth, strength, colour),
  clouds=(colour, emission), night=True` (turns on `nl_*` lights). `K.night_light(name, loc, power, color)`,
  `K.clouds(coll, center, n, rmin, rmax, zmin, zmax)`. Azimuth: `sun_rot=(17, -25)` = low sun from the south-west.
- Camera effects: `K.shake(target, f0, f1, amp)`, `K.handheld(target, n, amp)`, `K.punch(cam, [f])`, `K.impact(cam,
  target, f)`, `K.beat_fx(cam, target, frames)` (punch-ins + shakes + speed lines on beats), `K.fade(cam, f0, f1,
  color)`, `K.cam_overlay(cam, png)`.
- Gestures: `K.talk(ch, f0, f1)`, `K.nod`, `K.wave(ch, f0, f1, side="L", amp)`, `K.point(ch, f, side, up, hold_to)`,
  `K.cheer([chs], f0, f1)`, `K.clap`, `K.laugh`, `K.idle_all`, `K.blink`, `K.turn(ch, f0, f1, rz0, rz1, loc=)`,
  `K.crouch`, `K.stand`, `K.sit(ch, f, seat_h)`, `K.run(ch, f0, f1, p0, p1, step=6)`, `K.crawl`, `K.climb`, `K.aim`,
  `K.release`, `K.fly(obj, f0, f1, p0, p1, arc, spin)`.
- Particles: `K.confetti(center, f0, n, spread)`, `K.motes(center, n, spread, color, size)` (dust, impacts),
  `K.smoke(loc, f0, f1, n, color, size, rise, alpha)` (cyclic: chimneys, not impacts), `K.rows(builder, n, …)`.

## lib/fx.py (FX) — effects and on-screen words
- `speed_lines(cam, f0, f1)`, `shockwave(loc, f0)`, `papers(center, f0, …)`, `sparkles(center, f0, n, spread,
  color)`, `sparkle_at`, `idea_bulb(ch, f)`, `sweat(ch, f0, f1)`, `heart_pop`, `puff`, `buzz_lines`.
- Facing the camera (**call `FX.aim_all()` at the END of any shot that uses them**): `counter(ch, value, f_pop)` (a
  number above a head), `counter_seq(ch, [(f, value), …])`, `free_counter`, `say(ch, "WORD!", f0, …, anchor)`
  (comic-style word next to the mouth), `fmt`.

## lib/tex.py (T) — images
`img(png)`, `image_mat(png, emit_png, emit_strength, …, unlit)`, `decal(name, png, size, loc, parent, rot, coll)`,
`box_tex_mat(front, back, side, top)` (a block with an image per face).

## lib/rig.py — characters
- `Blocky` skeleton: `ch.root`, `ch.hips`, `ch.neck`, `ch.limbs["armL"|"armR"|"legL"|"legR"]`, `ch.s`, `ch.faces`,
  `ch.pose(f, armL=(x,y,z), armR=, legL=, legR=, neck=)` in degrees (arm forward = negative X: -90 horizontal,
  -165 raised; positive Z on the right arm = inwards; arm "L" on the +X side), `ch.set_face(f, expr)`,
  `ch.idle(f0, f1)`, `ch.walk(f0, f1, p0, p1, step_frames=8, swing=32, run=False)`, `ch.place(f, loc, rot_z)`.
- **Build a character**: `body(name, s, skin, (front, back, side), arm=sleeve.png|None, leg=leg.png|None, top,
  pants_top, short_sleeve=, faces=(prefix, [exprs]), default, loc, rot_z, coll)`; then details:
  hair `hair_spiky`, `hair_messy`, `hair_curly`, `hair_long(braid, length, bangs)`, `hair_flat`, `hair_bowl`,
  `short_hair`, `bun`, `hair_band`; face `stache3d`, `beard`, `big_nose`, `glasses` (frame only), `shades`,
  `earrings`; clothes `tee_collar`, `shirt_collar`, `hoodie_details`, `belt`, `cuffs`, `watch`, `pants_seams`,
  `skirt`, `shoes(ch, upper, sole, lace, toe, boot)`, `sneakers`; hats `cap`, `bucket_hat`, `helmet`.
- Faces: `face(ch, f, expr)` (safe: falls back to the closest existing expression), `add_faces(ch, prefix, [exprs])`.
- Holding: `hold(ch, obj, side, loc, rot)` (the object turns with the arm), `hold_up` (stays upright: drinking,
  brandishing), `leash(name, a, b)`. Shapes: `frustum`, `bumpy`, `hexcol_mul`.

## lib/props.py (PR) — generic props (each returns its root)
- Vehicles: `car(name, loc, rot_z, color, kind=sedan|suv|hatch|pickup|van)`, `school_bus`, `bike`, `skateboard`,
  `kick_scooter`, `wheel`.
- Street: `lamp_post`, `power_pole`, `wires`, `string_lights`, `bunting`, `hydrant`, `mailbox` (returns a dict),
  `bench`, `fence(name, p0, p1, parent, coll, h)`, `bike_rack`, `tube(name, p0, p1, r, m, parent, coll)`,
  `contact_shadow`.
- Yards: `gnome`, `flower_bed`, `bird_bath`, `swing_set`, `kiddie_pool`, `dog_house`, `lemonade_stand`, `pumpkin`,
  `hay_bale`, `leaf_pile`, `rake`, `dog`, `slide`, `soccer_goal`.
- Nature and far scenery: `tree(kind=oak|pine|birch|blossom)`, `puffy_tree`, `willow`, `tree_lo` (cheap, far),
  `bush`, `mountain`, `far_house`, `water_tower(name, loc, coll, label, color)`, `bird_flock`, `hot_air_balloon`,
  `wind_turbine`, `cyclic(obj)`.
- House parts and objects: `gable_roof`, `door_unit`, `backpack`, `gift_box`, `basketball`, `binoculars`.
- Furniture: `kitchen_set`, `dining`, `bookshelf`, `kid_desk`, `sofa`, `armchair`, `coffee_table`, `tv_set`, `bed`,
  `nightstand`, `rug`, `floor_lamp`, `plant_pot`, `picture_frame`. Positions always with 3 numbers.
- `PR.PASTEL`, `PR.ROOFS`: colour lists for houses.

## lib/sets.py
`load_handles()` (used by `render_shot.py`), `obj(name)`, `wpos(root, lx, ly, lz)` (local → world position),
`world_loc`, `dist`.

## A world module (model: `starter_town.py`)
Must provide `build()` (creates the `LOC_*` collections, calls `K.sky`), `MOODS` + `mood(name)`, and constants the
shots use (sidewalk `WALK_X`/`WALK_Z`, `HERO_SPOTS`, landmark positions). Starter town: `mood("day"|"golden"|"night"|
"inside_day")`, `house(name, x, y, west, kind, coll, …)`, `lite_house` (far, cheap), `window`, `yard`, `stop_sign`,
`street_sign`, `living_room` (`LOC_home`). Build it: `blender -b --factory-startup -P tools/blender/build_world.py --
--world <world> --out assets/blender/<world>.blend`.

## A characters module (model: `starter_people.py`)
`make_hero(loc, rot_z, coll, face, name, bag)`, `make_extra(name, k, loc, rot_z, coll, face, kid=False)` (seeded:
the same k gives the same person), `crowd(prefix, specs, …)`, `FACE_EXPRS`. Story creatures follow the same
pattern (`pet_dragon` + `dragon_hover` in the example).

## Textures (`tools/textures/`, plain Python + Pillow + numpy)
- `toolkit.py`: `Canvas(w_m, h_m, px)` (coordinates in metres, origin at the centre, z up: `rect`, `ell`, `line`,
  `poly`, `save`), `BC` (opaque canvas), `finish(c, grain, seed)`, `folds`, `shine`, `soft`, `stitch`, `ribbing`,
  `buttons`, `text`, `gradient`, `body_parts`, `leg`, `sign(name, [lines], bg, fg, w, h)`.
- `faces.py`: `faceset(prefix, exprs, frk, stache, lashes, lips, cheeks)` → `assets/textures/face_<prefix>_<expr>.png`;
  17 expressions: neutral smile excited shock sad scared determined laugh angry closed curious proud talk worried
  deadpan smirk suspicious. A new one: draw it in the world's textures file.
- New video = new `make_textures_<world>.py` importing `toolkit` and `faces`, with its own prefix. Sizes: torso
  0.74 × 0.74 (front, back), side and sleeve 0.37 × 0.74, leg 0.36 × 0.62, face 0.44 × 0.36. Slow on small
  computers: run it in the background.

## Scripts (commands: `production.md`)
`tools/blender/build_world.py`, `render_shot.py` (`-- --video V --shots 1-N --quality preview|final|hq [--still]`,
honours `RESUME=1` and `SPLIT=k/K`), `check_shots.py`, `mock_check.py`; `tools/montage/*`; `tools/pod/*`.
In `shots.py`: `POST_ENGINE(sc, quality)` (render settings of the video), `STILL_AT = {shot: fraction}`,
`CHECK_OK = {shot: ["CODE" or "CODE:object*"]}` (alerts of `check_shots.py` that are wanted).
