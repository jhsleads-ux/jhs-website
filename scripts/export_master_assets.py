import cv2
import numpy as np
import os
import shutil

hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"

# 1. Export High-Res Master Files
pub_img_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\images"
videos_dir = r"E:\Veer\JHS\Videos"

os.makedirs(pub_img_dir, exist_ok=True)
os.makedirs(videos_dir, exist_ok=True)

# Sources
src_ent = os.path.join(art_dir, "jhs_entrance_clean_paved_final.jpg")
src_sc = os.path.join(art_dir, "clean_paved_landscaping_1791805250782.jpg")
src_ent_comp = os.path.join(art_dir, "entrance_option2_final_comparison.jpg")
src_sc_comp = os.path.join(art_dir, "sports_center_option2_final_comparison.jpg")

# Copy to public/images
shutil.copy2(src_ent, os.path.join(pub_img_dir, "jhs-entrance-clean-paved-official.jpg"))
shutil.copy2(src_sc, os.path.join(pub_img_dir, "jhs-sports-center-paved-terrace.jpg"))
shutil.copy2(src_ent_comp, os.path.join(pub_img_dir, "jhs-entrance-option2-comparison.jpg"))
shutil.copy2(src_sc_comp, os.path.join(pub_img_dir, "jhs-sports-center-option2-comparison.jpg"))

# Copy to Videos folder
shutil.copy2(src_ent, os.path.join(videos_dir, "JHS Entrance Canopy - Clean Paved & Official Name.jpg"))
shutil.copy2(src_sc, os.path.join(videos_dir, "JHS Sports Center - Clean Paved Terrace.jpg"))

print("Exported master assets to public/images and Videos folder successfully!")
