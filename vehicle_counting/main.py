# main.py

import cv2
import time
import config
from detector import VehicleDetector
from tracker import VehicleTracker
from counter import LineCounter
import utils

def main():
    print("[INFO] Starting Vehicle Detection and Tracking System...")
    
    # Ensure dependencies and setup
    detector = VehicleDetector()
    tracker = VehicleTracker(detector)
    counter = LineCounter(config.COUNTING_LINE)

    # Validate video source
# OLD (wrong)
    try:
        video_source = int(config.INPUT_VIDEO_PATH)
    except ValueError:
        video_source = config.INPUT_VIDEO_PATH    
    cap = cv2.VideoCapture(video_source)
    if not cap.isOpened():
        print(f"[ERROR] Could not open video source '{config.INPUT_VIDEO_PATH}'. Please ensure 'sample_video.mp4' exists or use webcam '0'.")
        return

    # Prepare VideoWriter
    if config.SAVE_OUTPUT:
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps_out = int(cap.get(cv2.CAP_PROP_FPS))
        if fps_out == 0: fps_out = 30
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(config.OUTPUT_VIDEO_PATH, fourcc, fps_out, (width, height))

    prev_time = time.time()
    
    # Process stream block
    while True:
        ret, frame = cap.read()
        if not ret:
            print("[INFO] Stream ended.")
            break

        # Frame rate calculation
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time) if (curr_time - prev_time) > 0 else 0
        prev_time = curr_time

        # 1. Prediction & Tracking
        results = tracker.track(frame)

        # 2. Rendering overlay components
        frame = counter.draw_line(frame)
        frame = counter.process_and_draw(frame, results, fps)
        frame = counter.draw_counts(frame)
        
        # 3. FPS display
        frame_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        utils.draw_text_with_background(frame, f"FPS: {int(fps)}", (frame_w - 150, 40), bg_color=(150, 0, 0))

        # 4. Save and Present output
        if config.SAVE_OUTPUT:
            out.write(frame)
            
        if config.SHOW_DISPLAY:
            cv2.imshow("Vehicle Tracking & Counting System", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("[INFO] Quit signal received.")
                break

    # Graceful exit
    cap.release()
    if config.SAVE_OUTPUT:
        out.release()
    cv2.destroyAllWindows()
    print("[INFO] Operations completed successfully. Counts have been saved to CSV.")

if __name__ == "__main__":
    main()
