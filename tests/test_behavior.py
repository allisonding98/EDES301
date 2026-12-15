"""Behavior tests with fake hardware (run on a laptop; no PocketBeagle needed)."""
import os, sys, time, types, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("jukebox", "light_show", "led_strip"):
    sys.path.insert(0, os.path.join(HERE, "..", "python", d))

# Stub out hardware-only modules so jukebox.py can be imported on a laptop
for name in ("Adafruit_BBIO", "Adafruit_BBIO.ADC", "Adafruit_BBIO.GPIO", "spidev", "mpd"):
    sys.modules.setdefault(name, types.ModuleType(name))
sys.modules["mpd"].MPDClient = object
sys.modules["mpd"].CommandError = Exception
sys.modules["Adafruit_BBIO.GPIO"].IN = "in"
sys.modules["Adafruit_BBIO.GPIO"].setup = lambda *a, **k: None
sys.path.insert(0, os.path.join(HERE, "..", "python", "potentiometer"))
sys.path.insert(0, os.path.join(HERE, "..", "python", "push_button"))
sys.path.insert(0, os.path.join(HERE, "..", "python", "rfid_reader"))
sys.path.insert(0, os.path.join(HERE, "..", "python", "music_player"))
sys.path.insert(0, os.path.join(HERE, "..", "python", "beat_analyzer"))
import light_show, jukebox

class FakePlayer:
    def __init__(self): self.t0 = time.monotonic(); self.queued = []; self.vol = None
    def get_current_song(self): return "a.mp3"
    def is_playing(self): return True
    def get_position(self): return time.monotonic() - self.t0
    def queue_song(self, p): self.queued.append(p)
    def set_volume(self, v): self.vol = v
    def toggle_pause(self): self.paused = not getattr(self, 'paused', False)
    def skip(self): self.skipped = getattr(self, 'skipped', 0) + 1

class FakeStrip:
    def __init__(self): self.shows = 0; self.clears = 0
    def fill(self, r, g, b): pass
    def show(self): self.shows += 1
    def clear(self): self.clears += 1

class TestLightShow(unittest.TestCase):
    def test_flashes_on_beats_and_stops(self):
        player, strip = FakePlayer(), FakeStrip()
        ls = light_show.LightShow(strip, player)
        ls.set_track("a.mp3", [0.1, 0.4, 0.7])
        ls.start(); time.sleep(1.2); ls.cleanup()
        self.assertGreater(strip.shows, 10)        # flashes + fades happened
        self.assertFalse(ls.is_alive())            # thread stopped cleanly
        self.assertGreaterEqual(strip.clears, 1)   # LEDs turned off

class TestJukeboxCard(unittest.TestCase):
    def make(self):
        jb = object.__new__(jukebox.JukeboxMain)
        jb.debug = False; jb.absent_count = 0; jb.last_uid = None; jb.last_vol = None
        jb.tag_map = {"DEADBEEF": "a.mp3"}
        jb.player = FakePlayer()
        class A:
            def analyze(self, s): return 120.0, [0.5, 1.0]
        jb.analyzer = A()
        class L:
            def __init__(self): self.tracks = {}
            def set_track(self, s, b): self.tracks[s] = b
        jb.light_show = L()
        return jb
    def test_same_card_queues_once_until_removed(self):
        jb = self.make()
        for _ in range(5): jb._handle_card("DEADBEEF")
        self.assertEqual(jb.player.queued, ["a.mp3"])
        for _ in range(jukebox.ABSENT_POLLS): jb._handle_card(None)
        jb._handle_card("DEADBEEF")
        self.assertEqual(jb.player.queued, ["a.mp3", "a.mp3"])
        self.assertIn("a.mp3", jb.light_show.tracks)
    def test_unknown_card_ignored(self):
        jb = self.make(); jb._handle_card("00000000")
        self.assertEqual(jb.player.queued, [])

class TestJukeboxButton(unittest.TestCase):
    def test_short_pauses_long_skips(self):
        jb = object.__new__(jukebox.JukeboxMain)
        jb.player = FakePlayer()
        class B:
            down = False
            def is_pressed(self): return self.down
        jb.button = B()
        jb.press = jukebox.helpers.PressClassifier(0.2)
        jb.button.down = True;  jb._handle_button()
        jb.button.down = False; jb._handle_button()          # short press -> pause
        self.assertTrue(jb.player.paused)
        jb.button.down = True;  jb._handle_button()
        time.sleep(0.25);       jb._handle_button()          # held past threshold -> skip
        jb.button.down = False; jb._handle_button()          # release after long: nothing more
        self.assertEqual(jb.player.skipped, 1)
        self.assertTrue(jb.player.paused)                    # still just one pause toggle

if __name__ == "__main__":
    unittest.main()
