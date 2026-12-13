"""Application startup: create the Qt application and the main window."""

import sys

from PySide6.QtWidgets import QApplication, QMainWindow

WINDOW_TITLE = "Voxel Editor"
DEFAULT_SIZE = (1200, 800)


def create_main_window() -> QMainWindow:
    """Build the (still empty) main editor window."""
    window = QMainWindow()
    window.setWindowTitle(WINDOW_TITLE)
    window.resize(*DEFAULT_SIZE)
    return window


def main() -> None:
    """Start the editor and run the Qt event loop until the window closes."""
    app = QApplication(sys.argv)
    window = create_main_window()
    window.show()
    sys.exit(app.exec())
