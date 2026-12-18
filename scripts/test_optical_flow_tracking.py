import cv2
import numpy as np
import os

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"

# In master image (768x1376):
# The 4 corners of the canopy slab + signboard:
# Top-left corner of canopy: (240, 310)
# Top-right corner of canopy: (1165, 310)
# Bottom-right corner of sign: (1035, 520)
# Bottom-left corner of sign: (170, 520)
src_quad = np.float32([
    [240, 310],
    [1165, 310],
    [1035, 520],
    [170, 520]
])

master = cv2.imread(os.path.join(art_dir, "jhs_entrance_clean_paved_final.jpg"))

# Let's inspect frame 70 in hero-frames:
f70 = cv2.imread(os.path.join(hero_dir, "frame-0070.webp"))
h_f, w_f = f70.shape[:2]
print(f"Hero frame shape: {h_f}x{w_f}")

# In frame 70 (720x1280), where is the canopy?
# Let's find SIFT match between master and frame 70 specifically restricted to the canopy:
sift = cv2.SIFT_create()
mask_src = np.zeros(master.shape[:2], dtype=np.uint8)
cv2.fillConvexPoly(mask_src, np.int32(src_quad), 255)

kp_src, des_src = sift.detectAndCompute(master, mask=mask_src)
kp_f70, des_f70 = sift.detectAndCompute(f70, None)

bf = cv2.BFMatcher()
matches = bf.knnMatch(des_src, kp_f70 and des_f70, k=2)
good = [m for m, n in matches if m.distance < 0.75 * n.distance]
print(f"Canopy features: {len(kp_src)}, matches in f70: {len(good)}")

src_pts = np.float32([kp_src[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
dst_pts = np.float32([kp_f70[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
H, inliers = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 4.0)

# Transform src_quad into frame 70:
dst_quad_70 = cv2.perspectiveTransform(src_quad.reshape(-1, 1, 2), H).reshape(4, 2)
print("Detected quad in frame 70:\n", dst_quad_70)

# Draw on frame 70 to verify
f70_marked = f70.copy()
cv2.polylines(f70_marked, [np.int32(dst_quad_70)], True, (0, 255, 0), 2)
cv2.imwrite(os.path.join(art_dir, "f70_canopy_detected.jpg"), f70_marked)
print("Saved f70_canopy_detected.jpg")
