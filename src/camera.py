"""
Camera abstraction layer.
Supports webcam (Mac) and Pi Camera (Raspberry Pi via v4l2).
"""

import platform
import cv2


class Camera:
    def __init__(self, source=0, width=640, height=480, fps=30):
        self._source = source
        self._width = width
        self._height = height
        self._fps = fps
        self._cap = None

    def open(self):
        """Open the camera device and apply resolution/fps settings."""
        if isinstance(self._source, int) or self._source.isdigit():
            src = int(self._source)
        else:
            src = self._source

        # On macOS, use AVFoundation backend for better webcam support
        if platform.system() == "Darwin":
            self._cap = cv2.VideoCapture(src, cv2.CAP_AVFOUNDATION)
        else:
            self._cap = cv2.VideoCapture(src)

        if not self._cap.isOpened():
            raise RuntimeError(
                f"Cannot open camera source '{self._source}'. "
                "Check that the camera is connected and the source is correct."
            )

        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self._width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self._height)
        self._cap.set(cv2.CAP_PROP_FPS, self._fps)

        actual_w = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_h = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        actual_fps = self._cap.get(cv2.CAP_PROP_FPS)
        print(f"[Camera] Opened source={self._source}  "
              f"resolution={actual_w}x{actual_h}  fps={actual_fps:.1f}")
        return self

    def read(self):
        """Read a single frame. Returns the BGR frame or None on failure."""
        if self._cap is None:
            raise RuntimeError("Camera not opened. Call open() first.")
        ret, frame = self._cap.read()
        if not ret:
            return None
        return frame

    def release(self):
        """Release the camera device."""
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    @property
    def resolution(self):
        return (self._width, self._height)

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, *args):
        self.release()
