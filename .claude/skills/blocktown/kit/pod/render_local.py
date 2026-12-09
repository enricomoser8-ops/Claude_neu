"""Renders the shots on YOUR OWN computer (Windows, macOS or Linux) with your Blender, then packs each shot into a
small mp4, exactly like a pod would. Use it when you have a strong GPU at home instead of renting one.

python tools/pod/render_local.py videos/07-name --blend assets/blender/X.blend [--quality hq] [--shots 1-12,15]
       [--blender "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe"] [--workers 1] [--threads 0]
       [--still] [--fresh] [--no-pack] [-- extra arguments for render_shot.py]

Inputs : videos/07-name/timing.json (frames per shot), the world .blend (tools/blender/build_world.py), and
         tools/blender/render_shot.py.
Outputs: renders/<name>/<quality>/shotNN/####.png, then renders/<name>/<quality>/clips/shotNN.mp4 (x264 crf 12),
         ready for tools/montage/join_clips.py. With --still: renders/<name>/<quality>/shotNN.png only.
         Logs: renders/<name>/<quality>/logs/render_wK.log

Resume: run the same command again after a crash or Ctrl+C: finished shots are skipped and unfinished ones restart
at their first missing frame (RESUME=1 for render_shot.py). --fresh re-renders the listed shots from scratch (use it
after changing a shot: old frames would otherwise be kept) and deletes their clips.
Blender: --blender, or the BLENDER environment variable, or found automatically (PATH, then the usual install
folders; the newest version wins). Blender 4.5 LTS recommended.
Workers / threads: one worker = one Blender process that loads the world once and renders its shots one after the
other. On a single-GPU PC keep --workers 1 (2 can help with Eevee if the GPU is not full). --threads 0 lets Blender
choose; on a machine with very many cores set --threads 4 and --workers <cores/4>.
"""
import argparse
import glob
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time


def find_root():
    d = os.path.abspath(os.getcwd())
    while True:
        if os.path.exists(os.path.join(d, "studio.json")):
            return d
        up = os.path.dirname(d)
        if up == d:
            return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
        d = up


ROOT = find_root()


def version_key(path):
    return [int(x) for x in re.findall(r"\d+", path)] or [0]


def find_blender(arg):
    for c in (arg, os.environ.get("BLENDER")):
        if c:
            if os.path.isdir(c) and platform.system() == "Darwin":
                c = os.path.join(c, "Contents", "MacOS", "Blender")       # Blender.app given
            if os.path.exists(c):
                return os.path.abspath(c)          # absolute: Blender is started from the project root
            if shutil.which(c):
                return shutil.which(c)
            raise SystemExit(f"Blender not found at {c}")
    w = shutil.which("blender")
    if w:
        return w
    sysname = platform.system()
    if sysname == "Windows":
        pats = [os.path.join(os.environ.get(v, ""), "Blender Foundation", "Blender*", "blender.exe")
                for v in ("ProgramFiles", "ProgramFiles(x86)")]
        pats.append(os.path.join(os.environ.get("ProgramFiles", "C:/Program Files"), "Steam", "steamapps", "common",
                                 "Blender", "blender.exe"))
    elif sysname == "Darwin":
        pats = ["/Applications/Blender*.app/Contents/MacOS/Blender",
                os.path.expanduser("~/Applications/Blender*.app/Contents/MacOS/Blender")]
    else:
        pats = ["/usr/bin/blender", "/usr/local/bin/blender", "/snap/bin/blender", "/opt/blender*/blender",
                os.path.expanduser("~/blender*/blender"), os.path.expanduser("~/Applications/blender*/blender")]
    found = sorted({p for pat in pats for p in glob.glob(pat)}, key=version_key)
    if not found:
        raise SystemExit("Blender not found: install Blender 4.5 LTS, or pass --blender PATH")
    return found[-1]


def parse_shots(spec, n):
    if not spec or spec == "all":
        return list(range(1, n + 1))
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return [s for s in out if 1 <= s <= n]


def video_name(vdir):
    name = os.path.basename(vdir.rstrip("/\\"))
    if len(name) == 2:                         # language subfolder: videos/07-name/fr -> 07-name-fr
        name = os.path.basename(os.path.dirname(vdir.rstrip("/\\"))) + "-" + name
    return name


def png_count(d):
    return len([f for f in os.listdir(d) if re.fullmatch(r"\d{4}\.png", f)]) if os.path.isdir(d) else 0


