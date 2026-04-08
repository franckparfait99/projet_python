#!/usr/bin/env python3
import argparse, textwrap, time
from pathlib import Path
from typing import List, Dict
from PIL import Image, ImageDraw, ImageFont, ImageOps
def manual_resize_nearest(pil_img: Image.Image, new_w: int, new_h: int) -> Image.Image:
    src = pil_img.convert('RGBA')
    src_w, src_h = src.size
    dst = Image.new('RGBA', (new_w, new_h))
    src_px = src.load(); dst_px = dst.load()
    for y in range(new_h):
        sy = int(y * src_h / new_h)
        if sy >= src_h: sy = src_h - 1
        for x in range(new_w):
           
            sx = int(x * src_w / new_w)
            if sx >= src_w: sx = src_w - 1
            dst_px[x, y] = src_px[sx, sy]
    return dst

def manual_box_blur(pil_img: Image.Image, radius: int = 1) -> Image.Image:
    src = pil_img.convert('RGBA')
    w, h = src.size
    src_px = src.load()
    dst = Image.new('RGBA', (w, h))
    dst_px = dst.load()
    kr = max(0, int(radius))
    for y in range(h):
        y0 = max(0, y - kr); y1 = min(h - 1, y + kr)
        for x in range(w):
            x0 = max(0, x - kr); x1 = min(w - 1, x + kr)
            r_tot = g_tot = b_tot = a_tot = count = 0
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    r,g,b,a = src_px[xx, yy]
                    r_tot += r; g_tot += g; b_tot += b; a_tot += a
                    count += 1
            dst_px[x, y] = (r_tot//count, g_tot//count, b_tot//count, a_tot//count)
    return dst

def fit_and_fill(im: Image.Image, target_w: int, target_h: int) -> Image.Image:
    src = im.convert("RGBA")
    sw, sh = src.size
    if sw == 0 or sh == 0:
        return Image.new("RGBA", (target_w, target_h), (230,230,230))
    scale = max(target_w / sw, target_h / sh)
    new_w = max(1, int(sw * scale)); new_h = max(1, int(sh * scale))
    if new_w > sw or new_h > sh:
        resized = manual_resize_nearest(src, new_w, new_h)
    else:
        try:
            resized = src.resize((new_w, new_h), Image.Resampling.LANCZOS)
        except:
            resized = src.copy()
    left = (new_w - target_w) // 2; top = (new_h - target_h) // 2
    cropped = resized.crop((left, top, left + target_w, top + target_h))
    return cropped

def find_csv_file(data_dir: str) -> Path:
    p = Path(data_dir)
    candidates = list(p.glob("promotion*.csv")) + list(p.glob("promo*.csv")) + list(p.glob("students*.csv")) + list(p.glob("*.csv"))
    return candidates[0] if candidates else None

def read_students_csv(csv_path: Path) -> List[Dict]:
    import csv, unicodedata
    def norm(s):
        if s is None: return ""
        s = s.strip().lstrip('\ufeff')
        s = unicodedata.normalize("NFKD", s).encode("ascii","ignore").decode("ascii").lower()
        return s.replace(" ", "_").replace("-", "_")
    students = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)
    if not rows:
        return students
    first = rows[0]; normalized = [norm(c) for c in first]
    wanted = {"id":("id","identifiant"), "prenom":("prenom","prénom"), "nom":("nom","name"), "role":("delegue","délégué","role"), "blur":("floutage","blur","flou")}
    header_present = any(any(tok in cell for tok in sum(wanted.values(), ())) for cell in normalized)
    if header_present:
        idx={}
        for key, variants in wanted.items():
            for v in variants:
                if v in normalized:
                    idx[key]=normalized.index(v); break
        data_rows = rows[1:]
    else:
        idx={"id":0,"prenom":1,"nom":2,"role":3,"blur":4}
        data_rows = rows
    for r in data_rows:
        while len(r) < max(idx.values())+1:
            r.append("")
        sid = r[idx.get("id",0)].strip()
        prenom = r[idx.get("prenom",1)].strip()
        nom = r[idx.get("nom",2)].strip()
        role_raw = r[idx.get("role",3)].strip().lower()
        blur_raw = r[idx.get("blur",4)].strip().lower()
        try:
            role = int(float(role_raw)) if role_raw!="" else 0
        except:
            role = 2 if any(k in role_raw for k in ("sup","supp","suppl")) else 1 if any(k in role_raw for k in ("del","deleg","oui","yes","1")) else 0
        blur = blur_raw in ("1","true","oui","yes","vrai","y","t")
        students.append({"id":sid,"prenom":prenom,"nom":nom,"role":role,"blur":blur})
    return students

def find_photo(data_dir: str, sid: str) -> Path:
    base_places = [Path(data_dir)/"images", Path(data_dir)/"photos", Path(data_dir)]
    exts = ("jpg","jpeg","png","JPG","PNG","JPEG")
    if not sid: return None
    for p in base_places:
        if not p.exists(): continue
        for e in exts:
            c = p / f"{sid}.{e}"
            if c.exists(): return c
    for p in base_places:
        if not p.exists(): continue
        for file in p.iterdir():
            if file.is_file() and sid in file.stem:
                return file
    return None

