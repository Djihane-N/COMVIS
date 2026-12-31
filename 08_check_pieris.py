from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw

base = Path("data/nouvel_insecte")
images = sorted((base / "images").glob("*.jpg"))
sheet = Image.new("RGB", (6 * 320, 6 * 320), "white")
classes, missing, total = Counter(), [], 0

for n, path in enumerate(images):
    img = Image.open(path).convert("RGB")
    img.thumbnail((320, 320))
    draw = ImageDraw.Draw(img)
    W, H = img.size
    label = base / "labels" / f"{path.stem}.txt"
    rows = label.read_text().split("\n") if label.exists() else []
    rows = [r.split() for r in rows if r.strip()]
    if not rows:
        missing.append(path.name)
    for r in rows:
        classes[r[0]] += 1
        total += 1
        x, y, w, h = map(float, r[1:])
        draw.rectangle([(x-w/2)*W, (y-h/2)*H, (x+w/2)*W, (y+h/2)*H], outline="red", width=3)
    draw.text((4, 4), path.stem, fill="red")
    sheet.paste(img, ((n % 6) * 320, (n // 6) * 320))

sheet.save("check_pieris.jpg")
print("photos :", len(images), "| boites :", total)
print("classes :", dict(classes))
print("sans boite :", missing or "aucune")