import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
crop = cv2.imread(os.path.join(art_dir, "panel_exact_crop.jpg"))
h_c, w_c, _ = crop.shape

# Let's inspect the panel region: y: 22..85, x: 50..920
panel = crop[22:85, 50:920].copy()

# Detect red letters specifically:
# Red letters have R much higher than B and G
b, g, r = panel[:, :, 0].astype(float), panel[:, :, 1].astype(float), panel[:, :, 2].astype(float)
red_mask = ((r - b > 15) & (r - g > 15) & (r > 35)).astype(np.uint8) * 255

# Also detect dark letter shadows / edges
gray = cv2.cvtColor(panel, cv2.COLOR_BGR2GRAY)
# In the text area (y: 12..50), any pixel significantly darker than local background
bg_est = cv2.medianBlur(panel, 25)
bg_gray = cv2.cvtColor(bg_est, cv2.COLOR_BGR2GRAY)
dark_text = ((bg_gray.astype(float) - gray.astype(float) > 18) & (gray < 110)).astype(np.uint8) * 255

combined_mask = cv2.bitwise_or(red_mask, dark_text)
# Dilate mask slightly so no border artifacts remain
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
dilated_mask = cv2.dilate(combined_mask, kernel, iterations=1)

# Inpaint
cleaned_panel = cv2.inpaint(panel, dilated_mask, 5, cv2.INPAINT_TELEA)

# Let's test placing EN on left panel, KN on right panel:
en_crop = cv2.imread(os.path.join(art_dir, "en_part.png"), cv2.IMREAD_UNCHANGED)
kn_crop = cv2.imread(os.path.join(art_dir, "kn_part.png"), cv2.IMREAD_UNCHANGED)

# Target height for texts: panel is 63px tall. Text height ~ 28px
target_h_en = 28
scale_en = target_h_en / en_crop.shape[0]
en_res = cv2.resize(en_crop, (int(en_crop.shape[1] * scale_en), target_h_en), interpolation=cv2.INTER_AREA)

target_h_kn = 28
scale_kn = target_h_kn / kn_crop.shape[0]
kn_res = cv2.resize(kn_crop, (int(kn_crop.shape[1] * scale_kn), target_h_kn), interpolation=cv2.INTER_AREA)

print("En res shape:", en_res.shape)
print("Kn res shape:", kn_res.shape)

# Left panel is x: 50..484 in cleaned_panel (seam is at x=484, corresponding to x=534 in crop)
# Let's center EN on left panel (x range: 50 to 470)
en_x = 50 + int((420 - en_res.shape[1]) / 2)
en_y = int((cleaned_panel.shape[0] - en_res.shape[0]) / 2)

# Right panel is x: 490..860 in cleaned_panel (width 370)
# Center KN on right panel
kn_x = 490 + int((370 - kn_res.shape[1]) / 2)
kn_y = int((cleaned_panel.shape[0] - kn_res.shape[0]) / 2)

# Blend EN
def blend_png(bg, fg, x, y):
    h, w = fg.shape[:2]
    alpha = fg[:, :, 3].astype(float) / 255.0
    for c in range(3):
        bg[y:y+h, x:x+w, c] = (alpha * fg[:, :, c] + (1.0 - alpha) * bg[y:y+h, x:x+w, c]).astype(np.uint8)

panel_with_text = cleaned_panel.copy()
blend_png(panel_with_text, en_res, en_x, en_y)
blend_png(panel_with_text, kn_res, kn_x, kn_y)

# Composite back into crop
test_crop = crop.copy()
test_crop[22:85, 50:920] = panel_with_text

cv2.imwrite(os.path.join(art_dir, "test_panel_composite.jpg"), test_crop)
print("Saved test_panel_composite.jpg")
