import cv2
import numpy as np
import os
import shutil

current_brain = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
prev_brain = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\999c95e1-53fa-4f0c-8a05-0b9fdcaa82ef"

# Copy comparison images to current artifact directory
images_to_copy = [
    "entrance_original_marked.jpg",
    "entrance_side_by_side_comparison.jpg",
    "entrance_paved_side_by_side_comparison.jpg",
    "entrance_landscaping_garden_1791806224064.jpg",
    "entrance_clean_paved_1791806267375.jpg",
    "sports_center_side_by_side_comparison.jpg",
    "user_target.jpg",
    "landscaped_clean_surface_1791805197124.jpg",
    "clean_paved_landscaping_1791805250782.jpg"
]

for img_name in images_to_copy:
    src = os.path.join(prev_brain, img_name)
    dst = os.path.join(current_brain, img_name)
    if os.path.exists(src):
        shutil.copy2(src, dst)
        print(f"Copied {img_name} -> {dst}")
    else:
        print(f"Warning: {src} not found")
