from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from controllers.data_manager import data_manager

class EditSchoolDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.school = data_manager.get_school()
        if not self.school:
            QMessageBox.critical(self, "خطأ", "لم يتم العثور على بيانات المدرسة")
            self.reject()
            return
            
        self.setWindowTitle(f"تعديل المدرسة {self.school.name}")
        self.setMinimumWidth(400)
        self.initUI()

    def initUI(self):
        self.setGeometry(100, 100, 400, 200)
        layout = QVBoxLayout()  

        # School name field
        self.name_label = QLabel("اسم المدرسة")
        self.name_input = QLineEdit(self.school.name)

        # Region field
        self.region_label = QLabel("المنطقة")
        self.region_input = QLineEdit(self.school.region)
        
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

        updated_school = data_manager.edit_school(name=name, region=region)
        if updated_school:
            QMessageBox.information(self, "نجاح", "تم تحديث بيانات المدرسة بنجاح")
            self.accept()
        else:
            QMessageBox.critical(self, "خطأ", "فشل تحديث بيانات المدرسة")

    def closeEvent(self, event):
        self.close()
        event.accept()
