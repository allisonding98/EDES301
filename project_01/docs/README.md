# RFID Jukebox
Uses RFID cards loaded with distinct songs to queue songs and a lightshow using a PocketBeagle, USB speaker, LED strip. Controls on the PocketBeagle us a button to pause, 
play and skip songs, and a potentiometer is used for volume control.

## Repo layout

    docs/                     Software diagram (check this in for the course)
    python/
      jukebox/                Main program (JukeboxMain), helpers, tag_map.json, run + configure_pins.sh
      potentiometer/          Knob driver (ADC)
      push_button/            Button driver (GPIO)
      rfid_reader/            RC522 driver (SPI1)
      music_player/           MPD wrapper
      beat_analyzer/          Aubio beat detection + cache
      led_strip/              WS2812B driver (SPI0)
      light_show/             Beat-synced light thread
    tools/                    hw_check.py, register_tags.py, precompute_beats.py
    tests/                    Unit tests that run on a laptop (no hardware)
