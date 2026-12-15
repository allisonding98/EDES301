"""Steady the beat times in beats_cache.json without re-analyzing.
   Keeps the original aubio beats under "raw_beats" so you can undo.

   Usage:  python3 tools/smooth_beats.py [/path/to/music]     (smooth every song)
           python3 tools/smooth_beats.py --undo               (put the raw beats back)
"""
import json, math, os, sys

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "python", "jukebox", "beats_cache.json")

def steady_grid(beats, duration):
    """ Fit an even grid (start + k*period) to the detected beats and run it to the end of the song """
    if len(beats) < 8:
        return list(beats)
    gaps = sorted(b - a for a, b in zip(beats, beats[1:]))
    period = gaps[len(gaps) // 2]
    if period <= 0:
        return list(beats)
    idx = [round((b - beats[0]) / period) for b in beats]
    n   = len(beats)
    mi  = sum(idx) / n
    mb  = sum(beats) / n
    var = sum((i - mi) ** 2 for i in idx)
    if var > 0:
        period = sum((i - mi) * (b - mb) for i, b in zip(idx, beats)) / var
    start = mb - period * mi
    t = start % period
    end = max(duration, beats[-1])
    grid = []
    while t <= end:
        grid.append(round(t, 4))
        t += period
    return grid

def song_length(music_dir, song):
    try:
        import aubio
        src = aubio.source(os.path.join(music_dir, song), 0, 512)
        return float(src.duration) / src.samplerate
    except Exception:
        return 0.0

def main():
    with open(CACHE) as f:
        cache = json.load(f)
    if "--undo" in sys.argv:
        for entry in cache.values():
            if "raw_beats" in entry:
                entry["beats"] = entry.pop("raw_beats")
        print("Restored the raw beats.")
    else:
        music_dir = sys.argv[1] if len(sys.argv) > 1 else "/var/lib/mpd/music"
        for song, entry in sorted(cache.items()):
            raw = entry.get("raw_beats", entry["beats"])
            entry["raw_beats"] = raw
            entry["beats"] = steady_grid(raw, song_length(music_dir, song))
            print("%s: %d raw beats -> %d steady beats" % (song, len(raw), len(entry["beats"])))
    with open(CACHE, "w") as f:
        json.dump(cache, f)

if __name__ == "__main__":
    main()
