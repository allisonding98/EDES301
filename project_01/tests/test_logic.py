import os, sys, json, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("jukebox", "led_strip"):
    sys.path.insert(0, os.path.join(HERE, "..", "python", d))
import helpers, led_strip

class TestHelpers(unittest.TestCase):
    def test_percent(self):
        self.assertEqual(helpers.knob_to_percent(0), 0)
        self.assertEqual(helpers.knob_to_percent(4095), 100)
        self.assertEqual(helpers.knob_to_percent(2048), 50)
        self.assertEqual(helpers.knob_to_percent(9999), 100)
        self.assertEqual(helpers.knob_to_percent(-5), 0)
    def test_deadband(self):
        self.assertTrue(helpers.volume_changed(50, None))
        self.assertFalse(helpers.volume_changed(51, 50))
        self.assertFalse(helpers.volume_changed(52, 50))
        self.assertTrue(helpers.volume_changed(53, 50))
    def test_tag_map(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"deadbeef": "a.mp3"}, f)
        m = helpers.load_tag_map(f.name)
        os.unlink(f.name)
        self.assertEqual(helpers.lookup_song(m, "DEADBEEF"), "a.mp3")
        self.assertIsNone(helpers.lookup_song(m, "00000000"))
        self.assertIsNone(helpers.lookup_song(m, None))

class TestPressClassifier(unittest.TestCase):
    def run_seq(self, samples):
        pc, events = helpers.PressClassifier(2.0), []
        for t, pressed in samples:
            e = pc.update(pressed, t)
            if e: events.append(e)
        return events
    def test_short_press(self):
        self.assertEqual(self.run_seq([(0, False), (1, True), (1.5, True), (1.6, False)]), ["short"])
    def test_long_press_fires_once_while_held(self):
        ev = self.run_seq([(0, True), (1, True), (2.1, True), (3, True), (3.1, False)])
        self.assertEqual(ev, ["long"])
    def test_two_presses(self):
        self.assertEqual(self.run_seq([(0, True), (0.2, False), (1, True), (1.1, False)]), ["short", "short"])
    def test_no_press(self):
        self.assertEqual(self.run_seq([(0, False), (1, False)]), [])

class TestLedEncoding(unittest.TestCase):
    def test_bytes(self):
        self.assertEqual(led_strip._LUT[0xFF], bytes.fromhex("DB6DB6"))
        self.assertEqual(led_strip._LUT[0x00], bytes.fromhex("924924"))
    def test_grb_order_and_length(self):
        out = led_strip.encode_frame([(255, 0, 0)])    # red -> G=0, R=255, B=0
        self.assertEqual(out, bytes.fromhex("924924" "DB6DB6" "924924"))
        self.assertEqual(len(led_strip.encode_frame([(1, 2, 3)] * 30)), 30 * 9)

if __name__ == "__main__":
    unittest.main()
