import cv2
import os

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
# Let's check frames 50, 60, 70, 80, 90, 95
for fn in [40, 50, 60, 70, 80, 90, 95]:
    p = os.path.join(hero_dir, f"frame-{str(fn).zfill(4)}.webp")
    if os.path.exists(p):
        img = cv2.imread(p)
        print(f"Frame {fn} loaded, size: {img.shape}")
