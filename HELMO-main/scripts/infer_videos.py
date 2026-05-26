#!/usr/bin/env python
"""
Batch inference for videos using Ultralytics YOLO model.
Saves annotated videos under `runs/detect/inference_videos/<video_name>/`.

Usage:
python scripts\infer_videos.py --weights runs/detect/helmet_detector/weights/best.pt --input-folder videos --output-folder runs/detect --device cpu

"""
import argparse
import os
from pathlib import Path
from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--weights', required=True, help='path to model weights (.pt)')
    parser.add_argument('--input-folder', default='videos', help='folder containing videos')
    parser.add_argument('--output-folder', default='runs/detect', help='output folder for annotated videos')
    parser.add_argument('--device', default='cpu', help="device to run on, e.g. 'cpu' or '0' for GPU")
    args = parser.parse_args()

    weights = Path(args.weights)
    if not weights.exists():
        print(f"Error: weights not found at {weights}")
        return

    input_folder = Path(args.input_folder)
    if not input_folder.exists() or not input_folder.is_dir():
        print(f"Error: input folder not found: {input_folder}")
        return

    output_folder = Path(args.output_folder)
    output_folder.mkdir(parents=True, exist_ok=True)

    model = YOLO(str(weights))

    video_files = sorted([p for p in input_folder.iterdir() if p.suffix.lower() in ['.mp4', '.avi', '.mov', '.mkv']])
    if not video_files:
        print(f"No video files found in {input_folder}")
        return

    for vid in video_files:
        print('---')
        print(f"Processing: {vid.name}")
        # name folder per video stem
        name = vid.stem
        print(f"Running model.track on {vid} -> project={output_folder} name=inference_videos_{name}")
        try:
            # track for video (temporal tracking) and save annotated video
            model.track(source=str(vid), save=True, project=str(output_folder), name=f'inference_videos_{name}', device=args.device)
            out_dir = output_folder / f'inference_videos_{name}'
            print(f"Saved outputs to: {out_dir}")
        except Exception as e:
            print(f"Error processing {vid.name}: {e}")

    print('\nAll videos processed.')

if __name__ == '__main__':
    main()
