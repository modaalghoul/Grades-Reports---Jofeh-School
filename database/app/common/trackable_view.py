from PyQt6.QtWidgets import QWidget

class TrackableView:
    """A mixin class to track windows/dialogs"""
    
    def __init__(self):
        self.open_windows = []  # List to track open windows
        
    def add_window(self, window):
        window.closed.connect(lambda w=window: self.remove_window(w))
        self.open_windows.append(window)
        
    def remove_window(self, window):
        if window in self.open_windows:
            self.open_windows.remove(window)
            
    def close_all_windows(self):
        for window in self.open_windows[:]:  # Create a copy of the list to iterate
            window.close()