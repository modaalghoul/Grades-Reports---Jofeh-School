from PyQt6.QtWidgets import QApplication, QMessageBox
from app.main_window import MainWindow
from app.splash_screen import SplashScreen


class AppController:
    def __init__(self):
        self.main_window = None
        self.splash_screen = None

    def start(self):
        self.show_splash()  # Show splash screen first

    def show_splash(self):
        self.splash_screen = SplashScreen()
        self.splash_screen.finished.connect(self.on_splash_finished)
        self.splash_screen.show()

    def on_splash_finished(self):
        """Handle splash screen completion"""
        try:
            # Initialize main window
            self.main_window = MainWindow()
            
            # Close the splash screen
            if self.splash_screen:
                self.splash_screen.close()
                self.splash_screen = None
            
            # Show the main window
            self.main_window.showMaximized()
        except Exception as e:
            print(f"Error initializing main window: {e}")
            QMessageBox.critical(None, "Error", f"Failed to initialize application: {e}")
