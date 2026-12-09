# Production: voice, timing, previews, render, edit, delivery

Course: lessons 9, 15, 16, 17, 20 (prompts 04, 12, 19-24, 27). Commands run from the studio root (the folder with
`studio.json`); `python` = the studio's virtual environment if there is one. Each script's header documents its
inputs and outputs in detail: read the header, not the whole file.

## Files of a video (`videos/NN-name/`)
```
script.txt  elevenlabs.txt            the words (story.md)
voice_raw.mp3                         from ElevenLabs (the user's file, never overwritten)
voice.mp3  voice.json                 processed voice + Whisper word times        (voice_prep.py)
voice_edit.json  sound_rules.json     optional settings for voice_edit.py
voice_final.wav  words.json  marks.json   final voice track, word times, inserted sounds   (voice_edit.py)
plans.md  shots.py  timing.json       shot list, shot code, frames per shot                  (cue_timing.py)
sfx_cues.json  sfx.json               sound effects on words                                  (sfx_cues.py)
NN-name_images.mp4                    the video without sound or subtitles                    (join_clips.py)
NN-name_hq.mp4  publication.txt       the delivery
```
A version you redo → move the old files to `v1/`, `v2/`… BEFORE writing over them.

## 1. Voice
Generating: on ElevenLabs with the studio's voice and `elevenlabs.txt`, or with the user's ElevenLabs connector
(text-to-speech with their voice ID: say how many characters / credits first). The user's own voice, or a voice
they have the right to use. → `voice_raw.mp3`.
```bash
python tools/montage/voice_prep.py videos/NN-name          # pitch + pre-speed + loudness, then Whisper
python tools/montage/voice_edit.py videos/NN-name          # gaps ≤ max_gap, final speed, sounds → voice_final.wav
```
- `voice_prep.py` prints the **last sentences Whisper heard**, audio left after the last word, long gaps and
  script passages not heard. **The MP3 wins**: if a sentence is missing or different, fix `script.txt` (or ask the
  user for a new take of that sentence). Whisper invents text on silent tracks: trust the sound, not the text.
- Whisper is slow on small computers (≈ 1-4 min for 70 s): run it in the background and do something else.
- Settings come from `studio.json` (`voice`: semitones, pre_speed, speed, max_gap, lufs). Try settings on the first
  video with the user (listen on a phone), then keep them for every video. A single video too dense to follow:
  `{"speed": 1.08}` in its `voice_edit.json`. A sentence to remove without a new take: `"drop"`.
- "In this town" must rise. If it falls, ask for a new take of the first sentence (or graft the first words of a
  take where it rises: same voice, same chain, cut in the quietest point, 8 ms fades).
- Send the user a listening copy (`voice_final.wav` → MP3) before going on.

### Sounds in the voice (a word replaced by a sound, a sound that interrupts)
`sound_rules.json` (format in `voice_edit.py`'s header): `replace` (the stand-in word is cut inside the real
silences around it and the sound takes its place), `after` (the voice waits for the sound: never for a short reward
sound), `under` (mixed under the voice). After each one, listen to the 0.3-0.9 s that follow. Shots can start on a
sound with the cue `"@NAME:k"`.

### Sound effects
- Library: `assets/sounds/`. Missing ones: generate them with the user's ElevenLabs connector (sound effects
  model; 1-6 s; several versions per request: say the credit cost first), keep the best in the library with a clear
  name (`door_creak.mp3`).
- Place them on words in `sfx_cues.json` (`hits` on a word, a sound mark or a time; `beds` for a sound that lasts),
  then `python tools/montage/sfx_cues.py videos/NN-name` → `sfx.json`. Levels: `shots.md` § 6.

## 2. Timing
`shots.py` holds `CUES` (one per shot: the first words of the shot, an offset in seconds for the cut, or
`"@NAME:k"`). Then:
```bash
python tools/montage/cue_timing.py videos/NN-name [--pad-end 0.2]   # → timing.json (frames per shot)
```
Run it again after every change of `CUES` or of the voice. It reads ALL of `script.txt`. It prints each shot's
duration: fix shots under 0.8 s or over ≈ 3 s.

## 3. Mock check (any computer, no Blender)
```bash
python tools/blender/mock_check.py --world <world> --video videos/NN-name --shots 1-N
```
Zero error before anything else. It catches code errors, not framing or light.

