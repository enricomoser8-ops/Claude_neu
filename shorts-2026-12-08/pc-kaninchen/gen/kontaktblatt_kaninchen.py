# Kontaktblatt fuer den Papercraft-Short (kaninchen): pro Szene 2 Bilder (kurz nach dem Schnitt, kurz vor dem naechsten),
# beschriftet mit Szene + Zeit, aus dem fertigen MP4 -> out/kontaktblatt_<name>.jpg
# Aufruf: python3 gen/kontaktblatt_kaninchen.py [out/probe_platzhalter.mp4]
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..'))
MP4 = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'probe_platzhalter.mp4')
TL = json.load(open(os.path.join(ROOT, 'data', 'timeline.json'), encoding='utf-8'))
TW, TH, COLS = 216, 384, 8
font = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 16)
picks = []
for s in TL['scenes']:
    a, b = s['start'], s['end']
    picks.append((s['id'], min(b - 0.05, a + 0.2))); picks.append((s['id'], max(a + 0.25, b - 0.12)))
tmp = os.path.join(ROOT, 'out', 'tmp', 'kb'); os.makedirs(tmp, exist_ok=True)
tiles = []
for i, (sid, t) in enumerate(picks):
    p = os.path.join(tmp, '%03d.png' % i)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % t, '-i', MP4, '-frames:v', '1', '-vf', 'scale=%d:%d' % (TW, TH), p], check=True)
    im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im)
    d.rectangle((0, TH - 24, TW, TH), fill=(0, 0, 0)); d.text((6, TH - 21), '%s %.2fs' % (sid, t), font=font, fill=(255, 255, 255))
    tiles.append(im)
rows = (len(tiles) + COLS - 1) // COLS
sheet = Image.new('RGB', (COLS * TW, rows * TH), (30, 30, 30))
for i, im in enumerate(tiles): sheet.paste(im, ((i % COLS) * TW, (i // COLS) * TH))
out = os.path.join(ROOT, 'out', 'kontaktblatt_%s.jpg' % os.path.splitext(os.path.basename(MP4))[0])
sheet.save(out, quality=88); print(out, len(tiles), 'Bilder')
