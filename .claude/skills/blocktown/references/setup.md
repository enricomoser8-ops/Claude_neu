# First run: set up the studio

Do this once per project folder (the user's "studio", opened in the Claude desktop app → Code tab → Local). The
course explains each step for the user: lessons 2, 3, 4 and 5, prompts 01 to 05. Keep each step short and say
what you are doing; ask before installing anything.

## 1. Look before touching
- List the folder. If `CLAUDE.md`, `style-bible.md` or `quality-rules.md` exist (prompt 03 of the course creates
  them), **keep them**: add to them, never overwrite.
- If `tools/` already exists, compare it with `kit/` before copying: the user (or a previous conversation) may have
  improved a file. Never overwrite a changed file without asking.

## 2. The studio layout
```
<studio>/
  CLAUDE.md            journal (template: kit/templates/CLAUDE.md)
  style-bible.md       the look (the course's Style Bible Template, filled in with the user)
  quality-rules.md     every flaw already fixed (template: kit/templates/quality-rules.md)
  studio.json          voice + subtitle settings (copy of kit/studio.json)
  tools/               the kit: blender/, textures/, montage/, pod/  (copy of kit/ without example/ and templates/)
  assets/              what the code reads: textures/, fonts/, sounds/, blender/ (built .blend files)
  videos/NN-name/      one folder per video (script, voice, plans.md, shots.py, final mp4…)
  renders/             rendered frames and clips (big: never send them anywhere)
```
Copy `kit/example/00-test-clip` to `videos/00-test-clip` (the first test clip). If the course's prompt 03 created
`library/`, leave it: `assets/` is only for files the code loads.

## 3. Tools
Check each one and tell the user what's missing in plain words (prompt 01 "Check my setup" does the same):
| Tool | Needed for | Check |
|---|---|---|
| Python 3.10+ with Pillow and numpy | drawing textures, editing scripts | `python3 -c "import PIL, numpy"` |
| ffmpeg | voice, sound, final video | `ffmpeg -version` |
| openai-whisper | word timings (subtitles, cuts) | `whisper --help` |
| Blender 4.5 LTS | only if the user renders at home (lesson 3) | `blender --version` or its full path |
| SSH key `~/.ssh/runpod_ed25519` | only for a rented pod (lesson 4) | `ls ~/.ssh/runpod_ed25519.pub` |
- Install into a virtual environment in the studio (`python3 -m venv .venv`, then `pip install pillow numpy
  openai-whisper`) rather than system-wide. Whisper pulls PyTorch (≈ 1-2 GB): say so before installing.
- ffmpeg: Homebrew on a Mac (`brew install ffmpeg`), `winget install ffmpeg` on Windows; if they don't have those,
  explain the download from ffmpeg.org.
- Blender on an Intel Mac: 4.5 LTS only (later versions don't run there). Rendering on an Intel Mac or a plain
  laptop is too slow: render on a pod (lesson 3 tells them how to judge).
- Windows: the pod scripts are bash. Use Git Bash or WSL if present; otherwise send files to the pod as a `.tar`
  over `scp`, and render at home with `tools/pod/render_local.py` (pure Python).

## 4. The subtitle font
The kit doesn't ship a font file. Default: **Fredoka One** (SIL Open Font License, free for commercial use), from
the official Google Fonts repository: `https://github.com/google/fonts/raw/main/ofl/fredokaone/FredokaOne-Regular.ttf`
→ `assets/fonts/FredokaOne-Regular.ttf`. Ask before downloading. Any bold, rounded font the user has the right to
use works: set `font_file` and `font_name` in `studio.json`.

## 5. The journal and the rules
- Create `CLAUDE.md` from `kit/templates/CLAUDE.md` if it doesn't exist, and fill in what you know (account,
  language, platform, settings). It says "Read before working. Update at every step".
- `quality-rules.md` from `kit/templates/quality-rules.md`.
- `style-bible.md`: if missing, offer to fill in the course's Style Bible Template with the user (prompt 13), or
  start from `look.md` and their answers to 4 questions: the hero (age, outfit, colours), the mood (sunny suburb,
  snowy town…), the subtitle colour, the narrator's voice.

## 6. The test clip (lesson 5, prompt 05)
Goal: prove the whole chain on 5 seconds before any real video.
1. Textures: `python3 tools/textures/make_textures_starter.py` → `assets/textures/st_*.png`.
2. Fake run on any computer: `python3 tools/blender/mock_check.py --world starter_town --video videos/00-test-clip
   --shots 1-3` (no Blender needed: catches code errors in seconds).
3. Voice: the user records the example line on ElevenLabs (or you do with the connector) and drops the MP3 in
   `videos/00-test-clip/voice_raw.mp3`; then the voice chain (`production.md` § Voice).
4. Build the world and render ONE still per shot (at home or on a pod), show it, wait for feedback. Then render the
   3 shots and edit with voice and subtitles.
5. Whatever bothers the user goes straight into `quality-rules.md` or `style-bible.md`.
After the test clip, the starter town and starter people are only an example: real videos get their own world and
characters (`look.md`).
