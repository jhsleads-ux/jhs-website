import cv2
import numpy as np
import os
import subprocess

art_dir = r"C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2"
base = cv2.imread(os.path.join(art_dir, "entrance_clean_paved_1791806267375.jpg"))
h, w, _ = base.shape

# The panel in base is from y=480 to 552, x=20 to 1100
# In panel_exact_crop (y: 460..570, x: 20..1100):
# Panel top line is y = 482 ( फुल base )
# Panel bottom line is y = 547
# Left panel: x = 110 to 554
# Seam line: x = 554 to 557
# Right panel: x = 557 to 920

# 1. First, create the high-res HTML renderings for English and Kannada separately:
html_en = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {
    margin: 0;
    padding: 0;
    background: transparent;
    overflow: hidden;
  }
  .en-text {
    font-family: Arial, "Segoe UI", sans-serif;
    font-size: 34px;
    font-weight: 800;
    letter-spacing: 1.8px;
    color: #7b121e;
    text-shadow: 1px 1px 0px rgba(255,255,255,0.45), 1px 2px 2px rgba(0,0,0,0.45);
    white-space: nowrap;
    display: inline-block;
  }
</style>
</head>
<body>
  <span class="en-text">JAIN HERITAGE SCHOOL</span>
</body>
</html>"""

html_kn = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {
    margin: 0;
    padding: 0;
    background: transparent;
    overflow: hidden;
  }
  .kn-text {
    font-family: 'Nirmala UI', sans-serif;
    font-size: 30px;
    font-weight: 700;
    letter-spacing: 0.8px;
    color: #7b121e;
    text-shadow: 1px 1px 0px rgba(255,255,255,0.45), 1px 2px 2px rgba(0,0,0,0.45);
    white-space: nowrap;
    display: inline-block;
  }
</style>
</head>
<body>
  <span class="kn-text">ಜೈನ್ ಹೆರಿಟೇಜ್ ಸ್ಕೂಲ್</span>
</body>
</html>"""

with open('scripts/sign_en.html', 'w', encoding='utf-8') as f: f.write(html_en)
with open('scripts/sign_kn.html', 'w', encoding='utf-8') as f: f.write(html_kn)

edge_path = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
en_png = os.path.abspath(os.path.join(art_dir, 'sign_en.png'))
kn_png = os.path.abspath(os.path.join(art_dir, 'sign_kn.png'))

subprocess.run([
    edge_path, '--headless', '--disable-gpu', '--default-background-color=00000000',
    f'--screenshot={en_png}', '--window-size=650,70',
    f'file:///{os.path.abspath("scripts/sign_en.html").replace(os.sep, "/")}'
], check=True)

subprocess.run([
    edge_path, '--headless', '--disable-gpu', '--default-background-color=00000000',
    f'--screenshot={kn_png}', '--window-size=450,70',
    f'file:///{os.path.abspath("scripts/sign_kn.html").replace(os.sep, "/")}'
], check=True)

print("Rendered en and kn pngs successfully")
