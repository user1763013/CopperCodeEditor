# ui/tabdata.py
from pathlib import Path
from dataclasses import dataclass
from typing import Optional
from core import CodeEditor

@dataclass
class TabData:
    widget: CodeEditor
    path: Optional[Path]
    autosave_path: Optional[Path]
    is_dirty: bool