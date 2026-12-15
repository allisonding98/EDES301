# --------------------------------------------------------------------------
# RFID Beat Jukebox - push_button.py
# --------------------------------------------------------------------------
# Author:  Allison Ding
# License: MIT (change if your course requires something else)
# --------------------------------------------------------------------------
# Push button driver (GPIO, active low: pull-up resistor to 3.3V, button to ground)
# --------------------------------------------------------------------------
import Adafruit_BBIO.GPIO as GPIO

class PushButton():
    """ Push button on a GPIO pin.
        Wiring: pin -> resistor -> 3.3V (pull-up), and pin -> button -> ground.
        Not pressed = 1, pressed = 0 (same wiring as the People Counter).
    """
    pin = None

    def __init__(self, pin="P2_2", active_low=True):
        self.pin        = pin
        self.active_low = active_low
        self._setup()
    # End def

    def _setup(self):
        """ Setup the hardware components. """
        GPIO.setup(self.pin, GPIO.IN)
    # End def

    def is_pressed(self):
        """ True while the button is held down """
        value = GPIO.input(self.pin)
        return (value == 0) if self.active_low else (value == 1)
    # End def

    def cleanup(self):
        """ Nothing to clean up """
        pass
    # End def
# End class
