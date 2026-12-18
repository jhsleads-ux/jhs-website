import cv2
import numpy as np
import os

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
# Let's inspect frames 50, 60, 70, 80, 90
for fnum in [50, 60, 70, 80, 90]:
    p = os.path.join(hero_dir, f"frame-{str(fnum).zfill(4)}.webp")
    if os.path.exists(p):
        f = cv2.imread(p)
        print(f"Frame {fnum}: shape {f.shape}")
