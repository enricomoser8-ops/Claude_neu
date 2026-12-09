# tools/pod: rendering on a rented GPU (RunPod) or on your own PC

| Script | Runs on | What it does |
|---|---|---|
| `rp "cmd"` | your computer | runs a command on the pod (address in `tools/pod/pod.txt`: one line `IP PORT`) |
| `rpsync SRC DST` | your computer | rsync to/from the pod, `POD:` = the pod (one remote source per command) |
| `setup.sh` | pod | installs Blender 4.5 LTS + ffmpeg + libraries, checks GPU / EGL, prints `BT=4 W=…` |
| `check_all.sh` | pod | the shot checker (`tools/blender/check_shots.py`) in parallel → `check.txt` |
| `stills_all.sh` | pod | one still per shot → `renders/<name>/<q>/shotNN.png` |
| `render_all.sh` | pod | renders the shots in W Blender processes → `renders/<name>/<q>/shotNN/####.png` |
| `render_split.sh` | pod | one long shot spread over W processes (one frame in W each) |
| `pack_shots.sh` | pod | each finished shot → `renders/<name>/<q>/clips/shotNN.mp4` (crf 12) |
| `render_local.py` | your PC | render + resume + pack on your own Blender (Windows, macOS, Linux) |
| `lib.sh` | pod | helpers sourced by the scripts above |

Needs on your computer: `ssh` and `rsync` (Windows: use WSL), an SSH key `~/.ssh/runpod_ed25519` whose public part
is in your RunPod settings. The pod line to copy is the "SSH over exposed TCP" one (`ssh root@IP -p PORT`):
write `IP PORT` in `tools/pod/pod.txt`. Never a password. A second pod at the same time: `POD_FILE=tools/pod/pod2.txt`.

## A pod session, in order
Everything is prepared on your computer BEFORE the pod is started (the pod is paid by the minute).
```bash
# 1. send the project, from its root folder (no renders, no audio, no mp4)
tools/pod/rp "mkdir -p /workspace/project"
tools/pod/rpsync -R --exclude '*.mp3' --exclude '*.wav' --exclude '*.mp4' \
  tools studio.json assets/textures assets/fonts videos/07-name POD:/workspace/project/
# 2. install (about 3-5 min)
tools/pod/rp "cd /workspace/project && bash tools/pod/setup.sh"          # note the BT / W it prints
# 3. build the world
tools/pod/rp "cd /workspace/project && blender -b --factory-startup -t 8 -P tools/blender/build_world.py -- --world X --out assets/blender/X.blend"
# 4. check the shots, read check.txt, fix, send the fixed files again, re-check
tools/pod/rp "cd /workspace/project && BT=4 W=6 setsid nohup bash tools/pod/check_all.sh videos/07-name assets/blender/X.blend > check.log 2>&1 &"
# 5. render (run the local ssh command itself in the background, then wait for render_done.txt)
tools/pod/rp "cd /workspace/project && BT=4 W=6 setsid nohup bash tools/pod/render_all.sh videos/07-name assets/blender/X.blend hq > render.log 2>&1 &"
until tools/pod/rp "test -f /workspace/project/render_done.txt"; do sleep 60; done
# 6. pack and bring back
tools/pod/rp "cd /workspace/project && bash tools/pod/pack_shots.sh videos/07-name hq"
tools/pod/rpsync POD:/workspace/project/renders/07-name/hq/clips/ renders/07-name/hq/clips/
```
7. Watch every clip IN MOTION (not only stills), re-render the bad shots (`render_all.sh … hq 4,9`, after deleting
   their old clips on the pod), pack, bring back again.
8. Only when all clips are on your computer AND checked in motion: **"you can Terminate the pod"**. Not before:
   a terminated pod loses everything on it.

## Good to know
- Progress: `tools/pod/rp "ls /workspace/project/renders/07-name/hq/shot05 | wc -l"`, logs `render_w*.log`.
- Resume after a crash or on another pod: `RESUME=1` before `render_all.sh` (missing frames only).
- Stop Blender: `tools/pod/rp "pkill -x blender"` (never `pkill -f`).
- Several pods + a re-render: delete the re-rendered shots' clips on EVERY pod, then bring back pod by pod only the
  clips of this round, or an old clip overwrites the new one.
- Time to announce: sending + setup + world: about 8-10 min, then the render, then bringing the clips back.
- Your own PC: `python tools/pod/render_local.py videos/07-name --blend assets/blender/X.blend --quality hq`
  (build the world first with the same Blender: `blender -b --factory-startup -P tools/blender/build_world.py --
  --world X --out assets/blender/X.blend`).
- Then: `python tools/montage/join_clips.py videos/07-name --quality hq` → `07-name_images.mp4` for the edit.
