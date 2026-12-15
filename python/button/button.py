# --------------------------------------------------------------------------
# RFID Beat Jukebox - button.py
# --------------------------------------------------------------------------
# Author:  Allison Ding
# License: MIT (change if your course requires something else)
# --------------------------------------------------------------------------
# Polled push button: short press vs. long press (non-blocking)
# --------------------------------------------------------------------------
import time
import Adafruit_BBIO.GPIO as GPIO

MIN_PRESS_S = 0.03      # Ignore contact bounce shorter than this

class Button():
    """ Push button on a GPIO pin.
        Wiring (same as the people counter): 3.3V -> resistor -> GPIO pin -> button -> GND.
        Not pressed = 1 (high), pressed = 0 (low).
    """
    pin = None

    def __init__(self, pin="P2_2", hold_time=2.0, active_low=True):
        self.pin         = pin
        self.hold_time   = hold_time
        self.active_low  = active_low
        self._pressed_at = None
        self._setup()
    # End def

    def _setup(self):
        """ Setup the hardware components. """
        GPIO.setup(self.pin, GPIO.IN)
    # End def

    def _is_pressed(self):
        value = GPIO.input(self.pin)
        return (value == 0) if self.active_low else (value == 1)
    # End def

    def poll(self):
        """ Call this often (every loop). Does not block.

            Returns:  "short" or "long" at the moment the button is RELEASED, otherwise None.
                      "long" means it was held for at least hold_time seconds.
        """
        pressed = self._is_pressed()
        now = time.monotonic()

        if pressed and self._pressed_at is None:
            self._pressed_at = now
            return None

        if not pressed and self._pressed_at is not None:
            duration = now - self._pressed_at
            self._pressed_at = None
            if duration < MIN_PRESS_S:
                return None
            return "long" if duration >= self.hold_time else "short"

        return None
    # End def

    def cleanup(self):
        """ Nothing to clean up """
        pass
    # End def
# End class
