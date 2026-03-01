# PlaySafe -- Real-Time TV Distance Monitor

A real-time computer vision system built with Python and OpenCV that monitors your child's distance from the TV while they play Nintendo. When the child gets too close, it plays an audio warning ("Please step back from the TV") automatically -- no manual nagging required.

Designed to run fully offline on a **Raspberry Pi 5** with a Pi Camera Module. Also works on **macOS** with a webcam for development and testing.

---

## How It Works

1. The camera (mounted on or near the TV) captures a live video feed facing toward the play area
2. **MobileNet SSD** (a lightweight neural network) detects people in each frame
3. A configurable **safety boundary line** defines the minimum safe distance from the TV
4. When a person's bounding box crosses the boundary, an **audio warning** plays
5. A **cooldown timer** prevents the warning from repeating too frequently
6. All violations are **logged** with timestamps for review

```
  Camera (on TV)
       |
       v
  +-----------+
  |           |
  |  Child    |  <-- detected by person detector
  |           |
  |-----------|  <-- SAFETY BOUNDARY LINE (configurable)
  |           |
  |  Safe     |
  |  Zone     |
  +-----------+
```

---

## Features

- **Person detection** using MobileNet SSD via OpenCV DNN (runs on CPU, no GPU needed)
- **Virtual safety boundary** -- a horizontal line in the camera frame representing the minimum safe distance
- **Audio alert** -- plays a spoken warning ("Please step back from the TV") with configurable cooldown
- **Live preview** -- shows the camera feed with bounding boxes, boundary line, FPS counter, and a red flash on violations
- **Violation logging** -- CSV log with timestamps, bounding box coordinates, and confidence scores
- **Interactive calibration** -- click on the live feed to visually set the boundary line
- **Cross-platform** -- same codebase runs on macOS (webcam) and Raspberry Pi 5 (Pi Camera)
- **Fully offline** -- no internet connection needed after initial setup

---

## Project Structure

```
play_safe/
├── main.py                    # Entry point -- starts the monitoring loop
├── download_model.py          # Downloads the MobileNet SSD model files
├── generate_audio.py          # Generates the warning audio file
├── requirements.txt           # Python dependencies
├── .env                       # Environment variable overrides
├── config/
│   └── settings.yaml          # All configurable settings
├── assets/
│   └── warning.wav            # Pre-recorded audio warning
├── models/
│   ├── MobileNetSSD_deploy.prototxt      # Model architecture
│   └── MobileNetSSD_deploy.caffemodel    # Model weights (~23 MB)
├── logs/
│   └── violations.log         # Boundary violation log (auto-created)
└── src/
    ├── camera.py              # Camera capture abstraction
    ├── detector.py            # Person detection (MobileNet SSD)
    ├── boundary.py            # Boundary line definition & violation check
    ├── alert.py               # Audio playback with cooldown state machine
    ├── overlay.py             # On-screen visual annotations
    ├── logger.py              # Violation event logging
    └── calibrate.py           # Interactive boundary calibration tool
```

---

## Setup Instructions

### Prerequisites

- **Python 3.9+**
- A webcam (macOS) or Pi Camera Module (Raspberry Pi 5)
- Speakers or audio output for warnings

### Step 1: Clone or copy the project

```bash
cd ~/Desktop/Naveen/projects
# If the project is already here, skip this step
```

### Step 2: Create a virtual environment and install dependencies

```bash
cd play_safe
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

This installs:
| Package | Purpose |
|---------|---------|
| `opencv-python` | Camera capture, person detection, live preview |
| `numpy` | Array operations (used by OpenCV internally) |
| `pygame` | Audio playback for warnings |
| `pyyaml` | Configuration file parsing |
| `python-dotenv` | Environment variable loading |

### Step 3: Download the detection model

```bash
python download_model.py
```

This downloads two files (~23 MB total) into the `models/` directory:
- `MobileNetSSD_deploy.prototxt` -- model architecture
- `MobileNetSSD_deploy.caffemodel` -- pre-trained weights

### Step 4: Generate the warning audio (if not already present)

```bash
python generate_audio.py
```

On macOS, this creates a spoken warning using the system text-to-speech ("Please step back from the TV"). On other platforms, it generates a 3-beep alert tone.

---

## Running PlaySafe

### Start the monitor

```bash
source venv/bin/activate
python main.py
```

You should see:
```
==================================================
  PlaySafe — TV Distance Monitor
==================================================
[Detector] MobileNet SSD loaded successfully
[Alert] Audio system initialized
[Logger] Logging violations to logs/violations.log
[Camera] Opened source=0  resolution=640x480  fps=30.0

Monitoring started. Press 'q' to quit.
```

A live preview window will open showing the camera feed with the safety boundary line drawn in red.

### Stopping the monitor

There are three ways to stop PlaySafe:

| Method | How |
|--------|-----|
| Preview window | Click the preview window, then press **`q`** or **`ESC`** |
| Terminal | Press **Ctrl+C** |
| Window close | Click the **X** button on the preview window |

### Calibrate the boundary line

Use this tool to visually position the safety boundary on the live camera feed:

```bash
python -m src.calibrate
```

| Control | Action |
|---------|--------|
| **Click** | Set boundary line at the clicked position |
| **Up/Down arrows** | Nudge the boundary by 5 pixels |
| **s** | Save the position to `config/settings.yaml` |
| **r** | Reset to the previously saved position |
| **q** or **ESC** | Quit without saving |

### Run in headless mode (no display, audio-only)

Useful for Raspberry Pi setups without a monitor:

```bash
HEADLESS=true python main.py
```

Or set it permanently in the `.env` file:

```
HEADLESS=true
```

---

## Configuration

All settings are in **`config/settings.yaml`**:

```yaml
camera:
  source: 0                    # 0 = default webcam/Pi Camera, or device path
  width: 640                   # Frame width in pixels
  height: 480                  # Frame height in pixels
  fps: 30                      # Target frames per second

