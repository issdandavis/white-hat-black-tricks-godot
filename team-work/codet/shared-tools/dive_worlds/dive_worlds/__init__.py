"""dive_worlds: seeded Dive-world generator for White Hat, Black Tricks (anime/manhwa structural patterns, original content).

Python API:
    from dive_worlds import generate, validate, keyword_profile
    w = generate(seed=7, rank="B", theme="cyber_ruin")      # or generate(keywords=["rusted", "boiling", "giant"])
"""
__version__ = "1.0.0"

from .generator import generate, keyword_profile, GenError  # noqa: F401,E402
from .validate import validate  # noqa: F401,E402
