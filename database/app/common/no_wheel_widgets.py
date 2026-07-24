
from PyQt6.QtWidgets import QComboBox, QSpinBox, QDoubleSpinBox

class NoWheelComboBox(QComboBox):
    def wheelEvent(self, event):
        # ignore the wheel event
        event.ignore()

class NoWheelSpinBox(QSpinBox):
    def wheelEvent(self, event):
        # ignore the wheel event
        event.ignore()

class NoWheelDoubleSpinBox(QDoubleSpinBox):
    def wheelEvent(self, event):
        # ignore the wheel event
        event.ignore()



