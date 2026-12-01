"""Test-only setup shared by every GUI test."""

import time
import tkinter as tk

_TK_INIT = tk.Tk.__init__
_TK_ATTEMPTS = 5


def _tk_init_with_retry(self, *args, **kwargs):
    """Create the Tk interpreter, retrying when Windows briefly fails to read Tk's own
    library files (e.g. ``couldn't read file .../ttk/classicTheme.tcl``) while many
    interpreters are created back to back.

    Args:
        self: The ``tk.Tk`` instance being initialised.
        *args: Positional arguments for ``tk.Tk``.
        **kwargs: Keyword arguments for ``tk.Tk``.
    """
    for attempt in range(_TK_ATTEMPTS):
        try:
            _TK_INIT(self, *args, **kwargs)
            return
        except tk.TclError:
            if attempt == _TK_ATTEMPTS - 1:
                raise
            time.sleep(0.2 * (attempt + 1))


tk.Tk.__init__ = _tk_init_with_retry
