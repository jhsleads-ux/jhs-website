import cv2
import numpy as np
import os
import shutil

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"
art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"

# Ensure backup exists
if not os.path.exists(backup_dir):
    print("Creating backup of original hero frames...")
    shutil.copytree(hero_dir, backup_dir)

# Load master clean entrance (768x1376)
master = cv2.imread(os.path.join(art_dir, "jhs_entrance_clean_paved_final.jpg"))

# In master, the canopy roof + sign quad:
# Top-left of canopy roof: (265, 310)
# Top-right of canopy roof: (1160, 315)
# Bottom-right of signboard: (1030, 520)
# Bottom-left of signboard: (175, 520)
src_quad = np.float32([
    [265, 310],
    [1160, 315],
    [1030, 520],
    [175, 520]
])

# Reference: Frame 70 (720x1280)
# Ground-truth canopy corners on Frame 70:
dst_quad_70 = np.float32([
    [448.0, 584.0],
    [592.0, 603.0],
    [588.0, 638.0],
    [458.0, 620.0]
])

# Create warped overlay on Frame 70
H_master_to_70 = cv2.getPerspectiveTransform(src_quad, dst_quad_70)

# Build a clean mask for the canopy and sign
master_mask = np.zeros(master.shape[:2], dtype=np.uint8)
cv2.fillConvexPoly(master_mask, np.int32(src_quad), 255)
# Feather mask slightly
master_mask = cv2.GaussianBlur(master_mask, (7, 7), 0)

# Let's inspect Frame 70 composite
f70_orig = cv2.imread(os.path.join(hero_dir, "frame-0070.webp"))
h_f, w_f = f70_orig.shape[:2]

warped_patch = cv2.warpPerspective(master, H_master_to_70, (w_f, h_f))
warped_mask = cv2.warpPerspective(master_mask, H_master_to_70, (w_f, h_f))
mask_f = (warped_mask.astype(float) / 255.0)[:, :, None]

f70_comp = (mask_f * warped_patch.astype(float) + (1.0 - mask_f) * f70_orig.astype(float)).astype(np.uint8)

# Save test composite for verification
cv2.imwrite(os.path.join(art_dir, "test_f70_composite.jpg"), f70_comp)
# Crop around canopy in frame 70
cv2.imwrite(os.path.join(art_dir, "test_f70_canopy_crop.jpg"), f70_comp[550:660, 420:620])
cv2.imwrite(os.path.join(art_dir, "test_f70_orig_crop.jpg"), f70_orig[550:660, 420:620])
print("Frame 70 test composite created!")
