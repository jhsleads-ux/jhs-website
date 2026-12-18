import cv2
import numpy as np
import os

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"

# Master entrance image (768x1376)
master = cv2.imread(os.path.join(art_dir, "jhs_entrance_clean_paved_final.jpg"))

# 4 corners in master:
# Top-left of paved canopy: (265, 310)
# Top-right of paved canopy: (1160, 315)
# Bottom-right of signboard: (1030, 520)
# Bottom-left of signboard: (175, 520)
src_quad = np.float32([
    [265, 310],
    [1160, 315],
    [1030, 520],
    [175, 520]
])

# 4 corners in Frame 70 (720x1280):
# In canopy_f70_exact (where crop was y: 380..470, x: 450..730):
# Top-left of canopy: (480, 392)
# Top-right of canopy: (715, 401)
# Bottom-right of signboard: (712, 442)
# Bottom-left of signboard: (480, 433)
dst_quad_70 = np.float32([
    [480.0, 392.0],
    [715.0, 401.0],
    [712.0, 442.0],
    [480.0, 433.0]
])

H = cv2.getPerspectiveTransform(src_quad, dst_quad_70)

f70 = cv2.imread(os.path.join(hero_dir, "frame-0070.webp"))
h_f, w_f = f70.shape[:2]

warped_master = cv2.warpPerspective(master, H, (w_f, h_f), flags=cv2.INTER_LINEAR)

# Create polygon mask
mask = np.zeros((h_f, w_f), dtype=np.uint8)
cv2.fillConvexPoly(mask, np.int32(dst_quad_70), 255)
# Slight feathering at borders
mask = cv2.GaussianBlur(mask, (3, 3), 0)
mask_f = (mask.astype(float) / 255.0)[:, :, None]

# Tree foliage on the left in frame 70:
# Preserve green tree leaves that naturally hang over the canopy in front
tree_roi = f70[380:450, 460:520]
# Tree leaves have G > R and G > B
leaf_mask = ((tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 0].astype(float) + 8) & 
             (tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 2].astype(float) - 5) & 
             (tree_roi[:, :, 1] > 35)).astype(np.uint8) * 255
full_leaf_mask = np.zeros((h_f, w_f), dtype=np.uint8)
full_leaf_mask[380:450, 460:520] = leaf_mask
full_leaf_mask = cv2.GaussianBlur(full_leaf_mask, (3, 3), 0)
leaf_mask_f = (full_leaf_mask.astype(float) / 255.0)[:, :, None]

# Combine
comp = (mask_f * warped_master.astype(float) + (1.0 - mask_f) * f70.astype(float))
comp = (leaf_mask_f * f70.astype(float) + (1.0 - leaf_mask_f) * comp).astype(np.uint8)

cv2.imwrite(os.path.join(art_dir, "f70_composited_result.jpg"), comp)
cv2.imwrite(os.path.join(art_dir, "f70_composited_crop.jpg"), comp[370:470, 440:740])
print("Frame 70 composited result saved!")
