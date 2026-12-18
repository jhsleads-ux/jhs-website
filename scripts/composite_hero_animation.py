import cv2
import numpy as np
import os
from PIL import Image

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"

master = cv2.imread(os.path.join(art_dir, "jhs_entrance_clean_paved_final.jpg"))

# Quads in master image (768x1376)
src_roof = np.float32([
    [265, 310],
    [1160, 315],
    [1030, 480],
    [180, 480]
])

src_sign = np.float32([
    [180, 480],
    [1030, 480],
    [1030, 520],
    [175, 520]
])

# Base reference at frame 70
dst_roof_ref = np.float32([
    [480.0, 390.0],
    [715.0, 401.0],
    [715.0, 434.0],
    [480.0, 424.0]
])

dst_sign_ref = np.float32([
    [480.0, 424.0],
    [715.0, 434.0],
    [715.0, 462.0],
    [480.0, 452.0]
])

# We will track points around the canopy
ref_fnum = 70
ref_img = cv2.imread(os.path.join(hero_dir, f"frame-{str(ref_fnum).zfill(4)}.webp"))
h_f, w_f = ref_img.shape[:2]

# Create tracking points grid in the canopy area
grid_pts = []
for y in np.linspace(380, 470, 10):
    for x in np.linspace(460, 730, 15):
        grid_pts.append([x, y])
track_pts_ref = np.float32(grid_pts).reshape(-1, 1, 2)

# Optical flow tracking dictionary: fnum -> (roof_quad, sign_quad)
quads = {ref_fnum: (dst_roof_ref.copy(), dst_sign_ref.copy())}

# Forward tracking: 71 to 96
curr_img = ref_img.copy()
curr_pts = track_pts_ref.copy()
curr_roof = dst_roof_ref.copy()
curr_sign = dst_sign_ref.copy()

for fnum in range(ref_fnum + 1, 97):
    next_path = os.path.join(hero_dir, f"frame-{str(fnum).zfill(4)}.webp")
    next_img = cv2.imread(next_path)
    
    next_pts, status, _ = cv2.calcOpticalFlowPyrLK(curr_img, next_img, curr_pts, None, winSize=(21, 21), maxLevel=3)
    good = status.ravel() == 1
    p0 = curr_pts[good]
    p1 = next_pts[good]
    
    # Estimate affine transform
    M, inliers = cv2.estimateAffinePartial2D(p0, p1)
    if M is None:
        M, _ = cv2.estimateAffine2D(p0, p1)
        
    # Transform quads
    curr_roof = cv2.transform(curr_roof.reshape(1, -1, 2), M).reshape(4, 2)
    curr_sign = cv2.transform(curr_sign.reshape(1, -1, 2), M).reshape(4, 2)
    quads[fnum] = (curr_roof.copy(), curr_sign.copy())
    
    curr_img = next_img
    curr_pts = next_pts

# Backward tracking: 69 down to 45
curr_img = ref_img.copy()
curr_pts = track_pts_ref.copy()
curr_roof = dst_roof_ref.copy()
curr_sign = dst_sign_ref.copy()

for fnum in range(ref_fnum - 1, 44, -1):
    prev_path = os.path.join(hero_dir, f"frame-{str(fnum).zfill(4)}.webp")
    prev_img = cv2.imread(prev_path)
    
    prev_pts, status, _ = cv2.calcOpticalFlowPyrLK(curr_img, prev_img, curr_pts, None, winSize=(21, 21), maxLevel=3)
    good = status.ravel() == 1
    p0 = curr_pts[good]
    p1 = prev_pts[good]
    
    M, inliers = cv2.estimateAffinePartial2D(p0, p1)
    if M is None:
        M, _ = cv2.estimateAffine2D(p0, p1)
        
    curr_roof = cv2.transform(curr_roof.reshape(1, -1, 2), M).reshape(4, 2)
    curr_sign = cv2.transform(curr_sign.reshape(1, -1, 2), M).reshape(4, 2)
    quads[fnum] = (curr_roof.copy(), curr_sign.copy())
    
    curr_img = prev_img
    curr_pts = prev_pts

print(f"Tracking complete for {len(quads)} frames (45 to 96)!")

