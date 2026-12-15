# --------------------------------------------------------------------------
# RFID Beat Jukebox - potentiometer.py
# --------------------------------------------------------------------------
# Author:  Allison Ding
# License: MIT (change if your course requires something else)
# --------------------------------------------------------------------------
# Potentiometer driver (stand-in: replace with the Canvas template if you prefer)
# --------------------------------------------------------------------------
import Adafruit_BBIO.ADC as ADC

class Potentiometer():
    """ Potentiometer on a PocketBeagle analog input.
        Wiring: power = P1_18 (1.8V REF+), signal = P1_19 (AIN0), ground = P1_17 (REF-)
    """
    pin = None

    def __init__(self, pin="P1_19"):
        self.pin = pin
        self._setup()
    # End def

    def _setup(self):
        """ Setup the hardware components. """
        ADC.setup()
    # End def

    def get_value(self):
        """ Get the value of the Potentiometer

            Returns:  Integer in [0, 4095]
        """
        return int(ADC.read_raw(self.pin))
    # End def

    def cleanup(self):
        """ Nothing to clean up """
        pass
    # End def
# End class
