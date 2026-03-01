"""
Virtual safety boundary line and violation checking.

The boundary is a horizontal line at a configurable y-coordinate.
A person is considered to be violating the boundary when the bottom edge
of their bounding box crosses below (greater y value) the boundary line.

Camera orientation: mounted on/near the TV facing the child.
  - Child approaching the TV = bounding box moves lower in frame + gets larger.
  - The boundary line represents the closest allowed distance.
"""


class Boundary:
    def __init__(self, y_position=350, color=(0, 0, 255)):
        self._y = y_position
        self._color = tuple(color)

    @property
    def y_position(self):
        return self._y

    @y_position.setter
    def y_position(self, value):
        self._y = max(0, int(value))

    @property
    def color(self):
        return self._color

    def check(self, detection):
        """
        Check if a Detection violates the boundary.

        Returns True if the bottom edge of the person's bounding box
        is at or beyond (below) the boundary line.
        """
        _, bottom_y = detection.bottom_center
        return bottom_y >= self._y

    def check_all(self, detections):
        """
        Check a list of detections. Returns (violators, safe) tuple,
        each being a list of Detection objects.
        """
        violators = []
        safe = []
        for det in detections:
            if self.check(det):
                violators.append(det)
            else:
                safe.append(det)
        return violators, safe
