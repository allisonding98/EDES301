#!/bin/bash
# --------------------------------------------------------------------------
# RFID Beat Jukebox Pin Configuration
# --------------------------------------------------------------------------
# Verify mode names on your image with:  config-pin -l P2_25
# --------------------------------------------------------------------------
# RC522 RFID reader on SPI1
config-pin P2_25 spi        # MOSI
config-pin P2_27 spi        # MISO
config-pin P2_29 spi_sclk   # SCK
config-pin P2_31 spi_cs     # SDA / chip select

# WS2812B LED strip data on SPI0 (MOSI = P1_12)
config-pin P1_12 spi

# Pause / skip button
config-pin P2_02 gpio

# Potentiometer on AIN0 (P1_19): no configuration needed
