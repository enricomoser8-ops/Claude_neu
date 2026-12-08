# Endbild fuer den Papercraft-Short 09.12. "Wie Groenland zu seinem Namen kam" (key groenland):
#   out/film.mp4 (Papierfilm aus render_groenland.py, ohne Ton)
#   + 0,3-s-Reinzoom mit Radial-(Zoom-)Unschaerfe auf dem ersten Bild (Alex: CapCut "Zoom 2"; der Kamera-Zoom selbst ist im Film)
#   + Untertitel: IMMER EIN Wort, mittig bei 50 % der Hoehe, weiss mit dunkler Kontur, das Wort huepft leicht und ist kurz
#     tuerkis-gruen (Alex: "Color bounce"), liegt einfach oben drauf (enno 03.12.)
#   + rundes Logo oben links (data/logo-ecke.png) die ganze Zeit
#   + stumme Folgen-Animation (Logo + Folgen-Button + Klick-Cursor, 1,5 s) direkt nach dem ersten Twist (timeline folgen)
#   + Ton: audio/groenland_mix.wav (echte Stimme) oder, fuer die Probe, audio/probe_mix.wav (Musik + SFX ohne Stimme)
# Aufruf: python3 gen/compose_groenland.py [--probe] [-o out/datei.mp4]
import argparse, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..'))
ap = argparse.ArgumentParser(); ap.add_argument('--probe', action='store_true'); ap.add_argument('-o', default=None); A = ap.parse_args()
TL = json.load(open(os.path.join(ROOT, 'data', 'timeline.json'), encoding='utf-8'))
W, Hh, FPS = 1080, 1920, 30
FILM = os.path.join(ROOT, 'out', 'film.mp4')
AUD = os.path.join(ROOT, 'audio', 'probe_mix.wav' if A.probe else 'groenland_mix.wav')
OUT = os.path.abspath(A.o) if A.o else os.path.join(ROOT, 'out', 'probe_platzhalter.mp4' if A.probe else 'groenland_final.mp4')
TMP = os.path.join(ROOT, 'out', 'tmp'); os.makedirs(TMP, exist_ok=True)
FONTDIR = os.path.join(ROOT, 'data', 'fonts')   # PC-tauglich (enno 07.12.: Zusammensetzen auch auf dem Windows-PC)
FONT_B = os.path.join(FONTDIR, 'InterDisplay-Bold.otf')
if not os.path.exists(FONT_B): FONT_B = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
if not os.path.exists(FILM): sys.exit('out/film.mp4 fehlt: erst python3 gen/render_groenland.py')
if not os.path.exists(AUD): sys.exit('%s fehlt: erst die Ton-Kette (README)' % os.path.relpath(AUD, ROOT))

