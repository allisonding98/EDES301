# --------------------------------------------------------------------------
# RFID Beat Jukebox - helpers.py
# --------------------------------------------------------------------------
# Author:  Allison Ding
# License: MIT (change if your course requires something else)
# --------------------------------------------------------------------------
# Pure-Python helper functions (no hardware needed, unit tested)
# --------------------------------------------------------------------------
import json

ADC_MAX         = 4095      # 12-bit ADC on the PocketBeagle
VOLUME_DEADBAND = 2         # Only change volume if knob moved more than 2 %

def knob_to_percent(raw, adc_max=ADC_MAX):
    """ Convert raw ADC value [0, 4095] to a volume percent [0, 100] """
    raw = max(0, min(int(raw), adc_max))
    return raw * 100 // adc_max
# End def

def volume_changed(new_pct, last_pct, deadband=VOLUME_DEADBAND):
    """ True if the knob moved more than 'deadband' percent (filters ADC noise) """
    if last_pct is None:
        return True
    return abs(new_pct - last_pct) > deadband
# End def

def load_tag_map(path):
    """ Load {tag_uid: song_path} from JSON. UIDs are normalized to upper case. """
    with open(path, "r") as f:
        raw = json.load(f)
    return {str(k).upper(): v for k, v in raw.items()}
# End def

def lookup_song(tag_map, uid):
    """ Return the song for a tag UID, or None if the tag is unknown """
    if uid is None:
        return None
    return tag_map.get(uid.upper())
# End def

LONG_PRESS_S = 2.0          # Hold this long to skip

class PressClassifier():
    """ Turns button samples into events.
        "short" -> button released before LONG_PRESS_S (pause / resume)
        "long"  -> button held for LONG_PRESS_S (skip); fires once, while still held
    """
    def __init__(self, long_press_s=LONG_PRESS_S):
        self.long_press_s = long_press_s
        self.pressed_at   = None
        self.long_sent    = False
    # End def

    def update(self, is_pressed, now):
        """ Call every loop with the current button state and time (seconds). Returns event or None. """
        if is_pressed:
            if self.pressed_at is None:
                self.pressed_at = now
                self.long_sent  = False
            elif not self.long_sent and (now - self.pressed_at) >= self.long_press_s:
                self.long_sent = True
                return "long"
            return None
        if self.pressed_at is not None:
            event = None if self.long_sent else "short"
            self.pressed_at = None
            self.long_sent  = False
            return event
        return None
    # End def
# End class
