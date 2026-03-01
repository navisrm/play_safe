"""
Audio alert system with cooldown state machine.

States:
  IDLE      -> no violation active
  TRIGGERED -> violation detected, audio playing
  COOLDOWN  -> waiting before allowing another alert

Transition:
  IDLE --violation--> TRIGGERED --audio done--> COOLDOWN --timer expires--> IDLE
"""

import os
import time
import threading

import pygame


class AlertState:
    IDLE = "idle"
    TRIGGERED = "triggered"
    COOLDOWN = "cooldown"


class AlertManager:
    def __init__(self, audio_file="assets/warning.wav", cooldown_seconds=10,
                 enabled=True):
        self._audio_file = audio_file
        self._cooldown_seconds = cooldown_seconds
        self._enabled = enabled
        self._state = AlertState.IDLE
        self._last_trigger_time = 0.0
        self._initialized = False

    def initialize(self):
        """Initialize the pygame mixer for audio playback."""
        if not self._enabled:
            print("[Alert] Alerts disabled in config")
            return self

        if not os.path.isfile(self._audio_file):
            print(f"[Alert] WARNING: Audio file '{self._audio_file}' not found. "
                  "Alerts will print to console only.")
            self._audio_file = None

        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self._initialized = True
            print("[Alert] Audio system initialized")
        except Exception as e:
            print(f"[Alert] Could not initialize audio: {e}. "
                  "Alerts will print to console only.")

        return self

    @property
    def state(self):
        self._update_state()
        return self._state

    def _update_state(self):
        """Transition from COOLDOWN back to IDLE when timer expires."""
        if self._state == AlertState.COOLDOWN:
            elapsed = time.time() - self._last_trigger_time
            if elapsed >= self._cooldown_seconds:
                self._state = AlertState.IDLE

        if self._state == AlertState.TRIGGERED:
            if self._initialized and not pygame.mixer.get_busy():
                self._state = AlertState.COOLDOWN

    def trigger(self):
        """
        Trigger an alert if not in cooldown.
        Returns True if the alert was fired, False if suppressed.
        """
        if not self._enabled:
            return False

        self._update_state()

        if self._state != AlertState.IDLE:
            return False

        self._state = AlertState.TRIGGERED
        self._last_trigger_time = time.time()

        print("[Alert] ⚠ BOUNDARY VIOLATION — Please step back from the TV!")

        if self._initialized and self._audio_file:
            try:
                sound = pygame.mixer.Sound(self._audio_file)
                sound.play()
            except Exception as e:
                print(f"[Alert] Audio playback error: {e}")
                # Still count as triggered for cooldown purposes
                self._state = AlertState.COOLDOWN

        else:
            # No audio available, go straight to cooldown
            self._state = AlertState.COOLDOWN

        return True

    @property
    def is_active(self):
        """True if currently in TRIGGERED or COOLDOWN state (violation recent)."""
        self._update_state()
        return self._state in (AlertState.TRIGGERED, AlertState.COOLDOWN)

    def shutdown(self):
        """Clean up pygame mixer."""
        if self._initialized:
            pygame.mixer.quit()
