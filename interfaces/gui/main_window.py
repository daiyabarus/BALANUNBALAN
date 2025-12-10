"""
interfaces/gui/main_window.py
Minimal PyQt6 GUI for Balance & Unbalance
"""

import base64
from pathlib import Path
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QTextEdit,
    QProgressBar, QGroupBox, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QPalette, QColor, QIcon, QPixmap

from use_cases.analysis_service import AnalysisService
from infrastructure.csv_repository import CsvRepository


APP_LOGO_BASE64 = ""

class AnalysisWorker(QThread):
    """Background worker for analysis"""
    progress = pyqtSignal(int)
    log = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, tdd_file: str, fdd_file: str, output_file: str):
        super().__init__()
        self.tdd_file = tdd_file
        self.fdd_file = fdd_file
        self.output_file = output_file

    def run(self):
        try:
            self.log.emit("🔄 Starting analysis...")
            self.progress.emit(10)

            repository = CsvRepository()
            service = AnalysisService(repository)

            self.log.emit("📂 Loading CSV files...")
            self.progress.emit(30)

            _ = service.analyze(self.tdd_file, self.fdd_file, self.output_file)

            self.log.emit("✅ Analysis completed successfully!")
            self.progress.emit(100)
            self.finished.emit(True, f"Results saved to: {self.output_file}")

        except Exception as e:
            self.log.emit(f"❌ Error: {str(e)}")
            self.finished.emit(False, str(e))


