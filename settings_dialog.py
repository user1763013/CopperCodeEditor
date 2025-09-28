# ui/settings_dialog.py
from __future__ import annotations
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QFormLayout, QSpinBox, QComboBox, QDialogButtonBox, QWidget, QLabel, QVBoxLayout
)


class SettingsDialog(QDialog):
    def __init__(self, mw):
        super().__init__(mw)
        self.mw = mw
        self.setWindowTitle("Preferences")
        self.setModal(True)

        # Controls
        self.spinAutosave = QSpinBox()
        self.spinAutosave.setRange(5, 3600)
        self.spinAutosave.setSuffix(" s")
        self.spinAutosave.setValue(int(self.mw.settings.data.get("autosave_interval", 30)))

        self.comboTheme = QComboBox()
        self.comboTheme.addItems(["light", "dark"])
        self.comboTheme.setCurrentText(self.mw.settings.data.get("theme", "light"))

        self.spinFontSize = QSpinBox()
        self.spinFontSize.setRange(8, 48)
        self.spinFontSize.setValue(int(self.mw.settings.data.get("font_size", 12)))

        # Layout
        form = QFormLayout()
        form.addRow("Autosave interval:", self.spinAutosave)
        form.addRow("Theme:", self.comboTheme)
        form.addRow("Editor font size:", self.spinFontSize)

        info = QLabel("Changes apply immediately and persist to settings.json.")
        info.setWordWrap(True)
        info.setStyleSheet("color: gray;")

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        wrapper = QVBoxLayout()
        wrapper.addLayout(form)
        wrapper.addWidget(info)
        wrapper.addWidget(buttons)
        self.setLayout(wrapper)

    def apply(self):
        # Persist settings
        self.mw.settings.data["autosave_interval"] = int(self.spinAutosave.value())
        self.mw.settings.data["theme"] = self.comboTheme.currentText()
        self.mw.settings.data["font_size"] = int(self.spinFontSize.value())
        self.mw.settings.save()

        # Apply to UI immediately
        self.mw.apply_settings_ui()