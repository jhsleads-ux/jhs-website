import cv2
import os
import numpy as np

backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"

# Let's inspect frame 70 coordinates in detail
f70 = cv2.imread(os.path.join(backup_dir, "frame-0070.webp"))
# Crop full region around the entrance portico
h, w, _ = f70.shape
print(f"Frame 70 dimensions: {w}x{h}")

# The portico is located around x: 500..800, y: 370..470
crop = f70[370:480, 520:790].copy()

# In crop coordinate space:
# y=0 is y=370 in full frame
# x=0 is x=520 in full frame

# Let's find where the sign panel is:
# In full frame, where is the white sign panel with red text?
# Let's draw horizontal and vertical guidelines every 10 pixels to precisely locate every corner
annotated = crop.copy()
for y in range(0, crop.shape[0], 10):
    cv2.line(annotated, (0, y), (crop.shape[1], y), (100, 100, 100), 1)
    cv2.putText(annotated, str(370 + y), (5, y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.28, (0, 255, 255), 1)

for x in range(0, crop.shape[1], 20):
    cv2.line(annotated, (x, 0), (x, crop.shape[0]), (100, 100, 100), 1)
    cv2.putText(annotated, str(520 + x), (x + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.28, (0, 255, 255), 1)

cv2.imwrite("scripts/canopy_grid_70.png", annotated)
print("Saved scripts/canopy_grid_70.png")
