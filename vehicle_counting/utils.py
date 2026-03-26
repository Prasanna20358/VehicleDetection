# utils.py

import cv2
import csv
import os
from datetime import datetime

def draw_text_with_background(img, text, pos, font_scale=0.6, font_thickness=2, text_color=(255, 255, 255), bg_color=(0, 0, 0)):
    """Draws text with a filled background rectangle for better visibility."""
    font = cv2.FONT_HERSHEY_SIMPLEX
    x, y = pos
    text_size, _ = cv2.getTextSize(text, font, font_scale, font_thickness)
    text_w, text_h = text_size
    
    cv2.rectangle(img, (x, y - text_h - 5), (x + text_w + 5, y + 5), bg_color, -1)
    cv2.putText(img, text, (x, y), font, font_scale, text_color, font_thickness, cv2.LINE_AA)
    
    return img

def log_count_to_csv(filepath, class_name, track_id, direction, speed="N/A"):
    """Saves the vehicle counting event to a CSV file."""
    file_exists = os.path.isfile(filepath)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with open(filepath, mode='a', newline='') as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(["Timestamp", "Class", "TrackID", "Direction", "EstimatedSpeed_kph"])
        writer.writerow([timestamp, class_name, track_id, direction, speed])

def estimate_speed(history, fps, pixel_to_meter_ratio=0.05):
    """
    Advanced: Simple speed estimation based on history of center points.
    Calculates distance moved over recent frames.
    Note: pixel_to_meter_ratio is highly dependent on camera perspective.
    """
    if len(history) < 10:
        return None
        
    p1 = history[-10]
    p2 = history[-1]
    
    pixel_distance = ((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)**0.5
    meters = pixel_distance * pixel_to_meter_ratio
    
    time_seconds = 10 / fps if fps > 0 else 1.0
    speed_mps = meters / time_seconds
    speed_kph = speed_mps * 3.6
    
    return round(speed_kph, 2)
