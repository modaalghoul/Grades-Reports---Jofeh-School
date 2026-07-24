from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from controllers.data_manager import data_manager


class AddSchoolDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("إضافة مدرسة")
        self.setGeometry(100, 100, 400, 200)

        layout = QVBoxLayout()

        # School name field
        self.name_label = QLabel("اسم المدرسة")
        self.name_input = QLineEdit()   

        # Region field
        self.region_label = QLabel("المنطقة")    
        self.region_input = QLineEdit()

        # Add widgets to layout
        layout.addWidget(self.name_label)
        layout.addWidget(self.name_input)
        layout.addWidget(self.region_label)
        layout.addWidget(self.region_input)

        # Save button
        self.save_button = QPushButton("حفظ")
        self.save_button.clicked.connect(self.save_school) 
        layout.addWidget(self.save_button)

        self.setLayout(layout)

    def save_school(self):
        name = self.name_input.text()
        region = self.region_input.text()
        
        if not name or not region:
            QMessageBox.warning(self, "خطأ", "الرجاء ملء جميع الحقول المطلوبة")
            return
        
        school = data_manager.create_school(name=name, region=region)
        if school:
            QMessageBox.information(self, "نجاح", "تم إضافة المدرسة بنجاح")
            self.accept()
        else:
            QMessageBox.critical(self, "خطأ", "فشل إضافة المدرسة")

