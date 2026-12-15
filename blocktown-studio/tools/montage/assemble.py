"""Final edit: rendered shots + voice + sound effects + one-word-at-a-time subtitles -> the vertical mp4.

python tools/montage/assemble.py videos/NN-name [--quality hq] [--video-src NN-name_images.mp4] [--end 10.0]
                                 [--out name.mp4] [--no-subs] [--font assets/fonts/X.ttf --font-name "Family"]

Inputs (video folder): timing.json, words.json, voice_final.wav (or voice.mp3 if there is none), sfx.json
  (optional), overlays.json (optional), and the images: either renders/<name>/<quality>/shotNN/0001.png ...
  (frame counts from timing.json; a shot with fewer PNGs holds its last frame), or --video-src = an images-only
  video already joined (join_clips.py), which lets you re-edit sound and subtitles without the PNGs.
Output: videos/NN-name/<name>_<quality>.mp4 (or --out, written in the video folder). No music.
Settings: studio.json "subtitles" (color, font_file, font_name, y_frac, size, outline, shadow) and "video"
  (fps, w, h, crf, preset; X264_PRESET=fast in the environment for quick tests).

--end T        stop at T seconds (0.4 s audio fade-out): quick checks of the start of a video.
overlays.json  [{"seq": "banner/%03d.png", "t0": 70.3}]: full-frame transparent PNG sequences (w x h) laid over the
               picture from t0 (the last image stays until the end), UNDER the subtitles.

Pitfalls:
  - libass picks the font by its FAMILY name (font_name), searched in the font file's folder: a wrong name falls
    back silently to a default font. Check one frame of the first test.
  - Windows: "C:\\..." breaks the subtitles filter: paths are written with / and the drive colon escaped.
  - Never re-compress the delivered file: send <name>_hq.mp4 as it is.
To change only the sound of a finished video: ffmpeg -i video.mp4 -i new.wav -map 0:v -map 1:a -c:v copy out.mp4
"""
import argparse
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402


