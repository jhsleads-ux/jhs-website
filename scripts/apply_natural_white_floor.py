import os
import shutil
import cv2
import numpy as np
from PIL import Image

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"
images_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\images"

print("Step 1: Ensuring pristine backup for frames 1..24 and 71..230...")
for f in range(1, 231):
    src = os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp")
    dst = os.path.join(hero_dir, f"frame-{str(f).zfill(4)}.webp")
    if f < 25 or f > 70:
        if os.path.exists(src):
            shutil.copy2(src, dst)

print("Step 2: Tracking canopy quad across frames 70 down to 25 using optical flow...")
# Reference quad on frame 70:
# Exactly covers the floor slab up to the top of the sign fascia without touching the sign text!
poly_70 = np.float32([
    [495, 404],  # top-left under upper building overhang
    [758, 422],  # top-right red wall corner
    [764, 425],  # top-right parapet outer corner
    [764, 449],  # bottom-right parapet outer corner
    [758, 448],  # bottom-right sign corner
    [720, 446],  # sign top edge (above Kannada text)
    [660, 444],  # sign top edge (mid)
    [600, 441],  # sign top edge (above "HERITAGE")
    [500, 438],  # sign top edge (left)
    [495, 437]   # left floor edge
])

f70 = cv2.imread(os.path.join(backup_dir, "frame-0070.webp"))
gray_curr = cv2.cvtColor(f70, cv2.COLOR_BGR2GRAY)

mask_track = np.zeros_like(gray_curr)
mask_track[360:480, 480:780] = 255
pts_curr = cv2.goodFeaturesToTrack(gray_curr, maxCorners=200, qualityLevel=0.005, minDistance=3, mask=mask_track)

polys = {70: poly_70.copy()}
curr_poly = poly_70.copy()

for f in range(69, 24, -1):
    prev_img = cv2.imread(os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp"))
    gray_prev = cv2.cvtColor(prev_img, cv2.COLOR_BGR2GRAY)
    
    nxt_pts, status, _ = cv2.calcOpticalFlowPyrLK(
        gray_curr, gray_prev, pts_curr, None,
        winSize=(21, 21), maxLevel=4,
        criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01)
    )
    
    good = status.ravel() == 1
    p_from = pts_curr[good]
    p_to = nxt_pts[good]
    
    if len(p_to) >= 10:
        M, inliers = cv2.estimateAffinePartial2D(p_from, p_to, method=cv2.RANSAC, ransacReprojThreshold=3.0)
        if M is None:
            M, inliers = cv2.estimateAffine2D(p_from, p_to)
            
        curr_poly = cv2.transform(curr_poly.reshape(1, -1, 2), M).reshape(-1, 2)
        
        if inliers is not None:
            in_mask = inliers.ravel() == 1
            pts_curr = p_to[in_mask].reshape(-1, 1, 2)
        else:
            pts_curr = p_to.reshape(-1, 1, 2)
            
        if len(pts_curr) < 60:
            m_sub = np.zeros_like(gray_prev)
            min_x = max(0, int(curr_poly[:, 0].min() - 40))
            max_x = min(f70.shape[1], int(curr_poly[:, 0].max() + 40))
            min_y = max(0, int(curr_poly[:, 1].min() - 40))
            max_y = min(f70.shape[0], int(curr_poly[:, 1].max() + 40))
            m_sub[min_y:max_y, min_x:max_x] = 255
            new_p = cv2.goodFeaturesToTrack(gray_prev, maxCorners=150, qualityLevel=0.005, minDistance=3, mask=m_sub)
            if new_p is not None:
                pts_curr = new_p
                
    polys[f] = curr_poly.copy()
    gray_curr = gray_prev

print("Tracking complete! Step 3: Rendering natural white floor on frames 25 to 70...")

