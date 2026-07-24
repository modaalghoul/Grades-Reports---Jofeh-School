from PyQt6.QtWidgets import (QDialog, QLineEdit, QLabel, QPushButton, QMessageBox, QWidget, 
                             QScrollArea, QVBoxLayout, QRadioButton, QButtonGroup)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QFont
import os

class AddRegistrationDialog(QDialog):
    """
    نافذة إضافة طالب لطباعة شهادة قيد (Registration Certificate)
    Dialog for adding a student to print a registration certificate
    """
    # Signal emitted when user requests to print registration certificate
    print_requested = pyqtSignal(object)  # Emits student_info object
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("طباعة شهادة قيد - نموذج مبسط")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        
        # Set fixed size to match A4 proportions (595x842 points at 72 DPI)
        # Using a scale factor for better visibility
        scale = 1.34
        self.cert_width = int(595 * scale)
        self.cert_height = int(842 * scale)
        
        # Set dialog size (can be smaller than content for scrolling)
        # حجم النافذة (يمكن أن يكون أصغر من المحتوى للسماح بالتمرير)
        max_height = 800  # Maximum dialog height to fit on screen
        dialog_width = min(self.cert_width + 20, 1000)  # Add some padding for scrollbar
        dialog_height = min(self.cert_height + 20, max_height)
        self.setFixedSize(dialog_width, dialog_height)
        
        # Create main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create scroll area
        # إنشاء منطقة التمرير - Create scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(False)  # Don't resize the widget, allow scrolling
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Create container widget for all content
        # إنشاء حاوية للمحتوى - Create container for content
        self.container = QWidget()
        self.container.setFixedSize(self.cert_width, self.cert_height)
        
        # Create background label on the container (so it's behind all other widgets)
        self.background_label = QLabel(self.container)
        self.background_label.setGeometry(0, 0, self.cert_width, self.cert_height)
        self.background_label.setScaledContents(True)
        
        # تعيين صورة الخلفية (قالب شهادة القيد)
        # Set background image (registration certificate template)
        self.set_background_image("resources/reg.jpg")
        
        # Set the container as the scroll area's widget
        scroll_area.setWidget(self.container)
        
        # Add scroll area to main layout
        main_layout.addWidget(scroll_area)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # قسم معلومات الطالب (شهادة القيد تحتاج فقط معلومات أساسية)
        # Student Info Section (registration certificate needs only basic info)
        # ═══════════════════════════════════════════════════════════════════════════════
        
        # اسم الطالب (المنتصف - بعد النص "بأن الطالب:")
        # Student name (center - after text "that the student:")
        # Based on line 151: name_text = f"بأن الطالب: {report_data.full_name}..."
        self.full_name_input = self.create_field(420, 430, 180, "اسم الطالب الكامل")
        
        # الصف (المنتصف - بعد النص "لدينا بالصف:")
        # Class (center - after text "enrolled in class:")
        # Based on line 156: class_year_text = f"لدينا بالصف: {report_data.class_name}..."
        self.class_name_input = self.create_field(480, 460, 120, "الصف والشعبة")
        
        # السنة الدراسية (المنتصف - بعد النص "في العام الدراسي:")
        # Academic year (center - after text "in academic year:")
        self.academic_year_input = self.create_field(300, 460, 120, "السنة الدراسية")
        
        # اسم مدير المدرسة
        # Principal name
        self.principal_name_input = self.create_field(140, 790, 120, "اسم مدير المدرسة")
        self.principal_name_input.setText("رامي شعبان")

        # ═══════════════════════════════════════════════════════════════════════════════
        # Radio buttons for registration type (ضمن / كان أحد)
        # ═══════════════════════════════════════════════════════════════════════════════
        self.registration_type_group = QButtonGroup(self.container)
        
        # Radio button for "ضمن"
        self.damna_radio = QRadioButton("ضمن", self.container)
        self.damna_radio.setGeometry(610, 430, 80, 25)
        self.damna_radio.setChecked(True)  # Default selection
        self.damna_radio.setStyleSheet("""
            QRadioButton {
                font-size: 12px;
                color: #000;
                background-color: rgba(255, 255, 255, 200);
                padding: 3px;
            }
            QRadioButton::indicator {
                width: 18px;
                height: 18px;
            }
        """)
        
        # Radio button for "كان أحد"
        self.kana_radio = QRadioButton("كان أحد", self.container)
        self.kana_radio.setGeometry(610, 455, 90, 25)
        self.kana_radio.setStyleSheet("""
            QRadioButton {
                font-size: 12px;
                color: #000;
                background-color: rgba(255, 255, 255, 200);
                padding: 3px;
            }
            QRadioButton::indicator {
                width: 18px;
                height: 18px;
            }
        """)
        
        self.registration_type_group.addButton(self.damna_radio)
        self.registration_type_group.addButton(self.kana_radio)
        
        # Notes field (shown only when "كان أحد" is selected)
        # حقل الملاحظات (يظهر فقط عند اختيار "كان أحد")
        self.kana_notes_input = self.create_field(50, 430, 350, "ملاحظات إضافية")
        self.kana_notes_input.hide()  # Initially hidden
        
        # Connect radio buttons to toggle notes visibility
        self.damna_radio.toggled.connect(self.toggle_notes_field)
        self.kana_radio.toggled.connect(self.toggle_notes_field)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # زر طباعة شهادة القيد (أسفل النافذة، خارج منطقة التمرير)
        # Print Registration Button (at the bottom of dialog, outside scroll area)
        # ═══════════════════════════════════════════════════════════════════════════════
        self.print_button = QPushButton("معاينة شهادة القيد", self)
        self.print_button.setFixedHeight(40)
        self.print_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)
        self.print_button.clicked.connect(self.print_registration)
        main_layout.addWidget(self.print_button)
    
    
    def set_background_image(self, image_path):
        """
        تعيين صورة الخلفية للنافذة
        Set the background image for the dialog
        """
        try:
            # معالجة المسار النسبي - Handle relative path
            if not os.path.isabs(image_path):
                # الحصول على المسار المطلق بالنسبة لموقع السكريبت
                # Get the absolute path relative to the script location
                current_dir = os.path.dirname(os.path.abspath(__file__))
                # الصعود إلى جذر المشروع (من app/students إلى جذر المشروع)
                # Go up to project root (from app/students to project root)
                project_root = os.path.dirname(os.path.dirname(current_dir))
                image_path = os.path.join(project_root, image_path)
            
            if os.path.exists(image_path):
                pixmap = QPixmap(image_path)
                if not pixmap.isNull():
                    # تغيير حجم الصورة لتناسب النافذة
                    # Scale image to fit dialog
                    scaled_pixmap = pixmap.scaled(
                        self.cert_width, 
                        self.cert_height, 
                        Qt.AspectRatioMode.IgnoreAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                    self.background_label.setPixmap(scaled_pixmap)
                else:
                    print(f"Failed to load pixmap from: {image_path}")
            else:
                print(f"Background image not found at: {image_path}")
        except Exception as e:
            print(f"Could not load background image: {e}")
    
    def create_field(self, x, y, width, placeholder):
        """
        إنشاء حقل إدخال نصي بموضع مطلق
        Create a line edit field with absolute positioning
        
        المعاملات / Parameters:
            x: الموضع الأفقي (من اليسار) - Horizontal position (from left)
            y: الموضع العامودي (من الأعلى) - Vertical position (from top)
            width: عرض الحقل بالبكسل - Width of field in pixels
            placeholder: النص التوضيحي للحقل - Placeholder text for the field
        """
        field = QLineEdit(self.container)  # Use container as parent
        field.setGeometry(x, y, width, 25)  # Slightly taller for registration form
        field.setPlaceholderText(placeholder)
        field.setStyleSheet("""
            QLineEdit {
                background-color: rgba(255, 255, 255, 200);
                border: 1px solid #2196F3;
                padding: 3px;
                font-size: 12px;
            }
            QLineEdit:focus {
                background-color: rgba(255, 255, 255, 250);
                border: 2px solid #2196F3;
            }
        """)
        
        # تعيين الخط - Set font
        font = QFont()
        font.setPointSize(10)
        field.setFont(font)
        
        return field
    
    def toggle_notes_field(self):
        """
        Toggle visibility of notes field based on registration type selection
        إظهار/إخفاء حقل الملاحظات بناءً على نوع التسجيل المختار
        """
        if self.kana_radio.isChecked():
            self.kana_notes_input.show()
        else:
            self.kana_notes_input.hide()
    
    def print_registration(self):
        """
        جمع بيانات الطالب وطباعة شهادة القيد
        Collect student data and print registration certificate
        """
        try:
            # جمع جميع قيم الحقول - Collect all field values
            field_values = {}
            for field in dir(self):
                if field.endswith('_input'):
                    field_name = field[:-6]  # Remove '_input' suffix
                    widget = getattr(self, field)
                    if isinstance(widget, QLineEdit):
                        field_values[field_name] = widget.text()
            
            # Add registration type selection (ضمن / كان أحد)
            if self.damna_radio.isChecked():
                field_values['registration_type'] = 'ضمن'
            else:
                field_values['registration_type'] = 'كان أحد'

            # التحقق من ملء الحقول المطلوبة - Check if required fields are filled
            if not field_values.get('full_name'):
                QMessageBox.warning(self, "تحذير", "الرجاء إدخال اسم الطالب")
                return
            
            if not field_values.get('class_name'):
                QMessageBox.warning(self, "تحذير", "الرجاء إدخال الصف")
                return
            
            if not field_values.get('academic_year'):
                QMessageBox.warning(self, "تحذير", "الرجاء إدخال السنة الدراسية")
                return

            # إضافة قيم افتراضية للحقول الأخرى المطلوبة من قبل نظام قاعدة البيانات
            # Add default values for other fields required by the database system
            default_fields = [
                'nationality', 'place_of_birth', 'section',
                'date_of_birth_day', 'date_of_birth_month', 'date_of_birth_year',
                'islamic_edu_sem1', 'islamic_edu_sem2', 'islamic_edu_avg',
                'arabic_lang_sem1', 'arabic_lang_sem2', 'arabic_lang_avg',
                'english_lang_sem1', 'english_lang_sem2', 'english_lang_avg',
                'math_sem1', 'math_sem2', 'math_avg',
                'social_studies_sem1', 'social_studies_sem2', 'social_studies_avg',
                'science_sem1', 'science_sem2', 'science_avg',
                'art_sem1', 'art_sem2', 'art_avg',
                'sports_sem1', 'sports_sem2', 'sports_avg',
                'craft_sem1', 'craft_sem2', 'craft_avg',
                'computer_sem1', 'computer_sem2', 'computer_avg',
                'finance_sem1', 'finance_sem2', 'finance_avg',
                'discipline', 'absence_days', 'total_year_days', 'total', 'average', 'result',
                'teacher_sem1', 'principal_sem1', 'sem1_date',
                'teacher_sem2', 'principal_sem2', 'sem2_date',
                'teacher_notes', 'repeat_date', 'next_year_start_date', 'next_academic_year',
                'islamic_max', 'arabic_max', 'english_max', 'math_max',
                'social_studies_max', 'science_max'
            ]
            
            for field in default_fields:
                if field not in field_values:
                    field_values[field] = ""

            # حفظ بيانات الطالب مؤقتاً لإنشاء شهادة القيد
            # Store the student data temporarily for registration certificate generation
            self.student_data = field_values
            
            # Emit signal with student data instead of closing dialog
            # This allows the dialog to stay open for editing
            student_info = self.get_student_data()
            if student_info:
                self.print_requested.emit(student_info)
                
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"حدث خطأ أثناء إعداد بيانات الطالب: {str(e)}")
    
    def get_student_data(self):
        """
        إرجاع بيانات الطالب المؤقتة ككائن بسيط يحاكي كائن قاعدة البيانات
        Return the temporary student data as a simple object to mimic database object
        """
        if hasattr(self, 'student_data'):
            # إضافة معرف مؤقت لإنشاء الشهادة
            # Add a temporary ID for certificate generation
            data_with_id = self.student_data.copy()
            data_with_id['id'] = 'REG-TEMP'  # Temporary ID for registration
            
            # إنشاء كائن بسيط بخصائص من القاموس
            # Create a simple object with attributes from the dictionary
            # Using a simple class instead of namedtuple so it's mutable
            class StudentInfo:
                def __init__(self, **kwargs):
                    for key, value in kwargs.items():
                        setattr(self, key, value)
            
            return StudentInfo(**data_with_id)
        return None
