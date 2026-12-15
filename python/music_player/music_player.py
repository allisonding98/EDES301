# --------------------------------------------------------------------------
# RFID Beat Jukebox - music_player.py
# --------------------------------------------------------------------------
# Author:  Allison Ding
# License: MIT (change if your course requires something else)
# --------------------------------------------------------------------------
# MPD wrapper (python-mpd2). Thread-safe; caches status so polling is cheap
# --------------------------------------------------------------------------
import threading
import time
from mpd import MPDClient, CommandError

STATUS_REFRESH_S = 0.25     # Re-ask MPD for status at most this often

class MusicPlayer():
    """ Wrapper around the Music Player Daemon. Songs are MPD paths relative to its music directory. """
    client = None

    def __init__(self, host="localhost", port=6600):
        self.host   = host
        self.port   = port
        self.lock   = threading.Lock()
        self._state   = "stop"
        self._elapsed = 0.0
        self._file    = None
        self._t       = 0.0
        self._setup()
    # End def

    def _setup(self):
        """ Connect to MPD """
        self.client = MPDClient()
        self.client.timeout = 10
        self.client.connect(self.host, self.port)
        self.client.clear()
        self._refresh(force=True)
    # End def

    def _reconnect(self):
        try:
            self.client.disconnect()
        except Exception:
            pass
        self.client.connect(self.host, self.port)
    # End def

    def _refresh(self, force=False):
        """ Update cached state / position / current song """
        with self.lock:
            now = time.monotonic()
            if not force and (now - self._t) < STATUS_REFRESH_S:
                return
            try:
                status = self.client.status()
                song   = self.client.currentsong() if status.get("state") != "stop" else {}
            except (OSError, ConnectionError):
                self._reconnect()
                status = self.client.status()
                song   = self.client.currentsong() if status.get("state") != "stop" else {}
            self._state   = status.get("state", "stop")
            self._elapsed = float(status.get("elapsed", 0.0))
            self._file    = song.get("file")
            self._t       = time.monotonic()
    # End def

    def queue_song(self, path):
        """ Add a song to the end of the queue; start playing if idle """
        with self.lock:
            self.client.add(path)
        self._refresh(force=True)
        if self._state != "play":
            with self.lock:
                self.client.play()
            self._refresh(force=True)
    # End def

    def toggle_pause(self):
        """ Pause if playing, resume if paused, start if stopped """
        self._refresh(force=True)
        with self.lock:
            if self._state == "play":
                self.client.pause(1)
            elif self._state == "pause":
                self.client.pause(0)
            else:
                self.client.play()
        self._refresh(force=True)
    # End def

    def skip(self):
        """ Skip to the next song in the queue (does nothing if nothing is playing) """
        with self.lock:
            try:
                self.client.next()
            except CommandError:
                pass
        self._refresh(force=True)
    # End def

    def set_volume(self, pct):
        """ Set volume 0-100 """
        with self.lock:
            self.client.setvol(max(0, min(int(pct), 100)))
    # End def

    def is_playing(self):
        self._refresh()
        return self._state == "play"
    # End def

    def get_current_song(self):
        """ Path of the song playing now (or None) """
        self._refresh()
        return self._file
    # End def

    def get_position(self):
        """ Seconds into the current song (extrapolated between MPD polls) """
        self._refresh()
        if self._state == "play":
            return self._elapsed + (time.monotonic() - self._t)
        return self._elapsed
    # End def

    def cleanup(self):
        """ Stop playback and disconnect """
        with self.lock:
            try:
                self.client.stop()
                self.client.close()
                self.client.disconnect()
            except Exception:
                pass
    # End def
# End class
