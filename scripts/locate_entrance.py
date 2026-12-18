import cv2
import numpy as np
import os

target = cv2.imread(r"C:\Users\Pravina\.gemini\antigravity-ide\brain\999c95e1-53fa-4f0c-8a05-0b9fdcaa82ef\entrance_cleaned_base.jpg")
print("Target shape:", target.shape)

# Let's search inside drone shoot jhs 2 - Trim.mp4, drone shoot jhs 2.mp4, etc.
videos = [
    r"E:\Veer\JHS\Videos\drone shoot jhs 2 - Trim.mp4",
    r"E:\Veer\JHS\Videos\drone shoot jhs 2.mp4",
    r"E:\Veer\JHS\Videos\drone shoot jhs 3 - Trim.mp4",
    r"E:\Veer\JHS\Videos\drone shoot jhs 4 - Trim.mp4",
    r"E:\Veer\JHS\Videos\drone shoot jhs.mp4",
]

# We can also check public/hero-frames
hero_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\hero-frames"
hero_files = sorted([os.path.join(hero_dir, f) for f in os.listdir(hero_dir) if f.endswith('.webp')])

# Let's check SIFT matches with hero frames
sift = cv2.SIFT_create()
kp_tgt, des_tgt = sift.detectAndCompute(target, None)
bf = cv2.BFMatcher()

best_matches = []
for idx, hf in enumerate(hero_files):
    himg = cv2.imread(hf)
    kp_h, des_h = sift.detectAndCompute(himg, None)
    if des_h is not None and len(des_h) > 0:
        matches = bf.knnMatch(des_tgt, des_h, k=2)
        good = [m for m, n in matches if m.distance < 0.75 * n.distance]
        if len(good) > 10:
            best_matches.append((len(good), idx + 1, hf))

best_matches.sort(reverse=True)
print("Top hero-frames matches:")
for count, fnum, path in best_matches[:10]:
    print(f"  Frame {fnum}: {count} matches")

# Also search video files
for vpath in videos:
    if not os.path.exists(vpath): continue
    cap = cv2.VideoCapture(vpath)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"\nChecking {os.path.basename(vpath)}: {total_frames} frames, {fps} fps")
    v_best = []
    # Sample every 15 frames
    for fn in range(0, total_frames, 15):
        cap.set(cv2.CAP_PROP_POS_FRAMES, fn)
        ret, frame = cap.read()
        if not ret: break
        kp_f, des_f = sift.detectAndCompute(frame, None)
        if des_f is not None and len(des_f) > 0:
            matches = bf.knnMatch(des_tgt, des_f, k=2)
            good = [m for m, n in matches if m.distance < 0.75 * n.distance]
            if len(good) > 15:
                v_best.append((len(good), fn, fn / fps))
    v_best.sort(reverse=True)
    for count, fn, sec in v_best[:5]:
        print(f"  Time {sec:.2f}s (frame {fn}): {count} matches")
    cap.release()
