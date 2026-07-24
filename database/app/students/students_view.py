from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QTableView, QLineEdit, QHeaderView, QMessageBox, QHBoxLayout
from PyQt6.QtSql import QSqlDatabase, QSqlTableModel,QSqlQuery
from PyQt6.QtCore import QModelIndex, QObject, Qt, QSortFilterProxyModel, QDateTime
from PyQt6.QtGui import QIcon
from sqlalchemy.exc import IntegrityError

from app.common.button_delegate import ButtonDelegate
from app.common.custom_model import CustomSqlModel
from app.common.progress_dialog import ProgressDialog
from app.common.column_search_widget import ColumnSearchWidget
from app.students.add_student_dialog import AddStudentDialog
from app.students.add_registration_dialog import AddRegistrationDialog
from app.students.edit_student_dialog import EditStudentDialog
from config import SCHOOL_NAME, LOGO_PATH, SCHOOL_NAME_WITH_APP_NAME
from reports.certificate_report import create_certificate_report
from reports.certificate_report_with_finance import create_certificate_report_with_finance
from reports.registration_report import create_registration_report
from reports.report_dialog import PdfReportDialog
from reports.generate_report_landscape import create_document

from controllers.data_manager import data_manager, notifier
from controllers.task_manager import task_manager
from reports.report_window import PdfPreviewWindow

import datetime


# Constants
REPORT_TITLE = "تقرير الطلاب"
TEMP_PDF_PATH = "temp/students_report_temp.pdf"
TEMP_CER_PDF_PATH = "temp/certificate_report_temp.pdf"
BACKGROUND_IMG_PATH = "resources/bg_new.jpeg"
BACKGROUND_IMG_PATH_SIXTH = "resources/bg_new2.jpeg"
BACK_IMG_PATH_WITH_FINANCE_WITH_COMPUTER = "resources/bg_fin_comp.jpeg"
BACK_IMG_PATH_WITHOUT_FINANCE_WITH_COMPUTER = "resources/bg_no_fin_comp.jpeg"
BACK_IMG_PATH_WITHOUT_FINANCE_WITHOUT_COMPUTER = "resources/bg_no_fin_no_comp.jpeg"
REG_IMG_PATH = "resources/reg.jpg"
TEMP_REG_PDF_PATH = "temp/registration_report_temp.pdf"



