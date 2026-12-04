"""
===============================================================================
FileName:       jukebox.py
Description:    Main RFID Beat Jukebox application controller.
Author:         Allison Ding
License:        MIT License
===============================================================================
"""

import time
import sys
from rfid_reader import RFIDReader
from music_player import MusicPlayer
from beat_analyzer import BeatAnalyzer
from led_strip import LEDStrip

# Song lookup dictionary mapping RFID Card UIDs to audio files
TAG_TO_SONG = {
    "A1B2C3D4": "/music/tame_impala_less_i_know.mp3",
    "E5F67890": "/music/daft_punk_one_more_time.mp3",
    "12345678": "/music/the_weeknd_blinding_lights.mp3"
}

class JukeboxApp:
    def __init__(self, debug=True):
        self.rfid = RFIDReader(debug=debug)
        self.player = MusicPlayer(debug=debug)
        self.analyzer = BeatAnalyzer(debug=debug)
        self.leds = LEDStrip(num_leds=30, debug=debug)

    def run(self):
        print("\n==========================================")
        print("   RFID Beat Jukebox Started (Mock Mode)  ")
        print("==========================================\n")
        
        while True:
            print("\nWaiting for RFID Card placement...")
            uid = self.rfid.read_uid()
            
            if uid in TAG_TO_SONG:
                song_path = TAG_TO_SONG[uid]
                print(f"\n[Match Found] Card UID {uid} -> {song_path}")
                
                # Analyze track
                bpm, beat_times = self.analyzer.analyze(song_path)
                print(f"[BeatAnalyzer] Track BPM: {bpm}")
                
                # Queue and start playback
                self.player.queue_song(song_path)
                
                # Simulate beat lighting flash
                for beat in beat_times[:4]:
                    self.leds.fill(255, 100, 0)  # Flash Amber/Gold
                    self.leds.show()
                    time.sleep(0.2)
                    self.leds.clear()
                    time.sleep(0.3)
            else:
                print(f"[Unknown Card] UID {uid} not registered.")
                self.leds.fill(255, 0, 0)  # Red error flash
                self.leds.show()
                time.sleep(0.5)
                self.leds.clear()

    def cleanup(self):
        print("\nShutting down Jukebox application...")
        self.rfid.cleanup()
        self.player.cleanup()
        self.leds.cleanup()

if __name__ == "__main__":
    app = JukeboxApp(debug=True)
    try:
        app.run()
    except KeyboardInterrupt:
        app.cleanup()
        print("Application terminated cleanly.")
