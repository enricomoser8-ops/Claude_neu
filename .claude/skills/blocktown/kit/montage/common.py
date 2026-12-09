"""Shared helpers for the montage scripts (project root, studio.json, ffmpeg, audio I/O, word matching).

Not run directly. Needs Python 3.8+ and ffmpeg; numpy only for voice_edit.py; openai-whisper for voice_prep.py.
Every montage script works from any current folder: paths given on the command line are tried relative to the
current folder first, then relative to the project root (the folder that holds studio.json, or the folder two
levels above tools/montage/).
"""
import copy
import json
import os
import re
import shutil
import subprocess
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100          # working sample rate of the voice chain

DEFAULTS = {
    "voice": {
        "semitones": 3,       # pitch raise of the raw ElevenLabs voice (younger, more cartoon-like)
        "pre_speed": 1.10,    # speed-up applied by voice_prep.py (before Whisper)
        "speed": 1.13,        # second speed-up applied by voice_edit.py (after Whisper)
        "max_gap": 0.18,      # longest silence kept between two phrases (s)
        "lufs": -15,          # loudness of voice.mp3
        "true_peak": -1.5,
        "lra": 9,
    },
    "whisper": {"model": "small.en", "language": "en"},
    "subtitles": {
        "color": "#D7FF3A",
        "font_file": "assets/fonts/FredokaOne-Regular.ttf",
        "font_name": "Fredoka One",
        "y_frac": 0.60,       # vertical position of the word centre (0 = top, 1 = bottom)
        "size": 134,
        "outline": 9,
        "shadow": 4,
    },
    "video": {"fps": 30, "w": 1080, "h": 1920, "crf": 16, "preset": "slow"},
}


def find_root():
    """Project root: first folder holding studio.json going up from the current folder, else ../.. of this file."""
    d = os.path.abspath(os.getcwd())
    while True:
        if os.path.exists(os.path.join(d, "studio.json")):
            return d
        up = os.path.dirname(d)
        if up == d:
            break
        d = up
    return os.path.abspath(os.path.join(HERE, "..", ".."))


ROOT = find_root()


def load_studio():
    """studio.json merged over DEFAULTS (a missing file or a missing key falls back to the default)."""
    cfg = copy.deepcopy(DEFAULTS)
    p = os.path.join(ROOT, "studio.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            user = json.load(f)
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    return cfg


def resolve(path, *bases):
    """Absolute path: as given if it exists (absolute or relative to cwd), else relative to each base, else ROOT."""
    if os.path.isabs(path) or os.path.exists(path):
        return os.path.abspath(path)
    for b in list(bases) + [ROOT]:
        p = os.path.join(b, path)
        if os.path.exists(p):
            return os.path.abspath(p)
    return os.path.abspath(os.path.join(ROOT, path))


def video_dir(arg):
    d = resolve(arg.rstrip("/\\"))
    if not os.path.isdir(d):
        raise SystemExit(f"video folder not found: {arg}")
    return d


def video_name(vdir):
    """Name used for renders/<name>/: the folder name; a language subfolder (videos/07-x/fr) gives 07-x-fr."""
    name = os.path.basename(vdir.rstrip("/\\"))
    if len(name) == 2:
        name = os.path.basename(os.path.dirname(vdir.rstrip("/\\"))) + "-" + name
    return name


def ffmpeg():
    f = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or os.path.expanduser("~/.local/bin/ffmpeg")
    if not (f and (os.path.exists(f) or shutil.which(f))):
        raise SystemExit("ffmpeg not found (install it, or set FFMPEG=/path/to/ffmpeg)")
    return f


def load_audio(path, af=None):
    """Decode any audio file to float32 stereo at SR, optionally through an ffmpeg audio filter."""
    import numpy as np            # only the voice scripts need numpy; the others run on a plain Python 3
    p = subprocess.run([ffmpeg(), "-v", "error", "-i", path] + (["-af", af] if af else []) +
                       ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).reshape(-1, 2).copy()


def filter_audio(samples, af):
    """Runs float32 stereo samples at SR through an ffmpeg audio filter."""
    import numpy as np
    p = subprocess.run([ffmpeg(), "-v", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", af,
                        "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                       input=samples.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).reshape(-1, 2).copy()


def write_wav(path, samples):
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", path],
                   input=samples.astype("float32").tobytes(), check=True)


def duration(path):
    """Media duration in seconds, read from `ffmpeg -i` (no ffprobe needed)."""
    p = subprocess.run([ffmpeg(), "-hide_banner", "-i", path], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", p.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def lufs(path):
    """Integrated loudness (LUFS) measured by ffmpeg's ebur128 filter."""
    p = subprocess.run([ffmpeg(), "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", p.stderr)
    return float(m[-1]) if m else None


def norm(w):
    """Word key for matching: lower case, accents and punctuation removed (accents first, or an accented one-letter word would vanish)."""
    w = unicodedata.normalize("NFKD", w.lower().replace("\u2019", "'"))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if not unicodedata.combining(c)))


def script_words(path):
    """Spoken words of script.txt. [bracketed] parts are ignored, so ElevenLabs tags and notes can stay in it;
    anything else in the file is treated as spoken."""
    with open(path, encoding="utf-8") as f:
        txt = re.sub(r"\[[^\]]*\]", " ", f.read())
    return [w for w in txt.split() if norm(w)]


def read_json(path, default=None):
    if default is not None and not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, data, indent=1):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)
