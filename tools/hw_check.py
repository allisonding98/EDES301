"""Test one component at a time on the PocketBeagle:
       python3 tools/hw_check.py pot | button | rfid | led | mpd
   (run python/jukebox/configure_pins.sh first so the pins are set up)"""
import sys, time
import _paths  # noqa: F401

def pot():
    import potentiometer
    p = potentiometer.Potentiometer("P1_19")
    while True:
        print(p.get_value()); time.sleep(0.2)

def button():
    import push_button, helpers
    b = push_button.PushButton("P2_2")
    c = helpers.PressClassifier()
    print("Press the button: short press = 'short', hold 2 s = 'long' (Ctrl-C to quit)")
    while True:
        e = c.update(b.is_pressed(), time.monotonic())
        if e: print(e)
        time.sleep(0.05)

def rfid():
    import rfid_reader
    r = rfid_reader.RFIDReader(1, 1)
    v = r.get_version()
    print("RC522 version register: 0x%02X" % v)
    print("  0x91 or 0x92 = chip found.  0x00 or 0xFF = no communication (check wiring / SPI pins).")
    print("Hold each card on the reader (Ctrl-C to quit)")
    seen = set()
    try:
        while True:
            uid = r.read_uid()
            if uid and uid not in seen:
                seen.add(uid)
                print("Card UID:", uid)
            time.sleep(0.2)
    except KeyboardInterrupt:
        r.cleanup()

def led():
    import led_strip
    s = led_strip.LEDStrip(30, 0, 0)
    try:
        for c in [(255,0,0),(0,255,0),(0,0,255)]:
            s.fill(*c); s.show(); time.sleep(1)
    finally:
        s.cleanup()

def mpd():
    import music_player
    p = music_player.MusicPlayer()
    print("Connected. Playing:", p.get_current_song(), "pos", p.get_position())
    p.set_volume(30); print("Volume set to 30")

if __name__ == "__main__":
    {"pot": pot, "button": button, "rfid": rfid, "led": led, "mpd": mpd}[sys.argv[1]]()
