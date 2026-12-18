import cv2
import numpy as np
import os

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
frames = [os.path.join(hero_dir, f"frame-{str(i).zfill(4)}.webp") for i in range(1, 231)]

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"

# Targets:
# 1. Entrance canopy sign crop from pristine
p_ent = cv2.imread(os.path.join(art_dir, "panel_exact_crop.jpg"))
# English sign text in panel: x=180..520, y=35..75
ent_tmpl = p_ent[35:75, 180:520]

# 2. Sports Center opening crop
p_sc = cv2.imread(os.path.join(art_dir, "user_target.jpg"))
# Opening in user_target
sc_tmpl = p_sc[160:260, 260:440]

sift = cv2.SIFT_create()
kp_ent, des_ent = sift.detectAndCompute(ent_tmpl, None)
kp_sc, des_sc = sift.detectAndCompute(sc_tmpl, None)
bf = cv2.BFMatcher()

print(f"Keypoints: Ent={len(kp_ent)}, SC={len(kp_sc)}")

ent_matches = []
sc_matches = []

for idx, fpath in enumerate(frames):
    f_num = idx + 1
    if not os.path.exists(fpath): continue
    img = cv2.imread(fpath)
    if img is None: continue
    
    kp_f, des_f = sift.detectAndCompute(img, None)
    if des_f is None or len(des_f) == 0: continue
    
    # Ent match
    m_ent = bf.knnMatch(des_ent, des_f, k=2)
    good_ent = [m for m, n in m_ent if m.distance < 0.75 * n.distance]
    if len(good_ent) >= 6:
        ent_matches.append((f_num, len(good_ent)))
        
    # SC match
    m_sc = bf.knnMatch(des_sc, des_f, k=2)
    good_sc = [m for m, n in m_sc if m.distance < 0.75 * n.distance]
    if len(good_sc) >= 6:
        sc_matches.append((f_num, len(good_sc)))

print(f"\nEntrance canopy detected in frames ({len(ent_matches)}):")
for f_num, count in ent_matches:
    print(f"  Frame {f_num}: {count} keypoint matches")

print(f"\nSports Center opening detected in frames ({len(sc_matches)}):")
for f_num, count in sc_matches:
    print(f"  Frame {f_num}: {count} keypoint matches")
