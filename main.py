"""
LTE Cell Performance Analyzer
Main GUI Application Entry Point
"""

import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from interfaces.gui.main_window import MainWindow


def main():
    """Application entry point"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
