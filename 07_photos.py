import csv, json, sys, urllib.parse, urllib.request
from pathlib import Path

ETUDIANT, STADE, N, PAGE = "Djihane", "adulte", 30, 1
folder = Path("data/nouvel_insecte/images")
table = Path("data/photos.csv")
folder.mkdir(parents=True, exist_ok=True)
FIELDS = ["fichier", "lien", "auteur", "licence", "date", "stade", "etudiant", "partie"]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "projet-etudiant-pest/1.0"})
    return urllib.request.urlopen(req, timeout=30).read()

rows = list(csv.DictReader(table.open(encoding="utf-8"))) if table.exists() else []

if "finaliser" in sys.argv:   # garde seulement les photos non supprimees
    rows = [r for r in rows if (folder / r["fichier"]).exists()]
else:
    query = urllib.parse.urlencode({
        "taxon_name": "Pieris brassicae", "term_id": 1,
        "term_value_id": 6 if STADE == "jeune" else 2,   # 6 = larve, 2 = adulte
        "photo_license": "cc0,cc-by,cc-by-nc", "quality_grade": "research",
        "per_page": 200, "page": PAGE})
    results = json.loads(get("https://api.inaturalist.org/v1/observations?" + query))["results"]
    links, authors, added = {r["lien"] for r in rows}, set(), 0
    for obs in results:
        user = obs["user"]["login"]
        photos = [p for p in obs["photos"] if p.get("license_code") in ("cc0", "cc-by", "cc-by-nc")]
        if added >= N or not photos or obs["uri"] in links or user in authors:
            continue
        name = f"pieris_{STADE}_{obs['id']}.jpg"
        (folder / name).write_bytes(get(photos[0]["url"].replace("square", "large")))
        rows.append(dict(zip(FIELDS, [name, obs["uri"], user, photos[0]["license_code"].upper(),
                                      obs.get("observed_on") or "", STADE, ETUDIANT, ""])))
        authors.add(user)
        added += 1

with table.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, FIELDS)
    w.writeheader()
    w.writerows(rows)
print("photos dans photos.csv :", len(rows))