import cv2
import os
import shutil
import numpy as np
from PIL import Image

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"

# Step 1: Ensure frames 71..230 are pristine from backup
print("Step 1: Ensuring frames 71..230 are pristine from backup...")
for f in range(71, 231):
    src = os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp")
    dst = os.path.join(hero_dir, f"frame-{str(f).zfill(4)}.webp")
    shutil.copy2(src, dst)

# Step 2: Optical flow point tracking across all frames 70 down to 1
print("Step 2: Tracking physical building features using optical flow...")
f70 = cv2.imread(os.path.join(backup_dir, 'frame-0070.webp'))
gray70 = cv2.cvtColor(f70, cv2.COLOR_BGR2GRAY)

mask_roi = np.zeros_like(gray70)
mask_roi[380:460, 560:760] = 255
pts_ref = cv2.goodFeaturesToTrack(gray70, maxCorners=140, qualityLevel=0.01, minDistance=4, mask=mask_roi)

# Full floor surface quad covering 100% of the floor and eliminating all black/dirty gaps:
quad_70 = np.float32([
    [570.0, 412.0],  # Top-left (base of red wall, left edge near tree)
    [762.0, 423.0],  # Top-right (base of red wall, right corner)
    [762.0, 446.0],  # Bottom-right (front edge directly above sign)
    [570.0, 446.0]   # Bottom-left (front edge directly above sign)
])

quads = {70: quad_70.copy()}

curr_gray = gray70.copy()
curr_pts = pts_ref.copy()
curr_quad = quad_70.copy()

for f in range(69, 0, -1):
    prev_img = cv2.imread(os.path.join(backup_dir, f'frame-{str(f).zfill(4)}.webp'))
    prev_gray = cv2.cvtColor(prev_img, cv2.COLOR_BGR2GRAY)
    
    nxt_pts, status, _ = cv2.calcOpticalFlowPyrLK(curr_gray, prev_gray, curr_pts, None, winSize=(21, 21), maxLevel=3)
    good = status.ravel() == 1
    
    if np.sum(good) >= 8:
        M, _ = cv2.estimateAffinePartial2D(curr_pts[good], nxt_pts[good])
        if M is None:
            M, _ = cv2.estimateAffine2D(curr_pts[good], nxt_pts[good])
        curr_quad = cv2.transform(curr_quad.reshape(1, -1, 2), M).reshape(4, 2)
        curr_pts = nxt_pts[good].reshape(-1, 1, 2)
        
        # Replenish feature points if count drops
        if len(curr_pts) < 40:
            x_min = max(0, int(curr_quad[:, 0].min() - 25))
            x_max = min(f70.shape[1], int(curr_quad[:, 0].max() + 25))
            y_min = max(0, int(curr_quad[:, 1].min() - 30))
            y_max = min(f70.shape[0], int(curr_quad[:, 1].max() + 30))
            m_sub = np.zeros_like(prev_gray)
            m_sub[y_min:y_max, x_min:x_max] = 255
            new_p = cv2.goodFeaturesToTrack(prev_gray, maxCorners=80, qualityLevel=0.01, minDistance=4, mask=m_sub)
            if new_p is not None:
                curr_pts = new_p
                
    quads[f] = curr_quad.copy()
    curr_gray = prev_gray

print(f"Tracking complete for {len(quads)} frames! Full floor surface locked to camera.")

