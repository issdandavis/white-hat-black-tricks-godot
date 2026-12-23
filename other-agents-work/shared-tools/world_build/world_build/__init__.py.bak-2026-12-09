"""world_build: let several agents build one game world in parallel, safely.

Region leases + per-region append-only op logs (hash-chained), seam leases for border work,
a validator with style-rule hooks, snapshots/diff/rollback, a top-down PNG preview and a Godot
export. Standard library only. See README.md and AGENT_GUIDE.md.
"""
__version__ = "1.0.0"

from .errors import (WBError, BadInput, LeaseConflict, SeamConflict, NotLeaseHolder,  # noqa: F401
                     IntegrityError, LockTimeout, OpRejected)
from .world import World, init_world  # noqa: F401