for f in range(25, 71):
    raw_path = os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp")
    out_path = os.path.join(hero_dir, f"frame-{str(f).zfill(4)}.webp")
    
    img = cv2.imread(raw_path)
    h, w = img.shape[:2]
    poly = polys[f]
    
    # 1. Floor mask covering all black dirt & rubble
    mask = np.zeros((h, w), dtype=np.float32)
    cv2.fillPoly(mask, [np.int32(poly)], 1.0)
    
    # Soft feathering proportional to scale
    scale_w = poly[:, 0].max() - poly[:, 0].min()
    ksize = 3
    mask = cv2.GaussianBlur(mask, (ksize, ksize), 0.5)
    
    # 2. Tree leaf occlusion on the left side
    # Leaves must hang naturally in front of the floor
    x_min_poly = int(poly[:, 0].min())
    x_max_poly = int(poly[:, 0].max())
    y_min_poly = int(poly[:, 1].min())
    y_max_poly = int(poly[:, 1].max())
    
    tree_x1 = max(0, x_min_poly - 15)
    tree_x2 = min(w, x_min_poly + int(scale_w * 0.32))
    tree_y1 = max(0, y_min_poly - 10)
    tree_y2 = min(h, y_max_poly + 10)
    
    leaf_mask = np.zeros((h, w), dtype=np.float32)
    if tree_x2 > tree_x1 and tree_y2 > tree_y1:
        roi = img[tree_y1:tree_y2, tree_x1:tree_x2]
        b = roi[:, :, 0].astype(float)
        g = roi[:, :, 1].astype(float)
        r = roi[:, :, 2].astype(float)
        is_leaf = ((g > r + 3) & (g > b - 5) & (g > 25)).astype(np.float32)
        leaf_mask[tree_y1:tree_y2, tree_x1:tree_x2] = is_leaf
        leaf_mask = cv2.GaussianBlur(leaf_mask, (3, 3), 0.5)
        
    # Smooth temporal fade-in for frames 25 to 34
    fade_alpha = min(1.0, (f - 24) / 10.0)
    
    alpha = np.clip(mask * (1.0 - leaf_mask) * fade_alpha, 0.0, 1.0)[:, :, None]
    
    # 3. Natural architectural white finish:
    # Daylight pearl white matching the building's facade
    paint = np.zeros_like(img, dtype=np.float32)
    y_top = max(0, y_min_poly)
    y_bot = min(h - 1, y_max_poly)
    
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1.0, float(y_bot - y_top))
        # Natural ambient sunlight gradient (subtle daylight falloff)
        b_val = 218.0 + t * 20.0
        g_val = 217.0 + t * 19.0
        r_val = 216.0 + t * 19.0
        paint[y, :] = [b_val, g_val, r_val]
        
    # Parapet subtle vertical shadow
    parapet_x = int(poly[1, 0])
    paint[y_top:y_bot+1, parapet_x:] = [206.0, 204.0, 203.0]
    
    # Camera sensor grain
    np.random.seed(f)
    paint += np.random.normal(0, 1.3, (h, w, 3))
    
    # Contact ambient shadow line at the base of the red wall
    p_tl = (int(poly[0, 0]), int(poly[0, 1]))
    p_tr = (int(poly[1, 0]), int(poly[1, 1]))
    cv2.line(paint, p_tl, p_tr, [175, 172, 170], max(1, int(round(scale_w / 250.0))))
    
    # Crisp architectural lip highlight line along the front edge directly above sign
    p_bl = (int(poly[8, 0]), int(poly[8, 1]))
    p_br = (int(poly[4, 0]), int(poly[4, 1]))
    cv2.line(paint, p_bl, p_br, [248, 246, 245], max(1, int(round(scale_w / 250.0))))
    
    paint = np.clip(paint, 0, 255)
    
    # Photorealistic composite:
    # 95% clean natural white paint + 5% subtle ambient lighting depth
    target_layer = 0.95 * paint + 0.05 * img.astype(float)
    comp = (alpha * target_layer + (1.0 - alpha) * img.astype(float)).astype(np.uint8)
    
    # Save as high-quality WEBP
    pil_img = Image.fromarray(cv2.cvtColor(comp, cv2.COLOR_BGR2RGB))
    pil_img.save(out_path, "WEBP", quality=75)

print("All frames 25 to 70 rendered and saved successfully!")

# Step 4: Update comparison page assets
f66_before = cv2.imread(os.path.join(backup_dir, "frame-0066.webp"))
f66_after = cv2.imread(os.path.join(hero_dir, "frame-0066.webp"))

c_before = f66_before[380:480, 520:780]
c_after = f66_after[380:480, 520:780]

cv2.imwrite(os.path.join(images_dir, "jhs_canopy_before.png"), c_before)
cv2.imwrite(os.path.join(images_dir, "jhs_canopy_after.png"), c_after)

board = np.hstack([c_before, c_after])
cv2.putText(board, "BEFORE: Original Dirty / Black Rubble", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 2)
cv2.putText(board, "AFTER: Natural Clean White Floor (Sign Intact)", (c_before.shape[1] + 10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 2)
cv2.imwrite(os.path.join(images_dir, "jhs_canopy_comparison_board.png"), board)
cv2.imwrite("scripts/final_board_preview.png", board)

print("Comparison board and images updated successfully!")
