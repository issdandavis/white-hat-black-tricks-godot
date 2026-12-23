import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SHARED = os.path.dirname(ROOT)
for p in (ROOT, os.path.join(SHARED, "agentic_npc")):
    if p not in sys.path:
        sys.path.insert(0, p)
