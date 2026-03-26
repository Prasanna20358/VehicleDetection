# counter.py

import cv2
import utils
import config

class LineCounter:
    def __init__(self, line_coords):
        """
        Initializes the counting logic with a specific line.
        """
        self.line = line_coords
        self.counted_ids = set()
        self.counts = {"total": 0, "classes": {}}
        self.track_history = {} # Maps track_id to a list of (cx, cy) coordinates
        
    def _intersects(self, p1, p2, p3, p4):
        """
        Mathematically determines if line segment (p1, p2) intersects with line segment (p3, p4).
        This guarantees counting accuracy regardless of frame drops or vehicle speed.
        """
        def ccw(A, B, C):
            return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])
        return ccw(p1, p3, p4) != ccw(p2, p3, p4) and ccw(p1, p2, p3) != ccw(p1, p2, p4)

    def draw_line(self, frame):
        """Draws the static counting line on the frame."""
        cv2.line(frame, (self.line[0], self.line[1]), (self.line[2], self.line[3]), (0, 0, 255), 3)
        utils.draw_text_with_background(frame, "Counting Line", (self.line[0], self.line[1] - 20),
                                        font_scale=0.5, bg_color=(0, 0, 255))
        return frame

    def process_and_draw(self, frame, results, fps):
        """
        Processes bounding boxes, draws tracked objects, checks for line crosses, 
        and computes speed estimations.
        """
        if results is None or results.boxes is None or results.boxes.id is None:
            return frame

        boxes = results.boxes.xyxy.cpu().numpy()
        clss = results.boxes.cls.cpu().numpy()
        track_ids = results.boxes.id.cpu().numpy()

        x1_l, y1_l, x2_l, y2_l = self.line

        for box, cls, track_id in zip(boxes, clss, track_ids):
            x1, y1, x2, y2 = map(int, box)
            cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
            class_name = results.names[int(cls)]

            # Maintain position history for the ID
            if track_id not in self.track_history:
                self.track_history[track_id] = []
            self.track_history[track_id].append((cx, cy))
            
            # Keep history buffer lightweight to preserve memory
            if len(self.track_history[track_id]) > 30:
                self.track_history[track_id].pop(0)

            # Speed estimation (Advanced calculation)
            speed_kph = utils.estimate_speed(self.track_history[track_id], fps)
            speed_text = f"{speed_kph} km/h" if speed_kph is not None else "Estimating..."

            # Draw bounding box entirely
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            label = f"#{int(track_id)} {class_name} | {speed_text}"
            utils.draw_text_with_background(frame, label, (x1, y1 - 10), font_scale=0.5, bg_color=(0, 150, 0))

            # Draw position trail
            for i in range(1, len(self.track_history[track_id])):
                pt1 = self.track_history[track_id][i - 1]
                pt2 = self.track_history[track_id][i]
                cv2.line(frame, pt1, pt2, (0, 255, 255), 2)

            # Line Intersection Logic
            if len(self.track_history[track_id]) >= 2:
                prev_pt = self.track_history[track_id][-2]
                curr_pt = self.track_history[track_id][-1]
                
                # Check for physical segment intersection with our designated line
                if self._intersects(prev_pt, curr_pt, (x1_l, y1_l), (x2_l, y2_l)):
                    if track_id not in self.counted_ids:
                        self.counted_ids.add(track_id)
                        self.counts["total"] += 1
                        self.counts["classes"][class_name] = self.counts["classes"].get(class_name, 0) + 1
                        
                        # Determine simple Up/Down direction based on Y coordinates
                        direction = "Down" if curr_pt[1] > prev_pt[1] else "Up"
                        
                        # Log to CSV immediately
                        utils.log_count_to_csv(config.CSV_OUTPUT_PATH, class_name, int(track_id), direction, speed_kph if speed_kph is not None else "N/A")
                        
                        # Flash counting line Green to symbolize successful count
                        cv2.line(frame, (self.line[0], self.line[1]), (self.line[2], self.line[3]), (0, 255, 0), 5)

        return frame

    def draw_counts(self, frame):
        """Overlays the total statistical counts onto the frame."""
        utils.draw_text_with_background(frame, f"Total Vehicles: {self.counts['total']}", (20, 40), font_scale=0.8, bg_color=(0, 0, 200))
        y_offset = 80
        for cls_name, count in self.counts["classes"].items():
            utils.draw_text_with_background(frame, f"{cls_name.capitalize()}: {count}", (20, y_offset), font_scale=0.6, bg_color=(100, 100, 100))
            y_offset += 35
        return frame
