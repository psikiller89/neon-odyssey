"""Render a specimen/key sheet of every Neon language font (PNG pages)."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from gen_fonts import LANGS, OUT
LABEL = {"common": "Common", "sign": "Common Sign Language", "smugglersslang": "Smuggler's Slang", "signal": "SIGNAL"}
def specimen(keys, path, size=46):
    W, rowh = 2000, 300
    img = Image.new("RGB", (W, rowh * len(keys) + 40), "white"); d = ImageDraw.Draw(img)
    lab = ImageFont.truetype("DejaVuSans-Bold.ttf", 30); small = ImageFont.truetype("DejaVuSans.ttf", 20)
    for r, k in enumerate(keys):
        fam, disp, _, _ = LANGS[k]; f = ImageFont.truetype(os.path.join(OUT, fam + ".ttf"), size); y = 20 + r * rowh
        d.text((20, y), f"{LABEL.get(k, k.title())}  -  font \"{disp}\"", font=lab, fill="black")
        x = 20
        for c in "abcdefghijklmnopqrstuvwxyz0123456789":
            if x > W - 60: break
            d.text((x + 14, y + 50), c, font=small, fill=(150, 0, 120)); d.text((x, y + 75), c, font=f, fill="black"); x += 54
        d.text((20, y + 170), "The ship leaves at dawn, friend.", font=f, fill=(20, 20, 90))
        d.line([(0, y + rowh - 12), (W, y + rowh - 12)], fill=(200, 200, 200))
    img.save(path)
if __name__ == "__main__":
    keys = list(LANGS); per = int(sys.argv[2]) if len(sys.argv) > 2 else 9; out = sys.argv[1]
    for i in range(0, len(keys), per): specimen(keys[i:i + per], f"{out}-{i // per + 1}.png")
