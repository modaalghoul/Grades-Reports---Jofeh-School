import sys
from PyQt6.QtWidgets import QApplication, QMessageBox, QStyleFactory
from app.app_controller import AppController
from utils import load_stylesheet
from PyQt6.QtCore import QCoreApplication
from controllers.data_manager import data_manager
import resources.resources_rc # to load the resources
import os
import config


# SQLite setup - no additional configuration needed


def main():
    # Create application
    app = QApplication(sys.argv)
    
    # Set up clean exit handler
    app.aboutToQuit.connect(clean_exit)
    
    app.setStyleSheet(load_stylesheet())

    try:
        # Initialize database connection at startup (no authentication needed)
        data_manager.initialize_qt_connection('', '')  # Empty credentials for SQLite
        
        controller = AppController()
        controller.start()
        exit_code = app.exec()
        
        # Clean shutdown
        data_manager.close()
        sys.exit(exit_code)
        
    except Exception as e:
        error_dialog = QMessageBox()
        error_dialog.setIcon(QMessageBox.Icon.Critical)
        error_dialog.setText("Database Error")
        error_dialog.setInformativeText(str(e))
        error_dialog.setWindowTitle("Error")
        error_dialog.exec()


def clean_exit():
    """Clean up resources before application exit"""
    try:
        if data_manager:
            data_manager.close()
    except Exception as e:
        print(f"Error during cleanup: {e}")

if __name__ == "__main__":
    sys.exit(main())