def find_logo(ressources_dir: str) -> Path:
    p = Path(ressources_dir)
    preferred = p / "SUPINFO_LOGO_QUADRI.jpg"
    if preferred.exists(): return preferred
    for name in ("logo.png","SUPINFO_LOGO_QUADRI.png","SUPINFO_LOGO_QUADRI.jpeg","SUPINFO_LOGO_QUADRI.JPG"):
        cand = p / name
        if cand.exists(): return cand
    for f in p.iterdir():
        if f.is_file() and ("logo" in f.name.lower() or "supinfo" in f.name.lower()):
            return f
    return None

def paste_badge(page: Image.Image, x: int, y: int, role: int, scale: float = 1.0):
    d = ImageDraw.Draw(page)
    r = int(max(10, 10 * scale))
    if role == 1:
        color = (255,205,0); text = "D"; outline = (120,80,0)
    elif role == 2:
        color = (200,200,200); text = "S"; outline = (120,120,120)
    else:
        return
    bbox = (x, y, x + 2*r, y + 2*r)
    d.ellipse(bbox, fill=color, outline=outline, width=max(1, int(1*scale)))
    try:
        f = ImageFont.truetype("arial.ttf", max(12, int(14*scale)))
    except:
        f = ImageFont.load_default()
    tb = d.textbbox((0,0), text, font=f)
    tw = tb[2] - tb[0]; th = tb[3] - tb[1]
    d.text((x + r - tw/2, y + r - th/2), text, font=f, fill=(0,0,0))

# --- génération de pages avec messages détaillés (verbose) ---

