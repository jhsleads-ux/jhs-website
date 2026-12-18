import os
import numpy as np
import cv2

backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"
f70_path = os.path.join(backup_dir, "frame-0070.webp")
img = cv2.imread(f70_path)
h, w = img.shape[:2]

# Exact perspective quad for the portico floor surface on frame 70:
# Back-left: base of red wall near tree
# Back-right: base of red wall at right corner
# Front-right: right corner of canopy floor directly above sign corner
# Front-left: left edge of canopy floor directly above sign top edge
poly_floor = np.array([
    [535, 408],
    [758, 422],
    [758, 447],
    [660, 444],
    [535, 440]
], dtype=np.int32)

# Also the parapet side wall on the right edge:
poly_parapet = np.array([
    [758, 422],
    [763, 425],
    [763, 449],
    [758, 447]
], dtype=np.int32)

# Floor mask
mask_floor = np.zeros((h, w), dtype=np.float32)
cv2.fillPoly(mask_floor, [poly_floor], 1.0)
cv2.fillPoly(mask_floor, [poly_parapet], 0.95)

# Soft feathering at the outer borders (0.8px) for photorealistic integration
mask_floor = cv2.GaussianBlur(mask_floor, (3, 3), 0.5)

# Tree leaves occlusion on the left (x: 520 to 570, y: 395 to 445)
# In real life, the drone shot has tree leaves hanging in front of the portico
tree_roi = img[395:448, 520:575]
b = tree_roi[:, :, 0].astype(float)
g = tree_roi[:, :, 1].astype(float)
r = tree_roi[:, :, 2].astype(float)
is_leaf = ((g > r + 3) & (g > b - 5) & (g > 28)).astype(np.float32)
leaf_mask = np.zeros((h, w), dtype=np.float32)
leaf_mask[395:448, 520:575] = is_leaf
leaf_mask = cv2.GaussianBlur(leaf_mask, (3, 3), 0.6)

# Effective floor alpha (leaves sit in front of the floor)
alpha = np.clip(mask_floor * (1.0 - leaf_mask), 0.0, 1.0)[:, :, None]

# Generate NATURAL architectural floor surface:
# Match the natural white building wall color from the same photo:
# Base tone: daylight architectural pearl white (RGB ~ 230, 232, 234) -> BGR [234, 232, 230]
natural_floor = np.zeros_like(img, dtype=np.float32)

y_min = 408
y_max = 448
for y in range(y_min, y_max + 1):
    t = (y - y_min) / float(y_max - y_min)
    # Subtle natural daylight gradient:
    # Back (near wall): slightly shaded ambient occlusion (BGR ~ 216, 215, 214)
    # Front (open sky): crisp clean daylight white (BGR ~ 238, 236, 235)
    b_val = 216.0 + t * 22.0
    g_val = 215.0 + t * 21.0
    r_val = 214.0 + t * 21.0
    natural_floor[y, :] = [b_val, g_val, r_val]

# Parapet side: slightly shaded vertical face
for y in range(422, 450):
    natural_floor[y, 758:764] = [205.0, 203.0, 202.0]

# Add subtle realistic surface grain matching camera sensor noise
np.random.seed(123)
noise = np.random.normal(0, 1.5, (h, w, 3))
natural_floor += noise

# Add subtle architectural joints/paving lines for realistic depth:
# Let's add 2 subtle longitudinal perspective joints and subtle transverse joints
for joint_x in [590, 645, 700]:
    # joint line from back to front
    y_b = int(408 + (joint_x - 535) * (422 - 408) / (758 - 535))
    y_f = int(440 + (joint_x - 535) * (447 - 440) / (758 - 535))
    cv2.line(natural_floor, (joint_x, y_b), (joint_x, y_f), [200, 198, 197], 1)

# Subtle middle transverse seam
cv2.line(natural_floor, (535, 424), (758, 434), [205, 203, 202], 1)

# Crisp architectural front rim highlight (top edge of canopy slab):
cv2.line(natural_floor, (535, 440), (660, 444), [246, 244, 243], 1)
cv2.line(natural_floor, (660, 444), (758, 447), [246, 244, 243], 1)

# Back wall ambient occlusion line (contact shadow against red brick):
cv2.line(natural_floor, (535, 408), (758, 422), [175, 172, 170], 1)

natural_floor = np.clip(natural_floor, 0, 255)

# Composite onto raw image
comp = (alpha * natural_floor + (1.0 - alpha) * img.astype(float)).astype(np.uint8)

# Save result crop
crop = comp[380:470, 520:780]
cv2.imwrite("scripts/natural_v2_f70_crop.png", crop)

# Also create side-by-side comparison:
# Original | Previous Ugly Patch | New Natural Floor
orig_crop = img[380:470, 520:780]
prev_crop = cv2.imread("scripts/inspect_curr_70.png")

row = np.hstack([orig_crop, prev_crop, crop])
cv2.imwrite("scripts/compare_v2_f70.png", row)
print("Rendered and saved scripts/compare_v2_f70.png successfully!")
