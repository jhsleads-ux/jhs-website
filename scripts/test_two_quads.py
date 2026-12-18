import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"

master = cv2.imread(os.path.join(art_dir, "jhs_entrance_clean_paved_final.jpg"))
f70 = cv2.imread(os.path.join(hero_dir, "frame-0070.webp"))
h_f, w_f = f70.shape[:2]

# 1. Roof in master: y: 310 to 480, x: 265 to 1160
src_roof = np.float32([
    [265, 310],
    [1160, 315],
    [1030, 480],
    [180, 480]
])

dst_roof_70 = np.float32([
    [480.0, 392.0],
    [715.0, 401.0],
    [715.0, 430.0],
    [480.0, 426.0]
])

# 2. Sign in master: y: 480 to 520, x: 175 to 1030
src_sign = np.float32([
    [180, 480],
    [1030, 480],
    [1030, 520],
    [175, 520]
])

dst_sign_70 = np.float32([
    [480.0, 426.0],
    [715.0, 430.0],
    [715.0, 452.0],
    [480.0, 448.0]
])

H_roof = cv2.getPerspectiveTransform(src_roof, dst_roof_70)
H_sign = cv2.getPerspectiveTransform(src_sign, dst_sign_70)

warped_roof = cv2.warpPerspective(master, H_roof, (w_f, h_f), flags=cv2.INTER_LINEAR)
warped_sign = cv2.warpPerspective(master, H_sign, (w_f, h_f), flags=cv2.INTER_LINEAR)

mask_roof = np.zeros((h_f, w_f), dtype=np.uint8)
cv2.fillConvexPoly(mask_roof, np.int32(dst_roof_70), 255)

mask_sign = np.zeros((h_f, w_f), dtype=np.uint8)
cv2.fillConvexPoly(mask_sign, np.int32(dst_sign_70), 255)

comp = f70.copy()
# Blend roof
m_r = (mask_roof.astype(float) / 255.0)[:, :, None]
comp = (m_r * warped_roof.astype(float) + (1.0 - m_r) * comp.astype(float)).astype(np.uint8)

# Blend sign
m_s = (mask_sign.astype(float) / 255.0)[:, :, None]
comp = (m_s * warped_sign.astype(float) + (1.0 - m_s) * comp.astype(float)).astype(np.uint8)

# Tree leaves occlusion on left
tree_roi = f70[390:455, 455:515]
leaf_mask = ((tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 0].astype(float) + 6) & 
             (tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 2].astype(float) - 5) & 
             (tree_roi[:, :, 1] > 30)).astype(np.uint8) * 255
full_leaf_mask = np.zeros((h_f, w_f), dtype=np.uint8)
full_leaf_mask[390:455, 455:515] = leaf_mask
full_leaf_mask = cv2.GaussianBlur(full_leaf_mask, (3, 3), 0)
leaf_mask_f = (full_leaf_mask.astype(float) / 255.0)[:, :, None]

comp = (leaf_mask_f * f70.astype(float) + (1.0 - leaf_mask_f) * comp.astype(float)).astype(np.uint8)

cv2.imwrite(os.path.join(art_dir, "f70_two_quads_crop.jpg"), comp[380:465, 460:735])
print("Saved f70_two_quads_crop.jpg")
