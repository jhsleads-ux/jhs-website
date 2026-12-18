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

# Step 2: Track entrance sign position from frame 70 backward to frame 1
print("Step 2: Tracking entrance across all frames 1 to 70...")
f70 = cv2.imread(os.path.join(backup_dir, 'frame-0070.webp'))
tracked = {70: (600, 444)}
curr_loc = (600, 444)
curr_tmpl = f70[443:456, 600:710]

for f in range(69, 0, -1):
    img = cv2.imread(os.path.join(backup_dir, f'frame-{str(f).zfill(4)}.webp'))
    cx, cy = curr_loc
    
    x1 = max(0, cx - 20)
    x2 = min(img.shape[1], cx + curr_tmpl.shape[1] + 20)
    y1 = max(0, cy - 20)
    y2 = min(img.shape[0], cy + curr_tmpl.shape[0] + 20)
    
    roi = img[y1:y2, x1:x2]
    best_val = -1
    best_loc = curr_loc
    best_st = curr_tmpl
    
    for s_step in [0.99, 0.995, 1.0, 1.005]:
        st = cv2.resize(curr_tmpl, (0, 0), fx=s_step, fy=s_step)
        if st.shape[0] >= roi.shape[0] or st.shape[1] >= roi.shape[1]:
            continue
        res = cv2.matchTemplate(roi, st, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(res)
        if mv > best_val:
            best_val = mv
            best_loc = (x1 + ml[0], y1 + ml[1])
            best_st = st
            
    tracked[f] = best_loc
    curr_loc = best_loc
    
    bx, by = best_loc
    bw, bh = best_st.shape[1], best_st.shape[0]
    if by + bh <= img.shape[0] and bx + bw <= img.shape[1]:
        curr_tmpl = img[by:by+bh, bx:bx+bw]

print("Tracking complete for frames 1 to 70!")

# Step 3: Render clean white paint attached to the floor surface from frame 1 along with scroll
print("Step 3: Rendering clean white floor surface from frame 1 to 70...")
for f in range(1, 71):
    raw_path = os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp")
    out_path = os.path.join(hero_dir, f"frame-{str(f).zfill(4)}.webp")
    
    img = cv2.imread(raw_path)
    h, w = img.shape[:2]
    
    sx, sy = tracked[f]
    s = 0.38 + 0.62 * ((f - 1) / 69.0)
    
    # Precise 4-corner perspective floor slab polygon
    poly = np.array([
        [sx + int(15 * s), sy + int(-28 * s)],
        [sx + int(153 * s), sy + int(-24 * s)],
        [sx + int(153 * s), sy + int(-4 * s)],
        [sx + int(15 * s), sy + int(-4 * s)]
    ], dtype=np.int32)
    
    # Mask of the floor slab
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.fillPoly(mask, [poly], 255)
    
    # Soft feathered boundary (proportional to resolution/scale)
    ksize = 3 if s < 0.6 else 5
    mask_soft = cv2.GaussianBlur(mask, (ksize, ksize), 0)
    
    # Tree leaf occlusion protection on left side
    tree_x1 = max(0, sx + int(5 * s))
    tree_x2 = min(w, sx + int(45 * s))
    tree_y1 = max(0, sy + int(-35 * s))
    tree_y2 = min(h, sy + int(5 * s))
    
    leaf_mask = np.zeros((h, w), dtype=np.float32)
    if tree_x2 > tree_x1 and tree_y2 > tree_y1:
        roi = img[tree_y1:tree_y2, tree_x1:tree_x2]
        b_ch = roi[:, :, 0].astype(float)
        g_ch = roi[:, :, 1].astype(float)
        r_ch = roi[:, :, 2].astype(float)
        is_leaf = ((g_ch > r_ch + 3) & (g_ch > b_ch - 5) & (g_ch > 30)).astype(np.float32)
        leaf_mask[tree_y1:tree_y2, tree_x1:tree_x2] = is_leaf
        leaf_mask = cv2.GaussianBlur(leaf_mask, (3, 3), 0)
        
    alpha = (mask_soft.astype(float) / 255.0) * (1.0 - leaf_mask)
    alpha = np.clip(alpha, 0.0, 1.0)[:, :, None]
    
    # Clean white paint layer with subtle natural lighting gradient
    paint = np.full_like(img, [222, 219, 218], dtype=np.uint8)
    y1_p = max(0, sy + int(-28 * s))
    y2_p = min(h, sy + int(-4 * s))
    for y in range(y1_p, y2_p + 1):
        t = (y - y1_p) / max(1.0, float(y2_p - y1_p))
        v = int(220 + t * 5)
        paint[y, :] = [v, v - 3, v - 4]
        
    # Architectural crimson rim on bottom edge and right edge
    rim_color = [115, 100, 140]
    rim_w = max(1, int(round(1.5 * s)))
    # Bottom rim above sign
    cv2.line(paint, (sx + int(15 * s), sy + int(-4 * s)), (sx + int(153 * s), sy + int(-4 * s)), rim_color, rim_w)
    # Right rim along vertical corner
    cv2.line(paint, (sx + int(153 * s), sy + int(-24 * s)), (sx + int(153 * s), sy + int(-4 * s)), rim_color, rim_w)
    
    # 90% clean white paint + 10% underlying depth for realistic attached feel
    target_layer = 0.90 * paint.astype(float) + 0.10 * img.astype(float)
    comp = (alpha * target_layer + (1.0 - alpha) * img.astype(float)).astype(np.uint8)
    
    # Save as high quality WEBP
    pil_img = Image.fromarray(cv2.cvtColor(comp, cv2.COLOR_BGR2RGB))
    pil_img.save(out_path, "WEBP", quality=75)

print("All frames 1 to 70 rendered and saved!")

# Step 4: Update comparison boards
f66_before = cv2.imread(os.path.join(backup_dir, 'frame-0066.webp'))
f66_after = cv2.imread(os.path.join(hero_dir, 'frame-0066.webp'))
c_before = f66_before[380:480, 520:780]
c_after = f66_after[380:480, 520:780]

cv2.imwrite(r'e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\images\jhs_canopy_before.png', c_before)
cv2.imwrite(r'e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\images\jhs_canopy_after.png', c_after)

board = np.hstack([c_before, c_after])
cv2.putText(board, 'Before (Dirty Floor)', (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
cv2.putText(board, 'After (Clean Attached Paint)', (c_before.shape[1] + 10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
cv2.imwrite(r'e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\images\jhs_canopy_comparison_board.png', board)

print("Comparison board updated successfully!")
