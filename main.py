

from pathlib import Path
import csv, unicodedata, textwrap, os
from PIL import Image, ImageDraw, ImageFont


def charger_donnees_etudiants(chemin_fichier_csv):
    
    import unicodedata

    def norm(s):
        if s is None:
            return ""
        s = s.strip()
        s = s.lstrip("\ufeff")
        s = unicodedata.normalize("NFKD", s)
        s = s.encode("ascii", "ignore").decode("ascii")
        return s.strip().lower().replace(" ", "_")
    etudiants = []
    try:
        with open(chemin_fichier_csv, mode='r', encoding='utf-8') as fichier:
            lecteur = csv.reader(fichier)
            rows = list(lecteur)
            if not rows:
                print("CSV vide.")
                return None
            first = rows[0]
            normalized = [norm(c) for c in first]
            if any(x in ("id","identifiant","id_de_l_etudiant") for x in normalized):
                idx = {}
                for i, h in enumerate(normalized):
                    if h in ("id","identifiant","id_de_l_etudiant","id_etudiant"):
                        idx['ID'] = i
                    elif h in ("prenom","prénom","prenom_de_l_etudiant","first_name"):
                        idx['Prénom'] = i
                    elif h in ("nom","name","last_name"):
                        idx['Nom'] = i
                    elif h in ("delegue","delegue_flag","délégué","role"):
                        idx['Délégué'] = i
                    elif h in ("floutage","flouter","blur","flou"):
                        idx['Floutage'] = i
                data_rows = rows[1:]
            else:
                idx = {'ID':0,'Prénom':1,'Nom':2,'Délégué':3,'Floutage':4}
                data_rows = rows
            for r in data_rows:
                while len(r) < max(idx.values())+1:
                    r.append("")
                sid = r[idx.get('ID',0)].strip()
                prenom = r[idx.get('Prénom',1)].strip()
                nom = r[idx.get('Nom',2)].strip()
                role_raw = r[idx.get('Délégué',3)].strip().lower()
                blur_raw = r[idx.get('Floutage',4)].strip().lower()
                try:
                    role = int(float(role_raw)) if role_raw != "" else 0
                except:
                    if any(k in role_raw for k in ("sup","supp","suppl")):
                        role = 2
                    elif any(k in role_raw for k in ("del","deleg","délégu","oui","yes","1")):
                        role = 1
                    else:
                        role = 0
                blur = blur_raw in ("1","true","oui","yes","vrai","y","t")
                etudiants.append({
                    'ID': sid,
                    'Prénom': prenom,
                    'Nom': nom,
                    'Délégué': role,
                    'Floutage': blur
                })
    except FileNotFoundError:
        # Fichier introuvable => on informe l'utilisateur
        print(f"Erreur : Le fichier {chemin_fichier_csv} n'a pas été trouvé.")
        return None
    except Exception as e:
        # Autre erreur lors de la lecture/parsing
        print(f"Une erreur est survenue en lisant le CSV : {e}")
        return None
    return etudiants


def find_photo_for_student(data_dir, sid):
    from pathlib import Path
    base_places = [Path(data_dir) / "images", Path(data_dir) / "photos", Path(data_dir)]
    exts = ("jpg","jpeg","png","JPG","PNG","JPEG")
    if not sid:
        return None
    for p in base_places:
        if not p.exists():
            continue
        for e in exts:
            candidate = p / f"{sid}.{e}"
            if candidate.exists():
                return candidate
 
    for p in base_places:
        if not p.exists():
            continue
        for file in p.iterdir():
            if file.is_file() and sid in file.stem:
                return file
    return None


def ecrire_rapport_photos(data_dir, students, report_name="rapport_photos.txt"):
       
        report_path = Path(report_name)
        missing = []
        with report_path.open("w", encoding="utf-8") as out:
                out.write("Rapport des photos - Yearbook\n\n")
                out.write(f"Total étudiants trouvés: {len(students)}\n\n")
                out.write("ID\tPrénom Nom\tRole\tFloutage\tPhoto\n")
                out.write("-"*80 + "\n")
                for s in students:
                        photo = find_photo_for_student(data_dir, s['ID'])
                        status = "OK" if photo else "MANQUANTE"
                        out.write(f"{s['ID']}\t{s['Prénom']} {s['Nom']}\t{s['Délégué']}\t{str(s['Floutage'])}\t{status}\n")
                        if not photo:
                                missing.append(s)
        return report_path, missing


def generer_page_test(data_dir, students, out_path="page_test.png"):
    w, h = 1200, 800
    page = Image.new("RGB", (w,h), (255,255,255))
    draw = ImageDraw.Draw(page)
    try:
        font_title = ImageFont.truetype("arial.ttf", 28)
        font_name = ImageFont.truetype("arial.ttf", 20)
    except Exception:
        font_title = ImageFont.load_default()
        font_name = ImageFont.load_default()
    # Titre de la page
    draw.text((30,20), "Page de test - Yearbook (exemple)", font=font_title, fill=(0,0,0))
    sample = students[:3]
    cols = max(1, len(sample))
    margin = 40
    cell_w = (w - margin*(cols+1)) // cols
    photo_h = 420
    y_photo = 80

    for i, s in enumerate(sample):
        x = margin + i*(cell_w + margin)
        p = find_photo_for_student(data_dir, s['ID'])
        if p:
            try:
                im = Image.open(p)
                im.thumbnail((cell_w, photo_h), Image.Resampling.LANCZOS)
                px = x + (cell_w - im.width)//2
                page.paste(im.convert("RGB"), (px, y_photo))
            except Exception:
                placeholder = Image.new("RGB", (cell_w, photo_h), (230,230,230))
                page.paste(placeholder, (x, y_photo))
        else:
            placeholder = Image.new("RGB", (cell_w, photo_h), (240,240,240))
            dph = ImageDraw.Draw(placeholder)
            dph.text((10,10), "Photo manquante", font=font_name, fill=(0,0,0))
            page.paste(placeholder, (x, y_photo))
        name_line = f"{s['Prénom']} {s['Nom']}"
        wrapped = textwrap.fill(name_line, width=20)
        text_y = y_photo + photo_h + 10
        draw.text((x+10, text_y), wrapped, font=font_name, fill=(0,0,0))
    page.save(out_path)
    return out_path


def main():
    
    print("Démarrage du programme de création du Yearbook...")
    data_dir = "data"
    csv_path = os.path.join(data_dir, "promotion.csv")
    students = charger_donnees_etudiants(csv_path)
    if not students:
        print("Échec du chargement des données. Le programme va s'arrêter.")
        return
    print(f"Succès ! {len(students)} étudiants ont été chargés.")
    print("Voici le premier étudiant de la liste :")
    print(students[0])

    report_path, missing = ecrire_rapport_photos(data_dir, students)
    print(f"Rapport photos écrit : {report_path} (manquantes: {len(missing)})")

    sample = generer_page_test(data_dir, students, out_path="page_test.png")
    print("Page de test créée :", sample)
    print("Vérifie 'rapport_photos.txt' et ouvre 'page_test.png' pour voir le rendu.")

if __name__ == "__main__":
    main()