# ---------------------------------------------------------------- Untertitel (ASS)
def ass_time(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return '%d:%02d:%05.2f' % (h, m, s)
def clean(w):
    w = w.strip().strip('"„“”')
    return w.rstrip('.,;:') if not w.endswith(('?', '!')) else w
words = TL['wordlist']; end = TL['end']
ev = []
for i, w in enumerate(words):
    a = w['s'] - 0.02
    b = words[i + 1]['s'] - 0.02 if i + 1 < len(words) else end
    b = min(b, max(w['e'] + 0.35, a + 0.25)) if i + 1 < len(words) and words[i + 1]['s'] - w['e'] > 0.6 else b
    txt = clean(w['w'])
    # huepfen: 72 % -> 112 % -> 100 % in 0,18 s, 14 px hoch und zurueck; tuerkis-gruen, nach 0,2 s weiss
    anim = r'{\an5\move(540,974,540,960,0,120)\fscx72\fscy72\t(0,90,\fscx112\fscy112)\t(90,180,\fscx100\fscy100)\1c&HB8E63E&\t(200,420,\1c&HFFFFFF&)}'
    ev.append('Dialogue: 0,%s,%s,Wort,,0,0,0,,%s%s' % (ass_time(a), ass_time(b), anim, txt))
ASS = os.path.join(TMP, 'subs.ass')
open(ASS, 'w', encoding='utf-8').write('''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Wort,Inter Display,104,&H00FFFFFF,&H00FFFFFF,&H00140E0A,&H64000000,-1,0,0,0,100,100,0,0,1,8,3,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
''' + '\n'.join(ev) + '\n')

# ---------------------------------------------------------------- Logo oben links (rund, ~150 px)
logo = Image.open(os.path.join(ROOT, 'data', 'logo-ecke.png')).convert('RGBA')
LOGO = os.path.join(TMP, 'logo150.png'); logo.resize((150, 150), Image.LANCZOS).save(LOGO)

# ---------------------------------------------------------------- Folgen-Animation als PNG-Folge (Ausschnitt 760 x 420)
FW, FH = 760, 420; FX, FY = (W - FW) // 2, 1190
fdir = os.path.join(TMP, 'folgen'); os.makedirs(fdir, exist_ok=True)
font = ImageFont.truetype(FONT_B, 64); fsm = ImageFont.truetype(FONT_B, 34)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def back(x):  # Ueberschwinger
    x = min(1, max(0, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
lg = logo.resize((200, 200), Image.LANCZOS)
def cursor(scale=1.0):
    s = 1.6 * scale; pts = [(0, 0), (0, 44), (11, 34), (19, 52), (27, 48), (19, 31), (34, 31)]
    im = Image.new('RGBA', (80, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    P = [(8 + x * s, 8 + y * s) for x, y in pts]
    d.polygon(P, fill=(255, 255, 255, 255), outline=(20, 14, 10, 255), width=4); return im
NF = int(round(TL['folgen']['dur'] * FPS))
for f in range(NF):
    t = f / FPS; T = TL['folgen']['dur']
    im = Image.new('RGBA', (FW, FH), (0, 0, 0, 0))
    k_in = back(t / 0.28); k_out = 1 - ease((t - (T - 0.25)) / 0.25)
    sc = max(0.01, k_in * k_out)
    card = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((30, 60, FW - 30, FH - 60), radius=60, fill=(250, 244, 230, 245), outline=(40, 28, 18, 255), width=5)
    card.alpha_composite(lg, (62, (FH - 200) // 2))
    clicked = t >= 0.78
    bx0, by0, bx1, by1 = 300, 140, 690, 280
    pressed = 0.74 <= t < 0.86
    col = (232, 65, 60, 255) if not clicked else (120, 120, 120, 255)
    if pressed: bx0, by0, bx1, by1 = bx0 + 8, by0 + 6, bx1 - 8, by1 - 6
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=(by1 - by0) // 2, fill=col)
    label = 'Folgen' if not clicked else 'Gefolgt'
    tw = d.textlength(label, font=font); d.text(((bx0 + bx1) / 2 - tw / 2, (by0 + by1) / 2 - 40), label, font=font, fill=(255, 255, 255, 255))
    if sc < 0.999:
        cw, ch = max(1, int(FW * sc)), max(1, int(FH * sc)); card = card.resize((cw, ch), Image.LANCZOS)
        im.alpha_composite(card, ((FW - cw) // 2, (FH - ch) // 2))
    else: im.alpha_composite(card)
    # cursor: fliegt von unten rechts auf den Button, klickt bei 0,78 s
    if 0.18 <= t < T - 0.2:
        u = ease((t - 0.18) / 0.5); cx = int(FW + 40 + (560 - FW - 40) * u); cy = int(FH + 40 + (235 - FH - 40) * u)
        cimg = cursor(0.82 if pressed else 1.0); im.alpha_composite(cimg, (min(FW - 80, max(0, cx)), min(FH - 100, max(0, cy))))
    shadow = im.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda a: int(a * 0.35))
    out = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); out.putalpha(shadow); sh = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); sh.paste((20, 12, 6, 255), (0, 0, FW, FH)); sh.putalpha(shadow)
    base = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); base.alpha_composite(sh, (0, 8)); base.alpha_composite(im)
    base.save(os.path.join(fdir, 'f%03d.png' % f))

# ---------------------------------------------------------------- ffmpeg: Zoom-Unschaerfe, Logo, Folgen, Untertitel, Ton
t0 = TL['folgen']['start']
zb = []   # Zoom-Unschaerfe: Mittel aus 5 vergroesserten Kopien, Staerke faellt ueber 0,3 s
for i, k in enumerate([1.0, 1.025, 1.05, 1.075, 1.10]):
    zb.append('[z%d]scale=%d:%d,crop=%d:%d[zs%d]' % (i, int(W * k) // 2 * 2, int(Hh * k) // 2 * 2, W, Hh, i))
fc = ('[0:v]split=6[base][z0][z1][z2][z3][z4];' + ';'.join(zb) + ';' +
      '[zs0][zs1][zs2][zs3][zs4]mix=inputs=5:weights=1 1 1 1 1[zm];'
      '[base][zm]blend=all_expr=\'A*min(1,T/0.3)+B*(1-min(1,T/0.3))\':enable=\'lt(t,0.3)\'[v1];'
      '[v1][1:v]overlay=38:150[v2];'
      '[2:v]setpts=PTS-STARTPTS+%.3f/TB[fo];[v2][fo]overlay=%d:%d:eof_action=pass:enable=\'between(t,%.3f,%.3f)\'[v3];'
      '[v3]subtitles=subs.ass:fontsdir=%s[v]' % (t0, FX, FY, t0, t0 + TL['folgen']['dur'], os.path.relpath(FONTDIR, TMP).replace(os.sep, '/')))   # relativ (cwd=TMP), keine Laufwerks-Doppelpunkte
# two passes at a fixed bitrate so the file stays under 50 MB (paper grain is expensive for crf)
DUR = TL['end']
VKBPS = int((46e6 * 8 / DUR - 192e3) / 1000)
LOG = os.path.join(os.path.dirname(ASS), 'x264pass')
import shutil
FF = shutil.which('ffmpeg') or 'ffmpeg'
base = [FF, '-v', 'error', '-y', '-i', FILM, '-i', LOGO, '-framerate', str(FPS), '-i', os.path.join(fdir, 'f%03d.png'), '-i', AUD,
        '-filter_complex', fc, '-map', '[v]', '-c:v', 'libx264', '-preset', 'slow', '-b:v', '%dk' % VKBPS,
        '-maxrate', '%dk' % int(VKBPS * 1.6), '-bufsize', '%dk' % int(VKBPS * 2), '-pix_fmt', 'yuv420p', '-passlogfile', LOG]
subprocess.run(base + ['-pass', '1', '-an', '-f', 'mp4', os.devnull], check=True, cwd=TMP)
subprocess.run(base + ['-pass', '2', '-map', '3:a', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], check=True, cwd=TMP)
print('fertig:', OUT)
