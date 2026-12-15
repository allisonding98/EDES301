"""Teach the jukebox your cards (run on the PocketBeagle):

       python3 tools/register_tags.py

   Tap a card, then type the song it should play (path relative to the MPD music folder,
   e.g. "song1.mp3" - the same names `mpc ls` shows).  Repeat for each card.
   Press Ctrl-C when done.  Saves python/jukebox/tag_map.json.
"""
import json, os, time
import _paths  # noqa: F401
import helpers, rfid_reader

TAG_MAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "python", "jukebox", "tag_map.json")

def save(tag_map):
    with open(TAG_MAP, "w") as f:
        json.dump(tag_map, f, indent=4, sort_keys=True)

def wait_for_card(reader):
    while True:
        uid = reader.read_uid()
        if uid:
            return uid
        time.sleep(0.1)

def wait_for_removal(reader):
    gone = 0
    while gone < 10:                       # About 1 second with no card
        gone = gone + 1 if reader.read_uid() is None else 0
        time.sleep(0.1)

def main():
    tag_map = helpers.load_tag_map(TAG_MAP) if os.path.exists(TAG_MAP) else {}
    reader = rfid_reader.RFIDReader(1, 1)
    print("RC522 version register: 0x%02X (0x91 / 0x92 = OK)" % reader.get_version())
    print("Tap a card (Ctrl-C to finish)")
    try:
        while True:
            uid = wait_for_card(reader)
            current = tag_map.get(uid)
            note = " (now %s, Enter to keep)" % current if current else ""
            song = input("Card %s -> song%s: " % (uid, note)).strip()
            if song:
                tag_map[uid] = song
                save(tag_map)
                print("Saved.")
            print("Remove the card, then tap the next one.")
            wait_for_removal(reader)
    except KeyboardInterrupt:
        print("\nDone. %d cards in tag_map.json" % len(tag_map))
    finally:
        reader.cleanup()

if __name__ == "__main__":
    main()
