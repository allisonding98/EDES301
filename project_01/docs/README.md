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
## How the software works
 
| Folder | What it does |
|---|---|
| `python/jukebox/` | Main program (`jukebox.py`), helper functions, `tag_map.json` (card to song), `run` and `configure_pins.sh` |
| `python/potentiometer/` | Volume knob driver (ADC AIN0) |
| `python/push_button/` | Button driver (GPIO P2_2) |
| `python/rfid_reader/` | RC522 driver (SPI1, `/dev/spidev1.1`) |
| `python/music_player/` | Wrapper around the Music Player Daemon (MPD) |
| `python/beat_analyzer/` | Aubio beat detection, cached in `beats_cache.json` |
| `python/led_strip/` | WS2812B driver (SPI0, `/dev/spidev0.0`) |
| `python/light_show/` | Background thread that flashes the strip on each beat |
| `tools/` | Hardware tests, card registration, beat precompute and smoothing |
| `tests/` | Unit tests that run on a laptop with no hardware |
 
## Software build instructions
 
These steps assume a PocketBeagle running Debian (tested on buster, Python 3.7) with the hardware from the
Hackster page already wired.
 
1. **Get the code** onto the board:
 
       cd /var/lib/cloud9
       git clone https://github.com/allisonding98/EDES301.git
       cd EDES301/project_01
 
2. **Install the packages.**
 
       sudo apt update
       sudo apt install -y mpd mpc python3-pip python3-aubio ffmpeg
       sudo python3 -m pip install python-mpd2 spidev Adafruit_BBIO
 
   Use `python3 -m pip`, not plain `pip3`, so the packages go to the same Python the program uses.
 
3. **Set up the USB speaker.** Find its card number:
 
       aplay -l
 
   Then edit `/etc/mpd.conf`. Set `music_directory "/var/lib/mpd/music"`, and set the audio output to the
   USB card with a software mixer so the knob can change the volume:
 
       audio_output {
           type        "alsa"
           name        "USB speaker"
           device      "hw:1,0"        # card number from aplay -l
           mixer_type  "software"
       }
 
   Restart MPD: `sudo systemctl restart mpd`
 
4. **Add music.** Copy mp3 files into `/var/lib/mpd/music` (for example with `scp` to `/tmp`, then
   `sudo cp`), then run `mpc update` and check `mpc ls`.
 
5. **Set the pins and check SPI.**
 
       chmod 755 python/jukebox/run python/jukebox/configure_pins.sh
       ./python/jukebox/configure_pins.sh
       ls /dev/spidev*
 
   You should see `/dev/spidev0.0`, `/dev/spidev1.0` and `/dev/spidev1.1`. The code expects the RC522 on
   `spidev1.1` and the LED strip on `spidev0.0`.
 
6. **Test each part** (one at a time, with `sudo`):
 
       sudo python3 tools/hw_check.py pot      # turn the knob: values 0 to 4095
       sudo python3 tools/hw_check.py button   # prints "short", or "long" after a 2 s hold
       sudo python3 tools/hw_check.py rfid     # version 0x91 or 0x92 means the RC522 is talking
       sudo python3 tools/hw_check.py led      # red, green, blue
       sudo python3 tools/hw_check.py mpd      # connects to MPD and sets the volume
 
7. **Link each card to a song.** Tap a card, type the song name that `mpc ls` shows (for example
   `song1.mp3`), and repeat for each card. Press Ctrl-C when done. This writes `python/jukebox/tag_map.json`.
 
       sudo python3 tools/register_tags.py
 
8. **Analyze the beats** for every song in `tag_map.json`, and then steady them:
 
       python3 tools/precompute_beats.py /var/lib/mpd/music
       python3 tools/smooth_beats.py
 
   This takes a minute or two per song on the PocketBeagle and writes `python/jukebox/beats_cache.json`.
   `smooth_beats.py` fits an even beat grid to each song so the lights do not wander, and it keeps the
   original beats. Undo it with `python3 tools/smooth_beats.py --undo`.
 
## Software operation instructions
 
Start the program (from the `project_01` folder):
 
    sudo ./python/jukebox/run
 
| Action | Result |
|---|---|
| Tap a registered card | Adds that card's song to the queue, and plays it if nothing is playing |
| Turn the knob | Sets the volume (0 to 100 %) |
| Short press of the button | Pauses, or resumes if paused |
| Hold the button for 2 seconds | Skips to the next song in the queue |
| Ctrl-C | Stops playback, turns the LEDs off and exits |
 
Tapping a card does not interrupt the song that is playing. Skip with the button to reach it.
 
### Start on boot (optional)
 
    mkdir -p /var/lib/cloud9/logs
    sudo crontab -e
 
Add this line at the end, then save:
 
    @reboot sleep 30 && bash /var/lib/cloud9/EDES301/project_01/python/jukebox/run > /var/lib/cloud9/logs/cronlog 2>&1
 
### Adding a new song
 
1. Copy the mp3 into `/var/lib/mpd/music` and run `mpc update`.
2. Run `sudo python3 tools/register_tags.py` and tap the card that should play it.
3. Run `python3 tools/precompute_beats.py /var/lib/mpd/music` and `python3 tools/smooth_beats.py`.
4. Commit `tag_map.json` and `beats_cache.json`.
 
### Settings you can tune
 
- `LightShow.LATENCY_S` (`python/light_show/light_show.py`): shifts the flashes earlier or later to match the audio delay.
- `VOLUME_DEADBAND` and `LONG_PRESS_S` (`python/jukebox/helpers.py`): how far the knob must move to change the volume, and how long a hold counts as a skip.
- `NUM_LEDS` (`python/jukebox/jukebox.py`): set it to the number of LEDs on your strip.
- `brightness` (`python/led_strip/led_strip.py`): lower it to reduce the current the strip draws.
 
## Run the unit tests (laptop, no hardware)
 
    python3 -m unittest discover tests -v
 
## Troubleshooting
 
- **`ModuleNotFoundError: spidev` or `aubio`:** install with `sudo python3 -m pip install ...` or `sudo apt install python3-aubio`.
- **RC522 version prints `0xff` or `0x00`:** wrong SPI device or wiring. The code expects `spidev1.1`.
- **No speaker in `aplay -l`:** check the USB wiring on the Hackster page, then reboot.
- **`command not found` for `run`:** run `chmod 755 python/jukebox/run`.
- **No lights for a song:** its beats are missing from `beats_cache.json`. Run the precompute and smooth steps again.
