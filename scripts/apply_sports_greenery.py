import cv2
import os
import numpy as np

def main():
    sports_dir = r'e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\sports-frames'
    backup_dir = r'e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\public\sports-frames-backup'
    plate_path = r'e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react\scripts\debug_sports\pure_greenery_plate.jpg'

    if not os.path.exists(plate_path):
        print("Constructing pure greenery background plate...")
        bg_left = cv2.imread(r'C:\Users\Pravina\.gemini\antigravity-ide\brain\79cb911d-c6ea-4677-a993-41e1ac9c8b76\sports_greenery_bg_1792056426556.jpg')
        bg_left_res = cv2.resize(bg_left, (1280, 720), interpolation=cv2.INTER_LANCZOS4)

        bg_right = cv2.imread(r'C:\Users\Pravina\.gemini\antigravity-ide\brain\79cb911d-c6ea-4677-a993-41e1ac9c8b76\sports_f201_greenery_1792058151683.jpg')
        bg_right_res = cv2.resize(bg_right, (1280, 720), interpolation=cv2.INTER_LANCZOS4)

        for y in range(310, 720):
            bg_right_res[y, :] = bg_right_res[305 - (y % 30), :]

        pure_bg = bg_left_res.copy()
        for x in range(650, 850):
            w = (x - 650) / 200.0
            pure_bg[:, x] = (bg_left_res[:, x] * (1.0 - w) + bg_right_res[:, x] * w).astype(np.uint8)
        pure_bg[:, 850:] = bg_right_res[:, 850:]
        os.makedirs(os.path.dirname(plate_path), exist_ok=True)
        cv2.imwrite(plate_path, pure_bg)
    else:
        pure_bg = cv2.imread(plate_path)

    print("Rendering 57 enhanced frames (145 to 201) with greenery replacement...")
    for idx in range(145, 202):
        t = (idx - 145) / 56.0
        
        # Parallax background motion (distant hills move subtly)
        scale = 1.0 + 0.10 * t
        tx = -40 * t
        ty = -15 * t
        M = np.array([
            [scale, 0, (1 - scale) * 640 + tx],
            [0, scale, (1 - scale) * 150 + ty]
        ], dtype=np.float32)

        bg_warped = cv2.warpAffine(pure_bg, M, (1280, 720), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)

        fence_y = 315
        x_left = int(max(0, 280 * (1.0 - 1.4 * t)))
        y_left = int(380 * (1.0 - t) + fence_y * t) if x_left > 0 else fence_y

        # Building left wall coordinates:
        bldg_top_x = int(960 + 340 * (t / 0.85))
        bldg_base_x = int(740 + 540 * (t / 0.85))
        bldg_roof_y = int(170 * (1.0 - t) + 80 * t)

        if bldg_top_x < 1280:
            poly = np.array([
                [0, 0],
                [1280, 0],
                [1280, bldg_roof_y],
                [bldg_top_x, bldg_roof_y],
                [bldg_base_x, fence_y],
                [x_left, fence_y],
                [0, y_left]
            ], dtype=np.int32)
        else:
            poly = np.array([
                [0, 0],
                [1280, 0],
                [1280, fence_y],
                [0, fence_y]
            ], dtype=np.int32)

        mask = np.zeros((720, 1280), dtype=np.float32)
        cv2.fillPoly(mask, [poly], 1.0)
        mask = cv2.GaussianBlur(mask, (9, 9), 0)
        m3 = np.dstack([mask] * 3)

        backup_frame_path = os.path.join(backup_dir, f'frame-{str(idx).zfill(4)}.webp')
        orig = cv2.imread(backup_frame_path)
        comp = (bg_warped * m3 + orig * (1.0 - m3)).astype(np.uint8)

        out_path = os.path.join(sports_dir, f'frame-{str(idx).zfill(4)}.webp')
        cv2.imwrite(out_path, comp, [cv2.IMWRITE_WEBP_QUALITY, 80])

        if idx % 10 == 0 or idx == 145 or idx == 201:
            print(f"Processed and saved frame-{str(idx).zfill(4)}.webp")

    print("All 57 sports frames successfully generated and replaced!")

if __name__ == '__main__':
    main()
