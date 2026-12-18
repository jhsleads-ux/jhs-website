import os
import cv2
import numpy as np

backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"

# Let's inspect tracking from frame 70 down to 25
f70 = cv2.imread(os.path.join(backup_dir, "frame-0070.webp"))
tmpl = f70[443:456, 600:710] # "HERITAGE SCHOOL" sign
curr_loc = (600, 443)

tracked = {70: (600, 443, 1.0)}

for f in range(69, 24, -1):
    img = cv2.imread(os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp"))
    cx, cy, s_prev = tracked[f + 1]
    
    # Search window around previous position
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

print("Tracking complete! Let's check sample frames: 30, 40, 50, 60, 70")
for f in [30, 40, 50, 60, 66, 70]:
    print(f"Frame {f}: loc={tracked[f][:2]}, scale={tracked[f][2]:.3f}")