class MainWindow(QMainWindow):
    """Main application window (minimal UI)"""

    def __init__(self):
        super().__init__()
        self.tdd_file: Optional[str] = None
        self.fdd_file: Optional[str] = None
        self.output_file: Optional[str] = None
        self.worker: Optional[AnalysisWorker] = None

        self.setWindowTitle("Balance & Unbalance")
        self.set_app_icon_from_base64()

        self.init_ui()
        self.apply_modern_style()

    # ------------------------------------------------------------------ UI

    def set_app_icon_from_base64(self):
        """Set window icon from base64 PNG (optional)."""
        if not APP_LOGO_BASE64.strip():
            return
        try:
            raw = base64.b64decode(APP_LOGO_BASE64)
            pixmap = QPixmap()
            if pixmap.loadFromData(raw, "PNG"):
                icon = QIcon(pixmap)
                self.setWindowIcon(icon)
        except Exception:
            pass

    def init_ui(self):
        """Initialize minimal UI components."""
        self.resize(900, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(24, 24, 24, 24)

        file_group = QGroupBox("Input Files")
        file_layout = QVBoxLayout()
        file_layout.setContentsMargins(10, 8, 10, 10)
        file_layout.setSpacing(6)

        button_width = 110

        tdd_layout = QHBoxLayout()
        tdd_layout.setSpacing(8)
        self.tdd_label = QLabel("TDD CSV: Not selected")
        self.tdd_label.setStyleSheet("color: #6c757d; padding: 2px 0;")
        tdd_btn = QPushButton("Browse")
        tdd_btn.setFixedWidth(button_width)
        tdd_btn.clicked.connect(self.browse_tdd)
        tdd_layout.addWidget(self.tdd_label, 1)
        tdd_layout.addWidget(tdd_btn, 0, Qt.AlignmentFlag.AlignRight)
        file_layout.addLayout(tdd_layout)

        fdd_layout = QHBoxLayout()
        fdd_layout.setSpacing(8)
        self.fdd_label = QLabel("FDD CSV: Not selected")
        self.fdd_label.setStyleSheet("color: #6c757d; padding: 2px 0;")
        fdd_btn = QPushButton("Browse")
        fdd_btn.setFixedWidth(button_width)
        fdd_btn.clicked.connect(self.browse_fdd)
        fdd_layout.addWidget(self.fdd_label, 1)
        fdd_layout.addWidget(fdd_btn, 0, Qt.AlignmentFlag.AlignRight)
        file_layout.addLayout(fdd_layout)

        output_layout = QHBoxLayout()
        output_layout.setSpacing(8)
        self.output_label = QLabel("Output: Not selected")
        self.output_label.setStyleSheet("color: #6c757d; padding: 2px 0;")
        output_btn = QPushButton("Save As")
        output_btn.setFixedWidth(button_width)
        output_btn.clicked.connect(self.browse_output)
        output_layout.addWidget(self.output_label, 1)
        output_layout.addWidget(output_btn, 0, Qt.AlignmentFlag.AlignRight)
        file_layout.addLayout(output_layout)

        file_group.setLayout(file_layout)
        main_layout.addWidget(file_group)

        progress_group = QGroupBox("Analysis")
        progress_layout = QVBoxLayout()
        progress_layout.setContentsMargins(10, 8, 10, 10)
        progress_layout.setSpacing(6)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(18)
        self.progress_bar.setTextVisible(True)
        progress_layout.addWidget(self.progress_bar)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(150)
        progress_layout.addWidget(self.log_text)

        progress_group.setLayout(progress_layout)
        main_layout.addWidget(progress_group, 1)

        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.analyze_btn = QPushButton("Start")
        self.analyze_btn.setMinimumSize(110, 32)
        self.analyze_btn.clicked.connect(self.start_analysis)
        self.analyze_btn.setEnabled(False)
        button_layout.addWidget(self.analyze_btn)

        self.clear_btn = QPushButton("Clear")
        self.clear_btn.setMinimumSize(80, 32)
        self.clear_btn.clicked.connect(self.clear_all)
        button_layout.addWidget(self.clear_btn)

        button_layout.addStretch()
        main_layout.addLayout(button_layout)

    def apply_modern_style(self):
        """Minimal, clean style."""
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor(245, 246, 248))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(33, 37, 41))
        palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(248, 249, 250))
        palette.setColor(QPalette.ColorRole.Button, QColor(13, 110, 253))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(255, 255, 255))
        self.setPalette(palette)

        self.setStyleSheet("""
            * {
                font-family: 'Segoe UI', 'Roboto', sans-serif;
                font-size: 10pt;
            }
            QMainWindow {
                background-color: #f5f6f8;
            }
            QGroupBox {
                font-size: 9pt;
                font-weight: 500;
                border: 1px solid #dde0e5;
                border-radius: 6px;
                margin-top: 8px;
                padding-top: 10px;
                background-color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
                color: #495057;
            }
            QLabel {
                font-size: 9pt;
            }
            QPushButton {
                background-color: #0d6efd;
                color: #ffffff;
                border: none;
                border-radius: 4px;
                padding: 4px 12px;
                font-size: 9pt;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #0b5ed7;
            }
            QPushButton:pressed {
                background-color: #0a58ca;
            }
            QPushButton:disabled {
                background-color: #adb5bd;
            }
            QProgressBar {
                border: 1px solid #dde0e5;
                border-radius: 4px;
                text-align: center;
                background-color: #e9ecef;
                font-size: 8pt;
            }
            QProgressBar::chunk {
                background-color: #198754;
                border-radius: 3px;
            }
            QTextEdit {
                border: 1px solid #dde0e5;
                border-radius: 4px;
                padding: 6px;
                font-family: 'Consolas','Courier New',monospace;
                font-size: 9pt;
                background-color: #f8f9fa;
            }
        """)


    def browse_tdd(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Select TDD CSV File", "", "CSV Files (*.csv)"
        )
        if file:
            self.tdd_file = file
            self.tdd_label.setText(f"TDD CSV: {Path(file).name}")
            self.tdd_label.setStyleSheet(
                "color: #28a745; padding: 2px 0; font-weight: bold;"
            )
            self.check_ready()

    def browse_fdd(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Select FDD CSV File", "", "CSV Files (*.csv)"
        )
        if file:
            self.fdd_file = file
            self.fdd_label.setText(f"FDD CSV: {Path(file).name}")
            self.fdd_label.setStyleSheet(
                "color: #28a745; padding: 2px 0; font-weight: bold;"
            )
            self.check_ready()

    def browse_output(self):
        file, _ = QFileDialog.getSaveFileName(
            self, "Save Output CSV", "", "CSV Files (*.csv)"
        )
        if file:
            if not file.endswith(".csv"):
                file += ".csv"
            self.output_file = file
            self.output_label.setText(f"Output: {Path(file).name}")
            self.output_label.setStyleSheet(
                "color: #28a745; padding: 2px 0; font-weight: bold;"
            )
            self.check_ready()

    def check_ready(self):
        ready = all([self.tdd_file, self.fdd_file, self.output_file])
        self.analyze_btn.setEnabled(ready)

    def start_analysis(self):
        self.analyze_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.log_text.clear()

        self.worker = AnalysisWorker(self.tdd_file, self.fdd_file, self.output_file)
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.log.connect(self.log_text.append)
        self.worker.finished.connect(self.analysis_finished)
        self.worker.start()

    def analysis_finished(self, success: bool, message: str):
        self.analyze_btn.setEnabled(True)

        if success:
            QMessageBox.information(self, "Success", message)
        else:
            QMessageBox.critical(self, "Error", f"Analysis failed:\n{message}")

    def clear_all(self):
        self.tdd_file = None
        self.fdd_file = None
        self.output_file = None

        self.tdd_label.setText("TDD CSV: Not selected")
        self.tdd_label.setStyleSheet("color: #6c757d; padding: 2px 0;")

        self.fdd_label.setText("FDD CSV: Not selected")
        self.fdd_label.setStyleSheet("color: #6c757d; padding: 2px 0;")

        self.output_label.setText("Output: Not selected")
        self.output_label.setStyleSheet("color: #6c757d; padding: 2px 0;")

        self.progress_bar.setValue(0)
        self.log_text.clear()
        self.analyze_btn.setEnabled(False)
