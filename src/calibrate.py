"""
Interactive boundary calibration tool.

Opens the camera feed and lets the user click to set the safety boundary line.
The chosen y-position is saved back to config/settings.yaml.

Usage:
    python -m src.calibrate

Controls:
    Click       — set boundary line at the clicked y-coordinate
    Up/Down     — nudge the boundary by 5 pixels
    s           — save the current position to settings.yaml
    r           — reset to the value from settings.yaml
    q / ESC     — quit without saving
"""

import os
import sys
import cv2
import yaml

from src.camera import Camera

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                           "config", "settings.yaml")
WINDOW_NAME = "PlaySafe - Boundary Calibration"

boundary_y = 350
original_y = 350


def _mouse_callback(event, x, y, flags, param):
    global boundary_y
    if event == cv2.EVENT_LBUTTONDOWN:
        boundary_y = y
        print(f"[Calibrate] Boundary set to y={y}")


def _load_config():
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)


def _save_config(config):
    with open(CONFIG_PATH, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)


def main():
    global boundary_y, original_y

    config = _load_config()
    boundary_y = config.get("boundary", {}).get("y_position", 350)
    original_y = boundary_y
    boundary_color = tuple(config.get("boundary", {}).get("color", [0, 0, 255]))

    cam_cfg = config.get("camera", {})
    camera = Camera(
        source=cam_cfg.get("source", 0),
        width=cam_cfg.get("width", 640),
        height=cam_cfg.get("height", 480),
        fps=cam_cfg.get("fps", 30),
    )

    print("[Calibrate] Starting calibration mode")
    print("  Click on the video to set the boundary line")
    print("  Up/Down arrows to nudge | s = save | r = reset | q = quit")

    with camera:
        cv2.namedWindow(WINDOW_NAME)
        cv2.setMouseCallback(WINDOW_NAME, _mouse_callback)

        while True:
            frame = camera.read()
            if frame is None:
                continue

            h, w = frame.shape[:2]

            # Draw the boundary line
            cv2.line(frame, (0, boundary_y), (w, boundary_y),
                     boundary_color, 2)
            cv2.putText(frame, f"Boundary: y={boundary_y}",
                        (10, boundary_y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, boundary_color,
                        1, cv2.LINE_AA)
            cv2.putText(frame,
                        "Click to set | s=save | r=reset | q=quit",
                        (10, h - 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255),
                        1, cv2.LINE_AA)

            cv2.imshow(WINDOW_NAME, frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or key == 27:  # q or ESC
                print("[Calibrate] Quit without saving")
                break
            elif key == ord("s"):
                config["boundary"]["y_position"] = boundary_y
                _save_config(config)
                print(f"[Calibrate] Saved boundary y={boundary_y} to {CONFIG_PATH}")
                break
            elif key == ord("r"):
                boundary_y = original_y
                print(f"[Calibrate] Reset to y={original_y}")
            elif key == 0:  # Up arrow
                boundary_y = max(0, boundary_y - 5)
            elif key == 1:  # Down arrow
                boundary_y = min(h - 1, boundary_y + 5)

        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