def main():
    argv = sys.argv[1:]
    extra = []
    if "--" in argv:
        i = argv.index("--")
        argv, extra = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video")
    ap.add_argument("--blend", required=True, help="world .blend (tools/blender/build_world.py)")
    ap.add_argument("--quality", default="hq", help="preview | final | hq")
    ap.add_argument("--shots", default="all", help='e.g. "1-12,15" (default: every shot)')
    ap.add_argument("--blender", default="")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--threads", type=int, default=0, help="Blender -t (0 = Blender decides)")
    ap.add_argument("--still", action="store_true", help="one still per shot instead of the animation")
    ap.add_argument("--fresh", action="store_true", help="re-render the listed shots from frame 1")
    ap.add_argument("--no-pack", action="store_true", help="do not make the clips")
    a = ap.parse_args(argv)

    vdir = os.path.abspath(a.video if os.path.isdir(a.video) else os.path.join(ROOT, a.video))
    blend = os.path.abspath(a.blend if os.path.exists(a.blend) else os.path.join(ROOT, a.blend))
    script = os.path.join(ROOT, "tools", "blender", "render_shot.py")
    for p in (vdir, blend, script):
        if not os.path.exists(p):
            raise SystemExit(f"not found: {p}")
    timing = json.load(open(os.path.join(vdir, "timing.json"), encoding="utf-8"))
    fps = int(timing.get("fps", 30))
    frames = {int(k): int(v["frames"]) for k, v in timing["shots"].items()}
    shots = parse_shots(a.shots, len(frames))
    name = video_name(vdir)
    rdir = os.path.join(ROOT, "renders", name, a.quality)
    logs = os.path.join(rdir, "logs")
    os.makedirs(logs, exist_ok=True)
    blender = find_blender(a.blender)
    ver = subprocess.run([blender, "--version"], capture_output=True, text=True).stdout.splitlines()
    print(f"Blender: {blender} ({ver[0] if ver else '?'})")
    # paths relative to the project root, as render_shot.py expects them (Blender runs from the root)
    vrel = os.path.relpath(vdir, ROOT).replace(os.sep, "/")

    def done(s):
        if a.still:
            return bool(glob.glob(os.path.join(rdir, f"shot{s:02d}*.png")))
        return png_count(os.path.join(rdir, f"shot{s:02d}")) >= frames[s]

    if a.fresh:
        for s in shots:
            if a.still:
                p = os.path.join(rdir, f"shot{s:02d}.png")
                if os.path.exists(p):
                    os.remove(p)
            else:
                shutil.rmtree(os.path.join(rdir, f"shot{s:02d}"), ignore_errors=True)
                c = os.path.join(rdir, "clips", f"shot{s:02d}.mp4")
                if os.path.exists(c):
                    os.remove(c)
    todo = [s for s in shots if not done(s)]
    skipped = len(shots) - len(todo)
    print(f"{len(shots)} shot(s) asked, {skipped} already done, {len(todo)} to render"
          + (f": {','.join(map(str, todo))}" if todo else ""))

    procs = []
    if todo:
        env = dict(os.environ)
        if not a.still:
            env["RESUME"] = "1"            # render_shot.py renders only the missing frames of each shot
        W = max(1, min(a.workers, len(todo)))
        for w in range(W):
            lst = todo[w::W]
            cmd = [blender, "-b", blend, "-P", script]
            if a.threads:
                cmd[1:1] = ["-t", str(a.threads)]
            cmd += ["--", "--video", vrel, "--shots", ",".join(map(str, lst)), "--quality", a.quality]
            cmd += ["--still"] if a.still else []
            cmd += extra
            log = open(os.path.join(logs, f"render_w{w}.log"), "w", encoding="utf-8")
            procs.append((subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT), log, w))
        total = sum(frames[s] for s in todo) if not a.still else len(todo)
        t0 = time.time()
        try:
            while any(p.poll() is None for p, _, _ in procs):
                time.sleep(15)
                if a.still:
                    got = sum(done(s) for s in todo)
                else:
                    got = sum(min(frames[s], png_count(os.path.join(rdir, f"shot{s:02d}"))) for s in todo)
                el = time.time() - t0
                print(f"  {got}/{total} {'stills' if a.still else 'frames'}, {el / 60:.1f} min", flush=True)
        except KeyboardInterrupt:
            print("stopping Blender... (run the same command again to resume)")
            for p, _, _ in procs:
                p.terminate()
            raise SystemExit(1)
        for p, log, w in procs:
            log.close()
            if p.returncode:
                print(f"worker {w} exited with code {p.returncode}: see {os.path.join(logs, f'render_w{w}.log')}")
    missing = [s for s in shots if not done(s)]
    if missing:
        print(f"NOT finished: shots {','.join(map(str, missing))} (logs in {logs}); run again to resume")
    if a.still or a.no_pack:
        raise SystemExit(1 if missing else 0)
    ff = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not ff:
        raise SystemExit("ffmpeg not found: install it to pack the clips (or use --no-pack)")
    cdir = os.path.join(rdir, "clips")
    os.makedirs(cdir, exist_ok=True)
    for s in shots:
        if s in missing:
            continue
        d, out = os.path.join(rdir, f"shot{s:02d}"), os.path.join(cdir, f"shot{s:02d}.mp4")
        newest = max(os.path.getmtime(os.path.join(d, f)) for f in os.listdir(d) if f.endswith(".png"))
        if os.path.exists(out) and os.path.getmtime(out) >= newest:
            continue
        subprocess.run([ff, "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(d, "%04d.png"),
                        "-frames:v", str(frames[s]), "-c:v", "libx264", "-preset", "fast", "-crf", "12",
                        "-pix_fmt", "yuv420p", out], check=True)
        print(f"clip {s:02d}: {frames[s]} frames")
    print(f"clips in {cdir}" + (f"; missing shots: {missing}" if missing else ""))
    raise SystemExit(1 if missing else 0)


if __name__ == "__main__":
    main()
