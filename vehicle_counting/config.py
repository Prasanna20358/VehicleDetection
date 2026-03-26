# config.py

import os

# YOLOv8 settings
# Using yolov8n.pt (Nano) which is perfect for low-end hardware (e.g. i5, 8GB RAM)
MODEL_NAME = "yolov8n.pt" 
CONFIDENCE_THRESHOLD = 0.40

# COCO Class IDs for vehicles: 2: car, 3: motorcycle, 5: bus, 7: truck
TARGET_CLASSES = [2, 3, 5, 7] 

# Video Settings
INPUT_VIDEO_PATH = 0 # Path to input video, or use '0' to access your webcam
OUTPUT_VIDEO_PATH = "output_tracked.mp4"
CSV_OUTPUT_PATH = "vehicle_counts.csv"

# Line definition for counting (x1, y1, x2, y2)
# IMPORTANT: Adjust these coordinates based on the resolution of your actual video!
# This default assumes an approximate 1280x720 video, line across the middle.
COUNTING_LINE = (100, 400, 1180, 400) 

# Display & Output Settings
SHOW_DISPLAY = True
SAVE_OUTPUT = True
