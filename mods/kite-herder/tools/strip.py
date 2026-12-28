"""The strip over the launcher and the recent threads: the far end of the same sky at each hour, its top corners cut to the dialog's.
Usage: strip.py <art folder with the land in it> [folder to write to]"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from paint import CHROME, S, TOP, mix, rgb, step
import lacquer
ART, OUT = sys.argv[1], sys.argv[-1]; HAZE = {'light': CHROME, 'dark': lacquer.CHROME}  # what the land fades into, far below
W, H, R = round(638 * S), round(78 * S), 11 * S
big = Image.new('L', (W * 4, H * 4), 0); ImageDraw.Draw(big).rounded_rectangle((0, 0, W * 4 - 1, H * 8), R * 4, fill=255)
for look in ('light', 'dark'):
    for hour in ('dawn', 'day', 'dusk', 'night'):
        im = Image.open(f'{ART}/back-{hour}-{look}.png').convert('RGBA'); im.alpha_composite(Image.open(f'{ART}/front-{hour}-{look}.png').convert('RGBA'))
        x, y = round(1130 * S), round(34 * S); cut = np.asarray(im.convert('RGB').crop((x, y, x + W, y + H)), np.float32) / 255
        cut = mix(cut, rgb(HAZE[look]), np.broadcast_to(step(106, 125.4, (np.arange(y, y + H)[:, None] + TOP + .5) / S), (H, W)))
        cut = Image.fromarray((cut * 255 + .5).astype('uint8')); cut.putalpha(big.resize((W, H), Image.LANCZOS))
        cut.save(f'{OUT}/launch-{hour}-{look}.png', optimize=True)
print(cut.size)
