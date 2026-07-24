from PyQt6.QtWidgets import QApplication, QDialog, QVBoxLayout, QLabel
from PyQt6.QtCore import pyqtSignal, Qt, QTimer
from PyQt6.QtGui import QPixmap
from config import COPYRIGHT_TEXT


class SplashScreen(QDialog):
    """Splash screen shown briefly at application startup"""
    
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.init_ui()
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        # Auto-close after 1 second
        QTimer.singleShot(1000, self.close_splash)

    def init_ui(self):
        self.setWindowTitle('جاري التحميل...')
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.resize(440, 500)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)

        layout = QVBoxLayout()
        layout.setSpacing(20)

        # Image at the top
        image_label = QLabel()
        pixmap = QPixmap("resources/login.png")
        pixmap = pixmap.scaled(400, 330, Qt.AspectRatioMode.KeepAspectRatio)
        image_label.setPixmap(pixmap)
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(image_label)

        # Copyright
        copyright_label = QLabel(COPYRIGHT_TEXT)
        copyright_label.setStyleSheet("""
            QLabel {
                color: #6C757D;
                font-size: 12px;
            }
        """)
        copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(copyright_label)

        layout.addStretch()
        self.setLayout(layout)

        # Center the dialog on the screen
        self.center_on_screen()

    def center_on_screen(self):
        screen = QApplication.primaryScreen().availableGeometry()
        dialog_geometry = self.frameGeometry()
        center_point = screen.center()
        dialog_geometry.moveCenter(center_point)
        self.move(dialog_geometry.topLeft())

    def close_splash(self):
        """Automatically proceed to main window after delay"""
        self.finished.emit()
