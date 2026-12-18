import cv2
import numpy as np
import os
import subprocess

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
base_img = cv2.imread(os.path.join(art_dir, "entrance_clean_paved_1791806267375.jpg"))
h, w, c = base_img.shape
print(f"Base image shape: {h}x{w}")

# In entrance_clean_paved, let's identify the signboard bounding box:
# Top edge: y ~ 494
# Bottom edge: y ~ 556
# Left edge: x ~ 180 (where tree leaves end on the left)
# Right edge: x ~ 1035 (where the entrance canopy sign ends)
# Sign width = 855 px, height = 62 px.

# Let's generate an HTML template with transparent background that matches this exact sign dimensions and realistic 3D embossed look!
html_sign = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {
    margin: 0;
    padding: 0;
    background: transparent;
    font-family: 'Segoe UI', 'Nirmala UI', sans-serif;
    overflow: hidden;
  }
  .sign-container {
    width: 900px;
    height: 60px;
    display: flex;
    align-items: center;
    background: transparent;
    box-sizing: border-box;
    padding-left: 10px;
  }
  .en {
    color: #8c1724;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: 1.5px;
    white-space: nowrap;
    text-shadow: 1px 1px 0px rgba(255,255,255,0.7), 1px 2px 2px rgba(0,0,0,0.3);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  }
  .divider {
    width: 1px;
    height: 40px;
    background: rgba(0,0,0,0.18);
    margin: 0 24px;
  }
  .kn {
    color: #8c1724;
    font-size: 28px;
    font-weight: 700;
    letter-spacing: 0.5px;
    white-space: nowrap;
    text-shadow: 1px 1px 0px rgba(255,255,255,0.7), 1px 2px 2px rgba(0,0,0,0.3);
    font-family: 'Nirmala UI', sans-serif;
  }
</style>
</head>
<body>
  <div class="sign-container">
    <span class="en">JAIN HERITAGE SCHOOL</span>
    <div class="divider"></div>
    <span class="kn">ಜೈನ್ ಹೆರಿಟೇಜ್ ಸ್ಕೂಲ್</span>
  </div>
</body>
</html>"""

html_path = os.path.abspath('scripts/official_sign.html')
with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html_sign)

edge_path = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
sign_render_png = os.path.abspath(os.path.join(art_dir, 'official_sign_rendered.png'))

cmd = [
    edge_path,
    '--headless',
    '--disable-gpu',
    '--default-background-color=00000000',
    f'--screenshot={sign_render_png}',
    '--window-size=920,80',
    f'file:///{html_path.replace(os.sep, "/")}'
]
subprocess.run(cmd, check=True)
print("Sign rendered:", os.path.exists(sign_render_png))
