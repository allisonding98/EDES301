# --------------------------------------------------------------------------
# RFID Beat Jukebox - light_show.py
# --------------------------------------------------------------------------
# Author:  Allison Ding
# License: MIT (change if your course requires something else)
# --------------------------------------------------------------------------
# Background thread: flash the LED strip on every beat of the current song
# --------------------------------------------------------------------------
import bisect
import threading
import time

EMPTY = ()

class LightShow(threading.Thread):
    """ Flashes the strip on each beat, then fades out.
        The main loop registers beat times with set_track(); this thread watches MPD's current
        song and playback position and picks the right beat list itself.
    """
    PALETTE   = [(255, 0, 80), (0, 160, 255), (160, 0, 255), (255, 140, 0)]
    FADE_S    = 0.25       # Seconds for a flash to fade out
    TICK_S    = 0.01       # Loop period
    LATENCY_S = 0.0        # Tune: positive = lights fire earlier (to cover audio latency)
    MAX_LATE  = 0.2        # Skip beats that are already this far in the past

    def __init__(self, strip, player):
        threading.Thread.__init__(self)
        self.daemon      = True
        self.strip       = strip
        self.player      = player
        self._beats      = {}
        self._lock       = threading.Lock()
        self._stop_event = threading.Event()
    # End def

    def set_track(self, song, beat_times):
        """ Register the beat times (seconds) for a song path """
        with self._lock:
            self._beats[song] = list(beat_times)
    # End def

    def run(self):
        """ Thread body """
        beats, idx, last_pos = EMPTY, 0, 0.0
        color_i, flash_t = 0, None

        while not self._stop_event.is_set():
            now = time.monotonic()
            song = self.player.get_current_song()
            if song is not None and self.player.is_playing():
                pos = self.player.get_position() + self.LATENCY_S
                with self._lock:
                    cur = self._beats.get(song, EMPTY)
                if cur is not beats or pos < last_pos - 1.0:     # New song, new beats, or seek back
                    beats = cur
                    idx   = bisect.bisect_left(beats, pos)
                last_pos = pos

                flash = False
                while idx < len(beats) and pos >= beats[idx]:
                    if pos - beats[idx] < self.MAX_LATE:
                        flash = True
                    idx += 1
                if flash:
                    color_i += 1
                    flash_t = now
            else:
                beats = EMPTY

            if flash_t is not None:
                level = 1.0 - (now - flash_t) / self.FADE_S
                if level > 0:
                    r, g, b = self.PALETTE[color_i % len(self.PALETTE)]
                    self.strip.fill(r * level, g * level, b * level)
                    self.strip.show()
                else:
                    self.strip.clear()
                    flash_t = None

            time.sleep(self.TICK_S)
    # End def

    def stop(self):
        """ Ask the thread to finish """
        self._stop_event.set()
    # End def

    def cleanup(self):
        """ Stop the thread and turn the LEDs off """
        self.stop()
        if self.is_alive():
            self.join(timeout=2.0)
        self.strip.clear()
    # End def
# End class
