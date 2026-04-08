from pathlib import Path
from PIL import Image
import csv

data_dir = Path("data")
images_dir = data_dir / "images"
csv_path = list(data_dir.glob("promotion*.csv")) + list(data_dir.glob("promo*.csv")) + list(data_dir.glob("*.csv"))
csv_path = csv_path[0] if csv_path else None

print("Images dans :", images_dir)
if images_dir.exists():
    files = sorted([p for p in images_dir.iterdir() if p.is_file()])
    for p in files:
        try:
            im = Image.open(p)
            print(f"{p.name} — {im.width}x{im.height} px — {p.stat().st_size//1024} KB")
            im.close()
        except Exception as e:
            print(f"{p.name} — ERREUR à l'ouverture: {e}")
else:
    print("Dossier images/ introuvable.")

if csv_path:
    print("\nCSV trouvé:", csv_path)
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    print("Lignes CSV (y compris header) :", len(rows))
    print("Aperçu 1ère ligne(s):", rows[:2])
else:
    print("Aucun CSV trouvé dans data/")
