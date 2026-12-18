import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"

master = cv2.imread(os.path.join(art_dir, "jhs_entrance_clean_paved_final.jpg"))
src_quad = np.float32([
    [265, 310],
    [1160, 315],
    [1030, 520],
    [175, 520]
])

# Adjusted coordinates in frame 70:
dst_quad_70 = np.float32([
    [480.0, 415.0],
    [715.0, 426.0],
    [712.0, 452.0],
    [480.0, 442.0]
])

H = cv2.getPerspectiveTransform(src_quad, dst_quad_70)

f70 = cv2.imread(os.path.join(hero_dir, "frame-0070.webp"))
h_f, w_f = f70.shape[:2]

warped_master = cv2.warpPerspective(master, H, (w_f, h_f), flags=cv2.INTER_LINEAR)

mask = np.zeros((h_f, w_f), dtype=np.uint8)
cv2.fillConvexPoly(mask, np.int32(dst_quad_70), 255)
mask = cv2.GaussianBlur(mask, (3, 3), 0)
mask_f = (mask.astype(float) / 255.0)[:, :, None]

# Tree leaves occlusion on the left
tree_roi = f70[410:455, 460:515]
leaf_mask = ((tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 0].astype(float) + 6) & 
             (tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 2].astype(float) - 5) & 
             (tree_roi[:, :, 1] > 30)).astype(np.uint8) * 255
full_leaf_mask = np.zeros((h_f, w_f), dtype=np.uint8)
full_leaf_mask[410:455, 460:515] = leaf_mask
full_leaf_mask = cv2.GaussianBlur(full_leaf_mask, (3, 3), 0)
leaf_mask_f = (full_leaf_mask.astype(float) / 255.0)[:, :, None]

comp = (mask_f * warped_master.astype(float) + (1.0 - mask_f) * f70.astype(float))
comp = (leaf_mask_f * f70.astype(float) + (1.0 - leaf_mask_f) * comp).astype(np.uint8)

cv2.imwrite(os.path.join(art_dir, "f70_adjusted_crop.jpg"), comp[395:465, 460:735])
print("Saved f70_adjusted_crop.jpg")
