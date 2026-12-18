import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"

# Sports center comparison
sc_orig = cv2.imread(os.path.join(art_dir, "user_target.jpg"))
sc_grass = cv2.imread(os.path.join(art_dir, "landscaped_clean_surface_1791805197124.jpg"))
sc_paved = cv2.imread(os.path.join(art_dir, "clean_paved_landscaping_1791805250782.jpg"))

print("SC shapes:", sc_orig.shape, sc_grass.shape, sc_paved.shape)

# Let's crop the opening area
# In sc_orig, opening is roughly y: 150 to 350, x: 250 to 500
# Let's check dimensions of sc_orig
target_h, target_w = 320, 750
sc1 = cv2.resize(sc_orig, (target_w, target_h), interpolation=cv2.INTER_AREA)
sc2 = cv2.resize(sc_grass, (target_w, target_h), interpolation=cv2.INTER_AREA)
sc3 = cv2.resize(sc_paved, (target_w, target_h), interpolation=cv2.INTER_AREA)

def add_banner(img, title, color_bg, color_txt):
    h, w, _ = img.shape
    banner = np.zeros((45, w, 3), dtype=np.uint8)
    banner[:] = color_bg
    cv2.putText(banner, title, (20, 30), cv2.FONT_HERSHEY_DUPLEX, 0.75, color_txt, 2, cv2.LINE_AA)
    return np.vstack([banner, img])

b1 = add_banner(sc1, "BEFORE: Barren Dirt Floor in Opening", (20, 20, 20), (50, 100, 255))
b2 = add_banner(sc2, "AFTER OPTION 1: Manicured Lawn Grass Terrace", (15, 45, 20), (80, 230, 80))
b3 = add_banner(sc3, "AFTER OPTION 2: Architectural Pavers & Planters", (25, 30, 45), (100, 200, 255))

sc_triptych = np.vstack([b1, b2, b3])
out_path = os.path.join(art_dir, "sports_center_close_up_comparison.jpg")
cv2.imwrite(out_path, sc_triptych)
print(f"Saved {out_path}, shape: {sc_triptych.shape}")
