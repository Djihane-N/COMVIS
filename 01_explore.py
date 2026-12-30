import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

root = Path("IP102/IP102")
# subset 3 : numero IP102 des classes 0 a 5
CLASSES = ["37", "86", "23", "62", "27", "10"]

images = {p.stem for p in (root / "JPEGImages").iterdir()}
xmls = {p.stem: p for p in (root / "Annotations").glob("*.xml")}

for split in ["trainval", "test"]:
    lines = (root / "ImageSets/Main" / f"{split}.txt").read_text().splitlines()
    ids = [l.split()[0] for l in lines if l.strip()]
    boxes, photos = Counter(), Counter()
    for i in ids:
        if i in xmls:
            names = [o.findtext("name", "").strip()
                     for o in ET.parse(xmls[i]).findall("object")]
            boxes.update(names)
            photos.update(set(names))

    print(f"\n=== {split} : {len(ids)} photos ===")
    print("sans image :", sum(i not in images for i in ids))
    print("sans XML   :", sum(i not in xmls for i in ids))
    for new, old in enumerate(CLASSES):
        print(f"classe {new} (IP102 {old}) : {photos[old]} photos, {boxes[old]} boites")
    print("autres classes :", sum(n for c, n in boxes.items() if c not in CLASSES), "boites")