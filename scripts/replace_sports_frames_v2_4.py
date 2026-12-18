import os
import shutil
import subprocess

def replace_sports_frames():
    base_dir = r"e:\Veer\JHS\Website\jhs-premium-react\jhs-premium-react"
    target_dir = os.path.join(base_dir, "public", "sports-frames")
    dist_target_dir = os.path.join(base_dir, "dist", "sports-frames")
    backup_dir = os.path.join(base_dir, "public", "sports-frames-v5-2_5_new-backup")
    video_path = os.path.join(base_dir, "public", "videos", "drone shoot jhs 2_4 - sports.mp4")

    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Cannot find video at {video_path}")

    print("Step 1: Backing up current sports frames (2_5_new)...")
    if not os.path.exists(backup_dir) and os.path.exists(target_dir):
        shutil.copytree(target_dir, backup_dir)
        print(f"Backed up {len(os.listdir(backup_dir))} frames to {backup_dir}")
    elif os.path.exists(backup_dir):
        print(f"Backup already exists at {backup_dir}")

    temp_dir = os.path.join(base_dir, "scratch", "temp_sports_v2_4")
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir, exist_ok=True)

    print("Step 2: Extracting 201 frames from drone shoot jhs 2_4 - sports.mp4...")
    # Video duration is 20.086691s, extracting 201 frames evenly at 1280x720 webp
    subprocess.run([
        "ffmpeg", "-y",
        "-i", video_path,
        "-vf", "fps=201/20.086691,scale=1280:720",
        "-c:v", "libwebp",
        "-quality", "76",
        os.path.join(temp_dir, "frame-%04d.webp")
    ], check=True)

    extracted_files = sorted([f for f in os.listdir(temp_dir) if f.startswith("frame-") and f.endswith(".webp")])
    print(f"Extracted {len(extracted_files)} frames.")
    assert len(extracted_files) >= 201, f"Expected at least 201 frames, got {len(extracted_files)}"

    # In case ffmpeg outputs slightly more frames due to rounding, trim to exact 201 frames
    extracted_files = extracted_files[:201]

    print("Step 3: Deploying new frames to public/sports-frames...")
    os.makedirs(target_dir, exist_ok=True)
    for i, fname in enumerate(extracted_files):
        dest_name = f"frame-{str(i + 1).zfill(4)}.webp"
        shutil.copy2(os.path.join(temp_dir, fname), os.path.join(target_dir, dest_name))

    final_count = len([f for f in os.listdir(target_dir) if f.startswith("frame-") and f.endswith(".webp")])
    print(f"Successfully deployed {final_count} frames to {target_dir}")

    if os.path.exists(dist_target_dir):
        print("Step 4: Deploying new frames to dist/sports-frames...")
        for i, fname in enumerate(extracted_files):
            dest_name = f"frame-{str(i + 1).zfill(4)}.webp"
            shutil.copy2(os.path.join(temp_dir, fname), os.path.join(dist_target_dir, dest_name))
        print(f"Successfully synced frames to {dist_target_dir}")

    # Clean up temp
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    print("All done!")

if __name__ == "__main__":
    replace_sports_frames()
