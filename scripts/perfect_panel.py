import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
crop = cv2.imread(os.path.join(art_dir, "panel_exact_crop.jpg"))

# Panel face is y=26 to y=83 (height 57)
# Let's inspect the clean right panel strip: x=750..870, y=26..83
clean_strip = crop[26:83, 750:870].copy()
# Vertical profile of brightness/color (57 rows, 3 channels)
profile = np.median(clean_strip, axis=1) # shape (57, 3)

# Also let's check the left panel: left panel has the same vertical profile!
# Across x from 100 to 910:
# Left panel: x=100..534
# Seam line: x=534..538 (we MUST keep this physical structural seam!)
# Right panel: x=538..910

# Create a clean synthesized panel face for left and right:
panel_face = np.zeros((57, 910-100, 3), dtype=np.uint8)
for i in range(57):
    panel_face[i, :] = profile[i]

# Add subtle horizontal lighting variation across the panel (left side is slightly more shaded by the tree)
# Let's measure brightness from x=100 to 900 in the original clean top row (y=26..30)
top_row = crop[26:30, 100:910].mean(axis=(0, 2)) # shape (810,)
# Normalize to relative modulation
mean_top = top_row.mean()
mod = (top_row / mean_top).clip(0.85, 1.15)

for c in range(3):
    panel_face[:, :, c] = (panel_face[:, :, c].astype(float) * mod).clip(0, 255).astype(np.uint8)

# Now, restore the seam line at x = 534 - 100 = 434:
seam_orig = crop[26:83, 532:538]
panel_face[:, 432:438] = seam_orig

# Check edge blending: blend smoothly at top (y=24..28) and bottom (y=80..85)
test_crop = crop.copy()
# Smooth vertical blend at borders:
alpha_y = np.ones(57, dtype=float)
alpha_y[:4] = np.linspace(0.2, 1.0, 4)
alpha_y[-4:] = np.linspace(1.0, 0.2, 4)

for y_idx in range(57):
    a = alpha_y[y_idx]
    orig_row = test_crop[26 + y_idx, 100:910].astype(float)
    syn_row = panel_face[y_idx, :].astype(float)
    test_crop[26 + y_idx, 100:910] = (a * syn_row + (1 - a) * orig_row).astype(np.uint8)

# Now place English and Kannada texts!
en_crop = cv2.imread(os.path.join(art_dir, "en_part.png"), cv2.IMREAD_UNCHANGED)
kn_crop = cv2.imread(os.path.join(art_dir, "kn_part.png"), cv2.IMREAD_UNCHANGED)

target_h = 30
scale_en = target_h / en_crop.shape[0]
en_res = cv2.resize(en_crop, (int(en_crop.shape[1] * scale_en), target_h), interpolation=cv2.INTER_AREA)

scale_kn = target_h / kn_crop.shape[0]
kn_res = cv2.resize(kn_crop, (int(kn_crop.shape[1] * scale_kn), target_h), interpolation=cv2.INTER_AREA)

# Left panel range in test_crop: x=100..534 (width 434)
# Center EN text in left panel:
en_x = 100 + int((434 - en_res.shape[1]) / 2)
en_y = 26 + int((57 - en_res.shape[0]) / 2)

# Right panel range in test_crop: x=538..910 (width 372)
# Center KN text in right panel:
kn_x = 538 + int((372 - kn_res.shape[1]) / 2)
kn_y = 26 + int((57 - kn_res.shape[0]) / 2)

def blend_png(bg, fg, x, y):
    h, w = fg.shape[:2]
    alpha = fg[:, :, 3].astype(float) / 255.0
    for c in range(3):
        bg[y:y+h, x:x+w, c] = (alpha * fg[:, :, c] + (1.0 - alpha) * bg[y:y+h, x:x+w, c]).astype(np.uint8)

blend_png(test_crop, en_res, en_x, en_y)
blend_png(test_crop, kn_res, kn_x, kn_y)

# 4. Now restore tree foliage on the left:
# In the original crop, the tree foliage is green leaves on the left (x < 170)
# Let's detect green leaves: G > R and G > B + 5
tree_roi = crop[:, :170]
tree_mask = ((tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 0].astype(float) + 5) & 
             (tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 2].astype(float) - 5) &
             (tree_roi[:, :, 1] > 30)).astype(np.uint8) * 255
tree_mask = cv2.dilate(tree_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3,3)))
tree_mask_f = (tree_mask.astype(float) / 255.0)[:, :, None]

test_crop[:, :170] = (tree_mask_f * crop[:, :170].astype(float) + (1 - tree_mask_f) * test_crop[:, :170].astype(float)).astype(np.uint8)

cv2.imwrite(os.path.join(art_dir, "perfect_panel_composite.jpg"), test_crop)
print("Saved perfect_panel_composite.jpg")
