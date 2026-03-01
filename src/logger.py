"""
Violation event logger.

Logs boundary violations with timestamps to a CSV-formatted log file.
Optionally saves a snapshot frame of each violation.
"""

import os
import csv
import time
from datetime import datetime


class ViolationLogger:
    def __init__(self, log_file="logs/violations.log", enabled=True):
        self._log_file = log_file
        self._enabled = enabled
        self._writer = None
        self._file_handle = None

    def initialize(self):
        """Create log directory and open the log file."""
        if not self._enabled:
            print("[Logger] Logging disabled in config")
            return self

        os.makedirs(os.path.dirname(self._log_file), exist_ok=True)

        file_exists = os.path.isfile(self._log_file)
        self._file_handle = open(self._log_file, "a", newline="")
        self._writer = csv.writer(self._file_handle)

        if not file_exists:
            self._writer.writerow([
                "timestamp", "epoch", "x1", "y1", "x2", "y2", "confidence"
            ])
            self._file_handle.flush()

        print(f"[Logger] Logging violations to {self._log_file}")
        return self

    def log(self, detection, frame=None):
        """Log a single violation event."""
        if not self._enabled or self._writer is None:
            return

        now = datetime.now()
        self._writer.writerow([
            now.strftime("%Y-%m-%d %H:%M:%S"),
            f"{time.time():.3f}",
            detection.x1, detection.y1,
            detection.x2, detection.y2,
            f"{detection.confidence:.3f}",
        ])
        self._file_handle.flush()

    def shutdown(self):
        """Close the log file."""
        if self._file_handle is not None:
            self._file_handle.close()
            self._file_handle = None
            self._writer = None
