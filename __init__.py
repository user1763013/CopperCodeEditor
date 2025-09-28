"""
Core package for CopperCodeEditor V1.

This package contains:
- settings_session: handles AppData paths, JSON persistence, Settings, and Session
- editor_widgets: provides the CodeEditor widget, line numbers, and syntax highlighting
"""

from .settings_session import (
    Settings,
    Session,
    appdata_root,
    SETTINGS_PATH,
    SESSION_PATH,
    AUTOSAVE_DIR,
    safe_write_json,
    read_json,
    DEFAULT_SETTINGS,
    nice_path,   # <-- now exported
)

from .editor_widgets import (
    CodeEditor,
    LineNumberArea,
    PythonHighlighter,
)

__all__ = [
    # settings_session
    "Settings",
    "Session",
    "appdata_root",
    "SETTINGS_PATH",
    "SESSION_PATH",
    "AUTOSAVE_DIR",
    "safe_write_json",
    "read_json",
    "DEFAULT_SETTINGS",
    "nice_path",
    # editor_widgets
    "CodeEditor",
    "LineNumberArea",
    "PythonHighlighter",
]