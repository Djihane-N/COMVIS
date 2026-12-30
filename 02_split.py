import random, shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

root, out = Path("IP102/IP102"), Path("dataset")
IDS = ["37", "86", "23", "62", "27", "10"]
NAMES = ["flea beetle", "Prodenia litura", "army worm", "oides decempunctata",
         "english grain aphid", "rice water weevil", "Pieris brassicae"]

def read(split):
    data = {}
    for line in (root / f"ImageSets/Main/{split}.txt").read_text().splitlines():
        if not line.strip():
            continue
        i = line.split()[0]
        objs = []
        for o in ET.parse(root / f"Annotations/{i}.xml").findall("object"):
            c = o.findtext("name", "").strip()
            if c in IDS:
                b = [float(o.findtext(f"bndbox/{k}")) for k in ("xmin", "ymin", "xmax", "ymax")]
                objs.append((IDS.index(c), b))
        if objs:
            data[i] = objs
    return data

trainval, test = read("trainval"), read("test")

def count(ids, c):
    return sum(k == c for i in ids for k, _ in trainval[i])

# val = 15 % des boites de chaque classe (classe la plus rare d'abord)
rng, val = random.Random(42), set()
for c in sorted(range(6), key=lambda c: count(trainval, c)):
    target = round(0.15 * count(trainval, c))
    pool = sorted(i for i in trainval if i not in val and count([i], c) > 0)
    rng.shuffle(pool)
    for i in pool:
        if count(val, c) + count([i], c) <= target:
            val.add(i)

splits = {"train": sorted(set(trainval) - val), "val": sorted(val), "test": sorted(test)}
shutil.rmtree(out, ignore_errors=True)
Path("data").mkdir(exist_ok=True)

for split, ids in splits.items():
    (out / "images" / split).mkdir(parents=True)
    (out / "labels" / split).mkdir(parents=True)
    src = test if split == "test" else trainval
    for i in ids:
        img = root / f"JPEGImages/{i}.jpg"
        shutil.copy(img, out / "images" / split)
        W, H = Image.open(img).size
        rows = [f"{c} {(x1+x2)/2/W:.6f} {(y1+y2)/2/H:.6f} {(x2-x1)/W:.6f} {(y2-y1)/H:.6f}"
                for c, (x1, y1, x2, y2) in src[i]]
        (out / "labels" / split / f"{i}.txt").write_text("\n".join(rows) + "\n")
    Path(f"data/{split}.txt").write_text("\n".join(ids) + "\n")
    print(f"\n{split} : {len(ids)} photos")
    for c in range(6):
        n = sum(k == c for i in ids for k, _ in src[i])
        pct = f" ({100 * n / count(trainval, c):.1f} %)" if split == "val" else ""
        print(f"  {NAMES[c]} : {n} boites{pct}")

(out / "data.yaml").write_text(
    f"path: {out.resolve()}\ntrain: images/train\nval: images/val\ntest: images/test\n"
    f"names: {dict(enumerate(NAMES))}\n")