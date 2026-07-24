from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QLineEdit, QLabel, 
                           QPushButton, QHBoxLayout, QMessageBox, QComboBox,
                           QScrollArea, QWidget)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QDoubleValidator, QIntValidator
from sqlalchemy.exc import IntegrityError
from controllers.data_manager import data_manager

class EditStudentDialog(QDialog):
    def __init__(self, student_id, parent=None):
        super().__init__(parent)
        self.student_id = student_id
        self.student = data_manager.get_student_info(student_id)
        
        if not self.student:
            QMessageBox.critical(self, "خطأ", "لم يتم العثور على الطالب")
            self.reject()
            return
            
        self.setWindowTitle(f"تعديل بيانات الطالب {self.student.full_name}")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setMinimumWidth(600)
        self.setMinimumHeight(500)
        self.resize(700, 600)
        
        # Create the main layout for the dialog
        main_layout = QVBoxLayout()
        
        # Create scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Create widget to hold the form content
        scroll_widget = QWidget()
        layout = QVBoxLayout(scroll_widget)
        
        # Basic Info
        self.add_field(layout, "academic_year", "السنة الدراسية:", self.student.academic_year)
        self.add_field(layout, "class_name", "الصف:", self.student.class_name)
        self.add_field(layout, "section", "الشعبة:", self.student.section)
        self.add_field(layout, "full_name", "اسم الطالب الكامل:", self.student.full_name)
        self.add_field(layout, "nationality", "الجنسية:", self.student.nationality)
        self.add_field(layout, "place_of_birth", "مكان الولادة:", self.student.place_of_birth)
        
        # Birth Date
        birth_layout = QHBoxLayout()
        self.add_field(birth_layout, "date_of_birth_day", "يوم:", self.student.date_of_birth_day, horizontal=True)
        self.add_field(birth_layout, "date_of_birth_month", "شهر:", self.student.date_of_birth_month, horizontal=True)
        self.add_field(birth_layout, "date_of_birth_year", "سنة:", self.student.date_of_birth_year, horizontal=True)
        layout.addLayout(birth_layout)

        # Subjects with correct field names to match database
        subjects = [
            ("islamic", "التربية الإسلامية", "islamic_edu"),
            ("arabic", "اللغة العربية", "arabic_lang"),
            ("english", "اللغة الإنجليزية", "english_lang"),
            ("math", "الرياضيات", "math"),
            ("social_studies", "الدراسات الاجتماعية", "social_studies"),
            ("science", "العلوم", "science"),
            ("art", "الفنون", "art"),
            ("sports", "الرياضة البدنية", "sports"),
            ("craft", "الحرف", "craft"),
            ("computer", "الحاسوب", "computer"),
            ("finance", "المالية", "finance")
        ]

        for subject_code, subject_name, db_field in subjects:
            subject_layout = QHBoxLayout()
            self.add_field(subject_layout, f"{subject_code}_max", "الدرجة النهائية:", 
                          getattr(self.student, f"{db_field}_max"), horizontal=True)
            self.add_field(subject_layout, f"{db_field}_sem1", "الفصل الأول:", 
                          getattr(self.student, f"{db_field}_sem1"), horizontal=True)
            self.add_field(subject_layout, f"{db_field}_sem2", "الفصل الثاني:", 
                          getattr(self.student, f"{db_field}_sem2"), horizontal=True)
            self.add_field(subject_layout, f"{db_field}_avg", "المعدل:", 
                          getattr(self.student, f"{db_field}_avg"), horizontal=True)
            layout.addWidget(QLabel(subject_name))
            layout.addLayout(subject_layout)

        # Additional Info
        self.add_field(layout, "discipline", "السلوك:", self.student.discipline)
        self.add_field(layout, "absence_days", "أيام الغياب:", self.student.absence_days)
        self.add_field(layout, "total_year_days", "مجموع أيام السنة:", self.student.total_year_days)
        self.add_field(layout, "total", "المجموع:", self.student.total)
        self.add_field(layout, "average", "المعدل:", self.student.average)
        self.add_field(layout, "result", "النتيجة:", self.student.result)

        # Signatures and Dates
        sig_layout1 = QHBoxLayout()
        self.add_field(sig_layout1, "teacher_sem1", "المعلم (فصل ١):", self.student.teacher_sem1, horizontal=True)
        self.add_field(sig_layout1, "principal_sem1", "المدير (فصل ١):", self.student.principal_sem1, horizontal=True)
        self.add_field(sig_layout1, "sem1_date", "التاريخ (فصل ١):", self.student.sem1_date, horizontal=True)
        layout.addLayout(sig_layout1)

        sig_layout2 = QHBoxLayout()
        self.add_field(sig_layout2, "teacher_sem2", "المعلم (فصل ٢):", self.student.teacher_sem2, horizontal=True)
        self.add_field(sig_layout2, "principal_sem2", "المدير (فصل ٢):", self.student.principal_sem2, horizontal=True)
        self.add_field(sig_layout2, "sem2_date", "التاريخ (فصل ٢):", self.student.sem2_date, horizontal=True)
        layout.addLayout(sig_layout2)

        # Notes and Dates
        self.add_field(layout, "teacher_notes", "ملاحظات المعلم:", self.student.teacher_notes)
        self.add_field(layout, "repeat_date", "تاريخ الإعادة:", self.student.repeat_date)
        self.add_field(layout, "next_year_start_date", "تاريخ بدء السنة القادمة:", self.student.next_year_start_date)
        self.add_field(layout, "next_academic_year", "السنة الدراسية القادمة:", self.student.next_academic_year)

        # Set the scroll widget layout
        scroll_widget.setLayout(layout)
        scroll_area.setWidget(scroll_widget)
        
        # Add scroll area to main layout
        main_layout.addWidget(scroll_area)
        
        # Save Button
        self.save_button = QPushButton("حفظ التغييرات")
        self.save_button.clicked.connect(self.save_changes)
        main_layout.addWidget(self.save_button)
        
        self.setLayout(main_layout)

    def add_field(self, layout, field_name, label_text, initial_value="", horizontal=False):
        if horizontal:
            field_layout = QHBoxLayout()
        else:
            field_layout = QVBoxLayout()
            
        label = QLabel(label_text)
        line_edit = QLineEdit(str(initial_value) if initial_value is not None else "")
        setattr(self, f"{field_name}_input", line_edit)
        
        field_layout.addWidget(label)
        field_layout.addWidget(line_edit)
        
        layout.addLayout(field_layout)

    def save_changes(self):
        try:
            # Collect all field values
            field_values = {}
            for field in dir(self):
                if field.endswith('_input'):
                    field_name = field[:-6]  # Remove '_input' suffix
                    field_values[field_name] = getattr(self, field).text()

            # Update student using data manager
            updated_student = data_manager.edit_student_info(self.student_id, **field_values)
            
            if updated_student:
                QMessageBox.information(self, "نجاح", f"تم تحديث بيانات الطالب {updated_student.full_name} بنجاح")
                self.accept()
            else:
                QMessageBox.warning(self, "خطأ", "فشل في تحديث بيانات الطالب")
                
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"حدث خطأ أثناء تحديث بيانات الطالب: {str(e)}")