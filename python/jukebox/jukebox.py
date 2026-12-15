# --------------------------------------------------------------------------
# RFID Beat Jukebox - jukebox.py
# --------------------------------------------------------------------------
# Author:  Allison Ding
# License: MIT (change if your course requires something else)
# --------------------------------------------------------------------------
# Main program: RFID card -> queue song; button -> pause/skip; knob -> volume; thread -> beat-synced lights
# --------------------------------------------------------------------------
import os
import time

import helpers
import potentiometer as POT
import push_button   as BUTTON
import rfid_reader   as RFID
import music_player  as PLAYER
import beat_analyzer as ANALYZER
import led_strip     as LED
import light_show    as LIGHT

HERE             = os.path.dirname(os.path.abspath(__file__))
MUSIC_DIR        = os.environ.get("JUKEBOX_MUSIC_DIR", "/var/lib/mpd/music")
TAG_MAP_PATH     = os.path.join(HERE, "tag_map.json")
BEAT_CACHE_PATH  = os.path.join(HERE, "beats_cache.json")
NUM_LEDS         = 30
LOOP_SLEEP_S     = 0.05
ABSENT_POLLS     = 20       # Card must be gone ~1 s before the same card counts as "new" again

class JukeboxMain():
    """ RFID Beat Jukebox """
    tag_map    = None
    last_uid   = None
    last_vol   = None

    def __init__(self, music_dir=MUSIC_DIR, tag_map_path=TAG_MAP_PATH, debug=False):
        self.debug        = debug
        self.tag_map_path = tag_map_path
        self.absent_count = 0

        self.pot         = POT.Potentiometer("P1_19")
        self.button      = BUTTON.PushButton("P2_2")
        self.press       = helpers.PressClassifier()
        self.rfid        = RFID.RFIDReader(spi_bus=1, spi_dev=1)
        self.player      = PLAYER.MusicPlayer()
        self.analyzer    = ANALYZER.BeatAnalyzer(music_dir, BEAT_CACHE_PATH)
        self.strip       = LED.LEDStrip(NUM_LEDS, spi_bus=0, spi_dev=0)
        self.light_show  = LIGHT.LightShow(self.strip, self.player)

        self._setup()
    # End def

    def _setup(self):
        """ Setup the hardware components. """
        self.tag_map = helpers.load_tag_map(self.tag_map_path)
        self.strip.clear()
        self.light_show.start()
    # End def

    def _handle_card(self, uid):
        """ A card is on the reader: queue its song if it is new and known """
        if uid is None:
            self.absent_count += 1
            if self.absent_count >= ABSENT_POLLS:
                self.last_uid = None
            return
        self.absent_count = 0
        if uid == self.last_uid:
            return
        self.last_uid = uid

        song = helpers.lookup_song(self.tag_map, uid)
        if song is None:
            print("Unknown tag: " + uid + "  (add it to tag_map.json)")
            return
        print("Tag " + uid + " -> " + song)
        self.player.queue_song(song)
        try:
            bpm, beats = self.analyzer.analyze(song)
            self.light_show.set_track(song, beats)
            if self.debug:
                print("BPM %.1f, %d beats" % (bpm, len(beats)))
        except Exception as err:
            print("Beat analysis failed for " + song + ": " + str(err))
    # End def

    def _handle_knob(self):
        """ Map the knob to volume; only send when it moved enough """
        pct = helpers.knob_to_percent(self.pot.get_value())
        if helpers.volume_changed(pct, self.last_vol):
            self.player.set_volume(pct)
            self.last_vol = pct
    # End def

    def _handle_button(self):
        """ Short press: pause / resume.  Hold 2 s: skip to the next song. """
        event = self.press.update(self.button.is_pressed(), time.monotonic())
        try:
            if event == "short":
                self.player.toggle_pause()
            elif event == "long":
                self.player.skip()
        except Exception as err:
            print("Button action failed: " + str(err))
    # End def

    def run(self):
        """ Execute the main program. """
        while True:
            self._handle_card(self.rfid.read_uid())
            self._handle_knob()
            self._handle_button()
            time.sleep(LOOP_SLEEP_S)
    # End def

    def cleanup(self):
        """ Cleanup the hardware components. """
        self.light_show.cleanup()
        self.player.cleanup()
        self.rfid.cleanup()
        self.strip.cleanup()
        self.button.cleanup()
    # End def
# End class

if __name__ == '__main__':
    print("Program Start")

    jukebox = JukeboxMain()

    try:
        jukebox.run()
    except KeyboardInterrupt:
        jukebox.cleanup()

    print("Program Complete")
