# --------------------------------------------------------------------------
# RFID Beat Jukebox - beat_analyzer.py
# --------------------------------------------------------------------------
# Author:  Allison Ding
# License: MIT (change if your course requires something else)
# --------------------------------------------------------------------------
# Aubio beat / BPM analysis with a JSON cache
# --------------------------------------------------------------------------
import json
import os

class BeatAnalyzer():
    """ Finds the tempo and beat times of a song. Results are cached so each song is analyzed once.
        Songs are paths relative to music_dir (same strings MPD uses).
    """
    def __init__(self, music_dir, cache_path="beats_cache.json", win_s=1024, hop_s=512):
        self.music_dir  = music_dir
        self.cache_path = cache_path
        self.win_s      = win_s
        self.hop_s      = hop_s
        self.cache      = {}
        self._setup()
    # End def

    def _setup(self):
        """ Load the cache if it exists """
        if os.path.exists(self.cache_path):
            with open(self.cache_path, "r") as f:
                self.cache = json.load(f)
    # End def

    def _save(self):
        with open(self.cache_path, "w") as f:
            json.dump(self.cache, f)
    # End def

    def analyze(self, song):
        """ Analyze a song.

            Returns:  (bpm, beat_times) where beat_times is a list of seconds from song start
        """
        if song in self.cache:
            entry = self.cache[song]
            return entry["bpm"], entry["beats"]

        import aubio                      # Imported here so cached runs / laptop tests do not need aubio
        path = os.path.join(self.music_dir, song)
        src   = aubio.source(path, 0, self.hop_s)
        tempo = aubio.tempo("default", self.win_s, self.hop_s, src.samplerate)
        beats = []
        while True:
            samples, read = src()
            if tempo(samples):
                beats.append(float(tempo.get_last_s()))
            if read < self.hop_s:
                break
        bpm = float(tempo.get_bpm())

        self.cache[song] = {"bpm": bpm, "beats": beats}
        self._save()
        return bpm, beats
    # End def
# End class
