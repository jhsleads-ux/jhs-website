import os
import cv2
import numpy as np
from PIL import Image

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"
art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"

# 1. Reference frame 126
ref_fnum = 126
ref_img = cv2.imread(os.path.join(backup_dir, f"frame-{str(ref_fnum).zfill(4)}.webp"))
h_f, w_f = ref_img.shape[:2]

dst_roof_126 = np.float32([
    [624.0, 388.0],
    [744.0, 384.0],
    [744.0, 417.0],
    [605.0, 417.0]
])

dst_sign_126 = np.float32([
    [605.0, 417.0],
    [744.0, 416.0],
    [744.0, 437.0],
    [605.0, 438.0]
])

# Source textures
master = cv2.imread(os.path.join(art_dir, "jhs_entrance_clean_paved_final.jpg"))
src_roof = np.float32([
    [265, 310],
    [1160, 315],
    [1030, 480],
    [180, 480]
])

sign_strip = cv2.imread(os.path.join(art_dir, "strip_adjusted.jpg"))
sh, sw = sign_strip.shape[:2]
src_sign = np.float32([
    [0, 0],
    [sw, 0],
    [sw, sh],
    [0, sh]
])

# Feature tracking grid
grid_pts = []
for y in np.linspace(370, 450, 12):
    for x in np.linspace(600, 760, 16):
        grid_pts.append([x, y])
ref_pts = np.float32(grid_pts).reshape(-1, 1, 2)

quads = {ref_fnum: (dst_roof_126.copy(), dst_sign_126.copy())}

print("Tracking forward (127 to 148)...")
curr_img = ref_img.copy()
curr_pts = ref_pts.copy()
curr_roof = dst_roof_126.copy()
curr_sign = dst_sign_126.copy()

for f in range(127, 149):
    nxt_img = cv2.imread(os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp"))
    nxt_pts, status, _ = cv2.calcOpticalFlowPyrLK(curr_img, nxt_img, curr_pts, None, winSize=(21, 21), maxLevel=3)
    good = status.ravel() == 1
    M, _ = cv2.estimateAffinePartial2D(curr_pts[good], nxt_pts[good])
    if M is None:
        M, _ = cv2.estimateAffine2D(curr_pts[good], nxt_pts[good])
    curr_roof = cv2.transform(curr_roof.reshape(1, -1, 2), M).reshape(4, 2)
    curr_sign = cv2.transform(curr_sign.reshape(1, -1, 2), M).reshape(4, 2)
    quads[f] = (curr_roof.copy(), curr_sign.copy())
    curr_img = nxt_img
    curr_pts = nxt_pts

print("Tracking backward (125 down to 1)...")
curr_img = ref_img.copy()
curr_pts = ref_pts.copy()
curr_roof = dst_roof_126.copy()
curr_sign = dst_sign_126.copy()

for f in range(125, 0, -1):
    prev_img = cv2.imread(os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp"))
    prev_pts, status, _ = cv2.calcOpticalFlowPyrLK(curr_img, prev_img, curr_pts, None, winSize=(21, 21), maxLevel=3)
    good = status.ravel() == 1
    M, _ = cv2.estimateAffinePartial2D(curr_pts[good], prev_pts[good])
    if M is None:
        M, _ = cv2.estimateAffine2D(curr_pts[good], prev_pts[good])
    curr_roof = cv2.transform(curr_roof.reshape(1, -1, 2), M).reshape(4, 2)
    curr_sign = cv2.transform(curr_sign.reshape(1, -1, 2), M).reshape(4, 2)
    quads[f] = (curr_roof.copy(), curr_sign.copy())
    curr_img = prev_img
    curr_pts = prev_pts

print(f"Tracking complete for {len(quads)} frames!")

def composite_frame(img, r_quad, s_quad):
    H_roof = cv2.getPerspectiveTransform(src_roof, np.float32(r_quad))
    H_sign = cv2.getPerspectiveTransform(src_sign, np.float32(s_quad))
    
    warped_roof = cv2.warpPerspective(master, H_roof, (w_f, h_f), flags=cv2.INTER_LINEAR)
    warped_sign = cv2.warpPerspective(sign_strip, H_sign, (w_f, h_f), flags=cv2.INTER_LINEAR)
    
    mask_roof = np.zeros((h_f, w_f), dtype=np.uint8)
    cv2.fillConvexPoly(mask_roof, np.int32(r_quad), 255)
    
    mask_sign = np.zeros((h_f, w_f), dtype=np.uint8)
    cv2.fillConvexPoly(mask_sign, np.int32(s_quad), 255)
    
    comp = img.copy()
    mr = (mask_roof.astype(float) / 255.0)[:, :, None]
    comp = (mr * warped_roof.astype(float) + (1.0 - mr) * comp.astype(float)).astype(np.uint8)
    
    ms = (mask_sign.astype(float) / 255.0)[:, :, None]
    comp = (ms * warped_sign.astype(float) + (1.0 - ms) * comp.astype(float)).astype(np.uint8)
    
    # Natural tree occlusion on left
    min_x = int(min(r_quad[:, 0].min(), s_quad[:, 0].min()))
    min_y = int(min(r_quad[:, 1].min(), s_quad[:, 1].min()))
    max_y = int(max(r_quad[:, 1].max(), s_quad[:, 1].max()))
    
    x1, x2 = max(0, min_x - 15), min(w_f, min_x + 35)
    y1, y2 = max(0, min_y - 5), min(h_f, max_y + 5)
    
    roi = img[y1:y2, x1:x2]
    if roi.size > 0:
        is_leaf = ((roi[:, :, 1].astype(float) > roi[:, :, 0].astype(float) + 12) & 
                   (roi[:, :, 1].astype(float) > roi[:, :, 2].astype(float) - 5) & 
                   (roi[:, :, 1] > 35)).astype(np.uint8) * 255
        leaf_full = np.zeros((h_f, w_f), dtype=np.uint8)
        leaf_full[y1:y2, x1:x2] = is_leaf
        leaf_full = cv2.GaussianBlur(leaf_full, (3, 3), 0)
        ml = (leaf_full.astype(float) / 255.0)[:, :, None]
        comp = (ml * img.astype(float) + (1.0 - ml) * comp.astype(float)).astype(np.uint8)
        
    return comp

print("Compositing all frames 1 to 148...")
for f in sorted(quads.keys()):
    raw_path = os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp")
    out_path = os.path.join(hero_dir, f"frame-{str(f).zfill(4)}.webp")
    
    raw_img = cv2.imread(raw_path)
    r_quad, s_quad = quads[f]
    enhanced = composite_frame(raw_img, r_quad, s_quad)
    
    im_pil = Image.fromarray(cv2.cvtColor(enhanced, cv2.COLOR_BGR2RGB))
    im_pil.save(out_path, "WEBP", quality=75)

print("All hero frames 1 to 148 successfully composited and saved!")