## 4. Where to render: at home or on a pod
- **At home** (recent NVIDIA RTX or Apple M-series Mac, lesson 3): Blender 4.5 LTS installed;
  `python tools/pod/render_local.py …` (below).
- **On a pod** (anything else): RunPod, lesson 4. **Prepare everything first** (script, voice, timing, world,
  shots, mock check): the pod is paid by the minute. Then ask the user to start one (≤ $1/h, as many vCPUs as
  possible, ≥ 16; RTX 4090 / A5000 / A6000 / L40 / RTX PRO class; never a pod without `nvidia-smi`) and to send both
  SSH lines from its Connect tab. Write `IP PORT` (from "SSH over exposed TCP") in `tools/pod/pod.txt`.
  Never ask for a password, card or API key.

The full pod session, command by command, is in `tools/pod/README.md`: send the project → `setup.sh` → build the
world → `check_all.sh` → stills → render → `pack_shots.sh` → bring back. Key points:
- Launch every long job with `setsid nohup … &` and the local ssh command itself in the background; wait for the
  `*_done.txt` file in a background loop, never by polling in the conversation.
- `setup.sh` prints the `BT=4 W=…` to use (Blender threads × workers): always use it.
- Measure the speed in the first minutes and give the user the estimated total. Unusually slow → tell them; they
  can take another pod (RESUME=1 continues where it stopped).

## 5. Check and preview stills (lesson 15)
Before any full render:
1. The checker: on a pod `check_all.sh` (→ `check.txt`); at home
   `blender -b assets/blender/<world>.blend -P tools/blender/check_shots.py -- --video videos/NN-name --shots 1-N`.
   Read every alert, fix, re-check until **zero unexplained alert** (a wanted one goes in `CHECK_OK` of `shots.py`).
   Its thumbnails (`renders/NN-name/check/`) carry the 60 % line.
2. One still per shot (`stills_all.sh` / `render_local.py --still`), put on contact sheets (12 per sheet, the 60 %
   line drawn), look at them yourself with `shots.md` § 2-4, fix, then show the sheets to the user and wait for
   their OK.
3. First video of a world: a 10-15 s test clip of a hard passage, with voice and subtitles, before the full render.

## 6. Full render
```bash
# pod (see tools/pod/README.md for sending and bringing back)
BT=4 W=6 setsid nohup bash tools/pod/render_all.sh videos/NN-name assets/blender/<world>.blend hq > render.log 2>&1 &
bash tools/pod/pack_shots.sh videos/NN-name hq          # each shot → renders/NN-name/hq/clips/shotNN.mp4
# home
python tools/pod/render_local.py videos/NN-name --blend assets/blender/<world>.blend --quality hq
```
Shot by shot, resumable. Bring back only the clips, then:
```bash
python tools/montage/join_clips.py videos/NN-name --quality hq     # → NN-name_images.mp4 (keep it: re-edits in seconds)
```
**Check in motion** (`shots.md` § 7): contact sheets of each clip, e.g.
`ffmpeg -i renders/NN-name/hq/clips/shot05.mp4 -vf "fps=2,scale=270:-1,tile=6x2" -frames:v 1 sheet05.jpg`.
Re-render only the bad shots (on a pod: delete their old clips everywhere first).
On a pod: **"Everything is back, you can Terminate the pod"** only once every clip is on the user's computer AND
checked in motion — say it in big letters, with the pod's name.

## 7. Edit
```bash
X264_PRESET=fast python tools/montage/assemble.py videos/NN-name --quality hq --video-src NN-name_images.mp4 --end 12 --out test.mp4   # quick test
python tools/montage/assemble.py videos/NN-name --quality hq --video-src NN-name_images.mp4                                      # final
```
- Subtitles: one word at a time, style from `studio.json` (`subtitles`). Words of inserted sounds show their label.
- It prints duration and loudness: aim ≈ -15 LUFS, voice above everything.
- Watch it whole (1 frame / 3 s) and listen once fully. Only change the sound: re-run with `--video-src` (no
  render). An overlay (a sponsor card): `overlays.json` (see the script header).

## 8. Delivery
- Send `NN-name_hq.mp4` as it is (never a re-compressed copy).
- `publication.txt` (template `kit/templates/publication.txt`): TikTok caption + hashtags + pinned comment, Reels,
  Shorts. Posting advice: lesson 20. Disclose AI-generated content where the platform asks.
- Update `CLAUDE.md` (status line of the video, the place used, decisions) and `quality-rules.md` (every fix).
