import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
crop = cv2.imread(os.path.join(art_dir, "panel_exact_crop.jpg"))

# Panel face is y=23 to y=84
# Clean reference: right panel empty space x=730..880, y=23..84
clean_strip = crop[23:84, 730:880].copy()
# Smooth vertical profile: (61 rows, 3 channels)
profile = np.median(clean_strip, axis=1)

# The panel face across x=95..910
panel_face = np.zeros((84 - 23, 910 - 95, 3), dtype=np.uint8)
for i in range(len(profile)):
    panel_face[i, :] = profile[i]

# Natural subtle lighting across the building width:
# Left side has slightly more tree shadow, right side is slightly brighter
x_gradient = np.linspace(0.96, 1.04, panel_face.shape[1])
for c in range(3):
    panel_face[:, :, c] = (panel_face[:, :, c].astype(float) * x_gradient).clip(0, 255).astype(np.uint8)

# Physical vertical seam line between panels at x = 534
seam_x_in_crop = 535
seam_x_in_face = seam_x_in_crop - 95
# Copy the original physical seam
panel_face[:, seam_x_in_face-1:seam_x_in_face+2] = crop[23:84, seam_x_in_crop-1:seam_x_in_crop+2]

test_crop = crop.copy()
# Place the completely clean panel face directly over the old text (y: 23..84, x: 95..910)
# Feather only the top 2 rows and bottom 2 rows so the edge transitions seamlessly into the metal gutter
test_crop[25:82, 95:910] = panel_face[2:59, :]
for r in [0, 1]:
    a = (r + 1) / 3.0
    test_crop[23 + r, 95:910] = (a * panel_face[r, :].astype(float) + (1 - a) * test_crop[23 + r, 95:910].astype(float)).astype(np.uint8)
    test_crop[82 + r, 95:910] = ((1 - a) * panel_face[59 + r, :].astype(float) + a * test_crop[82 + r, 95:910].astype(float)).astype(np.uint8)

# Now load EN and KN text
en_crop = cv2.imread(os.path.join(art_dir, "en_part.png"), cv2.IMREAD_UNCHANGED)
kn_crop = cv2.imread(os.path.join(art_dir, "kn_part.png"), cv2.IMREAD_UNCHANGED)

# Optimal font height: 32px
target_h_en = 32
scale_en = target_h_en / en_crop.shape[0]
en_res = cv2.resize(en_crop, (int(en_crop.shape[1] * scale_en), target_h_en), interpolation=cv2.INTER_AREA)

target_h_kn = 31
scale_kn = target_h_kn / kn_crop.shape[0]
kn_res = cv2.resize(kn_crop, (int(kn_crop.shape[1] * scale_kn), target_h_kn), interpolation=cv2.INTER_AREA)

# Left panel: x from 95 to 534 (width 439).
# EN width is ~533px, or let's check its width:
print(f"en_res width: {en_res.shape[1]}, kn_res width: {kn_res.shape[1]}")
# If en_res is wider than 420px, let's scale it so it fits nicely inside the left panel with comfortable margins:
max_en_w = 415
if en_res.shape[1] > max_en_w:
    scale_en2 = max_en_w / en_res.shape[1]
    en_res = cv2.resize(en_res, (max_en_w, int(en_res.shape[0] * scale_en2)), interpolation=cv2.INTER_AREA)

max_kn_w = 345
if kn_res.shape[1] > max_kn_w:
    scale_kn2 = max_kn_w / kn_res.shape[1]
    kn_res = cv2.resize(kn_res, (max_kn_w, int(kn_res.shape[0] * scale_kn2)), interpolation=cv2.INTER_AREA)

print(f"Final EN: {en_res.shape}, Final KN: {kn_res.shape}")

# Placement:
# Left panel: x = 105 to 525 (center: ~315)
en_x = 105 + int((420 - en_res.shape[1]) / 2)
en_y = 23 + int((61 - en_res.shape[0]) / 2)

# Right panel: x = 545 to 895 (center: ~720)
kn_x = 545 + int((350 - kn_res.shape[1]) / 2)
kn_y = 23 + int((61 - kn_res.shape[0]) / 2)

def blend_png(bg, fg, x, y):
    h, w = fg.shape[:2]
    alpha = fg[:, :, 3].astype(float) / 255.0
    for c in range(3):
        bg[y:y+h, x:x+w, c] = (alpha * fg[:, :, c] + (1.0 - alpha) * bg[y:y+h, x:x+w, c]).astype(np.uint8)

blend_png(test_crop, en_res, en_x, en_y)
blend_png(test_crop, kn_res, kn_x, kn_y)

# Tree leaves occlusion on the left:
# Keep natural leaves overlay
tree_roi = crop[:, :160]
tree_mask = ((tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 0].astype(float) + 6) & 
             (tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 2].astype(float) - 4) &
             (tree_roi[:, :, 1] > 28)).astype(np.uint8) * 255
# Smooth tree mask
tree_mask = cv2.GaussianBlur(tree_mask, (3, 3), 0)
tree_mask_f = (tree_mask.astype(float) / 255.0)[:, :, None]

test_crop[:, :160] = (tree_mask_f * crop[:, :160].astype(float) + (1 - tree_mask_f) * test_crop[:, :160].astype(float)).astype(np.uint8)

cv2.imwrite(os.path.join(art_dir, "perfect_panel_composite_v2.jpg"), test_crop)
print("Saved perfect_panel_composite_v2.jpg")