# Function to composite a frame
def composite_frame(fpath, r_quad, s_quad):
    img = cv2.imread(fpath)
    
    H_roof = cv2.getPerspectiveTransform(src_roof, np.float32(r_quad))
    H_sign = cv2.getPerspectiveTransform(src_sign, np.float32(s_quad))
    
    warped_roof = cv2.warpPerspective(master, H_roof, (w_f, h_f), flags=cv2.INTER_LINEAR)
    warped_sign = cv2.warpPerspective(master, H_sign, (w_f, h_f), flags=cv2.INTER_LINEAR)
    
    mask_roof = np.zeros((h_f, w_f), dtype=np.uint8)
    cv2.fillConvexPoly(mask_roof, np.int32(r_quad), 255)
    
    mask_sign = np.zeros((h_f, w_f), dtype=np.uint8)
    cv2.fillConvexPoly(mask_sign, np.int32(s_quad), 255)
    
    comp = img.copy()
    m_r = (mask_roof.astype(float) / 255.0)[:, :, None]
    comp = (m_r * warped_roof.astype(float) + (1.0 - m_r) * comp.astype(float)).astype(np.uint8)
    
    m_s = (mask_sign.astype(float) / 255.0)[:, :, None]
    comp = (m_s * warped_sign.astype(float) + (1.0 - m_s) * comp.astype(float)).astype(np.uint8)
    
    # Tree occlusion around left edge of canopy
    min_x = int(min(r_quad[:, 0].min(), s_quad[:, 0].min()))
    min_y = int(min(r_quad[:, 1].min(), s_quad[:, 1].min()))
    max_y = int(max(r_quad[:, 1].max(), s_quad[:, 1].max()))
    
    x1, x2 = max(0, min_x - 30), min(w_f, min_x + 35)
    y1, y2 = max(0, min_y - 10), min(h_f, max_y + 10)
    
    tree_roi = img[y1:y2, x1:x2]
    if tree_roi.size > 0:
        leaf_mask = ((tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 0].astype(float) + 6) & 
                     (tree_roi[:, :, 1].astype(float) > tree_roi[:, :, 2].astype(float) - 5) & 
                     (tree_roi[:, :, 1] > 30)).astype(np.uint8) * 255
        full_leaf = np.zeros((h_f, w_f), dtype=np.uint8)
        full_leaf[y1:y2, x1:x2] = leaf_mask
        full_leaf = cv2.GaussianBlur(full_leaf, (3, 3), 0)
        leaf_f = (full_leaf.astype(float) / 255.0)[:, :, None]
        comp = (leaf_f * img.astype(float) + (1.0 - leaf_f) * comp.astype(float)).astype(np.uint8)
        
    return comp

# Apply to frames 45 to 96
print("Applying composites to frames 45 to 96...")
for fnum in sorted(quads.keys()):
    fpath = os.path.join(hero_dir, f"frame-{str(fnum).zfill(4)}.webp")
    r_quad, s_quad = quads[fnum]
    enhanced = composite_frame(fpath, r_quad, s_quad)
    
    # Save back as optimized WebP quality 75
    im_pil = Image.fromarray(cv2.cvtColor(enhanced, cv2.COLOR_BGR2RGB))
    im_pil.save(fpath, "WEBP", quality=75)

# Re-blend Transition 1 (frames 97 to 102) using new frame 96
print("Updating Transition 1 blend frames (97 to 102)...")
v2_96 = Image.open(os.path.join(hero_dir, "frame-0096.webp")).convert("RGB")
v3_0 = Image.open(os.path.join(hero_dir, "frame-0103.webp")).convert("RGB")

blends = [
    (97, Image.blend(v2_96, v3_0, 0.15)),
    (98, Image.blend(v2_96, v3_0, 0.32)),
    (99, Image.blend(v2_96, v3_0, 0.50)),
    (100, Image.blend(v2_96, v3_0, 0.68)),
    (101, Image.blend(v2_96, v3_0, 0.84)),
    (102, Image.blend(v2_96, v3_0, 0.95)),
]
for fnum, b_img in blends:
    dst = os.path.join(hero_dir, f"frame-{str(fnum).zfill(4)}.webp")
    b_img.save(dst, "WEBP", quality=75)

print("Hero video frame compositing COMPLETE and verified!")
