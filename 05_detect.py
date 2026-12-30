import csv
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw

def dhash(img):
    g = list(img.convert("L").resize((9, 8)).getdata())
    return sum(1 << (r*8 + c) for r in range(8) for c in range(8) if g[r*9+c] > g[r*9+c+1])

def iou(a, b):
    iw = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    ih = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = iw * ih
    union = (a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - inter
    return inter / union if union > 0 else 0

issues, items = [], []
for split in ["test", "val", "train"]:
    for path in sorted(Path(f"dataset/images/{split}").glob("*.jpg")):
        img = Image.open(path)
        W, H = img.size
        items.append((split, path, dhash(img)))
        if split == "test":   # le test est intouchable
            continue
        boxes = []
        label = Path(f"dataset/labels/{split}/{path.stem}.txt")
        for n, row in enumerate(label.read_text().splitlines()):
            c, x, y, w, h = map(float, row.split())
            b = [x-w/2, y-h/2, x+w/2, y+h/2]
            if min(b) < -0.001 or max(b) > 1.001:
                issues.append((split, path.stem, "hors_image", f"ligne {n}"))
            if w*W < 8 or h*H < 8:
                issues.append((split, path.stem, "boite_trop_petite", f"ligne {n}"))
            for m, (c2, b2) in enumerate(boxes):
                if iou(b, b2) > 0.9:
                    kind = "boite_double" if c == c2 else "classes_en_conflit"
                    issues.append((split, path.stem, kind, f"lignes {m} et {n}"))
            boxes.append((c, b))

pairs = []
for i, (s1, p1, h1) in enumerate(items):
    for s2, p2, h2 in items[:i]:
        if s1 != "test" and bin(h1 ^ h2).count("1") <= 4:
            kind = "fuite_test" if s2 == "test" else "fuite_val" if s1 != s2 else "image_double"
            issues.append((s1, p1.stem, kind, f"{s2}/{p2.stem}"))
            pairs.append((p1, p2))

with open("data/label_noise.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["split", "image", "probleme", "detail"])
    writer.writerows(issues)
print(Counter(i[2] for i in issues) or "Aucun probleme")

if pairs:
    sheet = Image.new("RGB", (640, 320 * min(len(pairs), 12)), "white")
    for row, pair in enumerate(pairs[:12]):
        for col, p in enumerate(pair):
            im = Image.open(p).convert("RGB")
            im.thumbnail((320, 320))
            ImageDraw.Draw(im).text((4, 4), p.stem, fill="red")
            sheet.paste(im, (col * 320, row * 320))
    sheet.save("duplicates.jpg")
    print("OK : duplicates.jpg")