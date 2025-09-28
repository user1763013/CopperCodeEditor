# ui/main_window.py
from pathlib import Path
from typing import Optional, List, Tuple

from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QMainWindow, QTabWidget, QLabel, QStatusBar, QMenu

from core import Settings, Session, CodeEditor
from .actions_menus import create_actions, create_menus, create_toolbar
from . import tab_manager, status_manager, autosave_manager, session_manager
from .tabdata import TabData


class MainWindow(QMainWindow):
    def __init__(self, settings: Settings, session: Session):
        super().__init__()
        self.settings = settings
        self.session = session
        self.setWindowTitle("CopperCodeEditor V1")
        self.setWindowIcon(QIcon())
        self.resize(1100, 700)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(lambda idx: tab_manager.close_tab_index(self, idx))
        self.tabs.currentChanged.connect(lambda _: status_manager.update_status(self))
        self.setCentralWidget(self.tabs)

        # Status bar
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.cursorLabel = QLabel("Ln 1, Col 1")
        self.pathLabel = QLabel("Untitled")
        self.status.addPermanentWidget(self.pathLabel)
        self.status.addPermanentWidget(self.cursorLabel)

        # Recent files menu
        self.recentMenu = QMenu("Open Recent", self)
        self.closed_stack: List[Tuple[Optional[Path], str]] = []

        # Build UI
        create_actions(self)
        create_menus(self)
        create_toolbar(self)

        # Autosave timer (create before applying settings)
        self.autosave_timer = QTimer(self)

        # Apply initial settings to UI (theme, font size, autosave interval)
        self.apply_settings_ui()

        # Start autosave timer
        self.autosave_timer.timeout.connect(lambda: autosave_manager.autosave_all(self))
        self.autosave_timer.start(max(5, int(self.settings.data.get("autosave_interval", 30))) * 1000)

        # Restore session
        session_manager.restore_session(self)

    # ---------- Delegated Methods ----------
    def new_tab(self, content: str = "", title: str = "Untitled"):
        return tab_manager.new_tab(self, content, title)

    def open_file(self, path: Optional[str] = None):
        return tab_manager.open_file(self, path)

    def save_file(self):
        return tab_manager.save_file(self)

    def save_file_as(self):
        return tab_manager.save_file_as(self)

    def close_tab_index(self, idx: int):
        return tab_manager.close_tab_index(self, idx)

    def reopen_closed_tab(self):
        return tab_manager.reopen_closed_tab(self)

    def update_status(self):
        return status_manager.update_status(self)

    def mark_dirty(self):
        return status_manager.mark_dirty(self)

    # ---------- Settings application ----------
    def apply_settings_ui(self):
        # Force light theme
        self.setStyleSheet("""
            QMainWindow { background: white; color: black; }
            QStatusBar { background: #f0f0f0; color: black; }
            QTabWidget::pane { border: 1px solid #ccc; }
        """)

        font_size = int(self.settings.data.get("font_size", 12))

        # Apply editor font size to all open editors
        for i in range(self.tabs.count()):
            w = self.tabs.widget(i)
            if isinstance(w, CodeEditor):
                f = w.font()
                f.setPointSize(font_size)
                w.setFont(f)

        # Restart autosave timer if interval changed
        interval = max(5, int(self.settings.data.get("autosave_interval", 30)))
        if hasattr(self, "autosave_timer"):
            self.autosave_timer.setInterval(interval * 1000)

    # ---------- Added for menu actions ----------
    def close_current_tab(self):
        """Close the currently active tab (used by File > Close)."""
        idx = self.tabs.currentIndex()
        if idx >= 0:
            self.close_tab_index(idx)

    def close_other_tabs(self):
        """Close all tabs except the current one."""
        idx = self.tabs.currentIndex()
        for i in reversed(range(self.tabs.count())):
            if i != idx:
                self.close_tab_index(i)

    # ---------- TabData Helpers ----------
    def current_tabdata(self) -> Optional[TabData]:
        return self.tabdata_at(self.tabs.currentIndex())

    def tabdata_at(self, idx: int) -> Optional[TabData]:
        if idx < 0 or idx >= self.tabs.count():
            return None
        w = self.tabs.widget(idx)
        if not isinstance(w, CodeEditor):
            return None
        if not hasattr(w, "_meta"):
            w._meta = {"path": None, "autosave_path": None, "is_dirty": False}
        return TabData(
            widget=w,
            path=w._meta["path"],
            autosave_path=w._meta["autosave_path"],
            is_dirty=w._meta["is_dirty"],
        )

    def set_tabdata(self, idx: int, td: TabData):
        w = self.tabs.widget(idx)
        if isinstance(w, CodeEditor):
            if not hasattr(w, "_meta"):
                w._meta = {}
            w._meta["path"] = td.path
            w._meta["autosave_path"] = td.autosave_path
            w._meta["is_dirty"] = td.is_dirty

    # ---------- Recent Files ----------
    def add_recent(self, path: str):
        recents = self.settings.data.get("recent_files", [])
        recents = [r for r in recents if r != path]
        recents.insert(0, path)
        self.settings.data["recent_files"] = recents[:15]
        self.settings.save()
        self.refresh_recent_menu()

    def refresh_recent_menu(self):
        self.recentMenu.clear()
        recents = self.settings.data.get("recent_files", [])
        if not recents:
            act = self.recentMenu.addAction("(No Recent Files)")
            act.setEnabled(False)
        else:
            for r in recents:
                act = self.recentMenu.addAction(r)
                act.triggered.connect(lambda checked=False, p=r: self.open_file(p))

    # ---------- Lifecycle ----------
    def closeEvent(self, event):
        # Persist session snapshot on close
        session_manager.save_session(self)
        super().closeEvent(event)