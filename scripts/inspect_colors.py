import cv2
import numpy as np

crop = cv2.imread(r'C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2\panel_exact_crop.jpg')
print("Crop shape:", crop.shape)

# Let's check the white panel on the right where there is empty space:
# In right panel, x from 820 to 880, y from 30 to 75
clean_right = crop[30:75, 820:880]
print("Clean right panel color (BGR mean):", clean_right.mean(axis=(0,1)))

# In left panel between letters or above/below letters:
# y from 25 to 33, x from 250 to 500
clean_top_left = crop[25:33, 250:500]
print("Clean top left color (BGR mean):", clean_top_left.mean(axis=(0,1)))

# Let's inspect the exact font and text color:
# Red letter color in BGR:
red_pixels = crop[40:70, 200:500]
# Find darkest red
red_mask = (red_pixels[:, :, 2] > 90) & (red_pixels[:, :, 0] < 50) & (red_pixels[:, :, 1] < 40)
if np.any(red_mask):
    print("Red letter color (BGR mean):", red_pixels[red_mask].mean(axis=0))
