import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"

# 1. Entrance comparison
orig_ent = cv2.imread(os.path.join(art_dir, "entrance_original_marked.jpg"))
final_ent = cv2.imread(os.path.join(art_dir, "jhs_entrance_clean_paved_final.jpg"))

# Crop matching areas or scale to identical dimensions:
# orig_ent is (224, 496, 3). final_ent is (768, 1376, 3)
target_h = 480
target_w = 850

orig_ent_res = cv2.resize(orig_ent, (target_w, target_h), interpolation=cv2.INTER_CUBIC)
final_ent_res = cv2.resize(final_ent, (target_w, target_h), interpolation=cv2.INTER_AREA)

def add_header(img, title, bg_color, txt_color):
    h, w = img.shape[:2]
    header = np.zeros((48, w, 3), dtype=np.uint8)
    header[:] = bg_color
    cv2.putText(header, title, (20, 32), cv2.FONT_HERSHEY_DUPLEX, 0.75, txt_color, 2, cv2.LINE_AA)
    return np.vstack([header, img])

h_left = add_header(orig_ent_res, "BEFORE: Dirt & Construction Debris on Canopy Roof", (25, 25, 25), (40, 110, 255))
h_right = add_header(final_ent_res, "AFTER (OPTION 2): Clean Architectural Pavers + Official Bilingual Name", (20, 35, 25), (60, 230, 90))

# Divider line
divider = np.zeros((h_left.shape[0], 4, 3), dtype=np.uint8)
divider[:] = [180, 180, 180]

ent_comparison = np.hstack([h_left, divider, h_right])
cv2.imwrite(os.path.join(art_dir, "entrance_option2_final_comparison.jpg"), ent_comparison)

# 2. Sports center comparison
sc_orig = cv2.imread(os.path.join(art_dir, "user_target.jpg"))
sc_opt2 = cv2.imread(os.path.join(art_dir, "clean_paved_landscaping_1791805250782.jpg"))

sc_orig_res = cv2.resize(sc_orig, (target_w, target_h), interpolation=cv2.INTER_AREA)
sc_opt2_res = cv2.resize(sc_opt2, (target_w, target_h), interpolation=cv2.INTER_AREA)

sc_left = add_header(sc_orig_res, "BEFORE: Barren Dirt Floor in Walkway Opening", (25, 25, 25), (40, 110, 255))
sc_right = add_header(sc_opt2_res, "AFTER (OPTION 2): Clean Architectural Pavers & Planters", (20, 35, 25), (60, 230, 90))

sc_comparison = np.hstack([sc_left, divider, sc_right])
cv2.imwrite(os.path.join(art_dir, "sports_center_option2_final_comparison.jpg"), sc_comparison)

print("Generated comparison images successfully!")
