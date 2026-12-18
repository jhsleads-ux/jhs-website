import cv2
import os
import numpy as np

backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"

# On frame 70:
# Sign top-left: (600, 444)
# Sign template: y: 443..456, x: 600..710
f70 = cv2.imread(os.path.join(backup_dir, 'frame-0070.webp'))

tracked = {70: {'loc': (600, 444), 'scale': 1.0, 'score': 1.0}}
curr_loc = (600, 444)

# We update template from the current frame to handle perspective & scale smoothly
curr_tmpl = f70[443:456, 600:710]

for f in range(69, 24, -1):
    img = cv2.imread(os.path.join(backup_dir, f'frame-{str(f).zfill(4)}.webp'))
    cx, cy = curr_loc
    
    # 50-pixel margin around curr_loc
    x1 = max(0, cx - 25)
    x2 = min(img.shape[1], cx + curr_tmpl.shape[1] + 25)
    y1 = max(0, cy - 20)
    y2 = min(img.shape[0], cy + curr_tmpl.shape[0] + 20)
    
    roi = img[y1:y2, x1:x2]
    
    # Try scales [0.985, 0.99, 0.995, 1.0, 1.005] relative to curr_tmpl
    best_val = -1
    best_loc = curr_loc
    best_st = curr_tmpl
    
    for s in [0.985, 0.99, 0.995, 1.0, 1.005]:
        st = cv2.resize(curr_tmpl, (0, 0), fx=s, fy=s)
        if st.shape[0] >= roi.shape[0] or st.shape[1] >= roi.shape[1]:
            continue
        res = cv2.matchTemplate(roi, st, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(res)
        if mv > best_val:
            best_val = mv
            best_loc = (x1 + ml[0], y1 + ml[1])
            best_st = st
            
    tracked[f] = {'loc': best_loc, 'score': best_val}
    curr_loc = best_loc
    
    # Extract new template at best_loc
    bx, by = best_loc
    bw, bh = best_st.shape[1], best_st.shape[0]
    if by + bh <= img.shape[0] and bx + bw <= img.shape[1]:
        curr_tmpl = img[by:by+bh, bx:bx+bw]

print("Tracking complete!")
for f in range(70, 24, -5):
    info = tracked[f]
    print(f"Frame {f}: score={info['score']:.3f}, loc={info['loc']}")
