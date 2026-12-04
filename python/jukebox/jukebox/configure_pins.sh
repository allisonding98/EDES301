#!/bin/bash
# --------------------------------------------------------------------------
# RFID Beat Jukebox Pin Configuration
# --------------------------------------------------------------------------
# Verify mode names on your image with:  config-pin -l P1_8
# --------------------------------------------------------------------------
# RC522 RFID reader on SPI0
config-pin P1_6  spi_cs
config-pin P1_8  spi_sclk
config-pin P1_10 spi
config-pin P1_12 spi

# WS2812B LED strip data on SPI1 (MOSI = P2_25)
config-pin P2_25 spi
config-pin P2_29 spi_sclk
config-pin P2_31 spi_cs

# Potentiometer on AIN0 (P1_19): no configuration needed
