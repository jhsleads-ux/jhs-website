import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
pristine_path = os.path.join(art_dir, "entrance_clean_paved_1791806267375.jpg")
img = cv2.imread(pristine_path)
h, w, _ = img.shape

# In full image:
# Panel top border: y = 482
# Panel bottom border: y = 519
# Face height = 37 pixels
# Left panel: x = 120 to 554
# Seam line: x = 554 to 556
# Right panel: x = 556 to 960

# Clean texture sample:
clean_sample = img[483:519, 860:955]
vert_profile = np.median(clean_sample, axis=1) # (36, 3)

# Build left and right clean face
left_face = np.zeros((36, 554 - 140, 3), dtype=np.uint8)
for i in range(36):
    left_face[i, :] = vert_profile[i]

right_face = np.zeros((36, 955 - 556, 3), dtype=np.uint8)
for i in range(36):
    right_face[i, :] = vert_profile[i]

# Copy clean faces into result
result = img.copy()
result[483:519, 140:554] = left_face
result[483:519, 556:955] = right_face

# Load texts
en_crop = cv2.imread(os.path.join(art_dir, "en_part.png"), cv2.IMREAD_UNCHANGED)
kn_crop = cv2.imread(os.path.join(art_dir, "kn_part.png"), cv2.IMREAD_UNCHANGED)

# Optimal font height: 22px
target_h_en = 22
scale_en = target_h_en / en_crop.shape[0]
en_w = int(en_crop.shape[1] * scale_en)
# Left panel available width (x=180 to 550) = 370px
if en_w > 360:
    scale_en = 360 / en_crop.shape[1]
    en_w = 360
    target_h_en = int(en_crop.shape[0] * scale_en)
en_res = cv2.resize(en_crop, (en_w, target_h_en), interpolation=cv2.INTER_AREA)

# Optimal font height for Kannada: 24px
target_h_kn = 24
scale_kn = target_h_kn / kn_crop.shape[0]
kn_w = int(kn_crop.shape[1] * scale_kn)
if kn_w > 360:
    scale_kn = 360 / kn_crop.shape[1]
    kn_w = 360
    target_h_kn = int(kn_crop.shape[0] * scale_kn)
kn_res = cv2.resize(kn_crop, (kn_w, target_h_kn), interpolation=cv2.INTER_AREA)

print(f"EN: {en_res.shape}, KN: {kn_res.shape}")

# Center EN on left panel (x: 180 to 550)
en_x = 180 + int((370 - en_res.shape[1]) / 2)
en_y = 482 + int((37 - en_res.shape[0]) / 2)

# Center KN on right panel (x: 556 to 955)
kn_x = 556 + int((399 - kn_res.shape[1]) / 2)
kn_y = 482 + int((37 - kn_res.shape[0]) / 2)

def blend_png(bg, fg, x, y):
    h, w = fg.shape[:2]
    alpha = fg[:, :, 3].astype(float) / 255.0
    for c in range(3):
        bg[y:y+h, x:x+w, c] = (alpha * fg[:, :, c] + (1.0 - alpha) * bg[y:y+h, x:x+w, c]).astype(np.uint8)

blend_png(result, en_res, en_x, en_y)
blend_png(result, kn_res, kn_x, kn_y)

# Tree leaves occlusion on x < 185
tree_roi = img[480:525, :190]
tree_mask = ((tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 0].astype(float) + 5) & 
             (tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 2].astype(float) - 5) &
             (tree_roi[:, :, 1] > 25)).astype(np.uint8) * 255
tree_mask = cv2.GaussianBlur(tree_mask, (3, 3), 0)
tree_mask_f = (tree_mask.astype(float) / 255.0)[:, :, None]

result[480:525, :190] = (tree_mask_f * img[480:525, :190].astype(float) + (1 - tree_mask_f) * result[480:525, :190].astype(float)).astype(np.uint8)

# Save high-res master output
final_entrance = os.path.join(art_dir, "jhs_entrance_option2_final.jpg")
cv2.imwrite(final_entrance, result)

# Save close-up of entrance and canopy
closeup = result[340:560, 100:1100]
cv2.imwrite(os.path.join(art_dir, "jhs_entrance_option2_closeup.jpg"), closeup)

# Save sign-only strip
strip = result[470:530, 100:1000]
cv2.imwrite(os.path.join(art_dir, "jhs_entrance_sign_strip.jpg"), strip)
print("Saved final entrance outputs successfully!")
