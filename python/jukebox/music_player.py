"""
===============================================================================
FileName:       music_player.py
Description:    Interface class for MPD (MusicPD) audio queue and playback.
Author:         Allison Ding
License:        MIT License
===============================================================================
"""

class MusicPlayer:
    """MusicPD Queue and Playback Controller"""

    def __init__(self, host="localhost", port=6600, debug=True):
        self.host = host
        self.port = port
        self.debug = debug
        self.current_song = None
        self.volume = 50
        self.position = 0.0
        self._setup()

    def _setup(self):
        """Initialize connection to MPD server."""
        if self.debug:
            print(f"[MusicPlayer] Connected to Mock MPD Host ({self.host}:{self.port})")
        else:
            import mpd
            self.client = mpd.MPDClient()
            self.client.connect(self.host, self.port)

    def queue_song(self, path):
        """Queue and play audio file path."""
        self.current_song = path
        self.position = 0.0
        print(f"[MusicPlayer] Queued & Playing: {path}")

    def set_volume(self, pct):
        """Set playback volume percentage (0 - 100)."""
        self.volume = max(0, min(100, pct))
        print(f"[MusicPlayer] Volume set to: {self.volume}%")

    def get_position(self):
        """Return current song playback position in seconds."""
        if self.current_song:
            self.position += 0.5
        return self.position

    def get_current_song(self):
        """Return active song path."""
        return self.current_song

    def cleanup(self):
        """Disconnect MPD client."""
        print("[MusicPlayer] Disconnected from MPD.")