def make_cover(data_dir: str, ressources_dir: str, title: str, a4_w: int, a4_h: int) -> Image.Image:
    page = Image.new("RGB", (a4_w, a4_h), (255,255,255))
    d = ImageDraw.Draw(page)
    logo = find_logo(ressources_dir)
    if logo:
        try:
            im = Image.open(logo)
            im.thumbnail((int(a4_w*0.5), int(a4_h*0.25)), Image.Resampling.LANCZOS)
            page.paste(im, ((a4_w - im.width)//2, int(a4_h*0.08)), im.convert("RGBA"))
        except Exception as e:
            print("Avertissement : problème logo:", e)
    try:
        font_title = ImageFont.truetype("arial.ttf", int(40 * a4_w / 2100))
    except:
        font_title = ImageFont.load_default()
    bbox = d.textbbox((0,0), title, font=font_title)
    tw = bbox[2] - bbox[0]; th = bbox[3] - bbox[1]
    d.text(((a4_w - tw)//2, int(a4_h*0.45)), title, font=font_title, fill=(0,0,80))
    return page

def make_class_page(data_dir: str, a4_w: int, a4_h: int) -> Image.Image:
    page = Image.new("RGB", (a4_w, a4_h), (255,255,255))
    candidates = list(Path(data_dir).glob("photo_classe.*"))
    if not candidates:
        for f in Path(data_dir).rglob("*"):
            if f.is_file() and "photo" in f.name.lower():
                candidates.append(f)
    if candidates:
        try:
            img = Image.open(candidates[0])
            max_w = int(a4_w * 0.9); max_h = int(a4_h * 0.75)
            ratio = min(max_w / img.width, max_h / img.height, 1.0)
            new_w = int(img.width * ratio); new_h = int(img.height * ratio)
            if img.width < new_w or img.height < new_h:
                img_rs = manual_resize_nearest(img, new_w, new_h)
            else:
                img_rs = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
            page.paste(img_rs.convert("RGB"), ((a4_w - new_w)//2, int(a4_h*0.08)))
        except Exception as e:
            print("Avertissement photo de classe:", e)
    return page

def make_student_pages(data_dir: str, students: List[Dict], with_quotes: bool, bw: bool, a4_w: int, a4_h: int) -> List[Image.Image]:
    pages = []
    rows, cols = ((2,5) if with_quotes else (3,5)) if a4_w > a4_h else ((3,3) if with_quotes else (5,3))
    per_page = rows * cols
    try:
        font_name = ImageFont.truetype("arial.ttf", int(16*a4_w/2100))
        font_quote = ImageFont.truetype("arial.ttf", int(12*a4_w/2100))
    except:
        font_name = ImageFont.load_default(); font_quote = ImageFont.load_default()
    total = len(students)
    processed = 0
    for i in range(0, total, per_page):
        chunk = students[i:i+per_page]
        page = Image.new("RGB", (a4_w, a4_h), (255,255,255))
        draw = ImageDraw.Draw(page)
        margin_x = int(a4_w*0.05); margin_y = int(a4_h*0.06)
        cell_w = (a4_w - 2*margin_x)//cols
        cell_h = (a4_h - 2*margin_y)//rows
        photo_h = int(cell_h*0.55) if with_quotes else int(cell_h*0.65)
        name_h = int(cell_h*0.15)
        print(f"Génération de la page pour les étudiants {i+1}..{i+len(chunk)} (par_page={per_page})")
        for idx, s in enumerate(chunk):
            processed += 1
            print(f"  [{processed}/{total}] traitement ID {s.get('id')}")
            r = idx // cols; c = idx % cols
            x0 = margin_x + c*cell_w; y0 = margin_y + r*cell_h
            p = find_photo(data_dir, s['id'])
            target_w = int(cell_w * 0.9); target_h = photo_h

            if p and p.exists():
                try:
                    im = Image.open(p)
                except Exception as e:
                    print("    avertissement ouverture image:", e)
                    im = Image.new("RGBA", (target_w, target_h), (230,230,230))
            else:
                print("    image manquante, placeholder utilisé")
                im = Image.new("RGBA", (target_w, target_h), (230,230,230))

            im_rs = fit_and_fill(im, target_w, target_h)

            if bw:
                try:
                    im_rs = ImageOps.grayscale(im_rs).convert("RGBA")
                except:
                    pass

            if s.get('blur', False):
                print("    application du flou")
                im_rs = manual_box_blur(im_rs, radius=1)

            px = x0 + (cell_w - target_w)//2
            py = y0
            page.paste(im_rs.convert("RGB"), (px, py))

            if s.get('role',0) in (1,2):
                paste_badge(page, px + target_w - int(18*a4_w/2100), py + int(8*a4_h/2100), s.get('role',0), scale=a4_w/2100)

            name_line = f"{s.get('prenom','')} {s.get('nom','')}"
            try:
                font_name_local = ImageFont.truetype("arial.ttf", max(14, int(18*a4_w/2100)))
            except:
                font_name_local = font_name
            wrapped = textwrap.fill(name_line, width=20)
            tb_name = draw.textbbox((0,0), wrapped, font=font_name_local)
            tw_name = tb_name[2] - tb_name[0]
            draw.text((x0 + (cell_w - tw_name)//2, py + photo_h), wrapped, font=font_name_local, fill=(0,0,0))

            if with_quotes:
                quote_path = Path(data_dir)/"citations"/f"{s.get('id')}.txt"
                if quote_path.exists():
                    try:
                        qtext = quote_path.read_text(encoding='utf-8').strip()
                        lines = textwrap.wrap(qtext, width=36)
                        ty = py + photo_h + int(name_h * 1.1)
                        try:
                            font_quote_local = ImageFont.truetype("arial.ttf", max(11, int(14*a4_w/2100)))
                        except:
                            font_quote_local = font_quote
                        for L in lines:
                            tb_line = draw.textbbox((0,0), L, font=font_quote_local)
                            draw.text((x0+5, ty), L, font=font_quote_local, fill=(30,30,30))
                            ty += tb_line[3] - tb_line[1] + 2
                    except Exception as e:
                        print("    warning quote:", e)
        pages.append(page)
    print("All student pages generated.")
    return pages

def run_yearbook(data_dir: str, ressources_dir: str, out_pdf: str, fmt: str, with_quotes: bool, bw: bool, dpi: int, promotion_name: str):
    start_all = time.time()
    if fmt == "portrait":
        a4_w = int(8.27 * dpi); a4_h = int(11.69 * dpi)
    else:
        a4_w = int(11.69 * dpi); a4_h = int(8.27 * dpi)
    csvp = find_csv_file(data_dir)
    if not csvp:
        print("ERROR: Aucun CSV trouvé dans", data_dir); return
    students = read_students_csv(csvp)
    if not students:
        print("ERROR: Aucun etudiant lu dans CSV"); return
    print(f"Chargés {len(students)} étudiants depuis {csvp}")
    pages = []
    print("Génération de la page de garde...")
    cover = make_cover(data_dir, ressources_dir, promotion_name or "Bachelor 1 - SUPINFO - 2025-2026", a4_w, a4_h)
    pages.append(cover)
    print("Génération de la page photo de classe...")
    pages.append(make_class_page(data_dir, a4_w, a4_h))
    print("Génération des pages étudiants...")
    pages.extend(make_student_pages(data_dir, students, with_quotes, bw, a4_w, a4_h))
    print(f"Enregistrement du PDF vers {out_pdf} ...")
    out_path = Path(out_pdf)
    pil_pages = [p.convert("RGB") for p in pages]
    pil_pages[0].save(out_path, "PDF", resolution=dpi, save_all=True, append_images=pil_pages[1:])
    end_all = time.time()
    print(f"Terminé. PDF enregistré dans {out_path} (durée {end_all-start_all:.2f}s)")

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data")
    p.add_argument("--ressources", default="ressources")
    p.add_argument("--format", choices=("portrait","landscape"), default="landscape")
    p.add_argument("--with-quotes", action="store_true")
    p.add_argument("--bw", action="store_true")
    p.add_argument("--out", default="yearbook_verbose.pdf")
    p.add_argument("--dpi", type=int, default=75)
    p.add_argument("--promotion-name", default=None)
    return p.parse_args()

def main():
    args = parse_args()
    run_yearbook(args.data, args.ressources, args.out, args.format, args.with_quotes, args.bw, args.dpi, args.promotion_name)

if __name__ == "__main__":
    main()
