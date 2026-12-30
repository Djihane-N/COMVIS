import random
from pathlib import Path
from PIL import Image, ImageDraw

NAMES = ["flea beetle", "Prodenia litura", "army worm", "oides decempunctata",
         "english grain aphid", "rice water weevil"]
S = 320
grid = Image.new("RGB", (4 * S, 6 * S), "white")
rng = random.Random(0)
labels = sorted(Path("dataset/labels/train").glob("*.txt"))

for c, name in enumerate(NAMES):
    pool = [p for p in labels
            if any(l.split()[0] == str(c) for l in p.read_text().splitlines())]
    for col, p in enumerate(rng.sample(pool, 4)):
        img = Image.open(f"dataset/images/train/{p.stem}.jpg").convert("RGB")
        img.thumbnail((S, S))
        draw = ImageDraw.Draw(img)
        W, H = img.size
        for line in p.read_text().splitlines():
            k, x, y, w, h = map(float, line.split())
            box = [(x - w/2) * W, (y - h/2) * H, (x + w/2) * W, (y + h/2) * H]
            draw.rectangle(box, outline="red", width=3)
        draw.rectangle([0, 0, W, 16], fill="black")
        draw.text((4, 2), f"{name} | {p.stem}", fill="white")
        grid.paste(img, (col * S, c * S))

grid.save("check.jpg")
print("OK : check.jpg")