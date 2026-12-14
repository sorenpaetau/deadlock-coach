"""The one error type the tools raise for input they cannot use, and the wrapper that turns it into an exit.

Library functions raise InputError (an unknown hero or item name, a frame of the wrong kind, a setting that does not
parse); the message says why and is meant for the person running the tool. Only a script's main() exits: decorated
with exits_on_input_error, it prints the message and exits with status 1, as `raise SystemExit(message)` did.
"""
import functools
import sys


class InputError(ValueError):
    """A name, file or setting the tools cannot use; str(e) is the message for the user."""


def exits_on_input_error(main):
    @functools.wraps(main)
    def run(*a, **kw):
        try:
            return main(*a, **kw)
        except InputError as e:
            sys.exit(str(e))
    return run
