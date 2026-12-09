"""Step 1 of the voice: raw ElevenLabs MP3 -> pitched, sped-up, loudness-normalised voice.mp3 -> Whisper voice.json.

python tools/montage/voice_prep.py videos/NN-name [--src voice_raw.mp3] [--semitones 3] [--pre-speed 1.10]
                                  [--no-whisper | --whisper-only] [--model small.en] [--language en]

Inputs  (video folder): voice_raw.mp3 (the ElevenLabs download, untouched), script.txt (optional, for the check).
Outputs (video folder): voice.mp3   = voice_raw.mp3 raised by `semitones`, sped up by `pre_speed`, at `lufs`;
                        voice.json  = Whisper transcript with word timestamps (segments[].words[].word/start/end).
Settings: studio.json "voice" (semitones, pre_speed, lufs, true_peak, lra) and "whisper" (model, language).

Then it prints what to check by ear and by eye:
  - the LAST sentences Whisper heard: ElevenLabs sometimes drops or garbles the end of a long text. The MP3 is the
    truth: if a sentence is missing, shorten script.txt (or regenerate the voice), never the other way round;
  - script words Whisper did not hear (skipped or mangled passages);
  - long gaps with no words.

Whisper notes:
  - no --initial_prompt: it makes Whisper skip the start of the file;
  - --condition_on_previous_text False: otherwise one mistake repeats through the whole file;
  - on a track with no voice Whisper invents sentences: never trust a transcript of music or effects;
  - it places shouted or cut-off words 0.1-0.35 s late and "corrects" deliberately mangled names: voice_edit.py
    cuts in real silences and cue_timing.py puts the script spelling back, so this is handled downstream;
  - other languages: a multilingual model ("medium", "language": "fr"...), about 15 min for 70 s on a laptop CPU:
    start it in the background straight away.
"""
import argparse
import difflib
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402


def prep_audio(src, dst, semitones, pre_speed, v):
    r = 2 ** (semitones / 12)
    # asetrate raises pitch AND speed by r; atempo then sets the speed we actually want (pre_speed)
    chain = f"aresample={C.SR},asetrate={C.SR}*{r:.6f},aresample={C.SR},atempo={pre_speed / r:.6f}"
    ln = f"loudnorm=I={v['lufs']}:TP={v['true_peak']}:LRA={v['lra']}"
    # two passes (measure, then a linear gain): a single loudnorm pass lands 1-1.5 dB under the target on these
    # voices; linear mode can still stay a little under when the true-peak limit forbids more gain
    p = subprocess.run([C.ffmpeg(), "-hide_banner", "-nostats", "-i", src, "-af", f"{chain},{ln}:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(p.stderr[p.stderr.rindex("{"):p.stderr.rindex("}") + 1])
    af = (f"{chain},{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run([C.ffmpeg(), "-v", "error", "-y", "-i", src, "-af", af, "-ar", str(C.SR),
                    "-c:a", "libmp3lame", "-b:a", "192k", dst], check=True)
    print(f"voice.mp3: {C.duration(src):.2f} s -> {C.duration(dst):.2f} s, {semitones:+g} semitones, "
          f"x{pre_speed:g}, {C.lufs(dst)} LUFS")


def whisper_cmd():
    w = shutil.which("whisper") or os.path.expanduser("~/.local/bin/whisper")
    if os.path.exists(w):
        return [w]
    return [sys.executable, "-m", "whisper"]     # pip install openai-whisper in this Python


def run_whisper(vdir, mp3, model, language):
    cmd = whisper_cmd() + [mp3, "--model", model, "--language", language, "--word_timestamps", "True",
                           "--condition_on_previous_text", "False", "--output_format", "json",
                           "--output_dir", vdir, "--fp16", "False"]
    print("Whisper (slow on a CPU: about 1x to 3x the audio length with small.en)...", flush=True)
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


def report(vdir, mp3):
    wj = C.read_json(os.path.join(vdir, "voice.json"))
    segs = wj.get("segments", [])
    words = [w for s in segs for w in s.get("words", [])]
    if not words:
        raise SystemExit("Whisper heard no words: check voice.mp3")
    dur = C.duration(mp3)
    print("\nLAST sentences Whisper heard (compare with the end of script.txt):")
    for s in segs[-3:]:
        print(f"  {s['start']:6.2f}-{s['end']:6.2f}  {s['text'].strip()}")
    tail = dur - float(words[-1]["end"])
    print(f"last word ends at {float(words[-1]['end']):.2f} s, file lasts {dur:.2f} s"
          + ("  <- more than 1.5 s of audio after the last word: listen to the end" if tail > 1.5 else ""))
    gaps = [(float(a["end"]), float(b["start"])) for a, b in zip(words, words[1:])
            if float(b["start"]) - float(a["end"]) > 1.0]
    for a, b in gaps:
        print(f"  gap with no words {a:.2f}-{b:.2f} s: listen (pause, sound, or skipped passage?)")
    sp = os.path.join(vdir, "script.txt")
    if os.path.exists(sp):
        sw = C.script_words(sp)
        a = [C.norm(x) for x in sw]
        b = [C.norm(w["word"]) for w in words]
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        heard = sum(blk.size for blk in sm.get_matching_blocks())
        print(f"script: {heard}/{len(a)} words heard as written")
        for tag, i0, i1, j0, j1 in sm.get_opcodes():
            if tag in ("delete", "replace") and i1 - i0 >= 3:
                miss = " ".join(sw[i0:i1])
                miss = miss if len(miss) < 140 else miss[:60] + " ... " + miss[-60:]
                heard_as = " ".join(w["word"].strip() for w in words[j0:j1])[:80]
                print(f"  not heard ({i1 - i0} words): \"{miss}\"" + (f"  heard: \"{heard_as}\"" if heard_as else ""))


def main():
    st = C.load_studio()
    v, wcfg = st["voice"], st["whisper"]
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video")
    ap.add_argument("--src", default="voice_raw.mp3", help="raw voice file in the video folder")
    ap.add_argument("--semitones", type=float, default=float(v["semitones"]))
    ap.add_argument("--pre-speed", type=float, default=float(v["pre_speed"]))
    ap.add_argument("--model", default=wcfg["model"])
    ap.add_argument("--language", default=wcfg["language"])
    ap.add_argument("--no-whisper", action="store_true", help="only make voice.mp3")
    ap.add_argument("--whisper-only", action="store_true", help="keep voice.mp3, redo voice.json")
    a = ap.parse_args()
    vdir = C.video_dir(a.video)
    mp3 = os.path.join(vdir, "voice.mp3")
    if not a.whisper_only:
        src = C.resolve(a.src, vdir)
        if not os.path.exists(src):
            raise SystemExit(f"raw voice not found: {src}")
        prep_audio(src, mp3, a.semitones, a.pre_speed, v)
    if a.no_whisper:
        return
    run_whisper(vdir, mp3, a.model, a.language)
    report(vdir, mp3)


if __name__ == "__main__":
    main()
