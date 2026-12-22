"""Build the printable alphabet key (PDF) for the Neon Odyssey language fonts."""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from font_specimen import specimen
from gen_fonts import LANGS
out = sys.argv[1]; keys = list(LANGS); pages = []
for i in range(0, len(keys), 7):
    p = f"/tmp/neon-key-{i}.png"; specimen(keys[i:i + 7], p); pages.append(Image.open(p).convert("RGB"))
pages[0].save(out, save_all=True, append_images=pages[1:], resolution=200)
