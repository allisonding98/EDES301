"""Analyze every song in tag_map.json on your laptop and save beats_cache.json (then commit it).
   Usage: python tools/precompute_beats.py /path/to/music"""
import os, sys
import _paths  # noqa: F401
import helpers, beat_analyzer

music_dir = sys.argv[1]
jb = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "python", "jukebox")
tags = helpers.load_tag_map(os.path.join(jb, "tag_map.json"))
analyzer = beat_analyzer.BeatAnalyzer(music_dir, os.path.join(jb, "beats_cache.json"))
for song in sorted(set(tags.values())):
    bpm, beats = analyzer.analyze(song)
    print("%s: %.1f BPM, %d beats" % (song, bpm, len(beats)))
