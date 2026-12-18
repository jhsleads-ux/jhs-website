import subprocess
import os

html_content = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {
    margin: 0;
    padding: 10px;
    background: transparent;
    font-family: 'Segoe UI', 'Nirmala UI', sans-serif;
  }
  .sign {
    display: inline-flex;
    align-items: center;
    gap: 35px;
    background: #ffffff;
    padding: 10px 25px;
  }
  .en {
    color: #8c1822;
    font-size: 36px;
    font-weight: 700;
    letter-spacing: 1.5px;
  }
  .kn {
    color: #8c1822;
    font-size: 32px;
    font-weight: 700;
  }
</style>
</head>
<body>
  <div class="sign">
    <span class="en">JAIN HERITAGE SCHOOL</span>
    <span class="kn">ಜೈನ್ ಹೆರಿಟೇಜ್ ಸ್ಕೂಲ್</span>
  </div>
</body>
</html>"""

html_path = os.path.abspath('scripts/test_sign.html')
with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html_content)

edge_path = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
out_img = os.path.abspath(r'C:\Users\Pravina\.gemini\antigravity-ide\brain\15fb07a6-2dc4-41ac-a445-96bbcb1986f2\edge_sign_test.png')

cmd = [
    edge_path,
    '--headless',
    '--disable-gpu',
    f'--screenshot={out_img}',
    '--window-size=1100,120',
    f'file:///{html_path.replace(os.sep, "/")}'
]
subprocess.run(cmd, check=True)
print('Screenshot created:', os.path.exists(out_img))
