# ui/actions_menus.py
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWidgets import QToolBar
from .settings_dialog import SettingsDialog

def create_actions(main_window):
    mw = main_window
    mw.actNew = QAction("New", mw, shortcut=QKeySequence.StandardKey.New)
    mw.actOpen = QAction("Open...", mw, shortcut=QKeySequence.StandardKey.Open)
    mw.actSave = QAction("Save", mw, shortcut=QKeySequence.StandardKey.Save)
    mw.actSaveAs = QAction("Save As...", mw, shortcut=QKeySequence.StandardKey.SaveAs)
    mw.actClose = QAction("Close Tab", mw, shortcut=QKeySequence(Qt.KeyboardModifier.ControlModifier | Qt.Key.Key_W))
    mw.actCloseOthers = QAction("Close Others", mw)
    mw.actReopenClosed = QAction("Reopen Closed Tab", mw)
    mw.actPreferences = QAction("Preferences...", mw, shortcut=QKeySequence(Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier | Qt.Key.Key_P))

    # Connect signals
    mw.actNew.triggered.connect(mw.new_tab)
    mw.actOpen.triggered.connect(mw.open_file)
    mw.actSave.triggered.connect(mw.save_file)
    mw.actSaveAs.triggered.connect(mw.save_file_as)
    mw.actClose.triggered.connect(mw.close_current_tab)
    mw.actCloseOthers.triggered.connect(mw.close_other_tabs)
    mw.actReopenClosed.triggered.connect(mw.reopen_closed_tab)
    mw.actPreferences.triggered.connect(lambda: open_preferences(mw))


def open_preferences(mw):
    dlg = SettingsDialog(mw)
    if dlg.exec():
        dlg.apply()


def create_menus(main_window):
    mw = main_window
    menubar = mw.menuBar()
    fileMenu = menubar.addMenu("&File")
    fileMenu.addAction(mw.actNew)
    fileMenu.addAction(mw.actOpen)
    fileMenu.addMenu(mw.recentMenu)
    fileMenu.addSeparator()
    fileMenu.addAction(mw.actSave)
    fileMenu.addAction(mw.actSaveAs)
    fileMenu.addSeparator()
    fileMenu.addAction(mw.actClose)
    fileMenu.addAction(mw.actCloseOthers)
    fileMenu.addAction(mw.actReopenClosed)
    fileMenu.addSeparator()
    fileMenu.addAction(mw.actPreferences)


def create_toolbar(main_window):
    mw = main_window
    tb = QToolBar("Main")
    tb.setIconSize(QSize(16, 16))
    mw.addToolBar(tb)
    tb.addAction(mw.actNew)
    tb.addAction(mw.actOpen)
    tb.addAction(mw.actSave)