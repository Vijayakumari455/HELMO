"""
Small helper to transcode AVI -> MP4 using OpenCV (mp4v) on Windows
Usage:
  python scripts\transcode_avi_to_mp4.py <input.avi> <output.mp4>

This is a fallback if ffmpeg is not installed. Install `opencv-python` in your venv:
  pip install opencv-python

"""
import sys
from pathlib import Path

def run_cv_transcode(avi, mp4):
    try:
        import cv2
    except Exception as e:
        print("OpenCV not installed. Run: pip install opencv-python")
        return 2

    cap = cv2.VideoCapture(str(avi))
    if not cap.isOpened():
        print("Cannot open AVI:", avi)
        return 1

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(str(mp4), fourcc, fps, (w, h))
    if not out.isOpened():
        print("MP4 writer failed")
        cap.release()
        return 3

    frame_count = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        out.write(frame)
        frame_count += 1
        if frame_count % 100 == 0:
            print(f"Processed {frame_count} frames...")

    cap.release()
    out.release()
    print("Transcode done:", mp4)
    return 0

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python scripts\\transcode_avi_to_mp4.py <input.avi> <output.mp4>")
        sys.exit(1)
    avi = Path(sys.argv[1])
    mp4 = Path(sys.argv[2])
    if not avi.exists():
        print("Input AVI not found:", avi)
        sys.exit(1)
    rc = run_cv_transcode(avi, mp4)
    sys.exit(rc)
