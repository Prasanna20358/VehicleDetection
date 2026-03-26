# Vehicle Detection, Tracking, and Counting System

A robust, resume-level Computer Vision project that detects, tracks, and counts vehicles crossing a defined line in real-time. It uses YOLOv8 for highly efficient object detection and ByteTrack for robust object tracking.

## Features
- **Real-time processing**: Capable of processing webcam streams or video files.
- **Advanced Tracking**: Utilizes YOLOv8's built-in tracker (ByteTrack) which outperforms standard DeepSORT.
- **Line Crossing Detection**: Robust mathematical intersection algorithm to count vehicles going over a line.
- **Speed Estimation**: Basic speed estimation based on centroid history.
- **Data Export**: Logs all crossing events to a CSV file (`vehicle_counts.csv`).
- **Low-end Friendly**: Uses YOLOv8 Nano (`yolov8n.pt`) which is highly optimized for CPUs or low-end GPUs (e.g. i5, 8GB RAM).

## Project Structure
- `config.py` - Global settings (paths, thresholds, target classes, line coordinates).
- `detector.py` - Wrapper for YOLOv8 model loading.
- `tracker.py` - Encapsulating the tracking logic.
- `counter.py` - Contains logic for bounding boxes, line crossing math, and ID tracking.
- `utils.py` - Helpers for drawing UI elements and CSV logging.
- `main.py` - Entry point for the video processing loop, bringing all modules together.

## Setup & Installation

1. Ensure Python 3.10+ is installed on your system.
2. Navigate to this project directory:
   ```bash
   cd c:\Users\prasa\java\stock\vehicle_counting
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Test Instructions

1. Obtain a sample traffic video and place it in the project directory as `sample_video.mp4`.
   *(Or modify `INPUT_VIDEO_PATH = '0'` in `config.py` to use your computer's webcam)*
2. Adjust the `COUNTING_LINE` coordinates in `config.py` `(100, 400, 1180, 400)` to correctly span across the road in your chosen video according to its resolution. 
3. Run the application:
   ```bash
   python main.py
   ```
4. A window will open showing the real-time tracking, counting metrics, and estimated speed. Press `q` to terminate the preview. Data will be saved to `vehicle_counts.csv` and an output video will be generated as `output_tracked.mp4`.

## Modules Explanation

- **detector.py**: Instead of manually parsing the raw detections, this module loads the ultra-fast Nano YOLO model into memory once.
- **tracker.py**: Takes the initialized model and executes real-time object tracking maintaining spatial IDs across frames. We avoid relying on separate standalone DeepSORT processes to minimize heavy external library overhead, making native use of ultralytics' hyper-optimized Tracking APIs.
- **counter.py**: As objects are tracked, this module keeps a rolling history of their positional centroids. The history segments are continually evaluated against the `COUNTING_LINE` using a strict geometric Cross-Product Intersection Theorem. This accurately detects crosses regardless of varying vehicle speeds or frame drops.
