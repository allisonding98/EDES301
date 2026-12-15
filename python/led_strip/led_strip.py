# --------------------------------------------------------------------------
# RFID Beat Jukebox - led_strip.py
# --------------------------------------------------------------------------
# Author:  Allison Ding
# License: MIT (change if your course requires something else)
# --------------------------------------------------------------------------
# WS2812B (NeoPixel) driver using SPI to generate the 800 kHz timing
# --------------------------------------------------------------------------
# How it works: SPI at 2.4 MHz.  Each WS2812B bit is sent as 3 SPI bits:
#   data 1 -> 110   (long high)       data 0 -> 100   (short high)
# SPI MOSI -> 3.3V-to-5V level shifter -> strip DIN.  Strip needs its own 5V supply, common ground.

SPI_SPEED_HZ = 2400000
RESET_BYTES  = 20             # Idle-low gap >50 us latches the data
MAX_LEDS     = 440            # spidev buffer is 4096 bytes: 9 bytes per LED

def _build_lut():
    lut = []
    for value in range(256):
        bits = 0
        for i in range(7, -1, -1):
            bits = (bits << 3) | (0b110 if (value >> i) & 1 else 0b100)
        lut.append(bits.to_bytes(3, "big"))
    return lut
# End def

_LUT = _build_lut()

def encode_frame(pixels):
    """ pixels: list of (r, g, b) ints 0-255.  Returns bytes ready for SPI (GRB order). """
    out = bytearray()
    for r, g, b in pixels:
        out += _LUT[g] + _LUT[r] + _LUT[b]
    return bytes(out)
# End def

class LEDStrip():
    """ WS2812B LED strip. Default: SPI0 (/dev/spidev0.0), data on P1_12 (MOSI) """
    spi = None

    def __init__(self, num_leds=30, spi_bus=0, spi_dev=0, brightness=0.3):
        if num_leds > MAX_LEDS:
            raise ValueError("num_leds too large for one SPI transfer")
        self.num_leds   = num_leds
        self.spi_bus    = spi_bus
        self.spi_dev    = spi_dev
        self.brightness = brightness       # Global scale 0.0-1.0 (keeps current draw down)
        self.pixels     = [(0, 0, 0)] * num_leds
        self._setup()
    # End def

    def _setup(self):
        """ Open SPI and blank the strip """
        import spidev
        self.spi = spidev.SpiDev()
        self.spi.open(self.spi_bus, self.spi_dev)
        self.spi.max_speed_hz = SPI_SPEED_HZ
        self.spi.mode = 0
        self.clear()
    # End def

    def set_pixel(self, i, r, g, b):
        """ Set one pixel (takes effect on show()) """
        s = self.brightness
        self.pixels[i] = (int(r * s), int(g * s), int(b * s))
    # End def

    def fill(self, r, g, b):
        """ Set every pixel to one color (takes effect on show()) """
        s = self.brightness
        self.pixels = [(int(r * s), int(g * s), int(b * s))] * self.num_leds
    # End def

    def show(self):
        """ Send the pixel buffer to the strip """
        data = encode_frame(self.pixels) + bytes(RESET_BYTES)
        self.spi.xfer2(list(data))
    # End def

    def clear(self):
        """ All LEDs off """
        self.pixels = [(0, 0, 0)] * self.num_leds
        self.show()
    # End def

    def cleanup(self):
        """ LEDs off, close SPI """
        if self.spi is not None:
            self.clear()
            self.spi.close()
            self.spi = None
    # End def
# End class
