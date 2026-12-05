import sys, textwrap
from PIL import Image, ImageDraw, ImageFont
lines_in = open(sys.argv[1]).read().rstrip('\n').split('\n'); out = sys.argv[2]; title = sys.argv[3]
W = 104
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 26)
FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 26)
FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
rows = []
for l in lines_in:
    kind = 'cmd' if l.startswith('$ ') else ('hi' if l.startswith('[table store]') else 'out')
    for i, w in enumerate(textwrap.wrap(l, W, subsequent_indent='   ', drop_whitespace=False) or ['']): rows.append((kind, w))
lh = 36; pad = 30; top = 64
img = Image.new('RGB', (2000, top + pad + lh * len(rows) + pad), (38, 38, 38)); d = ImageDraw.Draw(img)
for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): d.ellipse((24 + i * 34, 20, 46 + i * 34, 42), fill=c)
tw = d.textlength(title, font=FT); d.text(((2000 - tw) / 2, 18), title, font=FT, fill=(200, 200, 200))
y = top + pad
for kind, t in rows:
    if kind == 'cmd': d.text((pad, y), t, font=FB, fill=(152, 195, 121))
    elif kind == 'hi': d.text((pad, y), t, font=FB, fill=(97, 175, 239))
    else: d.text((pad, y), t, font=F, fill=(220, 220, 220))
    y += lh
img.save(out); print(img.size)
