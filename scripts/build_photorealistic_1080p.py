import os
import subprocess
import cv2
import numpy as np

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
html_path = os.path.join(art_dir, "clean_fascia_1080p.html")
png_path = os.path.join(art_dir, "clean_fascia_1080p.png")

html = """<!DOCTYPE html>
<html>
<head>
<meta charset='utf-8'>
<style>
  body {
    margin: 0;
    padding: 0;
    width: 1400px;
    height: 160px;
    background: linear-gradient(to bottom, #eaebee 0%, #f4f5f7 15%, #f0f1f4 85%, #d8d9dc 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;
    border-top: 3px solid #b8b9bc;
    border-bottom: 4px solid #3a3b3d;
    overflow: hidden;
  }
  .container {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 36px;
    width: 100%;
    padding: 0 40px;
  }
  .en {
    font-family: 'Arial Black', 'Impact', sans-serif;
    font-weight: 900;
    font-size: 52px;
    letter-spacing: 2px;
    color: #93141f;
    text-shadow: 0 1px 2px rgba(0,0,0,0.25);
    white-space: nowrap;
  }
  .divider {
    width: 4px;
    height: 60px;
    background: #93141f;
    opacity: 0.6;
  }
  .kn {
    font-family: 'Nirmala UI', 'Tunga', 'Kavi', sans-serif;
    font-weight: 700;
    font-size: 50px;
    letter-spacing: 1px;
    color: #93141f;
    text-shadow: 0 1px 2px rgba(0,0,0,0.2);
    white-space: nowrap;
  }
</style>
</head>
<body>
  <div class='container'>
    <div class='en'>JAIN HERITAGE SCHOOL</div>
    <div class='divider'></div>
    <div class='kn'>ಜೈನ್ ಹೆರಿಟೇಜ್ ಸ್ಕೂಲ್</div>
  </div>
</body>
</html>"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
file_url = "file:///" + html_path.replace("\\", "/")
cmd = [
    edge_path,
    "--headless",
    "--disable-gpu",
    f"--screenshot={png_path}",
    "--window-size=1400,160",
    file_url
]
subprocess.run(cmd, check=True)
print("Fascia rendered successfully:", png_path)

# Now composite onto 1080p frame
frame = cv2.imread(os.path.join(art_dir, "v2_f580_1080p.jpg"))
h_f, w_f = frame.shape[:2]

dst_roof = np.float32([
    [930.0, 604.0],
    [1128.0, 599.0],
    [1128.0, 626.0],
    [905.0, 628.0]
])

dst_fascia = np.float32([
    [905.0, 628.0],
    [1112.0, 625.0],
    [1112.0, 654.0],
    [905.0, 656.0]
])

# Generate high-resolution architectural paver texture
tex_w, tex_h = 1200, 300
# Base color matching the clean concrete/stone slab on the left of the original canopy
paver_tex = np.full((tex_h, tex_w, 3), (172, 174, 175), dtype=np.uint8)

# Natural fine stone grain
np.random.seed(42)
noise = np.random.normal(0, 3.5, (tex_h, tex_w, 3)).astype(np.int16)
paver_tex = np.clip(paver_tex.astype(np.int16) + noise, 0, 255).astype(np.uint8)

# Subtle lighting gradient from back to front
for y in range(tex_h):
    factor = 1.0 - (y / tex_h) * 0.08
    paver_tex[y, :] = np.clip(paver_tex[y, :].astype(float) * factor, 0, 255).astype(np.uint8)

# Joint lines
row_h = tex_h // 4
for r in range(1, 4):
    y = r * row_h
    paver_tex[y-1:y+1, :] = (135, 137, 138)
    paver_tex[y+1:y+2, :] = (190, 192, 194)

for r in range(4):
    y1 = r * row_h
    y2 = (r + 1) * row_h
    offset = (r % 2) * 120
    for x in range(offset, tex_w, 240):
        if 0 < x < tex_w:
            paver_tex[y1:y2, x-1:x+1] = (135, 137, 138)
            paver_tex[y1:y2, x+1:x+2] = (190, 192, 194)

# Subtle edge trim
paver_tex[-4:, :] = (148, 150, 152)

src_paver = np.float32([[0, 0], [tex_w, 0], [tex_w, tex_h], [0, tex_h]])
H_roof = cv2.getPerspectiveTransform(src_paver, dst_roof)
warped_roof = cv2.warpPerspective(paver_tex, H_roof, (w_f, h_f), flags=cv2.INTER_LANCZOS4)

mask_roof = np.zeros((h_f, w_f), dtype=np.uint8)
cv2.fillConvexPoly(mask_roof, np.int32(dst_roof), 255)
mask_roof = cv2.GaussianBlur(mask_roof, (3, 3), 0)

# Fascia
fascia_img = cv2.imread(png_path)
fh, fw = fascia_img.shape[:2]
src_fascia = np.float32([[0, 0], [fw, 0], [fw, fh], [0, fh]])
H_fascia = cv2.getPerspectiveTransform(src_fascia, dst_fascia)
warped_fascia = cv2.warpPerspective(fascia_img, H_fascia, (w_f, h_f), flags=cv2.INTER_LANCZOS4)

mask_fascia = np.zeros((h_f, w_f), dtype=np.uint8)
cv2.fillConvexPoly(mask_fascia, np.int32(dst_fascia), 255)
mask_fascia = cv2.GaussianBlur(mask_fascia, (3, 3), 0)

# Composite
comp = frame.copy()
mr = (mask_roof.astype(float) / 255.0)[:, :, None]
comp = (mr * warped_roof.astype(float) + (1.0 - mr) * comp.astype(float)).astype(np.uint8)

mf = (mask_fascia.astype(float) / 255.0)[:, :, None]
comp = (mf * warped_fascia.astype(float) + (1.0 - mf) * comp.astype(float)).astype(np.uint8)

# Natural tree foliage restoration on left (x < 940)
roi = frame[590:665, 890:945]
is_leaf = ((roi[:, :, 1].astype(float) > roi[:, :, 0].astype(float) + 12) & 
           (roi[:, :, 1].astype(float) > roi[:, :, 2].astype(float) - 5) & 
           (roi[:, :, 1] > 35)).astype(np.uint8) * 255
leaf_full = np.zeros((h_f, w_f), dtype=np.uint8)
leaf_full[590:665, 890:945] = is_leaf
leaf_full = cv2.GaussianBlur(leaf_full, (3, 3), 0)
ml = (leaf_full.astype(float) / 255.0)[:, :, None]
comp = (ml * frame.astype(float) + (1.0 - ml) * comp.astype(float)).astype(np.uint8)

# Save high-res results
out_1080p = os.path.join(art_dir, "jhs_canopy_1080p_photorealistic.jpg")
cv2.imwrite(out_1080p, comp, [cv2.IMWRITE_JPEG_QUALITY, 96])

crop_enhanced = comp[530:700, 850:1180]
out_crop = os.path.join(art_dir, "jhs_canopy_photorealistic_crop.jpg")
cv2.imwrite(out_crop, crop_enhanced, [cv2.IMWRITE_JPEG_QUALITY, 96])

print("Photorealistic 1080p master saved successfully!")
