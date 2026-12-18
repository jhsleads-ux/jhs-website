import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
pristine_path = os.path.join(art_dir, "entrance_clean_paved_1791806267375.jpg")
img = cv2.imread(pristine_path)
h, w, _ = img.shape

# Clean sample from x=935..955 (completely clean column with no letters):
clean_col = img[477:526, 935:955]
clean_profile = np.median(clean_col, axis=1) # shape (49, 3)

result = img.copy()

# Replace left panel: x=140 to 554
# Replace right panel: x=556 to 935
for i in range(49):
    result[477 + i, 140:554] = clean_profile[i]
    result[477 + i, 556:935] = clean_profile[i]

# Load EN and KN
en_crop = cv2.imread(os.path.join(art_dir, "en_part.png"), cv2.IMREAD_UNCHANGED)
kn_crop = cv2.imread(os.path.join(art_dir, "kn_part.png"), cv2.IMREAD_UNCHANGED)

# Height of panel face is 49px.
# Target font height: ~24px for both
target_h_en = 24
scale_en = target_h_en / en_crop.shape[0]
en_w = int(en_crop.shape[1] * scale_en)
if en_w > 360:
    en_w = 360
    target_h_en = int(en_crop.shape[0] * (360 / en_crop.shape[1]))
en_res = cv2.resize(en_crop, (en_w, target_h_en), interpolation=cv2.INTER_AREA)

target_h_kn = 26
scale_kn = target_h_kn / kn_crop.shape[0]
kn_w = int(kn_crop.shape[1] * scale_kn)
if kn_w > 340:
    kn_w = 340
    target_h_kn = int(kn_crop.shape[0] * (340 / kn_crop.shape[1]))
kn_res = cv2.resize(kn_crop, (kn_w, target_h_kn), interpolation=cv2.INTER_AREA)

# Center vertically in y=477..526 (center is 477 + (49 - h)/2)
en_x = 180 + int((370 - en_res.shape[1]) / 2)
en_y = 477 + int((49 - en_res.shape[0]) / 2)

kn_x = 556 + int((375 - kn_res.shape[1]) / 2)
kn_y = 477 + int((49 - kn_res.shape[0]) / 2)

def blend_png(bg, fg, x, y):
    h, w = fg.shape[:2]
    alpha = fg[:, :, 3].astype(float) / 255.0
    for c in range(3):
        bg[y:y+h, x:x+w, c] = (alpha * fg[:, :, c] + (1.0 - alpha) * bg[y:y+h, x:x+w, c]).astype(np.uint8)

blend_png(result, en_res, en_x, en_y)
blend_png(result, kn_res, kn_x, kn_y)

# Tree leaves occlusion on left (x < 185)
tree_roi = img[470:530, :190]
tree_mask = ((tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 0].astype(float) + 5) & 
             (tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 2].astype(float) - 5) &
             (tree_roi[:, :, 1] > 25)).astype(np.uint8) * 255
tree_mask = cv2.GaussianBlur(tree_mask, (3, 3), 0)
tree_mask_f = (tree_mask.astype(float) / 255.0)[:, :, None]

result[470:530, :190] = (tree_mask_f * img[470:530, :190].astype(float) + (1 - tree_mask_f) * result[470:530, :190].astype(float)).astype(np.uint8)

# Strip test
strip = result[468:532, 100:1000]
cv2.imwrite(os.path.join(art_dir, "strip_test.jpg"), strip)

# Full output
cv2.imwrite(os.path.join(art_dir, "jhs_entrance_clean_paved_final.jpg"), result)

# Close up
cv2.imwrite(os.path.join(art_dir, "jhs_entrance_clean_paved_closeup.jpg"), result[320:560, 100:1100])
print("Done! Saved strip_test.jpg and final images.")