# Step 3: Render clean white paint covering the entire floor surface on frames 1 to 70
print("Step 3: Rendering clean white floor surface covering all black/dirty areas on frames 1 to 70...")
for f in range(1, 71):
    raw_path = os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp")
    out_path = os.path.join(hero_dir, f"frame-{str(f).zfill(4)}.webp")
    
    img = cv2.imread(raw_path)
    h, w = img.shape[:2]
    
    poly = np.int32(quads[f])
    
    # 1. Floor slab mask covering full dirt & black area
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.fillPoly(mask, [poly], 255)
    
    # Soft feathering
    scale_w = quads[f][1, 0] - quads[f][0, 0]
    ksize = 3 if scale_w < 50 else 5
    mask_soft = cv2.GaussianBlur(mask, (ksize, ksize), 0)
    
    # 2. Strict green leaf occlusion protection on left side only
    left_x = int(quads[f][:, 0].min())
    x_min = max(0, left_x - 10)
    x_max = min(w, left_x + int(max(10, 35 * (scale_w / 185.0))))
    y_min = max(0, int(quads[f][:, 1].min() - 10))
    y_max = min(h, int(quads[f][:, 1].max() + 10))
    
    leaf_mask = np.zeros((h, w), dtype=np.float32)
    if x_max > x_min and y_max > y_min:
        roi = img[y_min:y_max, x_min:x_max]
        b_ch = roi[:, :, 0].astype(float)
        g_ch = roi[:, :, 1].astype(float)
        r_ch = roi[:, :, 2].astype(float)
        is_leaf = ((g_ch > r_ch + 8) & (g_ch > b_ch + 2) & (g_ch > 45)).astype(np.float32)
        leaf_mask[y_min:y_max, x_min:x_max] = is_leaf
        leaf_mask = cv2.GaussianBlur(leaf_mask, (3, 3), 0)
        
    alpha = (mask_soft.astype(float) / 255.0) * (1.0 - leaf_mask)
    alpha = np.clip(alpha, 0.0, 1.0)[:, :, None]
    
    # 3. Clean white paint matching user reference (BGR ~ 222, 219, 218)
    paint = np.full_like(img, [222, 219, 218], dtype=np.uint8)
    y_top = max(0, int(quads[f][:, 1].min()))
    y_bot = min(h, int(quads[f][:, 1].max()))
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1.0, float(y_bot - y_top))
        v = int(220 + t * 5)
        paint[y, :] = [v, v - 3, v - 4]
        
    # Architectural crimson rim along bottom edge (above sign) and right edge
    rim_color = [115, 100, 140]
    rim_w = 1 if scale_w < 60 else 2
    # Bottom edge line
    p_bl = (int(quads[f][3, 0]), int(quads[f][3, 1]))
    p_br = (int(quads[f][2, 0]), int(quads[f][2, 1]))
    cv2.line(paint, p_bl, p_br, rim_color, rim_w)
    # Right edge line
    p_tr = (int(quads[f][1, 0]), int(quads[f][1, 1]))
    cv2.line(paint, p_tr, p_br, rim_color, rim_w)
    
    # 4. Realistic attached paint composite: 93% fresh paint + 7% subtle underlying depth
    target_layer = 0.93 * paint.astype(float) + 0.07 * img.astype(float)
    comp = (alpha * target_layer + (1.0 - alpha) * img.astype(float)).astype(np.uint8)
    
    # Save as high-quality WEBP
    pil_img = Image.fromarray(cv2.cvtColor(comp, cv2.COLOR_BGR2RGB))
    pil_img.save(out_path, "WEBP", quality=75)

print("All frames 1 to 70 successfully rendered covering the entire dirt and black areas of the floor surface!")

# Step 4: Update comparison assets
f66_before = cv2.imread(os.path.join(backup_dir, 'frame-0066.webp'))
f66_after = cv2.imread(os.path.join(hero_dir, 'frame-0066.webp'))
c_before = f66_before[380:480, 520:780]
c_after = f66_after[380:480, 520:780]

cv2.imwrite(r'e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\images\jhs_canopy_before.png', c_before)
cv2.imwrite(r'e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\images\jhs_canopy_after.png', c_after)

board = np.hstack([c_before, c_after])
cv2.putText(board, 'Before (Dirty / Black Floor)', (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
cv2.putText(board, 'After (Complete Clean Floor Coverage)', (c_before.shape[1] + 10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
cv2.imwrite(r'e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\images\jhs_canopy_comparison_board.png', board)
print("Updated comparison assets successfully!")
