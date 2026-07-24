from PyQt6.QtWidgets import QDialog, QVBoxLayout, QProgressBar, QLabel
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QProgressBar, QLabel
from PyQt6.QtCore import QTimer, QEvent
from PyQt6.QtGui import QResizeEvent, QMoveEvent

class ProgressDialog(QDialog):
    update_progress = pyqtSignal(int)
    update_status = pyqtSignal(str)

    def __init__(self, parent=None, title="Progress"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowMinimizeButtonHint)

        self.setup_ui()
        self.connect_signals()


    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        self.status_label = QLabel("Starting...")
        layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        layout.addWidget(self.progress_bar)

        self.setLayout(layout)
        self.resize(300, 100)

    def connect_signals(self):
        self.update_progress.connect(self.progress_bar.setValue)
        self.update_status.connect(self.status_label.setText)

    def set_progress(self, value):
        self.update_progress.emit(value)

    def set_status(self, status):
        self.update_status.emit(status)
