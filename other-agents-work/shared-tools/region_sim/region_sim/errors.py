"""Errors mapped to the shared-tools exit codes: 0 ok, 1 fail, 2 bad input, 3 environment."""


class RSError(Exception):
    exit_code = 1

    def __init__(self, message):
        super().__init__(message)
        self.message = message


class BadInput(RSError):
    exit_code = 2


class EnvError(RSError):
    exit_code = 3
