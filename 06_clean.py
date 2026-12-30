import csv, shutil
from pathlib import Path

src, dst = Path("dataset"), Path("dataset_clean")
REMOVE = ["IP010000822", "IP087001206"]   # doublons confirmes (train)

shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.cache"))
for i in REMOVE:
    (dst / "images/train" / f"{i}.jpg").unlink()
    (dst / "labels/train" / f"{i}.txt").unlink()

yaml = (src / "data.yaml").read_text()
(dst / "data.yaml").write_text(yaml.replace(str(src.resolve()), str(dst.resolve())))

ids = sorted(p.stem for p in (dst / "images/train").glob("*.jpg"))
Path("data/train_clean.txt").write_text("\n".join(ids) + "\n")

rows = [
    ["train", "IP010000822", "image_double", "copie de IP010000451", "supprime"],
    ["train", "IP087001206", "image_double", "copie de IP087001041", "supprime"],
    ["train", "IP010000382", "faux_doublon", "different de IP010000358", "garde"],
    ["train", "IP063000089", "quasi_doublon", "autre prise que IP063000087", "garde"],
    ["train", "IP023000531", "classe_douteuse", "2 chenilles dans 1 boite", "garde"],
    ["train", "IP027000189", "boites_manquantes", "pucerons non annotes", "garde"],
    ["train", "IP010000546", "classe_douteuse", "espece a verifier", "garde"],
]
with open("data/label_noise.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["split", "image", "probleme", "detail", "decision"])
    w.writerows(rows)

for split in ["train", "val", "test"]:
    print(split, ":", len(list((src / "images" / split).glob("*.jpg"))),
          "->", len(list((dst / "images" / split).glob("*.jpg"))))