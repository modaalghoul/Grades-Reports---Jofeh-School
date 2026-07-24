from PyQt6.QtWidgets import (QDialog, QLineEdit, QLabel, QPushButton, QMessageBox, QWidget, 
                             QScrollArea, QVBoxLayout)
from PyQt6.QtWidgets import QCheckBox
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QPixmap, QFont
import os

class AddStudentDialog(QDialog):
    # Signal emitted when user requests to print certificate
    print_requested = pyqtSignal(object)  # Emits student_info object
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("طباعة شهادة لطالب - نموذج مبسط")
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
        
        # تعيين صورة الخلفية (قالب الشهادة)
        # Set background image (certificate template)
        self.set_background_image("resources/bg_new -C.jpeg")
        
        # Set the container as the scroll area's widget
        scroll_area.setWidget(self.container)
        
        # Add scroll area to main layout
        main_layout.addWidget(scroll_area)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # قسم معلومات الطالب الأساسية (المنطقة العليا - بعد الرأسية)
        # Student Info Section (top area - after header)
        # ═══════════════════════════════════════════════════════════════════════════════
        y_offset = 270  # البداية بعد رأسية الشهادة
        
        # حقل اسم الطالب (الجهة اليمنى)
        # Name field (right side)
        self.full_name_input = self.create_field(468, y_offset, 180, "اسم الطالب")
        
        # حقل الجنسية (الجهة اليمنى، الصف الثاني)
        # Nationality field (right side, row 2)
        self.nationality_input = self.create_field(468, y_offset + 25, 180, "الجنسية")

        # حقل الشعبة (الجهة اليسرى)
        # Section field (left side)
        self.section_input = self.create_field(130, y_offset + 24, 180, "الشعبة")
        
        # حقل مكان الولادة (الجهة اليمنى، الصف الثالث)
        # Place of birth (right side, row 3)
        self.place_of_birth_input = self.create_field(468, y_offset + 50, 180, "مكان الولادة")

        # حقل تاريخ الولادة (الجهة اليمنى، الصف الرابع)
        # Date of birth (right side, row 4) - split into three fields
        date_birth_x = 468
        date_birth_y = y_offset + 75
        field_width_date = 55  # Width for each date field
        field_spacing = 5  # Spacing between fields
        
        self.date_of_birth_year_input = self.create_field(date_birth_x, date_birth_y, field_width_date, "سنة")
        self.date_of_birth_month_input = self.create_field(date_birth_x + field_width_date + field_spacing, date_birth_y, field_width_date, "شهر")
        self.date_of_birth_day_input = self.create_field(date_birth_x + 2 * (field_width_date + field_spacing), date_birth_y, field_width_date, "يوم")
        
        # السنة الدراسية والصف (بالقرب من الأعلى)
        # Academic year and class (near the top)
        self.academic_year_input = self.create_field(250, 247, 100, "السنة")
        self.class_name_input = self.create_field(282, 222, 100, "الصف")
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # قسم جدول الدرجات (المنطقة الوسطى)
        # Grades Table Section (middle area)
        # ═══════════════════════════════════════════════════════════════════════════════
        # البداية حوالي y=280 بناءً على المسافات في certificate_report
        # Starting around y=280 based on spacers in certificate_report
        grades_start_y = 444
        row_height = 24  # ارتفاع تقريبي لكل صف مادة
        field_height = 20
        
        # مواضع الأعمدة (من اليمين لليسار حسب التخطيط العربي)
        # Column positions (right to left as per Arabic layout)
        col_subject = 430  # اسم المادة (أقصى اليمين)
        col_max = 470      
        col_sem1 = 400     # الفصل الأول
        col_sem2 = 335     # الفصل الثاني
        col_avg = 265      # المعدل
        field_width = 50   # عرض حقل الدرجة
        
        # قائمة المواد الدراسية الأساسية
        # List of core subjects
        subjects = [
            ("الإسلامية", "islamic_edu"),
            ("العربية", "arabic_lang"),
            ("الإنجليزية", "english_lang"),
            ("الرياضيات", "math"),
            ("الاجتماعيات", "social_studies"),
            ("العلوم", "science"),
            ("الرياضة", "sports"),
            ("الفنية", "art"),
            ("موسيقى", "music"), # no need to implement
            ("الثقافة المالية", "finance"),
            ("المهنية", "craft"),
            (" الحاسوب", "computer"),
            
        ]
        
        # Mapping for special cases where max field name differs from base field name
        max_field_mapping = {
            "islamic_edu": "islamic",
            "arabic_lang": "arabic",
            "english_lang": "english"
        }
        
        # إنشاء حقول الدرجات لكل مادة
        # Create grade fields for each subject
        for idx, (subject_name, field_name) in enumerate(subjects):
            y_pos = grades_start_y + (idx * row_height)
            
            # العلامة او النهاية العظمى
            # Max
            max_field_name = max_field_mapping.get(field_name, field_name)
            subject = self.create_field(col_max, y_pos, field_width, f"{subject_name} عظمى", height=field_height)
            setattr(self, f"{max_field_name}_max_input", subject)

            # الفصل الأول
            # Semester 1
            sem1 = self.create_field(col_sem1, y_pos, field_width, f"{subject_name} ف1", height=field_height)
            setattr(self, f"{field_name}_sem1_input", sem1)
            
            # الفصل الثاني
            # Semester 2
            sem2 = self.create_field(col_sem2, y_pos, field_width, f"{subject_name} ف2", height=field_height)
            setattr(self, f"{field_name}_sem2_input", sem2)
            
            # المعدل
            # Average
            avg = self.create_field(col_avg, y_pos, field_width, f"{subject_name} معدل", height=field_height)
            setattr(self, f"{field_name}_avg_input", avg)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # زر ملء العلامات العظمى
        # Fill Max Button
        # ═══════════════════════════════════════════════════════════════════════════════
        self.fill_max_button = QPushButton("100", self.container)
        self.fill_max_button.setGeometry(500, 410, 20, 10)
        self.fill_max_button.setStyleSheet("""
            QPushButton {
                background-color: #1DA2DA;
                color: white;
                font-size: 9px;
                font-weight: bold;
                border-radius: 3px;
                border: none;
            }
            QPushButton:hover {
                background-color: #1890C0;
            }
        """)
        self.fill_max_button.clicked.connect(self.fill_max_fields)
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # قسم النتيجة والمعدل (تحت جدول الدرجات)
        # Result and Average section (below grades table)
        # ═══════════════════════════════════════════════════════════════════════════════
        result_y = 735
        
        # حقل النتيجة (نجح/راسب/مكمل)
        # Result field (pass/fail/incomplete)
        self.result_input = self.create_field(420, result_y, 200, "النتيجة")
        
        # حقل المعدل العام
        # Overall average field
        self.average_input = self.create_field(225, result_y, 40, "المعدل")
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # قسم الغياب والسلوك وملاحظات المعلم (المنطقة السفلى)
        # Absence and discipline section (lower area)
        # ═══════════════════════════════════════════════════════════════════════════════
        absence_y = result_y + 61
        
        # حقل أيام الغياب
        # Absence days field
        self.absence_days_input = self.create_field(517, absence_y, 60, "أيام الغياب")
        
        # حقل السلوك
        # teacher notes field
        self.teacher_notes_input = self.create_field(315, absence_y + 24, 270, "ملاحظات المعلم والسلوك")

        # عدد ايام الدوام الرسمي الكامل
        # Total year days field
        self.total_year_days_input = self.create_field(96, absence_y , 60, "أيام الدوام الكامل")

        # ═══════════════════════════════════════════════════════════════════════════════
        # قسم معلومات المعلم والمدير - الفصل الثاني
        # Teacher and Principal Section - Semester 2
        # ═══════════════════════════════════════════════════════════════════════════════
        teacher_section_y = absence_y + 50
        
        # معلم الفصل الثاني
        # Teacher semester 2
        self.teacher_sem2_input = self.create_field(468, teacher_section_y + 82, 180, "معلم الفصل الثاني")
        
        # مدير المدرسة - الفصل الثاني
        # Principal semester 2
        self.principal_sem2_input = self.create_field(130, teacher_section_y + 43, 180, "المدير - الفصل الثاني")
        
        # تاريخ الفصل الثاني
        # Semester 2 date
        self.sem2_date_input = self.create_field(130, teacher_section_y + 84, 180, "تاريخ اصدار الشهادة لأول مرة")
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # قسم معلومات الاكمال والسنة القادمة
        # Repeat and Next Year Information Section
        # ═══════════════════════════════════════════════════════════════════════════════
        repeat_section_y = teacher_section_y + 185
        
        # Checkbox to disable this section
        self.disable_repeat_info_checkbox = QCheckBox("إخفاء معلومات الاكمال والسنة القادمة", self.container)
        self.disable_repeat_info_checkbox.setGeometry(250, repeat_section_y , 200, 20)
        self.disable_repeat_info_checkbox.setStyleSheet("color: red;")
        self.disable_repeat_info_checkbox.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        
        # تاريخ الاكمال
        # Repeat date
        self.repeat_date_input = self.create_field(460, repeat_section_y, 90, "تاريخ الاكمال")
        
        # السنة الدراسية القادمة
        # Next academic year
        self.next_academic_year_input = self.create_field(468+60, repeat_section_y + 25, 70, "السنة الدراسية القادمة")
        
        # تاريخ بداية السنة القادمة
        # Next year start date
        self.next_year_start_date_input = self.create_field(468-60, repeat_section_y + 25, 90, "تاريخ بداية السنة القادمة")
        
        # ═══════════════════════════════════════════════════════════════════════════════
        # زر ذهادة (أسفل النافذة، خارج منطقة التمرير)
        # Print Button (at the bottom of dialog, outside scroll area)
        # ═══════════════════════════════════════════════════════════════════════════════
        self.print_button = QPushButton("معاينة الشهادة", self)
        self.print_button.setFixedHeight(40)
        self.print_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.print_button.clicked.connect(self.print_certificate)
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
    
    def create_field(self, x, y, width, placeholder, height=22):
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
        field.setGeometry(x, y, width, height)  # الارتفاع ثابت 22 بكسل - Fixed height of 22 pixels
        field.setPlaceholderText(placeholder)
        field.setStyleSheet("""
            QLineEdit {
                background-color: rgba(255, 255, 255, 180);
                border: 1px solid #cccccc;
                padding: 2px;
                font-size: 10px;
            }
            QLineEdit:focus {
                background-color: rgba(255, 255, 255, 230);
                border: 2px solid #4CAF50;
            }
        """)
        
        # تعيين الخط - Set font
        font = QFont()
        font.setPointSize(9)
        field.setFont(font)
        
        return field
    
    def fill_max_fields(self):
        """
        ملء جميع حقول العلامات العظمى بـ 100
        Fill all max grade fields with 100
        """
        max_fields = [
            'islamic_max_input',
            'arabic_max_input',
            'english_max_input',
            'math_max_input',
            'social_studies_max_input',
            'science_max_input',
            'sports_max_input',
            'art_max_input',
            'music_max_input',
            'finance_max_input',
            'craft_max_input',
            'computer_max_input'
        ]
        
        for field_name in max_fields:
            if hasattr(self, field_name):
                field = getattr(self, field_name)
                field.setText("100")
    
    def print_certificate(self):
        """
        جمع بيانات الطالب وطباعة الشهادة
        Collect student data and print certificate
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

            # التحقق من ملء الحقول المطلوبة - Check if required fields are filled
            if not field_values.get('full_name'):
                QMessageBox.warning(self, "تحذير", "الرجاء إدخال اسم الطالب على الأقل")
                return

            # إضافة قيم فارغة افتراضية للحقول غير الموجودة في النموذج المبسط
            # Add default empty values for fields not in the simplified form
            default_fields = [
                'section',
                'art_sem1', 'art_sem2', 'art_avg',
                'sports_sem1', 'sports_sem2', 'sports_avg',
                'craft_sem1', 'craft_sem2', 'craft_avg',
                'computer_sem1', 'computer_sem2', 'computer_avg',
                'finance_sem1', 'finance_sem2', 'finance_avg',
                'total',
                'teacher_sem1', 'principal_sem1', 'sem1_date',
                'islamic_max', 'arabic_max', 'english_max', 'math_max', 
                'social_studies_max', 'science_max'
            ]
            
            for field in default_fields:
                if field not in field_values:
                    field_values[field] = ""

            # Check if repeat info should be disabled
            if hasattr(self, 'disable_repeat_info_checkbox') and self.disable_repeat_info_checkbox.isChecked():
                field_values['repeat_date'] = ""
                field_values['next_academic_year'] = ""
                field_values['next_year_start_date'] = ""

            # حفظ بيانات الطالب مؤقتاً لإنشاء الشهادة
            # Store the student data temporarily for certificate generation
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
            # Add a temporary ID for certificate generation
            data_with_id = self.student_data.copy()
            data_with_id['id'] = 'TEMP'  # Temporary ID for non-database student
            
            # Create a simple object with attributes from the dictionary
            # Using a simple class instead of namedtuple so it's mutable
            class StudentInfo:
                def __init__(self, **kwargs):
                    for key, value in kwargs.items():
                        setattr(self, key, value)
            
            return StudentInfo(**data_with_id)
        return None
