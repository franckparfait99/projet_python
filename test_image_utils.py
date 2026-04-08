from PIL import Image
from image_utils import manual_resize_nearest, manual_box_blur
from pathlib import Path

ID = "65280"
candidates = [Path("data/images") / f"{ID}.jpeg", Path("data/images") / f"{ID}.jpeg",
              Path("data/photos") / f"{ID}.jpeg", Path("data") / f"{ID}.jpeg"]

img_path = None
for p in candidates:
    if p.exists():
        img_path = p
        break

if img_path is None:
    print("Image de l'étudiant non trouvée. Consulte 'rapport_photos.txt' et modifie l'ID dans ce script.")
else:
    print("Image trouvée :", img_path)
    img = Image.open(img_path)

    new_w, new_h = img.width * 2, img.height * 2
    up = manual_resize_nearest(img, new_w, new_h)
    up.convert("RGB").save("test_upscale.png")
    print("test_upscale.png créé (nearest-neighbor).")

    blur = manual_box_blur(img, radius=2)
    blur.convert("RGB").save("test_blur.png")
    print("test_blur.png créé (box blur radius=2).")
