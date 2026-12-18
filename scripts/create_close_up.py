import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"

# Original marked image
orig_marked = cv2.imread(os.path.join(art_dir, "entrance_original_marked.jpg"))
# High-res green landscaping
green_full = cv2.imread(os.path.join(art_dir, "entrance_landscaping_garden_1791806224064.jpg"))
# High-res clean pavers
paved_full = cv2.imread(os.path.join(art_dir, "entrance_clean_paved_1791806267375.jpg"))

print("Shapes:", orig_marked.shape, green_full.shape, paved_full.shape)

# Let's crop the canopy area from orig_marked (height 224, width 496)
# Canopy in orig_marked: y roughly 65 to 165, x roughly 80 to 420
orig_crop = orig_marked[65:165, 80:420]
target_h, target_w = 300, 750
orig_crop_resized = cv2.resize(orig_crop, (target_w, target_h), interpolation=cv2.INTER_CUBIC)

# Now in green_full (768, 1376) and paved_full (768, 1376):
# Let's find where the canopy is in green_full:
# In 768x1376, canopy is roughly y: 320 to 520, x: 260 to 1180
# Let's inspect coordinates
green_crop = green_full[320:530, 260:1180]
green_crop_resized = cv2.resize(green_crop, (target_w, target_h), interpolation=cv2.INTER_AREA)

paved_crop = paved_full[320:530, 260:1180]
paved_crop_resized = cv2.resize(paved_crop, (target_w, target_h), interpolation=cv2.INTER_AREA)

# Add titles/labels directly on the crops
def add_banner(img, title, color_bg, color_txt):
    h, w, _ = img.shape
    banner = np.zeros((45, w, 3), dtype=np.uint8)
    banner[:] = color_bg
    cv2.putText(banner, title, (20, 30), cv2.FONT_HERSHEY_DUPLEX, 0.75, color_txt, 2, cv2.LINE_AA)
    return np.vstack([banner, img])

b1 = add_banner(orig_crop_resized, "BEFORE: Dirt & Construction Debris on Canopy", (20, 20, 20), (50, 100, 255))
b2 = add_banner(green_crop_resized, "AFTER OPTION 1: Realistic Green Grass & Landscaping", (15, 45, 20), (80, 230, 80))
b3 = add_banner(paved_crop_resized, "AFTER OPTION 2: Clean Architectural Stone Pavers", (25, 30, 45), (100, 200, 255))

# Vertical stack: Before -> Green Grass -> Clean Pavers
triptych = np.vstack([b1, b2, b3])
out_path = os.path.join(art_dir, "canopy_close_up_comparison.jpg")
cv2.imwrite(out_path, triptych)
print(f"Saved {out_path}, shape: {triptych.shape}")
