# tracker.py

import config

class VehicleTracker:
    def __init__(self, detector):
        """
        Initializes the tracking module. 
        Uses YOLOv8's built-in ByteTrack module. ByteTrack is highly optimized 
        and often outperforms DeepSORT, especially for generic objects on low end systems.
        """
        self.model = detector.get_model()
        
    def track(self, frame):
        """
        Runs object detection and tracking concurrently on the given frame using ByteTrack.
        """
        results = self.model.track(
            frame, 
            classes=config.TARGET_CLASSES, 
            conf=config.CONFIDENCE_THRESHOLD, 
            persist=True,               # Keep tracking IDs active across frames
            tracker="bytetrack.yaml",   # Robust tracker out-of-the-box
            verbose=False               # Hide per-frame terminal output
        )
        return results[0] if len(results) > 0 else None
