"""Windows settings the native window needs before it is created."""

from __future__ import annotations

# DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2
_PER_MONITOR_V2 = -4


def _use_per_monitor_dpi() -> None:
    """Draw the window at the scaling of whichever screen it is on.

    The window library only asks for one scaling for every screen, so Windows stretches the
    picture on a screen scaled differently, leaving a dark line down its left edge. The first
    caller decides, so this must run before the window library starts.
    """
    import ctypes

    windll = getattr(ctypes, "windll", None)
    # Missing before Windows 10 1703, where the library's own setting stays.
    set_context = getattr(getattr(windll, "user32", None), "SetProcessDpiAwarenessContext", None)
    if set_context is not None:
        set_context(ctypes.c_void_p(_PER_MONITOR_V2))