def ass_time(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def ass_color(hexcol):
    h = hexcol.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()        # ASS colours are &HAABBGGRR


SHOW = {"neunzehnhundertzweiunddreißig": "1932", "neunzehnhundertzweiundvierzig": "1942", "zweiundzwanzig": "22", "fünfundzwanzig": "25", "vierzehn": "14", "siebenmal": "7-mal", "neunzehnhundertneunzehn": "1919", "neunzehnhunderteinundneunzig": "1991", "fünftausend": "5000", "neunzehnhundertdreiundzwanzig": "1923", "fünfhundert": "500", "achtzehnhundertachtundsiebzig": "1878", "siebenhundert": "700", "siebenundfünfzig": "57", "achtundsechzig": "68", "fünf": "5", "zwei": "2", "zweihundert": "200", "zwanzigtausend": "20.000", "hundertfünfzig": "150", "neunzehnhundertsechs": "1906", "viertausend": "4000"}   # display forms (script keeps words)


def write_ass(words, path, sub, w, h):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,{sub['font_name']},{sub['size']},{ass_color(sub['color'])},&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,{sub['outline']},{sub['shadow']},5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    y = round(h * float(sub["y_frac"]))
    # each word pops in: 72% -> 114% -> 100% in 0.17 s
    pop = r"{\pos(%d,%d)\fscx72\fscy72\t(0,90,\fscx114\fscy114)\t(90,170,\fscx100\fscy100)}" % (w // 2, y)
    lines = []
    for i, wd in enumerate(words):
        txt = re.sub(r"[^\w'\u2019.%-]", "", wd["w"]).strip(".")    # keeps "site.com", "10%", "don't"
        if not txt:
            continue
        txt = SHOW.get(txt.lower(), txt)       # spelled-out numbers -> digits on screen ("1932")
        fit = min(1.0, 15.0 / max(len(txt), 1))   # long words shrink so they stay inside the frame
        pw = pop.replace("fscx72\\fscy72", "fscx%d\\fscy%d" % (72 * fit, 72 * fit)).replace(
            "fscx114\\fscy114", "fscx%d\\fscy%d" % (114 * fit, 114 * fit)).replace(
            "fscx100\\fscy100", "fscx%d\\fscy%d" % (100 * fit, 100 * fit))
        t1 = words[i + 1]["t0"] if i + 1 < len(words) else wd["t1"] + 0.3
        t1 = min(t1, wd["t1"] + 0.6)          # a word never lingers through a pause
        lines.append(f"Dialogue: 0,{ass_time(wd['t0'])},{ass_time(t1)},Word,,0,0,0,,{pw}{txt}")
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(lines) + "\n")


def filter_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return p.replace(":", "\\:") if os.name == "nt" else p


def run(cmd):
    print(" ".join(cmd[:6]), "...", flush=True)
    subprocess.run(cmd, check=True)


def link_or_copy(src, dst):
    try:
        os.symlink(src, dst)
    except (OSError, NotImplementedError):    # Windows without symlink rights
        shutil.copyfile(src, dst)


def main():
    st = C.load_studio()
    sub, vid = st["subtitles"], st["video"]
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video")
    ap.add_argument("--quality", default="hq")
    ap.add_argument("--font", default=sub["font_file"], help="font file (default: studio.json)")
    ap.add_argument("--font-name", default=sub["font_name"], help="font family name inside that file")
    ap.add_argument("--no-subs", action="store_true")
    ap.add_argument("--out", default="", help="output file name (in the video folder)")
    ap.add_argument("--video-src", default="", help="images-only video to reuse (no PNGs needed)")
    ap.add_argument("--end", type=float, default=0.0, help="stop at this time (s), 0.4 s audio fade-out")
    ap.add_argument("--audio", default="", help="finished mix to use instead of voice + sfx.json (mix_enno.py)")
    ap.add_argument("--no-logo", action="store_true", help="no studio.json logo in the corner")
    a = ap.parse_args()
    if not os.path.exists(C.resolve(a.font)) and sub.get("font_fallback") and a.font == sub["font_file"]:
        a.font, a.font_name = sub["font_fallback"], sub.get("font_fallback_name", "Inter Display")
        print(f"font {sub['font_file']} missing: using {a.font} ({a.font_name})")
    sub = dict(sub, font_name=a.font_name)
    fps, W, H = int(vid["fps"]), int(vid["w"]), int(vid["h"])
    ff = C.ffmpeg()
    vdir = C.video_dir(a.video)
    name = C.video_name(vdir)
    timing = C.read_json(os.path.join(vdir, "timing.json"))
    rdir = os.path.join(C.ROOT, "renders", name, a.quality)
    work = os.path.join(rdir, "_montage")
    os.makedirs(work, exist_ok=True)

    # 1) images: every shot's PNGs in order (numbered links), or the images-only video
    seq = os.path.join(work, "seq")
    k = sum(int(v["frames"]) for v in timing["shots"].values())
    if not a.video_src:
        shutil.rmtree(seq, ignore_errors=True)
        os.makedirs(seq)
        k = 0
        for i in sorted(int(x) for x in timing["shots"]):
            n = int(timing["shots"][str(i)]["frames"])
            d = os.path.join(rdir, f"shot{i:02d}")
            frames = sorted(f for f in os.listdir(d) if f.endswith(".png")) if os.path.isdir(d) else []
            if not frames:
                raise SystemExit(f"shot {i} not rendered ({d})")
            for j in range(n):
                k += 1
                link_or_copy(os.path.join(d, frames[min(j, len(frames) - 1)]), os.path.join(seq, f"{k:06d}.png"))

    # 2) audio: voice + sound effects
    voice = os.path.join(vdir, "voice_final.wav")
    if not os.path.exists(voice):
        voice = os.path.join(vdir, "voice.mp3")
    inputs = ["-i", voice]
    filt = "[0:a]aformat=sample_rates=48000:channel_layouts=stereo[v];"
    mix = ["[v]"]
    for j, s in enumerate(C.read_json(os.path.join(vdir, "sfx.json"), [])):
        f = C.resolve(s["file"], vdir)
        if not os.path.exists(f):
            print("missing sound effect:", s["file"])
            continue
        inputs += ["-i", f]
        idx = len(mix)
        ms = int(s["t"] * 1000)
        trim = ""
        if s.get("dur"):
            d = float(s["dur"])
            trim = f"atrim=0:{d},afade=t=out:st={max(0, d - 0.35)}:d=0.35,"
        filt += (f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,{trim}"
                 f"volume={s.get('gain_db', -10)}dB,adelay={ms}|{ms}[s{j}];")
        mix.append(f"[s{j}]")
    dur = a.end if a.end else k / fps
    tail = f",afade=t=out:st={a.end - 0.4}:d=0.4" if a.end else ""
    filt += "".join(mix) + f"amix=inputs={len(mix)}:normalize=0:dropout_transition=0,alimiter=limit=0.95{tail}[a]"
    audio = os.path.join(work, "audio.wav")
    if a.audio:
        audio = C.resolve(a.audio, vdir)
    else:
        run([ff, "-y", "-v", "error"] + inputs + ["-filter_complex", filt, "-map", "[a]", "-t", str(dur), audio])

    # 3) picture + subtitles + audio
    vf = "format=yuv420p"
    if not a.no_subs:
        font = C.resolve(a.font)
        if not os.path.exists(font):
            print(f"WARNING: font file not found ({a.font}): subtitles will use a default font")
        ass = os.path.join(work, "subs.ass")
        write_ass(C.read_json(os.path.join(vdir, "words.json")), ass, sub, W, H)
        fontsdir = os.path.dirname(font) if os.path.exists(font) else work
        vf = f"subtitles='{filter_path(ass)}':fontsdir='{filter_path(fontsdir)}',format=yuv420p"
    out = os.path.join(vdir, a.out or f"{name}_{a.quality}.mp4")
    src = (["-i", C.resolve(a.video_src, vdir)] if a.video_src
           else ["-framerate", str(fps), "-i", os.path.join(seq, "%06d.png")])
    ov_in, vmap = [], ["-map", "0:v", "-vf", vf]
    ovs = C.read_json(os.path.join(vdir, "overlays.json"), [])
    logo = C.resolve(st["logo"]) if st.get("logo") and not a.no_logo else ""
    if logo and not os.path.exists(logo):
        print("WARNING: logo not found:", st["logo"])
        logo = ""
    if ovs or logo:
        fc, cur = "", "[0:v]"
        for j, o in enumerate(ovs):
            ov_in += ["-framerate", str(fps), "-i", os.path.join(vdir, o["seq"])]
            fc += f"[{2 + j}:v]setpts=PTS+{float(o['t0']):.3f}/TB[o{j}];{cur}[o{j}]overlay=0:0:eof_action=repeat[w{j}];"
            cur = f"[w{j}]"
        if logo:                                       # our round logo in the top-left corner, slightly see-through
            lg = st.get("logo_px", 150)
            ov_in += ["-loop", "1", "-i", logo]
            fc += (f"[{2 + len(ovs)}:v]scale={lg}:{lg},format=rgba,colorchannelmixer=aa={st.get('logo_alpha', 0.85)}[lg];"
                   f"{cur}[lg]overlay={st.get('logo_x', 40)}:{st.get('logo_y', 150)}:shortest=1[wl];")
            cur = "[wl]"
        fc += f"{cur}{vf}[vout]"
        vmap = ["-filter_complex", fc, "-map", "[vout]"]
    run([ff, "-y", "-v", "error"] + src + ["-i", audio] + ov_in + vmap + ["-map", "1:a",
        "-c:v", "libx264", "-preset", os.environ.get("X264_PRESET", vid["preset"]), "-crf", str(vid["crf"]),
        "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-t", str(dur), "-movflags", "+faststart", out])
    print(f"OK {out}: {C.duration(out):.2f} s, {C.lufs(out)} LUFS")


if __name__ == "__main__":
    main()
