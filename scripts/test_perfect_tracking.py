import os
import cv2
import numpy as np

backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"

# Reference quad on frame 70:
# [0] Top-left (under overhang/behind leaves)
# [1] Top-right (red wall corner)
# [2] Parapet top-right
# [3] Parapet bottom-right
# [4] Bottom-right (sign top-right corner)
# [5] Sign top edge (x=720)
# [6] Sign top edge (x=660)
# [7] Sign top edge (x=600)
# [8] Sign top edge (x=500)
# [9] Left edge
poly_70 = np.float32([
    [495, 404],
    [758, 422],
    [764, 425],
    [764, 449],
    [758, 448],
    [720, 446],
    [660, 444],
    [600, 441],
    [500, 438],
    [495, 437]
])

f70 = cv2.imread(os.path.join(backup_dir, "frame-0070.webp"))
gray_curr = cv2.cvtColor(f70, cv2.COLOR_BGR2GRAY)

# Select high-quality feature points across the school building facade around the entrance
mask_track = np.zeros_like(gray_curr)
mask_track[360:480, 480:780] = 255
pts_curr = cv2.goodFeaturesToTrack(gray_curr, maxCorners=200, qualityLevel=0.005, minDistance=3, mask=mask_track)

polys = {70: poly_70.copy()}
curr_poly = poly_70.copy()

# Track backwards from 69 down to 25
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
        
        # Keep tracked points
        if inliers is not None:
            in_mask = inliers.ravel() == 1
            pts_curr = p_to[in_mask].reshape(-1, 1, 2)
        else:
            pts_curr = p_to.reshape(-1, 1, 2)
            
        # Replenish feature points if count drops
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

print("Tracking complete!")
# Let's verify on frames 30, 40, 50, 60, 66, 70:
crops = []
for f in [35, 45, 50, 60, 66, 70]:
    img = cv2.imread(os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp"))
    poly = polys[f]
    
    dbg = img.copy()
    # Draw polygon boundary
    cv2.polylines(dbg, [np.int32(poly)], True, (0, 255, 0), 2)
    # Crop around entrance
    cx = int(poly[:, 0].mean())
    cy = int(poly[:, 1].mean())
    c = dbg[max(0, cy-60):min(img.shape[0], cy+60), max(0, cx-140):min(img.shape[1], cx+140)]
    c = cv2.resize(c, (280, 120))
    cv2.putText(c, f"Frame {f}", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    crops.append(c)

grid = np.vstack([
    np.hstack(crops[:3]),
    np.hstack(crops[3:])
])
cv2.imwrite("scripts/tracking_verification_grid.png", grid)
print("Saved scripts/tracking_verification_grid.png")
