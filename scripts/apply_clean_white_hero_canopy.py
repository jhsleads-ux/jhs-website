import cv2
import os
import shutil
import numpy as np
from PIL import Image

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"

# Step 1: Ensure public/hero-frames has pristine frames for all 1..230
print("Step 1: Copying pristine frames 1..24 and 71..230 from backup...")
for f in range(1, 231):
    src = os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp")
    dst = os.path.join(hero_dir, f"frame-{str(f).zfill(4)}.webp")
    if f < 25 or f > 70:
        shutil.copy2(src, dst)

# Step 2: Track sign location from frame 70 backward to frame 25
print("Step 2: Tracking canopy entrance across frames 25 to 70...")
f70 = cv2.imread(os.path.join(backup_dir, 'frame-0070.webp'))
tracked = {70: (600, 444)}
curr_loc = (600, 444)
curr_tmpl = f70[443:456, 600:710]

for f in range(69, 24, -1):
    img = cv2.imread(os.path.join(backup_dir, f'frame-{str(f).zfill(4)}.webp'))
    cx, cy = curr_loc
    
    x1 = max(0, cx - 25)
    x2 = min(img.shape[1], cx + curr_tmpl.shape[1] + 25)
    y1 = max(0, cy - 20)
    y2 = min(img.shape[0], cy + curr_tmpl.shape[0] + 20)
    
    roi = img[y1:y2, x1:x2]
    best_val = -1
    best_loc = curr_loc
    best_st = curr_tmpl
    
    for s_step in [0.985, 0.99, 0.995, 1.0, 1.005]:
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

print("Tracking complete!")

# Step 3: Render clean white canopy matching attached user image on frames 25 to 70
print("Step 3: Rendering clean white canopy matching reference on frames 25 to 70...")
for f in range(25, 71):
    raw_path = os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp")
    out_path = os.path.join(hero_dir, f"frame-{str(f).zfill(4)}.webp")
    
    img = cv2.imread(raw_path)
    h, w = img.shape[:2]
    
    sx, sy = tracked[f]
    s = 0.63 + 0.37 * ((f - 25) / 45.0)
    
    # Roof slab quad relative to sign (sx, sy):
    x_left = sx - int(50 * s)
    x_right = sx + int(155 * s)
    y_top = sy - int(31 * s)
    y_bottom = sy - int(2 * s)
    
    poly = np.array([
        [x_left, y_top],
        [x_right, y_top],
        [x_right, y_bottom],
        [x_left, y_bottom]
    ], dtype=np.int32)
    
    # Roof mask
    mask_roof = np.zeros((h, w), dtype=np.uint8)
    cv2.fillPoly(mask_roof, [poly], 255)
    
    # Paint layer with clean, bright white matching target image (BGR ~ 222, 219, 218)
    paint_layer = np.full_like(img, [222, 219, 218], dtype=np.uint8)
    
    # Subtle vertical lighting gradient (natural illumination)
    for y in range(max(0, y_top), min(h, y_bottom + 1)):
        t = (y - y_top) / max(1.0, float(y_bottom - y_top))
        val = int(220 + t * 6)
        paint_layer[y, x_left:x_right] = [val, val - 3, val - 4]
        
    # Architectural crimson rim on bottom edge and right edge
    rim_color = [115, 100, 140]
    rim_w = max(1, int(round(2 * s)))
    # Bottom edge (above sign)
    cv2.line(paint_layer, (x_left, y_bottom - rim_w // 2), (x_right, y_bottom - rim_w // 2), rim_color, rim_w)
    # Right vertical edge
    cv2.line(paint_layer, (x_right - rim_w // 2, y_top), (x_right - rim_w // 2, y_bottom), rim_color, rim_w)
    
    # Tree leaf occlusion mask on left side
    tree_x1 = max(0, x_left - 15)
    tree_x2 = min(w, sx + int(10 * s))
    tree_y1 = max(0, y_top - 5)
    tree_y2 = min(h, y_bottom + 5)
    
    leaf_mask_full = np.zeros((h, w), dtype=np.uint8)
    if tree_x2 > tree_x1 and tree_y2 > tree_y1:
        roi = img[tree_y1:tree_y2, tree_x1:tree_x2]
        b_ch = roi[:, :, 0].astype(float)
        g_ch = roi[:, :, 1].astype(float)
        r_ch = roi[:, :, 2].astype(float)
        is_leaf = ((g_ch > r_ch + 3) & (g_ch > b_ch - 5) & (g_ch > 30)).astype(np.uint8) * 255
        leaf_mask_full[tree_y1:tree_y2, tree_x1:tree_x2] = is_leaf
        leaf_mask_full = cv2.GaussianBlur(leaf_mask_full, (3, 3), 0)
        
    # Temporal fade-in for smooth entrance (frames 25 to 34)
    fade_alpha = min(1.0, (f - 24) / 10.0)
    
    m_roof = (mask_roof.astype(float) / 255.0)
    m_leaf = (leaf_mask_full.astype(float) / 255.0)
    net_m = np.clip(m_roof * (1.0 - m_leaf) * fade_alpha, 0.0, 1.0)[:, :, None]
    
    comp = (net_m * paint_layer.astype(float) + (1.0 - net_m) * img.astype(float)).astype(np.uint8)
    
    # Save as high quality WEBP
    pil_img = Image.fromarray(cv2.cvtColor(comp, cv2.COLOR_BGR2RGB))
    pil_img.save(out_path, "WEBP", quality=75)

print("All frames 25 to 70 successfully rendered and saved!")
print(f"Total hero frames verified in {hero_dir}: {len(os.listdir(hero_dir))}")
