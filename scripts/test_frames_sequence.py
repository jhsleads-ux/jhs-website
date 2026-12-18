import os
import cv2
import numpy as np
from PIL import Image

backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"

# Run tracking from 70 to 25
f70 = cv2.imread(os.path.join(backup_dir, "frame-0070.webp"))
tmpl = f70[443:456, 600:710]
tracked = {70: (600, 443, 1.0)}

for f in range(69, 24, -1):
    img = cv2.imread(os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp"))
    cx, cy, s_prev = tracked[f + 1]
    
    pad_x = 25
    pad_y = 15
    x1 = max(0, cx - pad_x)
    x2 = min(img.shape[1], cx + int(tmpl.shape[1] * s_prev) + pad_x)
    y1 = max(0, cy - pad_y)
    y2 = min(img.shape[0], cy + int(tmpl.shape[0] * s_prev) + pad_y)
    roi = img[y1:y2, x1:x2]
    
    best_val = -1
    best_loc = (cx, cy)
    best_s = s_prev
    
    for s_step in [s_prev * 0.99, s_prev * 0.995, s_prev, s_prev * 1.005]:
        st = cv2.resize(tmpl, (0, 0), fx=s_step, fy=s_step)
        if st.shape[0] >= roi.shape[0] or st.shape[1] >= roi.shape[1]:
            continue
        res = cv2.matchTemplate(roi, st, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(res)
        if mv > best_val:
            best_val = mv
            best_loc = (x1 + ml[0], y1 + ml[1])
            best_s = s_step
            
    tracked[f] = (best_loc[0], best_loc[1], best_s)

# Relative polygon offsets at scale 1.0:
rel_pts = np.array([
    [-105, -39],  # top-left
    [158, -21],   # top-right wall corner
    [164, -18],   # parapet top-right
    [164, 6],     # parapet bottom-right
    [158, 5],     # parapet bottom-left
    [120, 3],     # sign top edge
    [60, 1],      # sign top edge
    [0, -2],      # sign top edge
    [-100, -5],   # sign top edge
    [-105, -6]    # left edge
], dtype=np.float32)

rendered_crops = []

for f in [50, 60, 66, 70]:
    raw_path = os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp")
    img = cv2.imread(raw_path)
    h, w = img.shape[:2]
    
    cx, cy, s = tracked[f]
    
    # Scale polygon to current frame
    scaled_pts = rel_pts * s
    abs_pts = np.int32(scaled_pts + np.array([cx, cy]))
    
    # Floor mask
    mask = np.zeros((h, w), dtype=np.float32)
    cv2.fillPoly(mask, [abs_pts], 1.0)
    mask = cv2.GaussianBlur(mask, (3, 3), max(0.4, 0.6 * s))
    
    # Tree leaf occlusion mask on left side:
    tree_x1 = max(0, cx - int(120 * s))
    tree_x2 = min(w, cx - int(25 * s))
    tree_y1 = max(0, cy - int(50 * s))
    tree_y2 = min(h, cy + int(10 * s))
    
    leaf_mask = np.zeros((h, w), dtype=np.float32)
    if tree_x2 > tree_x1 and tree_y2 > tree_y1:
        roi = img[tree_y1:tree_y2, tree_x1:tree_x2]
        b = roi[:, :, 0].astype(float)
        g = roi[:, :, 1].astype(float)
        r = roi[:, :, 2].astype(float)
        is_leaf = ((g > r + 3) & (g > b - 5) & (g > 25)).astype(np.float32)
        leaf_mask[tree_y1:tree_y2, tree_x1:tree_x2] = is_leaf
        leaf_mask = cv2.GaussianBlur(leaf_mask, (3, 3), 0.5)
        
    alpha = np.clip(mask * (1.0 - leaf_mask), 0.0, 1.0)[:, :, None]
    
    # Natural white paint layer:
    paint = np.zeros_like(img, dtype=np.float32)
    y_min = max(0, cy - int(40 * s))
    y_max = min(h - 1, cy + int(10 * s))
    for y in range(y_min, y_max + 1):
        t = (y - y_min) / max(1.0, float(y_max - y_min))
        # Natural daylight gradient:
        b_val = 218.0 + t * 20.0
        g_val = 217.0 + t * 19.0
        r_val = 216.0 + t * 19.0
        paint[y, :] = [b_val, g_val, r_val]
        
    # Subtle parapet shadow
    parapet_x1 = cx + int(158 * s)
    parapet_x2 = cx + int(165 * s)
    paint[y_min:y_max+1, parapet_x1:parapet_x2] = [206.0, 204.0, 203.0]
    
    # Grain
    np.random.seed(f)
    paint += np.random.normal(0, 1.4, (h, w, 3))
    
    # Back ambient line
    p_tl = (cx - int(105 * s), cy - int(39 * s))
    p_tr = (cx + int(158 * s), cy - int(21 * s))
    cv2.line(paint, p_tl, p_tr, [175, 172, 170], max(1, int(round(s))))
    
    # Front rim highlight
    p_bl = (cx - int(105 * s), cy - int(6 * s))
    p_br = (cx + int(158 * s), cy + int(5 * s))
    cv2.line(paint, p_bl, p_br, [248, 246, 245], max(1, int(round(s))))
    
    paint = np.clip(paint, 0, 255)
    
    comp = (alpha * paint + (1.0 - alpha) * img.astype(float)).astype(np.uint8)
    
    # Crop around canopy
    crop_x1 = max(0, cx - 80)
    crop_x2 = min(w, cx + 180)
    crop_y1 = max(0, cy - 60)
    crop_y2 = min(h, cy + 30)
    crop = cv2.resize(comp[crop_y1:crop_y2, crop_x1:crop_x2], (260, 90))
    cv2.putText(crop, f"Frame {f}", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
    rendered_crops.append(crop)

board = np.vstack([
    np.hstack(rendered_crops[:2]),
    np.hstack(rendered_crops[2:])
])
cv2.imwrite("scripts/check_frames_tracked.png", board)
print("Saved scripts/check_frames_tracked.png")
