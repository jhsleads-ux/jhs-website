import cv2
import os

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"
for fn in [70, 72, 74, 76, 78, 80]:
    p = os.path.join(hero_dir, f"frame-{str(fn).zfill(4)}.webp")
    if os.path.exists(p):
        f = cv2.imread(p)
        print(f"Frame {fn} loaded")
        # Save thumbnail
        cv2.imwrite(f"scripts/thumb_{fn}.jpg", cv2.resize(f, (320, 180)))
