# ui/session_manager.py
from __future__ import annotations
from pathlib import Path
from typing import List, Dict, Any
import json
from datetime import datetime

from core import CodeEditor


def appdata_dir(mw) -> Path:
    # Prefer a path provided by settings if available; else default to Roaming AppData
    base = mw.settings.data.get("appdata_dir")
    if base:
        p = Path(base)
    else:
        p = Path.home() / "AppData" / "Roaming" / "CopperCodeEditorV1"
    p.mkdir(parents=True, exist_ok=True)
    return p


def session_path(mw) -> Path:
    return appdata_dir(mw) / "session.json"


def make_tab_snapshot(mw, idx: int) -> Dict[str, Any]:
    w = mw.tabs.widget(idx)
    td = mw.tabdata_at(idx)
    label = mw.tabs.tabText(idx)
    if isinstance(w, CodeEditor) and td:
        return {
            "label": label,
            "path": str(td.path) if td.path else None,
            "content": w.toPlainText() if (td.path is None or td.is_dirty) else None,
            "is_dirty": bool(td.is_dirty),
        }
    return {
        "label": label,
        "path": None,
        "content": None,
        "is_dirty": False,
    }


def save_session(mw):
    tabs: List[Dict[str, Any]] = [make_tab_snapshot(mw, i) for i in range(mw.tabs.count())]
    data = {
        "tabs": tabs,
        "current_index": mw.tabs.currentIndex(),
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }
    sp = session_path(mw)
    try:
        sp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as e:
        mw.status.showMessage(f"Session save failed: {e}", 3000)


def restore_session(mw):
    sp = session_path(mw)
    if not sp.exists():
        # First run: open a single blank tab
        mw.new_tab()
        return
    try:
        raw = sp.read_text(encoding="utf-8")
        data = json.loads(raw)
    except Exception as e:
        mw.status.showMessage(f"Session load failed: {e}", 3000)
        mw.new_tab()
        return

    tabs = data.get("tabs", [])
    if not tabs:
        mw.new_tab()
        return

    # Rebuild tabs
    for t in tabs:
        path = t.get("path")
        content = t.get("content") or ""
        is_dirty = bool(t.get("is_dirty"))
        label = t.get("label") or "Untitled"
        if path:
            # Try to open from disk; if fails, fall back to content
            try:
                mw.open_file(path)
                if is_dirty and content:
                    # Replace content to reflect unsaved edits
                    curr = mw.tabs.widget(mw.tabs.currentIndex())
                    if isinstance(curr, CodeEditor):
                        curr.setPlainText(content)
                        mw.mark_dirty()
            except Exception:
                mw.new_tab(content=content, title=label)
        else:
            mw.new_tab(content=content, title=label)

    # Set current tab
    ci = data.get("current_index", 0)
    if 0 <= ci < mw.tabs.count():
        mw.tabs.setCurrentIndex(ci)
    mw.update_status()