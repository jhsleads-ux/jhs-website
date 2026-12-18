import cv2
import numpy as np
import os

user_img_path = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2\.user_uploaded\media_1791867219279.jpg"
user_img = cv2.imread(user_img_path)
print(f"User image shape: {user_img.shape}")

# Check against hero frames
frames_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
# Let's sample every 10 frames
for fnum in [1, 20, 40, 60, 80, 100, 120, 140, 160, 180, 200, 220]:
    fpath = os.path.join(frames_dir, f"frame-{str(fnum).zfill(4)}.webp")
    if os.path.exists(fpath):
        fimg = cv2.imread(fpath)
        print(f"Frame {fnum}: shape {fimg.shape}")

# Let's check the files in 999c95e1-53fa-4f0c-8a05-0b9fdcaa82ef
prev_brain = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\999c95e1-53fa-4f0c-8a05-0b9fdcaa82ef"
for fname in ["entrance_original_marked.jpg", "entrance_cleaned_base.jpg", "entrance_clean_paved_1791806267375.jpg", "entrance_landscaping_garden_1791806224064.jpg"]:
    p = os.path.join(prev_brain, fname)
    if os.path.exists(p):
        im = cv2.imread(p)
        print(f"{fname}: shape {im.shape}")
