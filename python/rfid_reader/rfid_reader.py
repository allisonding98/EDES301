# --------------------------------------------------------------------------
# RFID Beat Jukebox - rfid_reader.py
# --------------------------------------------------------------------------
# Author:  Allison Ding
# License: MIT (change if your course requires something else)
# --------------------------------------------------------------------------
# Minimal MFRC522 (RC522) driver over SPI: reads the 4-byte UID of a card
# --------------------------------------------------------------------------
import time
import spidev

# MFRC522 registers
COMMAND_REG, COM_IEN_REG, COM_IRQ_REG, ERROR_REG = 0x01, 0x02, 0x04, 0x06
FIFO_DATA_REG, FIFO_LEVEL_REG, CONTROL_REG, BIT_FRAMING_REG = 0x09, 0x0A, 0x0C, 0x0D
MODE_REG, TX_CONTROL_REG, TX_ASK_REG = 0x11, 0x14, 0x15
VERSION_REG = 0x37
T_MODE_REG, T_PRESCALER_REG, T_RELOAD_H_REG, T_RELOAD_L_REG = 0x2A, 0x2B, 0x2C, 0x2D

# Commands
CMD_IDLE, CMD_TRANSCEIVE, CMD_SOFT_RESET = 0x00, 0x0C, 0x0F

# ISO14443A card commands
PICC_REQA, PICC_ANTICOLL_CL1 = 0x26, 0x93

class RFIDReader():
    """ RC522 RFID reader.  Wire RST to 3.3V.  Default: SPI1 (/dev/spidev1.1): MOSI P2_25, MISO P2_27, SCK P2_29, CS P2_31 """
    spi = None

    def __init__(self, spi_bus=1, spi_dev=1, speed_hz=1000000):
        self.spi_bus  = spi_bus
        self.spi_dev  = spi_dev
        self.speed_hz = speed_hz
        self._setup()
    # End def

    # ---- low level register access ----
    def _write(self, reg, value):
        self.spi.xfer2([(reg << 1) & 0x7E, value])
    # End def

    def _read(self, reg):
        return self.spi.xfer2([((reg << 1) & 0x7E) | 0x80, 0])[1]
    # End def

    def _set_bits(self, reg, mask):
        self._write(reg, self._read(reg) | mask)
    # End def

    def _clear_bits(self, reg, mask):
        self._write(reg, self._read(reg) & (~mask & 0xFF))
    # End def

    def _setup(self):
        """ Open SPI, reset the chip, configure the timer, turn on the antenna. """
        self.spi = spidev.SpiDev()
        self.spi.open(self.spi_bus, self.spi_dev)
        self.spi.max_speed_hz = self.speed_hz
        self.spi.mode = 0

        self._write(COMMAND_REG, CMD_SOFT_RESET)
        time.sleep(0.05)

        self._write(T_MODE_REG, 0x8D)         # Timer starts automatically
        self._write(T_PRESCALER_REG, 0x3E)
        self._write(T_RELOAD_L_REG, 30)
        self._write(T_RELOAD_H_REG, 0)
        self._write(TX_ASK_REG, 0x40)         # 100 % ASK modulation
        self._write(MODE_REG, 0x3D)           # CRC preset 0x6363
        self._set_bits(TX_CONTROL_REG, 0x03)  # Antenna on
    # End def

    def _transceive(self, data, tx_last_bits=0):
        """ Send bytes to the card; return list of bytes received, or None on failure/timeout """
        self._write(COM_IEN_REG, 0x77 | 0x80)
        self._clear_bits(COM_IRQ_REG, 0x80)
        self._set_bits(FIFO_LEVEL_REG, 0x80)          # Flush FIFO
        self._write(COMMAND_REG, CMD_IDLE)
        for b in data:
            self._write(FIFO_DATA_REG, b)
        self._write(BIT_FRAMING_REG, tx_last_bits)
        self._write(COMMAND_REG, CMD_TRANSCEIVE)
        self._set_bits(BIT_FRAMING_REG, 0x80)         # Start send

        deadline = time.monotonic() + 0.05
        ok = False
        while time.monotonic() < deadline:
            irq = self._read(COM_IRQ_REG)
            if irq & 0x30:        # RxIRq or IdleIRq: got a response
                ok = True
                break
            if irq & 0x01:        # TimerIRq: no card answered
                break
        self._clear_bits(BIT_FRAMING_REG, 0x80)

        if not ok or (self._read(ERROR_REG) & 0x1B):
            return None
        n = self._read(FIFO_LEVEL_REG) or 1
        return [self._read(FIFO_DATA_REG) for _ in range(n)]
    # End def

    def get_version(self):
        """ Chip version register. 0x91 or 0x92 means the RC522 is wired and talking.
            0x00 or 0xFF means no communication (check wiring / SPI pin setup).
        """
        return self._read(VERSION_REG)
    # End def

    def read_uid(self):
        """ Look for a card.

            Returns:  UID as an upper-case hex string (e.g. "04A1B2C3"), or None if no card
        """
        atqa = self._transceive([PICC_REQA], tx_last_bits=7)
        if atqa is None or len(atqa) != 2:
            return None
        resp = self._transceive([PICC_ANTICOLL_CL1, 0x20])
        if resp is None or len(resp) != 5:
            return None
        check = 0
        for b in resp[:4]:
            check ^= b
        if check != resp[4]:
            return None
        return "".join("%02X" % b for b in resp[:4])
    # End def

    def cleanup(self):
        """ Antenna off, close SPI """
        if self.spi is not None:
            self._clear_bits(TX_CONTROL_REG, 0x03)
            self.spi.close()
            self.spi = None
    # End def
# End class
