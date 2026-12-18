import os
import cv2
import numpy as np

backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"

# Let's inspect frames 1, 15, 25, 35, 45, 55, 65, 70
frames_to_check = [1, 15, 25, 35, 45, 55, 65, 70]
thumbs = []
for f in frames_to_check:
    path = os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp")
    if os.path.exists(path):
        im = cv2.imread(path)
        # small thumb
        th = cv2.resize(im, (320, 180))
        cv2.putText(th, f"Frame {f}", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        thumbs.append(th)

row1 = np.hstack(thumbs[:4])
row2 = np.hstack(thumbs[4:])
grid = np.vstack([row1, row2])
cv2.imwrite("scripts/hero_frames_flight_overview.png", grid)
print("Saved scripts/hero_frames_flight_overview.png")
