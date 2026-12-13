"""Smoke tests for application startup."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from voxeleditor.app import WINDOW_TITLE, create_main_window  # noqa: E402


def test_main_window_is_created():
    """The main window can be built headless and carries the editor title."""
    app = QApplication.instance() or QApplication([])
    window = create_main_window()
    assert window.windowTitle() == WINDOW_TITLE
    window.close()
    del app
