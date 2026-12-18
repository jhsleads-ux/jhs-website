import cv2
import os

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
out_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\scripts\debug_v3"
os.makedirs(out_dir, exist_ok=True)

for fn in [100, 103, 105, 110, 115, 120, 125]:
    p = os.path.join(hero_dir, f"frame-{str(fn).zfill(4)}.webp")
    if os.path.exists(p):
        img = cv2.imread(p)
        cv2.imwrite(os.path.join(out_dir, f"frame_{fn}.jpg"), img)
print("Saved sample frames 100-125")
