import cv2
import numpy as np

f70 = cv2.imread("scripts/inspect_orig_70.png")
# In f70: y=0 is y=380 in original, x=0 is x=520 in original
# Let's find the exact pixel coordinates of the top of the sign in f70:
# Sign in f70 is around y=48..65 (which corresponds to y=428..445 in full frame 70)

# Let's save a zoomed-in version of the sign and floor with every single pixel visible
zoomed = cv2.resize(f70[20:75, 40:245], (0, 0), fx=4, fy=4, interpolation=cv2.INTER_NEAREST)

# Draw horizontal lines every 4 pixels (1 pixel in original)
for y_orig in range(20, 75):
    y_zoom = (y_orig - 20) * 4
    full_y = 380 + y_orig
    cv2.line(zoomed, (0, y_zoom), (zoomed.shape[1], y_zoom), (50, 50, 50), 1)
    if full_y % 5 == 0:
        cv2.putText(zoomed, str(full_y), (5, y_zoom - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 255), 1)

cv2.imwrite("scripts/zoomed_sign_pixels.png", zoomed)
print("Saved scripts/zoomed_sign_pixels.png")
