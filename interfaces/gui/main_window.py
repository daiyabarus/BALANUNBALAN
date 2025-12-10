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


APP_LOGO_BASE64 = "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"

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
