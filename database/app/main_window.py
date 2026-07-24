from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget, QTableView, 
                             QPushButton, QHBoxLayout, QTabWidget, QHeaderView, QDialog,
                             QLabel, QGridLayout, QListWidget, QStackedWidget, QListWidgetItem)
from PyQt6.QtCore import Qt, QModelIndex, QSize
from PyQt6.QtGui import QPixmap, QCursor

from app.students.students_view import StudentsTableView
from config import SCHOOL_NAME, COPYRIGHT_TEXT, SCHOOL_NAME_WITH_APP_NAME

from app.common.trackable_view import TrackableView
from app.settings_dialog import SettingsDialog

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle(SCHOOL_NAME_WITH_APP_NAME)
        self.setGeometry(100, 100, 1200, 800)
        self.initUI()
        # Set cursor for all buttons after UI is initialized
        self.set_button_cursors(self)

    def set_button_cursors(self, parent_widget):
        # Recursively find all buttons and set their cursor
        for child in parent_widget.findChildren(QPushButton):
            child.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

    def initUI(self):
        central_widget = QWidget()
        main_layout = QVBoxLayout()
        
        # Top bar with better spacing
        top_bar = QHBoxLayout()
        top_bar.setSpacing(20)  # Add space between elements
        
        # Logo and company name
        logo_label = QLabel()
        logo_pixmap = QPixmap("resources/banner.bmp")
        logo_label.setPixmap(logo_pixmap.scaled(500, 100, Qt.AspectRatioMode.KeepAspectRatio))

        school_name_label = QLabel(SCHOOL_NAME_WITH_APP_NAME)
        school_name_label.setStyleSheet("""
            QLabel {
                color: #2F3337;
                font-size: 18px;
                font-weight: bold;
                padding: 5px;
            }
        """)
        
        top_bar.addWidget(logo_label)
        top_bar.addWidget(school_name_label)
        top_bar.addStretch()  # Push settings button to the right
        
        # Settings button
        settings_layout = QVBoxLayout()
        settings_layout.setContentsMargins(0, 10, 0, 10)
        
        settings_button = QPushButton("الإعدادات")
        settings_button.setStyleSheet("""
            QPushButton {
                background-color: #E31E24;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 5px 15px;
                font-size: 12px;
                font-weight: bold;
                min-width: 80px;
                qproperty-cursor: pointing-hand;
            }
            QPushButton:hover {
                background-color: #C41920;
            }
        """)    
        settings_button.clicked.connect(self.show_settings)
        settings_button.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        settings_layout.addWidget(settings_button)
        settings_layout.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        top_bar.addLayout(settings_layout)
        main_layout.addLayout(top_bar)
        
        # Content area
        content_layout = QHBoxLayout()
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        # Sidebar with proper spacing
        self.sidebar = QListWidget()
        self.sidebar.setMaximumWidth(200)
        self.sidebar.setMinimumWidth(150)
        self.sidebar.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        # Stacked Widget to hold different views
        self.stack = QStackedWidget()

        self.views = [
            ("الطلاب", StudentsTableView()),
        ]

        for index, (name, view) in enumerate(self.views):
            self.stack.addWidget(view)
            self.add_sidebar_item(name, index)

        self.sidebar.currentRowChanged.connect(self.stack.setCurrentIndex)

        content_layout.addWidget(self.sidebar)
        content_layout.addWidget(self.stack)

        main_layout.addLayout(content_layout)

        copyright_label = QLabel(COPYRIGHT_TEXT)
        main_layout.addWidget(copyright_label)

        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

    def show_settings(self):
        dialog = SettingsDialog(self)
        dialog.exec()

    def add_sidebar_item(self, name, index):
        item = QListWidgetItem(name)
        font = item.font()
        font.setPointSize(11)
        font.setBold(True)
        item.setFont(font)
        item.setSizeHint(QSize(0, 33))
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sidebar.addItem(item)

    def close_all_tracked_windows(self):
        # Find all TrackableViews and close their windows
        for view in self.findChildren(TrackableView):
            view.close_all_windows()

    def closeEvent(self, event):
        self.close_all_tracked_windows()
        event.accept()

    def logout(self):
        self.close_all_tracked_windows()
        account_manager.logout()
        self.logout_requested.emit()