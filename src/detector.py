"""
Person detection using MobileNet SSD via OpenCV DNN.

The model is pre-trained on COCO and loaded from local Caffe files.
Only detections of class 'person' (class id 15) are returned.
"""

import os
import cv2
import numpy as np

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
PROTOTXT = os.path.join(MODEL_DIR, "MobileNetSSD_deploy.prototxt")
CAFFEMODEL = os.path.join(MODEL_DIR, "MobileNetSSD_deploy.caffemodel")

# COCO class index for 'person' in MobileNet SSD
PERSON_CLASS_ID = 15

# MobileNet SSD class labels (index -> name)
CLASS_LABELS = {
    0: "background", 1: "aeroplane", 2: "bicycle", 3: "bird", 4: "boat",
    5: "bottle", 6: "bus", 7: "car", 8: "cat", 9: "chair", 10: "cow",
    11: "diningtable", 12: "dog", 13: "horse", 14: "motorbike", 15: "person",
    16: "pottedplant", 17: "sheep", 18: "sofa", 19: "train", 20: "tvmonitor",
}


class Detection:
    """A single person detection result."""

    def __init__(self, x1, y1, x2, y2, confidence):
        self.x1 = int(x1)
        self.y1 = int(y1)
        self.x2 = int(x2)
        self.y2 = int(y2)
        self.confidence = confidence

    @property
    def bottom_center(self):
        """Bottom center point of the bounding box (feet position)."""
        return ((self.x1 + self.x2) // 2, self.y2)

    @property
    def bbox(self):
        return (self.x1, self.y1, self.x2, self.y2)

    def __repr__(self):
        return (f"Detection(bbox=({self.x1},{self.y1},{self.x2},{self.y2}), "
                f"conf={self.confidence:.2f})")


class PersonDetector:
    def __init__(self, confidence_threshold=0.5):
        self._conf_thresh = confidence_threshold
        self._net = None

    def load(self):
        """Load the MobileNet SSD Caffe model."""
        if not os.path.isfile(PROTOTXT) or not os.path.isfile(CAFFEMODEL):
            raise FileNotFoundError(
                f"Model files not found in '{MODEL_DIR}'. "
                "Run 'python download_model.py' to download them."
            )

        self._net = cv2.dnn.readNetFromCaffe(PROTOTXT, CAFFEMODEL)

        # Prefer CPU — keeps it portable and avoids GPU driver issues on Pi
        self._net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
        self._net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
        print("[Detector] MobileNet SSD loaded successfully")
        return self

    def detect(self, frame):
        """
        Run person detection on a BGR frame.
        Returns a list of Detection objects for persons above the confidence threshold.
        """
        if self._net is None:
            raise RuntimeError("Model not loaded. Call load() first.")

        h, w = frame.shape[:2]

        # MobileNet SSD expects 300x300 input, mean subtraction (127.5), scale 1/127.5
        blob = cv2.dnn.blobFromImage(
            frame, scalefactor=1.0 / 127.5, size=(300, 300),
            mean=(127.5, 127.5, 127.5), swapRB=False, crop=False
        )
        self._net.setInput(blob)
        output = self._net.forward()

        detections = []
        for i in range(output.shape[2]):
            confidence = output[0, 0, i, 2]
            class_id = int(output[0, 0, i, 1])

            if class_id != PERSON_CLASS_ID or confidence < self._conf_thresh:
                continue

            # Scale bounding box back to original frame dimensions
            x1 = int(output[0, 0, i, 3] * w)
            y1 = int(output[0, 0, i, 4] * h)
            x2 = int(output[0, 0, i, 5] * w)
            y2 = int(output[0, 0, i, 6] * h)

            # Clamp to frame bounds
            x1 = max(0, min(x1, w - 1))
            y1 = max(0, min(y1, h - 1))
            x2 = max(0, min(x2, w - 1))
            y2 = max(0, min(y2, h - 1))

            detections.append(Detection(x1, y1, x2, y2, float(confidence)))

        return detections
