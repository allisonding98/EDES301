import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "python")
for d in sorted(os.listdir(ROOT)):
    sys.path.insert(0, os.path.join(ROOT, d))
