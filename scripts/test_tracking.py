import cv2
import numpy as np
import os

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"

# Master clean entrance
master_ent = cv2.imread(os.path.join(art_dir, "jhs_entrance_clean_paved_final.jpg"))
# The canopy zone in master_ent (768x1376):
# Canopy slab + sign: y: 300 to 525, x: 180 to 1180
canopy_crop = master_ent[300:525, 180:1180].copy()
h_crop, w_crop = canopy_crop.shape[:2]

sift = cv2.SIFT_create()
kp_src, des_src = sift.detectAndCompute(master_ent, None)
bf = cv2.BFMatcher()

print(f"Master features: {len(kp_src)}")

# Test on frame 70, 80, 90
for fnum in [65, 75, 85, 95]:
    fpath = os.path.join(hero_dir, f"frame-{str(fnum).zfill(4)}.webp")
    frame = cv2.imread(fpath)
    kp_dst, des_dst = sift.detectAndCompute(frame, None)
    
    matches = bf.knnMatch(des_src, des_dst, k=2)
    good = [m for m, n in matches if m.distance < 0.72 * n.distance]
    print(f"Frame {fnum}: {len(good)} good matches")
    
    if len(good) >= 10:
        src_pts = np.float32([kp_src[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
        dst_pts = np.float32([kp_dst[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
        
        M, inliers = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
        num_inliers = np.sum(inliers) if inliers is not None else 0
        print(f"  Homography found! Inliers: {num_inliers}/{len(good)}")
