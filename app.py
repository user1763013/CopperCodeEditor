# app.py
import sys
from PyQt6.QtWidgets import QApplication
from core import Settings, Session
from ui.main_window import MainWindow

APP_NAME = "CopperCodeEditor"
ORG_NAME = "CopperWorks"
APP_VERSION = "1.0.0"

def main():
    app = QApplication(sys.argv)
    app.setOrganizationName(ORG_NAME)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)

    settings = Settings()
    session = Session()

    win = MainWindow(settings, session)
    win.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()