from collections import Counter
from pathlib import Path
import matplotlib.pyplot as plt
from PIL import Image

NAMES = ["flea beetle", "Prodenia litura", "army worm", "oides decempunctata",
         "english grain aphid", "rice water weevil"]
Path("stats").mkdir(exist_ok=True)
counts = {}

for split in ["train", "val", "test"]:
    boxes, sizes, per_img = Counter(), Counter(), []
    for f in Path(f"dataset/labels/{split}").glob("*.txt"):
        W, H = Image.open(f"dataset/images/{split}/{f.stem}.jpg").size
        scale = 640 / max(W, H)
        rows = f.read_text().splitlines()
        per_img.append(len(rows))
        for row in rows:
            c, _, _, w, h = map(float, row.split())
            area = w * W * scale * h * H * scale
            boxes[int(c)] += 1
            sizes["petite" if area < 32**2 else "moyenne" if area < 96**2 else "grande"] += 1
    counts[split] = [boxes[c] for c in range(6)]
    print(f"\n{split} : {len(per_img)} photos, {sum(per_img)} boites")
    print(f"  boites par photo : moyenne {sum(per_img)/len(per_img):.2f}, max {max(per_img)}")
    print("  tailles a 640 px :", dict(sizes))
    print("  desequilibre max/min :", round(max(counts[split]) / min(counts[split]), 1))

fig, axes = plt.subplots(1, 3, figsize=(15, 5), sharey=True)
for ax, (split, values) in zip(axes, counts.items()):
    ax.barh(NAMES, values)
    ax.set_title(split)
    ax.bar_label(ax.containers[0])
plt.tight_layout()
plt.savefig("stats/boites_par_classe.png", dpi=150)
print("\nOK : stats/boites_par_classe.png")