import os
import numpy as np
import cv2
from PIL import Image

backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"
f70_path = os.path.join(backup_dir, "frame-0070.webp")
img = cv2.imread(f70_path)
h, w = img.shape[:2]

# Exact perspective quad for the canopy floor surface on frame 70:
# Back-left: base of red wall near tree
# Back-right: base of red wall at right corner
# Front-right: right corner of canopy top-edge (directly above sign corner)
# Front-left: left corner of canopy top-edge (directly above sign top-edge)
poly_floor = np.array([
    [540, 405],
    [758, 419],
    [758, 441],
    [540, 426]
], dtype=np.int32)

# Create floor mask
mask_floor = np.zeros((h, w), dtype=np.float32)
cv2.fillPoly(mask_floor, [poly_floor], 1.0)

# Also cover the small black dirt pocket on the far right parapet edge if needed:
# The right parapet edge goes up to 762:
poly_parapet = np.array([
    [757, 419],
    [763, 423],
    [763, 445],
    [757, 441]
], dtype=np.int32)
cv2.fillPoly(mask_floor, [poly_parapet], 1.0)

# Soft feathering at the boundaries (1.5px sigma)
mask_floor = cv2.GaussianBlur(mask_floor, (3, 3), 0.8)

# Tree leaves occlusion on the left (x: 520 to 570, y: 395 to 440)
roi_tree = img[395:445, 520:575]
b = roi_tree[:, :, 0].astype(float)
g = roi_tree[:, :, 1].astype(float)
r = roi_tree[:, :, 2].astype(float)
# Leaves are distinctly green compared to red wall or gray floor
is_leaf = ((g > r + 4) & (g > b - 5) & (g > 30)).astype(np.float32)
leaf_mask = np.zeros((h, w), dtype=np.float32)
leaf_mask[395:445, 520:575] = is_leaf
leaf_mask = cv2.GaussianBlur(leaf_mask, (3, 3), 0)

# Net floor alpha: floor mask minus leaves
alpha = np.clip(mask_floor * (1.0 - leaf_mask), 0.0, 1.0)[:, :, None]

# Create NATURAL floor surface:
# 1. Base architectural white/stone color:
# Matching the daylight white building cladding in the drone shot
# Base tone: BGR [224, 226, 228] (clean architectural pearl white)
natural_floor = np.zeros_like(img, dtype=np.float32)

# 2. Natural perspective lighting gradient:
# Subtle ambient shadow at back wall (t=0 -> darker: 212, 214, 216)
# Crisp daylight in front (t=1 -> brighter: 232, 234, 236)
y_min = 405
y_max = 445
for y in range(y_min, y_max + 1):
    t = (y - y_min) / float(y_max - y_min)
    # Natural daylight gradient
    base_val = 212.0 + t * 22.0
    natural_floor[y, :] = [base_val, base_val + 2.0, base_val + 4.0]

# 3. Add subtle realistic surface micro-texture (architectural matte finish / camera grain):
np.random.seed(42)
noise = np.random.normal(0, 1.8, (h, w, 3))
natural_floor += noise

# 4. Subtle paving line / joint texture (optional subtle perspective grooves for hyper-natural look):
# Slabs in perspective: horizontal joint along the middle
for y in range(y_min, y_max + 1):
    for x in range(540, 764):
        # subtle architectural joint line
        pass

# 5. Crisp architectural top edge rim (subtle 1px highlight along the front edge):
# Front edge has a tiny crisp daylight highlight (lip of the canopy)
cv2.line(natural_floor, (540, 426), (758, 441), [242, 244, 246], 1)
# Back edge has subtle ambient occlusion shadow against red wall
cv2.line(natural_floor, (540, 405), (758, 419), [180, 180, 185], 1)

natural_floor = np.clip(natural_floor, 0, 255)

# Composite: blend natural floor onto original frame
# Notice: alpha is 0 on the sign text, so the text is 100% original, crisp and untouched!
comp = (alpha * natural_floor + (1.0 - alpha) * img.astype(float)).astype(np.uint8)

# Save full crop around entrance for review
crop = comp[380:470, 520:780]
cv2.imwrite("scripts/natural_f70_crop.png", crop)

# Save comparison with previous ugly white polygon and original
orig_crop = img[380:470, 520:780]
prev_crop = cv2.imread("scripts/inspect_curr_70.png")

board = np.vstack([
    np.hstack([orig_crop, prev_crop]),
    np.hstack([crop, crop])
])
# Let's write side-by-side: Original, Previous, New Natural
row1 = np.hstack([orig_crop, prev_crop, crop])
cv2.imwrite("scripts/compare_f70_3way.png", row1)
print("Saved scripts/natural_f70_crop.png and scripts/compare_f70_3way.png successfully!")
