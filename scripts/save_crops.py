import cv2
import os

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
out_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\scripts\debug_crops"
os.makedirs(out_dir, exist_ok=True)

# In previous conversation:
# f = cv2.imread(...)
# in f70, canopy is around x=420..620, y=580..660
f70 = cv2.imread(os.path.join(hero_dir, "frame-0070.webp"))
cv2.imwrite(os.path.join(out_dir, "f70_crop.jpg"), f70[500:700, 350:700])

f80 = cv2.imread(os.path.join(hero_dir, "frame-0080.webp"))
cv2.imwrite(os.path.join(out_dir, "f80_crop.jpg"), f80[500:720, 300:750])

f90 = cv2.imread(os.path.join(hero_dir, "frame-0090.webp"))
cv2.imwrite(os.path.join(out_dir, "f90_crop.jpg"), f90[450:720, 200:800])

print("Crops saved to debug_crops")
