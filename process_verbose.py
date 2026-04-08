
from pathlib import Path
import csv, time
from pathlib import Path
import csv, time
from PIL import Image, ImageOps
import sys

DATA_DIR = Path("data")
IMAGES_DIR = DATA_DIR / "images"
CSV = list(DATA_DIR.glob("promotion*.csv")) + list(DATA_DIR.glob("promo*.csv")) + list(DATA_DIR.glob("*.csv"))
CSV = CSV[0] if CSV else None


def read_csv(path):
    with path.open(encoding="utf-8") as f:
        rows = list(csv.reader(f))
    header = rows[0] if rows else []
    data = rows[1:] if len(rows) > 1 else []
    return header, data


def fit_and_fill_simple(im, tw, th):
    sw, sh = im.size
    scale = max(tw / sw, th / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    im2 = im.resize((nw, nh), Image.Resampling.LANCZOS) if (nw <= sw and nh <= sh) else im.resize((nw, nh))
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return im2.crop((left, top, left + tw, top + th))


if not CSV:
    print("Aucun CSV trouvé dans data/. Abandon.")
    sys.exit(1)

header, rows = read_csv(CSV)
print("CSV trouvé:", CSV)
print("Total étudiants (lignes data):", len(rows))
print("Traitement des images dans:", IMAGES_DIR)
if not IMAGES_DIR.exists():
    print("Dossier images/ introuvable.")
    sys.exit(1)

out_dir = Path("diag_out")
out_dir.mkdir(exist_ok=True)

TW, TH = 200, 300

start = time.time()
for i, r in enumerate(rows, start=1):
    sid = r[0].strip()
    found = None
    for ext in ("jpg", "jpeg", "png", "JPG", "PNG", "JPEG"):
        p = IMAGES_DIR / f"{sid}.{ext}"
        if p.exists():
            found = p
            break
    if not found:
        for p in IMAGES_DIR.iterdir():
            if p.is_file() and sid in p.stem:
                found = p
                break
    if not found:
        print(f"[{i}/{len(rows)}] ID {sid} — IMAGE MANQUANTE")
        continue
    try:
        im = Image.open(found)
        print(f"[{i}/{len(rows)}] {found.name} => {im.width}x{im.height}  ", end="")
        thumb = fit_and_fill_simple(im, TW, TH)
        thumb_bw = ImageOps.grayscale(thumb)
        outp = out_dir / f"{sid}_thumb.jpg"
        thumb_bw.save(outp, quality=85)
        print("-> OK (vignette enregistrée)")
    except Exception as e:
        print(f"-> ERREUR: {e}")
end = time.time()
print(f"Terminé en {end-start:.2f}s. Vignettes dans {out_dir}.")
