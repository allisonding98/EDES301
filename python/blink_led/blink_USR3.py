# -*- coding: utf-8 -*-
"""
--------------------------------------------------------------------------
Blink USR3 LED at 5 Hz
--------------------------------------------------------------------------
Description:
  Uses the Adafruit BBIO library to blink the USR3 LED at 5 Hz
  (5 full on/off cycles per second). Press Ctrl+C to stop.
--------------------------------------------------------------------------
"""
import time
import Adafruit_BBIO.GPIO as GPIO

LED = "USR3"
FREQUENCY_HZ = 5
HALF_PERIOD = 1.0 / (2 * FREQUENCY_HZ)   # 0.1 s on, 0.1 s off

if __name__ == "__main__":
    GPIO.setup(LED, GPIO.OUT)
    try:
        while True:
            GPIO.output(LED, GPIO.HIGH)
            time.sleep(HALF_PERIOD)
            GPIO.output(LED, GPIO.LOW)
            time.sleep(HALF_PERIOD)
    except KeyboardInterrupt:
        pass
    finally:
        GPIO.output(LED, GPIO.LOW)
        GPIO.cleanup()
