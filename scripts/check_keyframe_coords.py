import os
import cv2
import numpy as np

backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"

for f in [50, 55, 60, 65, 66, 70]:
    raw_path = os.path.join(backup_dir, f"frame-{str(f).zfill(4)}.webp")
    img = cv2.imread(raw_path)
    
    # Save a crop of the entrance area for each frame
    # In frame 50: where is the entrance?
    # Let's save a wider area x: 500..800, y: 350..470
    crop = img[350:470, 500:800].copy()
    
    # Add coordinate grid to easily read exact pixels
    for y in range(0, crop.shape[0], 10):
        cv2.line(crop, (0, y), (crop.shape[1], y), (80, 80, 80), 1)
        cv2.putText(crop, str(350 + y), (5, y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 255, 255), 1)
    for x in range(0, crop.shape[1], 25):
        cv2.line(crop, (x, 0), (x, crop.shape[0]), (80, 80, 80), 1)
        cv2.putText(crop, str(500 + x), (x + 2, 10), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 255, 255), 1)
        
    cv2.imwrite(f"scripts/grid_f{f}.png", crop)

print("Saved grids for frames 50, 55, 60, 65, 66, 70")
