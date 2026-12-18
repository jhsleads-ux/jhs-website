import os
import numpy as np
from PIL import Image

backup_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames-backup"
img = Image.open(os.path.join(backup_dir, "frame-0070.webp"))
arr = np.array(img)

# Let's crop x: 500..780, y: 390..460
crop = arr[390:465, 500:780]
crop_img = Image.fromarray(crop)
crop_img.save("scripts/f70_raw_region.png")

# Let's also create an image with coordinates labeled so we can see the exact pixel positions
import PIL.ImageDraw as ImageDraw
draw = ImageDraw.Draw(crop_img)

# Draw horizontal lines every 5 pixels from y=390 (index 0) to y=465 (index 75)
for y_abs in range(395, 465, 5):
    y_rel = y_abs - 390
    draw.line([(0, y_rel), (280, y_rel)], fill=(255, 255, 0))
    draw.text((2, y_rel - 5), str(y_abs), fill=(255, 255, 255))

for x_abs in range(520, 780, 20):
    x_rel = x_abs - 500
    draw.line([(x_rel, 0), (x_rel, 75)], fill=(0, 255, 255))
    draw.text((x_rel + 2, 2), str(x_abs), fill=(255, 255, 255))

crop_img.save("scripts/f70_raw_grid.png")
print("Saved f70_raw_region.png and f70_raw_grid.png successfully!")
