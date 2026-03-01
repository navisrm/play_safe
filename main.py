"""
PlaySafe — Real-Time TV Distance Monitor

Main entry point. Loads configuration, initializes all modules,
and runs the real-time processing loop.
"""

import os
import sys
import signal
import cv2
import yaml
from dotenv import load_dotenv

from src.camera import Camera
from src.detector import PersonDetector
from src.boundary import Boundary
from src.alert import AlertManager
from src.overlay import Overlay
from src.logger import ViolationLogger

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config", "settings.yaml")
WINDOW_NAME = "PlaySafe Monitor"


def load_config():
    """Load settings from YAML and apply any .env overrides."""
    load_dotenv()

    with open(CONFIG_PATH, "r") as f:
        config = yaml.safe_load(f)

    # Allow .env overrides for key settings
    env_source = os.getenv("CAMERA_SOURCE")
    if env_source is not None:
        try:
            config["camera"]["source"] = int(env_source)
        except ValueError:
            config["camera"]["source"] = env_source

    env_headless = os.getenv("HEADLESS", "").lower()
    if env_headless == "true":
        config["display"]["show_preview"] = False

    return config


def main():
    config = load_config()

    cam_cfg = config["camera"]
    det_cfg = config["detection"]
    bnd_cfg = config["boundary"]
    alt_cfg = config["alert"]
    dsp_cfg = config["display"]
    log_cfg = config["logging"]

    # --- Initialize modules ---
    camera = Camera(
        source=cam_cfg.get("source", 0),
        width=cam_cfg.get("width", 640),
        height=cam_cfg.get("height", 480),
        fps=cam_cfg.get("fps", 30),
    )

    detector = PersonDetector(
        confidence_threshold=det_cfg.get("confidence_threshold", 0.5),
    )

    boundary = Boundary(
        y_position=bnd_cfg.get("y_position", 350),
        color=bnd_cfg.get("color", [0, 0, 255]),
    )

    alert = AlertManager(
        audio_file=alt_cfg.get("audio_file", "assets/warning.wav"),
        cooldown_seconds=alt_cfg.get("cooldown_seconds", 10),
        enabled=alt_cfg.get("enabled", True),
    )

    overlay = Overlay(
        show_boundary=dsp_cfg.get("show_boundary", True),
        show_detections=dsp_cfg.get("show_detections", True),
    )

    logger = ViolationLogger(
        log_file=log_cfg.get("file", "logs/violations.log"),
        enabled=log_cfg.get("enabled", True),
    )

    show_preview = dsp_cfg.get("show_preview", True)

    # --- Startup ---
    print("=" * 50)
    print("  PlaySafe — TV Distance Monitor")
    print("=" * 50)

    try:
        detector.load()
    except FileNotFoundError as e:
        print(f"\n[ERROR] {e}")
        print("Run:  python download_model.py")
        sys.exit(1)

    alert.initialize()
    logger.initialize()
    camera.open()

    print(f"\n[Config] Boundary line at y={boundary.y_position}")
    print(f"[Config] Alert cooldown = {alt_cfg.get('cooldown_seconds', 10)}s")
    print(f"[Config] Preview = {show_preview}")
    print("\nMonitoring started. Press 'q' to quit.\n")

    print("Stop with: 'q' in preview window, Ctrl+C in terminal, or ESC.\n")

    # Graceful shutdown on Ctrl+C
    running = True

    def _signal_handler(sig, _frame):
        nonlocal running
        running = False
        print("\n[PlaySafe] Ctrl+C received, stopping...")

    signal.signal(signal.SIGINT, _signal_handler)
    signal.signal(signal.SIGTERM, _signal_handler)

    # --- Main loop ---
    try:
        while running:
            frame = camera.read()
            if frame is None:
                print("[WARNING] Failed to read frame, retrying...")
                continue

            # Detect persons
            detections = detector.detect(frame)

            # Check boundary violations
            violators, safe = boundary.check_all(detections)

            # Trigger alerts and log violations
            for person in violators:
                fired = alert.trigger()
                if fired:
                    logger.log(person, frame)

            # Draw overlay and check for quit keys
            if show_preview:
                overlay.draw(frame, detections, boundary,
                             violators=violators,
                             alert_active=alert.is_active)
                cv2.imshow(WINDOW_NAME, frame)

                key = cv2.waitKey(1) & 0xFF
                if key == ord("q") or key == 27:  # 'q' or ESC
                    break
            else:
                cv2.waitKey(1)

    except KeyboardInterrupt:
        pass
    finally:
        print("\n[PlaySafe] Shutting down...")
        camera.release()
        alert.shutdown()
        logger.shutdown()
        if show_preview:
            cv2.destroyAllWindows()
        print("[PlaySafe] Goodbye!")


if __name__ == "__main__":
    main()
