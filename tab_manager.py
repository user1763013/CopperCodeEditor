# ui/tab_manager.py
from pathlib import Path
from typing import Optional
from PyQt6.QtWidgets import QFileDialog, QMessageBox
from core import CodeEditor, nice_path
from .tabdata import TabData


def new_tab(mw, content: str = "", title: str = "Untitled"):
    """
    Create a new editor tab.
    QAction.triggered sometimes passes a bool (checked state),
    so we guard against that and treat it as empty content.
    """
    if isinstance(content, bool):
        content = ""

    ed = CodeEditor(mw.settings)
    ed.setPlainText(content)
    ed.textChanged.connect(mw.mark_dirty)
    ed.cursorPositionChanged.connect(mw.update_status)

    idx = mw.tabs.addTab(ed, title)
    mw.tabs.setCurrentIndex(idx)
    mw.set_tabdata(idx, TabData(widget=ed, path=None, autosave_path=None, is_dirty=False))
    mw.update_status()


def open_file(mw, path: Optional[str] = None):
    if not path:
        path, _ = QFileDialog.getOpenFileName(
            mw, "Open File", "", "All Files (*.*);;Python (*.py)"
        )
    if not path:
        return
    try:
        content = Path(path).read_text(encoding="utf-8")
    except Exception as e:
        QMessageBox.critical(mw, "Open Error", f"Could not open file:\n{e}")
        return

    ed = CodeEditor(mw.settings)
    ed.setPlainText(content)
    ed.textChanged.connect(mw.mark_dirty)
    ed.cursorPositionChanged.connect(mw.update_status)

    idx = mw.tabs.addTab(ed, Path(path).name)
    mw.tabs.setCurrentIndex(idx)
    mw.set_tabdata(idx, TabData(widget=ed, path=Path(path), autosave_path=None, is_dirty=False))
    mw.pathLabel.setText(nice_path(Path(path)))
    mw.add_recent(path)
    mw.update_status()


def save_file(mw):
    td = mw.current_tabdata()
    if not td:
        return
    if td.path is None:
        return save_file_as(mw)
    try:
        td.path.write_text(td.widget.toPlainText(), encoding="utf-8")
        td.is_dirty = False
        mw.set_tabdata(mw.tabs.currentIndex(), td)
        mw.tabs.setTabText(mw.tabs.currentIndex(), td.path.name)
        mw.status.showMessage("Saved", 1500)
        mw.add_recent(str(td.path))
    except Exception as e:
        QMessageBox.critical(mw, "Save Error", f"Could not save:\n{e}")


def save_file_as(mw):
    td = mw.current_tabdata()
    if not td:
        return
    path, _ = QFileDialog.getSaveFileName(
        mw, "Save As", "", "All Files (*.*);;Python (*.py)"
    )
    if not path:
        return
    td.path = Path(path)
    mw.set_tabdata(mw.tabs.currentIndex(), td)
    save_file(mw)


def close_tab_index(mw, idx: int):
    td = mw.tabdata_at(idx)
    if not td:
        return
    if td.is_dirty:
        r = QMessageBox.question(
            mw,
            "Unsaved Changes",
            "Save changes before closing?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
            | QMessageBox.StandardButton.Cancel,
        )
        if r == QMessageBox.StandardButton.Cancel:
            return
        if r == QMessageBox.StandardButton.Yes:
            mw.tabs.setCurrentIndex(idx)
            save_file(mw)

    mw.closed_stack.append((td.path, td.widget.toPlainText()))
    mw.tabs.removeTab(idx)
    mw.update_status()


def reopen_closed_tab(mw):
    if not mw.closed_stack:
        return
    path, content = mw.closed_stack.pop()
    if path and Path(path).exists():
        open_file(mw, str(path))
    else:
        new_tab(mw, content=content, title="Untitled")