detection:
  confidence_threshold: 0.5    # 0.0-1.0, higher = fewer false positives
  model: "mobilenet_ssd"       # Detection model

boundary:
  y_position: 350              # Boundary line Y-coordinate (pixels from top)
  color: [0, 0, 255]           # Line color in BGR (default: red)

alert:
  enabled: true                # Set to false to disable audio warnings
  cooldown_seconds: 10         # Wait time between repeated warnings
  audio_file: "assets/warning.wav"

display:
  show_preview: true           # Show the live video window
  show_boundary: true          # Draw the boundary line on preview
  show_detections: true        # Draw person bounding boxes

logging:
  enabled: true                # Log violations to file
  file: "logs/violations.log"  # Log file path
```

### Environment variable overrides (.env)

You can override select settings via the `.env` file without editing `settings.yaml`:

```bash
# Use a specific camera
CAMERA_SOURCE=0

# Run without display
HEADLESS=true
```

---

## Deploying to Raspberry Pi 5

### 1. Transfer the project to the Pi

From your Mac:

```bash
rsync -av --exclude='venv' --exclude='__pycache__' \
  ~/Desktop/Naveen/projects/play_safe/ \
  pi@<PI_IP_ADDRESS>:~/play_safe/
```

Replace `<PI_IP_ADDRESS>` with your Pi's IP (find it with `hostname -I` on the Pi).

### 2. Install system-level dependencies on the Pi

```bash
ssh pi@<PI_IP_ADDRESS>
sudo apt update
sudo apt install -y python3-venv python3-pip libatlas-base-dev libasound2-dev
```

### 3. Enable the Pi Camera

```bash
sudo raspi-config
# Go to: Interface Options → Camera → Enable
# Reboot when prompted
```

Verify the camera works:

```bash
libcamera-hello --timeout 3000
```

### 4. Set up the Python environment on the Pi

```bash
cd ~/play_safe
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

> **Headless Pi (no monitor)?** Edit `requirements.txt` and change `opencv-python` to `opencv-python-headless` before running pip install.

### 5. Copy model files (faster than re-downloading)

From your Mac:

```bash
scp -r ~/Desktop/Naveen/projects/play_safe/models/ pi@<PI_IP_ADDRESS>:~/play_safe/models/
```

Or download directly on the Pi:

```bash
python download_model.py
```

### 6. Run it

```bash
# With monitor attached
python main.py

# Without monitor (headless, audio-only)
HEADLESS=true python main.py
```

### 7. Auto-start on boot (optional)

Create a systemd service:

```bash
sudo nano /etc/systemd/system/playsafe.service
```

Paste:

```ini
[Unit]
Description=PlaySafe TV Distance Monitor
After=multi-user.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/play_safe
Environment=HEADLESS=true
ExecStart=/home/pi/play_safe/venv/bin/python main.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable playsafe
sudo systemctl start playsafe
```

Manage the service:

```bash
sudo systemctl status playsafe    # Check if running
sudo systemctl stop playsafe      # Stop
sudo systemctl restart playsafe   # Restart
journalctl -u playsafe -f         # View live logs
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `Cannot open camera source '0'` | Make sure the camera is connected. On Mac, grant camera permission in System Settings → Privacy → Camera. On Pi, enable the camera in `raspi-config`. |
| `Model files not found` | Run `python download_model.py` to download them. |
| No audio plays | Check your speaker/audio output. On Pi, run `sudo raspi-config` → System Options → Audio and select the correct output. |
| Low FPS on Pi | Reduce resolution to `320x240` in `settings.yaml`, or raise `confidence_threshold` to `0.6`. |
| Too many false alerts | Increase `confidence_threshold` (e.g., `0.6` or `0.7`) in `settings.yaml`. |
| Alert repeats too often | Increase `cooldown_seconds` (e.g., `15` or `20`). |
| SDL duplicate class warnings | Cosmetic only (opencv and pygame both bundle SDL2 on macOS). Does not affect functionality. |
| Preview window doesn't respond to 'q' | Click the preview window first to give it focus, then press `q`. Or use Ctrl+C in the terminal. |

---

## Violation Log Format

Violations are logged to `logs/violations.log` in CSV format:

```
timestamp,epoch,x1,y1,x2,y2,confidence
2026-03-01 08:15:32,1740825332.456,150,80,340,410,0.873
2026-03-01 08:16:45,1740825405.123,160,90,350,420,0.912
```

| Column | Description |
|--------|-------------|
| `timestamp` | Human-readable date and time |
| `epoch` | Unix timestamp (for programmatic use) |
| `x1, y1` | Top-left corner of bounding box |
| `x2, y2` | Bottom-right corner of bounding box |
| `confidence` | Detection confidence (0.0 to 1.0) |

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.9+ |
| Computer Vision | OpenCV (DNN module) |
| Detection Model | MobileNet SSD (Caffe, pre-trained on COCO) |
| Audio | Pygame mixer |
| Configuration | YAML + .env |
| Target Hardware | Raspberry Pi 5 + Pi Camera Module |
| Dev Hardware | macOS + webcam |
