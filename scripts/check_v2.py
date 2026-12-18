import cv2
import os

v2_path = r"E:\Veer\JHS\Videos\drone shoot jhs 2 - Trim.mp4"
out_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\scripts\debug_v2"
os.makedirs(out_dir, exist_ok=True)

cap = cv2.VideoCapture(v2_path)
fps = cap.get(cv2.CAP_PROP_FPS) or 30
total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(f"V2: {total} frames, {fps} fps, duration = {total/fps:.2f}s")

# Let's extract frames at 6.0s, 7.0s, 8.0s, 8.5s, 9.0s, 9.5s, 10.0s, 11.0s
for sec in [6.0, 7.0, 8.0, 8.5, 9.0, 9.5, 10.0, 11.0]:
    fn = int(sec * fps)
    cap.set(cv2.CAP_PROP_POS_FRAMES, fn)
    ret, frame = cap.read()
    if ret:
        cv2.imwrite(os.path.join(out_dir, f"v2_{sec}s.jpg"), frame)
cap.release()
print("Extracted V2 samples")
