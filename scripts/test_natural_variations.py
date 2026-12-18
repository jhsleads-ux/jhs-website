import os
import numpy as np
import cv2

backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"
f70_path = os.path.join(backup_dir, "frame-0070.webp")
img = cv2.imread(f70_path)
h, w = img.shape[:2]

# Full floor polygon covering 100% of the floor and all black areas:
# Extending leftwards to x=500 (completely covering all black under the tree/wall junction)
# Bottom edge traced to match the exact top edge of the sign:
# At x=500: y=438
# At x=600: y=441.5
# At x=660: y=444.0
# At x=720: y=446.5
# At x=758: y=448.0
# At x=764: y=449.5 (parapet corner)
poly_floor_full = np.array([
    [495, 404],  # top-left under upper building overhang
    [758, 422],  # top-right red wall corner
    [764, 425],  # top-right parapet outer corner
    [764, 449],  # bottom-right parapet outer corner
    [758, 448],  # bottom-right sign corner
    [720, 446],  # sign top edge
    [660, 444],  # sign top edge
    [600, 441],  # sign top edge
    [500, 438],  # sign top edge (left)
    [495, 437]   # left floor edge
], dtype=np.int32)

mask_full = np.zeros((h, w), dtype=np.float32)
cv2.fillPoly(mask_full, [poly_floor_full], 1.0)
mask_full = cv2.GaussianBlur(mask_full, (3, 3), 0.6)

# Real tree leaf occlusion mask:
tree_roi = img[395:455, 480:575]
b = tree_roi[:, :, 0].astype(float)
g = tree_roi[:, :, 1].astype(float)
r = tree_roi[:, :, 2].astype(float)
is_leaf = ((g > r + 3) & (g > b - 5) & (g > 25)).astype(np.float32)
leaf_mask = np.zeros((h, w), dtype=np.float32)
leaf_mask[395:455, 480:575] = is_leaf
leaf_mask = cv2.GaussianBlur(leaf_mask, (3, 3), 0.5)

alpha = np.clip(mask_full * (1.0 - leaf_mask), 0.0, 1.0)[:, :, None]

# VARIATION 1: Smooth architectural brilliant white with natural daylight gradient & camera grain
v1 = np.zeros_like(img, dtype=np.float32)
y_min, y_max = 404, 449
for y in range(y_min, y_max + 1):
    t = (y - y_min) / float(y_max - y_min)
    # Natural sunlight gradient:
    # Back ambient contact shadow: BGR [218, 217, 216]
    # Front direct daylight white: BGR [238, 236, 235] (matches the white building cladding above)
    b_val = 218.0 + t * 20.0
    g_val = 217.0 + t * 19.0
    r_val = 216.0 + t * 19.0
    v1[y, :] = [b_val, g_val, r_val]

# Parapet side:
for y in range(422, 450):
    v1[y, 758:765] = [206.0, 204.0, 203.0]

# Add subtle camera noise/grain
np.random.seed(42)
v1 += np.random.normal(0, 1.4, (h, w, 3))

# Contact ambient shadow line where floor meets red wall
cv2.line(v1, (495, 404), (758, 422), [175, 172, 170], 1)
# Clean architectural lip highlight along front edge
cv2.line(v1, (495, 437), (758, 448), [248, 246, 245], 1)
v1 = np.clip(v1, 0, 255)

comp1 = (alpha * v1 + (1.0 - alpha) * img.astype(float)).astype(np.uint8)

# VARIATION 2: Subtle architectural paving texture (soft matte stone tiles)
v2 = v1.copy()
# Add very soft, faint stone slab joints (barely 5% contrast for realism)
for joint_x in [550, 610, 670, 725]:
    y_b = int(404 + (joint_x - 495) * (422 - 404) / (758 - 495))
    y_f = int(437 + (joint_x - 495) * (448 - 437) / (758 - 495))
    cv2.line(v2, (joint_x, y_b), (joint_x, y_f), [208, 206, 205], 1)
# Mid horizontal seam
cv2.line(v2, (495, 420), (758, 435), [212, 210, 209], 1)
v2 = np.clip(v2, 0, 255)
comp2 = (alpha * v2 + (1.0 - alpha) * img.astype(float)).astype(np.uint8)

# Save side-by-side comparison of:
# Original Raw | Previous Ugly Polygon | Variation 1 (Clean Natural White) | Variation 2 (Soft Stone Paved White)
orig_crop = img[380:470, 520:780]
prev_crop = cv2.imread("scripts/inspect_curr_70.png")
c1_crop = comp1[380:470, 520:780]
c2_crop = comp2[380:470, 520:780]

board = np.hstack([orig_crop, prev_crop, c1_crop, c2_crop])
cv2.imwrite("scripts/compare_variations_f70.png", board)
cv2.imwrite("scripts/comp1_f70.png", comp1)
cv2.imwrite("scripts/comp2_f70.png", comp2)
print("Saved comparison variations!")
