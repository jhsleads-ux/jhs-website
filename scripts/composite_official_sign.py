import cv2
import numpy as np
import os

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
base = cv2.imread(os.path.join(art_dir, "entrance_clean_paved_1791806267375.jpg"))
sign_png = cv2.imread(os.path.join(art_dir, "official_sign_rendered.png"), cv2.IMREAD_UNCHANGED)

print("Base shape:", base.shape)
print("Sign png shape:", sign_png.shape)

# Let's crop the text area from sign_png
# Find non-transparent bounding box
alpha = sign_png[:, :, 3]
y_indices, x_indices = np.where(alpha > 10)
y_min, y_max = y_indices.min(), y_indices.max()
x_min, x_max = x_indices.min(), x_indices.max()

cropped_sign = sign_png[y_min:y_max+1, x_min:x_max+1]
print(f"Cropped sign shape: {cropped_sign.shape}")

# In base image, the signboard is located at:
# y ~ 494 to 552
# Let's clean the old text on the signboard:
# The signboard is white paneling with slight vertical seams and subtle lighting gradient
# In base, let's inspect the panel background color around x=200..1020, y=494..552
panel_bg = base[494:552, 180:1030].copy()
# Let's clean the text using inpainting or a clean white panel texture sampled from the clean areas of the signboard (e.g. x=850..1020)
clean_white = cv2.medianBlur(base[498:548, 850:1020], 5)
avg_color = np.median(clean_white, axis=(0, 1))
print("Average signboard panel color (BGR):", avg_color)

# Let's create a cleaned signboard panel
cleaned_panel = panel_bg.copy()
# Inpainting or masking the old red text:
# The old red text has high red, low green/blue in HSV or BGR
diff_red = panel_bg[:, :, 2].astype(float) - panel_bg[:, :, 0].astype(float)
text_mask = ((diff_red > 20) | (panel_bg[:, :, 2] < 120)).astype(np.uint8) * 255
# Dilate mask slightly
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
text_mask = cv2.dilate(text_mask, kernel, iterations=1)

# Inpaint the old text
inpainted_panel = cv2.inpaint(panel_bg, text_mask, 5, cv2.INPAINT_TELEA)

# Now scale cropped_sign to fit nicely into the signboard:
# Signboard height is 58px. Let's make sign height ~38px
target_sign_h = 36
scale = target_sign_h / cropped_sign.shape[0]
target_sign_w = int(cropped_sign.shape[1] * scale)
sign_resized = cv2.resize(cropped_sign, (target_sign_w, target_sign_h), interpolation=cv2.INTER_AREA)

# Center it horizontally on the panel, or position it naturally:
# Panel width is 850px.
# In original, sign started around x=190 (just past the tree) and ended around x=820
x_offset = int((panel_bg.shape[1] - target_sign_w) / 2)
y_offset = int((panel_bg.shape[0] - target_sign_h) / 2)

# Alpha blend sign_resized onto inpainted_panel
sign_rgb = sign_resized[:, :, :3]
sign_a = sign_resized[:, :, 3].astype(float) / 255.0

roi = inpainted_panel[y_offset:y_offset+target_sign_h, x_offset:x_offset+target_sign_w]
for c in range(3):
    roi[:, :, c] = (sign_a * sign_rgb[:, :, c] + (1.0 - sign_a) * roi[:, :, c]).astype(np.uint8)

inpainted_panel[y_offset:y_offset+target_sign_h, x_offset:x_offset+target_sign_w] = roi

# Put inpainted_panel back into base
enhanced_base = base.copy()
enhanced_base[494:552, 180:1030] = inpainted_panel

out_path = os.path.join(art_dir, "entrance_option2_official_name.jpg")
cv2.imwrite(out_path, enhanced_base)
print(f"Saved {out_path}")

# Also save a close-up of the signboard and canopy
sign_close_up = enhanced_base[320:580, 150:1100]
cv2.imwrite(os.path.join(art_dir, "entrance_option2_closeup.jpg"), sign_close_up)
print("Saved closeup")
