"""
On-screen visual overlay for the live preview.

Draws:
  - Boundary line
  - Person bounding boxes (green=safe, red=violation)
  - Visual warning flash when a violation is active
  - Status text (FPS, detection count)
"""

import cv2
import time

COLOR_SAFE = (0, 200, 0)       # Green
COLOR_VIOLATION = (0, 0, 255)  # Red
COLOR_BOUNDARY = (0, 0, 255)   # Red
COLOR_TEXT = (255, 255, 255)    # White
FONT = cv2.FONT_HERSHEY_SIMPLEX


class Overlay:
    def __init__(self, show_boundary=True, show_detections=True):
        self._show_boundary = show_boundary
        self._show_detections = show_detections
        self._prev_time = time.time()
        self._fps = 0.0

    def draw(self, frame, detections, boundary, violators=None, alert_active=False):
        """
        Draw all visual elements onto the frame (in-place).

        Args:
            frame: BGR image (numpy array)
            detections: list of all Detection objects
            boundary: Boundary object
            violators: set/list of Detection objects that are violating (optional)
            alert_active: whether the alert is currently active
        """
        h, w = frame.shape[:2]
        violator_set = set(id(d) for d in (violators or []))

        # Update FPS
        now = time.time()
        dt = now - self._prev_time
        self._prev_time = now
        self._fps = 1.0 / dt if dt > 0 else 0.0

        # Draw boundary line
        if self._show_boundary:
            by = boundary.y_position
            cv2.line(frame, (0, by), (w, by), boundary.color, 2)
            cv2.putText(frame, "SAFETY BOUNDARY", (10, by - 8),
                        FONT, 0.5, boundary.color, 1, cv2.LINE_AA)

        # Draw detection bounding boxes
        if self._show_detections:
            for det in detections:
                is_violator = id(det) in violator_set
                color = COLOR_VIOLATION if is_violator else COLOR_SAFE
                thickness = 3 if is_violator else 2

                cv2.rectangle(frame, (det.x1, det.y1), (det.x2, det.y2),
                              color, thickness)

                label = f"Person {det.confidence:.0%}"
                cv2.putText(frame, label, (det.x1, det.y1 - 8),
                            FONT, 0.5, color, 1, cv2.LINE_AA)

        # Flash red border when alert is active
        if alert_active:
            border = 8
            cv2.rectangle(frame, (0, 0), (w - 1, h - 1), COLOR_VIOLATION, border)
            cv2.putText(frame, "TOO CLOSE!", (w // 2 - 80, 40),
                        FONT, 1.0, COLOR_VIOLATION, 2, cv2.LINE_AA)

        # Status bar
        cv2.putText(frame, f"FPS: {self._fps:.1f}", (w - 120, 25),
                    FONT, 0.5, COLOR_TEXT, 1, cv2.LINE_AA)
        cv2.putText(frame, f"Persons: {len(detections)}", (w - 120, 45),
                    FONT, 0.5, COLOR_TEXT, 1, cv2.LINE_AA)

        return frame