class StudentsTableView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        notifier.data_changed.connect(self.on_data_changed)

        # Initialize the layout
        self.students_layout = QVBoxLayout(self)

        # Create and connect the "Add New Student" button
        self.add_student_button = QPushButton("طباعة شهادة لطالب جديد")
        self.add_student_button.clicked.connect(self.open_add_student_dialog)
        self.students_layout.addWidget(self.add_student_button)
        
        # Create and connect the "Add Registration" button
        self.add_registration_button = QPushButton("طباعة شهادة قيد لطالب جديد")
        self.add_registration_button.clicked.connect(self.open_add_registration_dialog)
        self.students_layout.addWidget(self.add_registration_button)
        
        # Create a layout for search box and toggle button
        search_layout = QHBoxLayout()
        
        # Create the search box
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("البحث عن الطلاب")
        self.search_box.setClearButtonEnabled(True)
        self.search_box.textChanged.connect(self.search_items)
        search_layout.addWidget(self.search_box)
        
        # Create toggle button for advanced search
        self.toggle_advanced_search_button = QPushButton("خيارات البحث المتقدمة")
        self.toggle_advanced_search_button.setCheckable(True)
        self.toggle_advanced_search_button.clicked.connect(self.toggle_advanced_search)

        search_layout.addWidget(self.toggle_advanced_search_button)
        
        # Add the search layout to the main layout
        self.students_layout.addLayout(search_layout)

        # Print Preview All Students button
        self.print_preview_all_button = QPushButton("تقرير كافة الطلاب")
        self.print_preview_all_button.clicked.connect(lambda: self.open_report(searched=False))
        self.print_preview_all_button.setDisabled(True)
        self.students_layout.addWidget(self.print_preview_all_button)


        # Print Preview Searched Students button
        self.print_preview_searched_button = QPushButton("تقرير الطلاب في البحث")
        self.print_preview_searched_button.clicked.connect(lambda: self.open_report(searched=True))
        self.print_preview_searched_button.setDisabled(True)
        self.students_layout.addWidget(self.print_preview_searched_button)

        # Define header data and searchable columns
        self.header_data = {
            'academic_year': 'السنة الدراسية',
            'full_name': 'اسم الطالب',
            'class_name': 'الصف',
            'section': 'الشعبة',
            'average': 'المعدل',
            'result': 'النتيجة',
            'nationality': 'الجنسية',
            'place_of_birth': 'مكان الولادة',
        }
        self.searchable_columns = ['full_name', 'academic_year', 'class_name', 'section','nationality','place_of_birth']
        
        # Add column search widget
        self.column_search_widget = ColumnSearchWidget(
            self.header_data, 
            self.searchable_columns,
            self
        )
        self.column_search_widget.searchColumnsChanged.connect(self.on_search_columns_changed)
        self.students_layout.addWidget(self.column_search_widget)
        
        # Hide the column search widget initially
        self.column_search_widget.setVisible(False)

        # Create the item view table
        self.students_table_view = QTableView()
        self.students_table_view.setAlternatingRowColors(True)
        
        self.setup_item_model()
        self.students_layout.addWidget(self.students_table_view)
        
        # Apply permissions after setting up the model
        self.apply_user_permissions()

        # Set the layout for this widget
        self.setLayout(self.students_layout)

    def open_add_student_dialog(self):
        dialog = AddStudentDialog(self)
        # Connect the dialog's print signal to generate certificate
        dialog.print_requested.connect(lambda student_info: self.generate_certificate_pdf_add_student(
            output_filename=TEMP_CER_PDF_PATH, 
            student_info=student_info
        ))
        # Show dialog non-modally so it stays open
        dialog.show()
    
    def open_add_registration_dialog(self):
        """طباعة شهادة قيد لطالب جديد بدون حفظ في قاعدة البيانات"""
        dialog = AddRegistrationDialog(self)
        # Connect the dialog's print signal to generate registration certificate
        dialog.print_requested.connect(lambda student_info: self.generate_registration_pdf(
            output_filename=TEMP_REG_PDF_PATH, 
            student_info=student_info
        ))
        # Show dialog non-modally so it stays open
        dialog.show()

    def setup_item_model(self):
        self.student_model = CustomSqlModel(header_data=self.header_data)
        self.student_model.setTable('student_info')

        # Set which columns can be searched
        self.student_model.setSearchableColumns(self.searchable_columns)
        
        self.student_model.select()

        # Add action buttons
        buttons = [
            {'name': 'preview', 'label': 'معاينة'},
            {'name': 'reg', 'label': 'اثبات'}
        ]
        self.student_model.setButtons(buttons)
        
        self.students_table_view.setModel(self.student_model)

        delegate = ButtonDelegate(self.students_table_view)
        self.students_table_view.setItemDelegateForColumn(self.student_model.columnCount() - 1, delegate)

        self.students_table_view.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        # Enable sorting in the view, but don't set an initial sort column
        # This allows the database-side sorting to take effect
        self.students_table_view.setSortingEnabled(True)

        # Set fixed width for action column
        self.students_table_view.horizontalHeader().setSectionResizeMode(self.student_model.columnCount() - 1, 
            QHeaderView.ResizeMode.Interactive
        )
        self.students_table_view.setColumnWidth(self.student_model.columnCount() - 1, 150)  # Adjust width as needed

        self.students_table_view.setEditTriggers(QTableView.EditTrigger.NoEditTriggers)  # Make table read-only
        
        # Set fixed width for fifth column
        self.students_table_view.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Interactive)

        # Get column indices by field names
        full_name_col = self.student_model.fieldIndex('full_name')
        result_col = self.student_model.fieldIndex('result')
        nationality_col = self.student_model.fieldIndex('nationality')
        class_name_col = self.student_model.fieldIndex('class_name')
        section_col = self.student_model.fieldIndex('section')

        # Set fixed widths using column names
        self.students_table_view.horizontalHeader().setSectionResizeMode(full_name_col, QHeaderView.ResizeMode.Interactive)
        self.students_table_view.setColumnWidth(full_name_col, 250)  # Column for full name

        self.students_table_view.horizontalHeader().setSectionResizeMode(result_col, QHeaderView.ResizeMode.Interactive)
        self.students_table_view.setColumnWidth(result_col, 300)  # Column for result

        self.students_table_view.horizontalHeader().setSectionResizeMode(nationality_col, QHeaderView.ResizeMode.Interactive)
        self.students_table_view.setColumnWidth(nationality_col, 70)  # Column for nationality

        self.students_table_view.horizontalHeader().setSectionResizeMode(class_name_col, QHeaderView.ResizeMode.Interactive)
        self.students_table_view.setColumnWidth(class_name_col, 70)  # Column for class name

        self.students_table_view.horizontalHeader().setSectionResizeMode(section_col, QHeaderView.ResizeMode.Interactive)
        self.students_table_view.setColumnWidth(section_col, 70)  # Column for section

        self.student_model.buttonClicked.connect(self.onButtonClicked)

        # Columns to hide
        cols_to_hide = [
                'id',
                'place_of_birth',
                'date_of_birth_day',
                'date_of_birth_month',
                'date_of_birth_year',
                'islamic_max',
                'islamic_edu_sem1',
                'islamic_edu_sem2',
                'islamic_edu_avg',
                'arabic_max',
                'arabic_lang_sem1',
                'arabic_lang_sem2',
                'arabic_lang_avg',
                'english_max',
                'english_lang_sem1',
                'english_lang_sem2',
                'english_lang_avg',
                'math_max',
                'math_sem1',
                'math_sem2',
                'math_avg',
                'social_studies_max',
                'social_studies_sem1',
                'social_studies_sem2',
                'social_studies_avg',
                'science_max',
                'science_sem1',
                'science_sem2',
                'science_avg',
                'art_max',
                'art_sem1',
                'art_sem2',
                'art_avg',
                'sports_max',
                'sports_sem1',
                'sports_sem2',
                'sports_avg',
                'craft_max',
                'craft_sem1',
                'craft_sem2',
                'craft_avg',
                'computer_max',
                'computer_sem1',
                'computer_sem2',
                'computer_avg',
                'discipline',
                'absence_days',
                'total_year_days',
                'teacher_sem1',
                'principal_sem1',
                'sem1_date',
                'teacher_sem2',
                'principal_sem2',
                'sem2_date',
                'teacher_notes',
                'repeat_date',
                'next_year_start_date',
                'next_academic_year',
                'total',
                'finance_sem1',
                'finance_sem2',
                'finance_avg',
                'finance_max',
        ]
        for col in cols_to_hide:
            logical_index = self.student_model.fieldIndex(col)
            self.students_table_view.setColumnHidden(logical_index, True)

    def apply_user_permissions(self):
        """Apply permissions to UI elements - no restrictions"""
        pass

    def onButtonClicked(self, button_name, item_id):
        if button_name == 'preview':
            self.print_preview_student_certificate(item_id)
        elif button_name == 'reg':
            self.print_preview_student_registration(item_id)
        elif button_name == 'delete':
            self.delete_item(item_id)

    def print_preview_student_certificate(self, student_id):
        student_info = data_manager.get_student_info(student_id)
        
        if student_info:
            self.generate_certificate_pdf(output_filename=TEMP_CER_PDF_PATH, student_info=student_info)
        else:
            QMessageBox.critical(self, "Error", f"Certificate with ID: {student_id} Not found")

    def print_preview_student_registration(self, student_id):
        student_info = data_manager.get_student_info(student_id)
        
        if student_info:
            self.generate_registration_pdf(output_filename=TEMP_REG_PDF_PATH, student_info=student_info)
        else:
            QMessageBox.critical(self, "Error", f"Certificate with ID: {student_id} Not found")

    def generate_registration_pdf(self, output_filename, student_info):
        self.progress_dialog = ProgressDialog(self, "Generating PDF")
        self.progress_dialog.show()

        task_manager.run_task(
            create_registration_report,
            output_filename=output_filename,
            school_name=SCHOOL_NAME,
            report_data=student_info,
            report_date=str(datetime.datetime.now().date()),
            footer_text=f"{SCHOOL_NAME_WITH_APP_NAME} - شهادة قيد رقم {student_info.id} - " if student_info.id != "REG-TEMP" else f"{SCHOOL_NAME_WITH_APP_NAME} - شهادة قيد",
            background_image=REG_IMG_PATH,
            on_result=lambda: self.on_reg_pdf_generated(f"{SCHOOL_NAME_WITH_APP_NAME} - شهادة  قيد رقم {student_info.id}" if student_info.id != "REG-TEMP" else f"{SCHOOL_NAME_WITH_APP_NAME} - شهادة قيد"),
            on_progress=self.progress_dialog.set_progress,
            on_status=self.progress_dialog.set_status,
            on_error=self.on_cer_pdf_error,
            on_finished=self.progress_dialog.close
        )


    # for students in the database records
    def generate_certificate_pdf(self, output_filename, student_info):
        self.progress_dialog = ProgressDialog(self, "Generating PDF")
        self.progress_dialog.show()

        # Existing logic for database records
        if student_info.academic_year == "2016/2015":
            if "بع" in student_info.class_name:
                background_image = BACK_IMG_PATH_WITH_FINANCE_WITH_COMPUTER
            elif "مس" in student_info.class_name or "دس" in student_info.class_name:
                background_image = BACK_IMG_PATH_WITHOUT_FINANCE_WITHOUT_COMPUTER
            else:
                background_image = BACK_IMG_PATH_WITHOUT_FINANCE_WITH_COMPUTER
                student_info.finance_sem1 = ""
                student_info.finance_sem2 = ""
                student_info.finance_avg = ""
        else:
            background_image = BACKGROUND_IMG_PATH_SIXTH if "دس" in student_info.class_name or "مس" in student_info.class_name  else BACKGROUND_IMG_PATH


        task_manager.run_task(
            create_certificate_report_with_finance if student_info.academic_year == "2016/2015" else create_certificate_report,
            output_filename=output_filename,
            school_name=SCHOOL_NAME,
            report_id=student_info.id,
            report_data=student_info,
            report_date=str(datetime.datetime.now()),
            student_name=student_info.full_name,
            report_details=student_info.result or "",
            footer_text=f"{SCHOOL_NAME_WITH_APP_NAME} - شهادة رقم {student_info.id} - " if student_info.id != "TEMP" else f"{SCHOOL_NAME_WITH_APP_NAME} - ",
            background_image=background_image,
            on_result=lambda: self.on_cer_pdf_generated(f"{SCHOOL_NAME_WITH_APP_NAME} - شهادة رقم {student_info.id}"),
            on_progress=self.progress_dialog.set_progress,
            on_status=self.progress_dialog.set_status,
            on_error=self.on_cer_pdf_error,
            on_finished=self.progress_dialog.close
        )


    # for students data from AddStudentDialog   
    def generate_certificate_pdf_add_student(self, output_filename, student_info):
        self.progress_dialog = ProgressDialog(self, "Generating PDF")
        self.progress_dialog.show()

        # Check if student_info is from AddStudentDialog (temporary data)
        if hasattr(student_info, 'id') and student_info.id == 'TEMP':
            # For temporary data from AddStudentDialog, use same logic as database
            class_name = getattr(student_info, 'class_name', '')
            academic_year = getattr(student_info, 'academic_year', '')
            computer_max = getattr(student_info, 'computer_max', '')
            computer_sem1 = getattr(student_info, 'computer_sem1', '')
            computer_sem2 = getattr(student_info, 'computer_sem2', '')
            computer_avg = getattr(student_info, 'computer_avg', '')
            finance_max = getattr(student_info, 'finance_max', '')
            finance_sem1 = getattr(student_info, 'finance_sem1', '')
            finance_sem2 = getattr(student_info, 'finance_sem2', '')
            finance_avg = getattr(student_info, 'finance_avg', '')

            has_computer_grade = computer_max and computer_sem1 and computer_sem2 and computer_avg
            has_finance_grade = finance_max and finance_sem1 and finance_sem2 and finance_avg
            
            if has_finance_grade and has_computer_grade:
                background_image = BACK_IMG_PATH_WITH_FINANCE_WITH_COMPUTER
            elif not has_finance_grade and has_computer_grade:
                background_image = BACK_IMG_PATH_WITHOUT_FINANCE_WITH_COMPUTER
            elif not has_finance_grade and not has_computer_grade:
                background_image = BACK_IMG_PATH_WITHOUT_FINANCE_WITHOUT_COMPUTER
            else:
                background_image = BACKGROUND_IMG_PATH
                

        task_manager.run_task(
            create_certificate_report_with_finance,
            output_filename=output_filename,
            school_name=SCHOOL_NAME,
            report_id=student_info.id,
            report_data=student_info,
            report_date=str(datetime.datetime.now()),
            student_name=student_info.full_name,
            report_details=student_info.result or "",
            footer_text=f"{SCHOOL_NAME_WITH_APP_NAME} - شهادة رقم {student_info.id} - " if student_info.id != "TEMP" else f"{SCHOOL_NAME_WITH_APP_NAME} - ",
            background_image=background_image,
            on_result=lambda: self.on_cer_pdf_generated(f"{SCHOOL_NAME_WITH_APP_NAME} - شهادة رقم {student_info.id}"),
            on_progress=self.progress_dialog.set_progress,
            on_status=self.progress_dialog.set_status,
            on_error=self.on_cer_pdf_error,
            on_finished=self.progress_dialog.close
        )

    def on_cer_pdf_generated(self, result):
        pdf_window = PdfPreviewWindow(self, pdf_path=TEMP_CER_PDF_PATH, report_name=result)
        pdf_window.show()

    def on_reg_pdf_generated(self, result):
        pdf_window = PdfPreviewWindow(self, pdf_path=TEMP_REG_PDF_PATH, report_name=result)
        pdf_window.show()

    def on_cer_pdf_error(self, error_tuple):
        exctype, value, traceback_str = error_tuple
        QMessageBox.critical(self, "Error", f"Failed to generate PDF: {value}")


    def edit_student(self, item_id):
        dialog = EditStudentDialog(item_id, self)
        dialog.exec()

    def delete_item(self, item_id):
        
        # Get the item details to display the name in confirmation
        item = data_manager.get_student_info(item_id)
        if not item:
            QMessageBox.warning(self, "خطأ", "لم يتم العثور على الطالب")
            return
            
        confirm = QMessageBox.question(
            self,
            " تأكيد الحذف",
            f" هل انت متأكد من حذف الطالب: {item.name}؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                if data_manager.delete_item(item_id):
                    QMessageBox.information(self, " نجحت العملية", f" تم حذف الصنف {item.name} بنجاح")
                else:
                    QMessageBox.warning(self, "خطأ", " حدث خطأ اثناء حذف الصنف")
            except IntegrityError:
                error_message = (
                    f" لا يمكن حذف الطالب {item.name} لانه مرتبط بفواتير او سجلات اخرى\n"
                    " لحذف هذا الطالب يجب اولا حذف جميع الروابط المرتبطة بجداول اخرى"
                )
                QMessageBox.critical(self, " خطأ في الحذف", error_message)
            except Exception as e:
                error_message = f"حدث خطأ غير متوقع اثناء حذف الطالب {item.name}:\n\n{str(e)}"
                QMessageBox.critical(self, "خطأ", error_message)

    def toggle_advanced_search(self):
        """Toggle the visibility of the advanced search widget."""
        is_visible = self.column_search_widget.isVisible()
        self.column_search_widget.setVisible(not is_visible)
        
        # Update button text based on visibility
        if not is_visible:
            self.toggle_advanced_search_button.setText("إخفاء خيارات البحث المتقدمة")
        else:
            self.toggle_advanced_search_button.setText("خيارات البحث المتقدمة")

    def search_items(self):
        search_term = self.search_box.text().strip()
        # Get the currently selected columns for searching
        selected_columns = self.column_search_widget.get_selected_columns()
        
        # Make sure we have at least one column selected
        if not selected_columns:
            # If no columns are selected, use the default searchable columns
            selected_columns = self.searchable_columns
            
        # Update the model's searchable columns
        self.student_model.setSearchableColumns(selected_columns)
        # Apply the filter
        self.student_model.filter(search_term)

    def on_search_columns_changed(self, selected_columns):
        """Handle changes to the selected search columns."""
        # Update the model's searchable columns
        self.student_model.setSearchableColumns(selected_columns)
        # Re-apply the current search term with the new column selection
        self.search_items()

    def on_data_changed(self, changed_entity):
        if changed_entity in ["students"]:  # Refresh for both item and customer changes
            self.refresh_table()

    def refresh_table(self):
        self.student_model.select()
        
        # Re-apply permissions when data changes
        # This ensures permission changes take effect immediately
        self.apply_user_permissions()

    def get_searched_table_data(self):
        model = self.students_table_view.model()
        rows = model.rowCount()
        
        # Use header_data for consistent structure
        headers = ['الرقم'] + list(self.header_data.values())
        
        data = []
        for row in range(rows):
            row_data = [str(row + 1)]  # Add counter as first column
            for col, field in enumerate(self.header_data.keys()):
                item = model.index(row, col).data()
                if field in ['cost_price', 'initial_price']:
                    row_data.append(f"{float(item):.3f}" if item else "0.000")
                elif field in ['stock_quantity']:
                    row_data.append(str(int(item)) if item else "0")
                else:
                    row_data.append(str(item) if item else "")
            data.append(row_data)
        
        return headers, data
    
    def get_table_data(self):
        items = data_manager.get_items()
        
        # Use header_data for consistent structure
        headers = ['الرقم'] + list(self.header_data.values())
        
        data = []
        for index, item in enumerate(items, start=1):
            row_data = [str(index)]  # Add counter as first column
            for field in self.header_data.keys():
                value = getattr(item, field)
                if field in ['cost_price', 'initial_price']:
                    row_data.append(f"{float(value):.3f}" if value is not None else "0.000")
                elif field in ['stock_quantity']:
                    row_data.append(str(int(value)) if value is not None else "0")
                else:
                    row_data.append(str(value) if value is not None else "")
            data.append(row_data)
        
        return headers, data

    def generate_pdf(self, output_filename, searched=False):
        if searched:
            headers, data = self.get_searched_table_data()
        else:
            headers, data = self.get_table_data()

        # Column widths optimized for:
        # counter, code, initial_price, cost_price, stock_quantity, name, id
        col_widths = [0.10, 0.10, 0.10, 0.10, 0.40, 0.10, 0.10]   # Total = 1.0
        
        col_alignments = ['RIGHT', 'RIGHT', 'RIGHT', 'RIGHT', 'RIGHT', 'RIGHT', 'RIGHT']
        
        # reverse the rows because of arabic data
        headers.reverse()
        for item in data:
            item.reverse()

        self.progress_dialog = ProgressDialog(self, " جاري انشاء التقرير")
        self.progress_dialog.show()

        task_manager.run_task(
            create_document,
            output_filename=output_filename,
            document_title=f"{REPORT_TITLE} - في البحث {self.search_box.text()}" if searched else f"{ REPORT_TITLE} الكلي",
            logo_path=LOGO_PATH,
            logo_size=(100, 50),
            company_name=SCHOOL_NAME,
            table_columns=headers,
            table_data=data,
            column_widths=col_widths,
            totals=None,
            footer_text=f"{SCHOOL_NAME_WITH_APP_NAME} - {REPORT_TITLE} - ",
            column_alignments=col_alignments,
            on_result=self.on_pdf_generated,
            on_error=self.on_pdf_error,
            on_finished=self.progress_dialog.close,
            on_progress=self.progress_dialog.set_progress,
            on_status=self.progress_dialog.set_status
        )

    def on_pdf_generated(self, result):
        pdf_window = PdfPreviewWindow(self, pdf_path=TEMP_PDF_PATH, report_name=f"{SCHOOL_NAME_WITH_APP_NAME} - {REPORT_TITLE} - ")
        pdf_window.show()

    def on_pdf_error(self, error_tuple):
        exctype, value, traceback_str = error_tuple
        QMessageBox.critical(self, "خطأ", f" خطأ في انشاء ملف PDF: {value}")

    def open_report(self, searched):
        try:
            self.generate_pdf(TEMP_PDF_PATH, searched)
        except Exception as e:
            pass
            QMessageBox.critical(self, "خطأ", f" خطأ في انشاء التقرير: {e}")
