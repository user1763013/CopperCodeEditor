# core/settings_session.py
import os, json
from pathlib import Path
from typing import Optional

APP_NAME = "CopperCodeEditor"

def appdata_root() -> Path:
    base = os.getenv("APPDATA") or str(Path.home() / ".config")
    root = Path(base) / APP_NAME
    root.mkdir(parents=True, exist_ok=True)
    (root / "autosave").mkdir(parents=True, exist_ok=True)
    return root

SETTINGS_PATH = appdata_root() / "settings.json"
SESSION_PATH  = appdata_root() / "session.json"
AUTOSAVE_DIR  = appdata_root() / "autosave"

# ---------- Utilities ----------
def safe_write_json(path: Path, data: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    tmp.replace(path)

def read_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def nice_path(p: Optional[Path]) -> str:
    """Return a human-friendly path string or 'Untitled' if None."""
    return "Untitled" if p is None else str(p)

# ---------- Settings ----------
DEFAULT_SETTINGS = {
    "version": 1,
    "theme": "dark",
    "font_family": "Consolas",
    "font_size": 12,
    "word_wrap": True,
    "autosave_interval_sec": 10,
    "recent_files": []
}

class Settings:
    def __init__(self):
        self.data = read_json(SETTINGS_PATH, DEFAULT_SETTINGS.copy())
        for k, v in DEFAULT_SETTINGS.items():
            if k not in self.data:
                self.data[k] = v

    def save(self):
        safe_write_json(SETTINGS_PATH, self.data)

    def theme(self): return self.data.get("theme", "dark")
    def font_family(self): return self.data.get("font_family", "Consolas")
    def font_size(self): return int(self.data.get("font_size", 12))
    def word_wrap(self): return bool(self.data.get("word_wrap", True))
    def autosave_interval(self): return int(self.data.get("autosave_interval_sec", 10))

# ---------- Session ----------
class Session:
    def __init__(self):
        self.data = read_json(SESSION_PATH, {"version": 1, "tabs": [], "active_index": 0})

    def save(self):
        safe_write_json(SESSION_PATH, self.data)