"""Error types. Every error carries an exit code the CLI uses.

0 ok | 1 validation found errors | 2 bad input / rejected op | 3 conflict (someone else holds it)
4 integrity problem (corrupt or tampered log) | 5 lock timeout
"""


class WBError(Exception):
    exit_code = 2
    code = "error"

    def __init__(self, message, **details):
        super().__init__(message)
        self.message = message
        self.details = details

    def to_dict(self):
        d = {"error": self.code, "message": self.message}
        d.update({k: v for k, v in self.details.items() if v is not None})
        return d


class BadInput(WBError):
    code = "bad_input"


class OpRejected(WBError):
    """The op is well-formed but breaks a rule (bounds, collision, budget, missing asset...)."""
    code = "op_rejected"


class NotLeaseHolder(WBError):
    code = "not_lease_holder"
    exit_code = 3


class LeaseConflict(WBError):
    code = "lease_conflict"
    exit_code = 3


class SeamConflict(LeaseConflict):
    code = "seam_conflict"


class IntegrityError(WBError):
    code = "integrity"
    exit_code = 4


class LockTimeout(WBError):
    code = "lock_timeout"
    exit_code = 5
