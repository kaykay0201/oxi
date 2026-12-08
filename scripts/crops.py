# Stacks the same crop of several page renders with a label strip above each.
import sys
from PIL import Image, ImageDraw, ImageFont
out, box = sys.argv[1], tuple(int(v) for v in sys.argv[2].split(','))
items = [a.split('=', 1) for a in sys.argv[3:]]
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
tiles = []
for label, path in items:
    im = Image.open(path).convert('RGB').crop(box)
    t = Image.new('RGB', (im.width, im.height + 36), 'white')
    ImageDraw.Draw(t).text((8, 6), label, fill=(20, 20, 20), font=font)
    t.paste(im, (0, 36)); tiles.append(t)
W = max(t.width for t in tiles); H = sum(t.height for t in tiles) + 12 * (len(tiles) - 1)
c = Image.new('RGB', (W, H), (200, 200, 200)); y = 0
for t in tiles: c.paste(t, (0, y)); y += t.height + 12
c.save(out); print(out, c.size)
