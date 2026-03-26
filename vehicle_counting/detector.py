# detector.py

from ultralytics import YOLO
import config

class VehicleDetector:
    def __init__(self):
        """Initializes the YOLO model for vehicle detection."""
        print(f"[INFO] Loading YOLO model: {config.MODEL_NAME}")
        # Automatically downloads weights if they don't exist locally
        self.model = YOLO(config.MODEL_NAME)
        
    def get_model(self):
        """Returns the underlying YOLO model instance to the tracker."""
        return self.model
