import csv, sys, zipfile
from pathlib import Path

base, table = Path("data/nouvel_insecte"), Path("data/photos.csv")

def read_csv(text):
    return list(csv.DictReader(text.lstrip("\ufeff").splitlines()))

rows = read_csv(table.read_text(encoding="utf-8"))
links = {r["lien"] for r in rows}
added = 0

with zipfile.ZipFile(sys.argv[1]) as z:
    files = {Path(n).name: n for n in z.namelist() if not n.endswith("/")}
    table_name = next(n for n in files if n.endswith(".csv"))
    for r in read_csv(z.read(files[table_name]).decode("utf-8-sig")):
        name = r["fichier"]
        label = Path(name).stem + ".txt"
        if r["lien"] in links:
            print("deja present, ignore :", name)
            continue
        if name not in files or label not in files:
            sys.exit(f"image ou label manquant : {name}")
        (base / "images" / name).write_bytes(z.read(files[name]))
        (base / "labels" / label).write_bytes(z.read(files[label]))
        rows.append(r)
        links.add(r["lien"])
        added += 1

with table.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, rows[0].keys())
    w.writeheader()
    w.writerows(rows)

print("ajoutees :", added)
for s in ["jeune", "adulte"]:
    print(s, ":", sum(r["stade"] == s for r in rows), "/ 50")