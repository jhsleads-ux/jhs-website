import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
pristine_path = os.path.join(art_dir, "entrance_clean_paved_1791806267375.jpg")
img = cv2.imread(pristine_path)
h, w, _ = img.shape
print(f"Pristine image: {h}x{w}")

# Panel coordinates in full image:
# y_top = 486
# y_bot = 550
# height = 64
# Clean texture sample from right panel empty area: x=860..945, y=486..550
clean_sample = img[486:550, 860:945].copy()
vertical_profile = np.median(clean_sample, axis=1) # shape (64, 3)

# Build pristine clean panels for left and right:
# Left panel: x=140..554 (width 414)
left_clean = np.zeros((64, 554 - 140, 3), dtype=np.uint8)
for i in range(64):
    left_clean[i, :] = vertical_profile[i]

# Right panel: x=557..955 (width 398)
right_clean = np.zeros((64, 955 - 557, 3), dtype=np.uint8)
for i in range(64):
    right_clean[i, :] = vertical_profile[i]

# Copy pristine clean backgrounds into image:
result = img.copy()
# Preserve 1px margin at top (y=486) and bottom (y=549) for perfect border antialiasing
result[487:549, 140:554] = left_clean[1:63, :]
result[487:549, 557:955] = right_clean[1:63, :]

# Load rendered texts:
en_crop = cv2.imread(os.path.join(art_dir, "en_part.png"), cv2.IMREAD_UNCHANGED)
kn_crop = cv2.imread(os.path.join(art_dir, "kn_part.png"), cv2.IMREAD_UNCHANGED)

# Let's scale English: panel height is 64px, text height ~27px
target_h_en = 27
scale_en = target_h_en / en_crop.shape[0]
en_w = int(en_crop.shape[1] * scale_en)
# Left panel visible width without being blocked by tree leaves (tree leaves end around x=185):
# Left panel x range: 185 to 545 -> available width is 360px!
if en_w > 355:
    scale_en = 355 / en_crop.shape[1]
    en_w = 355
    target_h_en = int(en_crop.shape[0] * scale_en)

en_res = cv2.resize(en_crop, (en_w, target_h_en), interpolation=cv2.INTER_AREA)

# Scale Kannada:
target_h_kn = 28
scale_kn = target_h_kn / kn_crop.shape[0]
kn_w = int(kn_crop.shape[1] * scale_kn)
# Right panel available width: x=565 to 945 -> available width is 380px
if kn_w > 360:
    scale_kn = 360 / kn_crop.shape[1]
    kn_w = 360
    target_h_kn = int(kn_crop.shape[0] * scale_kn)

kn_res = cv2.resize(kn_crop, (kn_w, target_h_kn), interpolation=cv2.INTER_AREA)

print(f"EN resized: {en_res.shape}, KN resized: {kn_res.shape}")

# Positioning:
# Left panel: center in x=180..550
en_x = 180 + int((370 - en_res.shape[1]) / 2)
en_y = 486 + int((64 - en_res.shape[0]) / 2)

# Right panel: center in x=557..950
kn_x = 557 + int((393 - kn_res.shape[1]) / 2)
kn_y = 486 + int((64 - kn_res.shape[0]) / 2)

# Alpha blend
def blend_png(bg, fg, x, y):
    h, w = fg.shape[:2]
    alpha = fg[:, :, 3].astype(float) / 255.0
    for c in range(3):
        bg[y:y+h, x:x+w, c] = (alpha * fg[:, :, c] + (1.0 - alpha) * bg[y:y+h, x:x+w, c]).astype(np.uint8)

blend_png(result, en_res, en_x, en_y)
blend_png(result, kn_res, kn_x, kn_y)

# Restore tree leaves over x < 185 on the left so tree is naturally in front:
tree_roi = img[486:550, :190]
tree_mask = ((tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 0].astype(float) + 5) & 
             (tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 2].astype(float) - 5) &
             (tree_roi[:, :, 1] > 25)).astype(np.uint8) * 255
tree_mask = cv2.GaussianBlur(tree_mask, (3, 3), 0)
tree_mask_f = (tree_mask.astype(float) / 255.0)[:, :, None]

result[486:550, :190] = (tree_mask_f * img[486:550, :190].astype(float) + (1 - tree_mask_f) * result[486:550, :190].astype(float)).astype(np.uint8)

out_full = os.path.join(art_dir, "entrance_option2_clean_official.jpg")
cv2.imwrite(out_full, result)

# Close up
crop_sign = result[380:600, 100:1100]
cv2.imwrite(os.path.join(art_dir, "entrance_option2_clean_closeup.jpg"), crop_sign)
print("Saved full and close-up images successfully!")
