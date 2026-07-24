import shutil
from PyQt6.QtWidgets import (QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout, 
                             QWidget, QSlider, QLabel, QComboBox, QFileDialog, QMessageBox)
from PyQt6.QtCore import QUrl, Qt, QPointF, QSizeF, QSize, QDateTime, QFile, QIODevice, QTimer
from PyQt6.QtPdfWidgets import QPdfView
from PyQt6.QtPdf import QPdfDocument
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from PyQt6.QtGui import QPainter, QPageSize, QImage

from app.common.progress_dialog import ProgressDialog
from controllers.task_manager import task_manager
from reports.pdf_printer import PdfPrinter


class PdfPreviewWindow(QMainWindow):
    def __init__(self, parent=None, pdf_path="", report_name="report"):
        super().__init__(parent)
        self.pdf_path = pdf_path
        self.report_name = report_name
        self.initUI()

    def initUI(self):
        self.setWindowTitle(f"PDF معاينة {self.report_name}")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.resize(850, 760)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Create PDF viewer
        self.pdf_view = QPdfView(self)
        self.pdf_document = QPdfDocument(self)
        self.pdf_document.load(self.pdf_path)
        self.pdf_view.setDocument(self.pdf_document)
        self.pdf_view.setPageMode(QPdfView.PageMode.MultiPage)
        self.pdf_view.setPageSpacing(10)
        layout.addWidget(self.pdf_view)

        # Add zoom controls
        zoom_layout = QHBoxLayout()
        self.zoom_out_button = QPushButton("تصغير")
        self.zoom_out_button.clicked.connect(self.zoom_out)
        zoom_layout.addWidget(self.zoom_out_button)

        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(50, 200)
        self.zoom_slider.setValue(100)
        self.zoom_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.zoom_slider.setTickInterval(25)
        self.zoom_slider.valueChanged.connect(self.zoom_changed)
        zoom_layout.addWidget(self.zoom_slider)

        self.zoom_in_button = QPushButton("تكبير")
        self.zoom_in_button.clicked.connect(self.zoom_in)
        zoom_layout.addWidget(self.zoom_in_button)

        self.zoom_label = QLabel("100%")
        zoom_layout.addWidget(self.zoom_label)

        layout.addLayout(zoom_layout)

        # Add page mode selector
        mode_layout = QHBoxLayout()
        mode_label = QLabel("عرض الاوراق:")
        mode_layout.addWidget(mode_label)

        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["صفحة واحدة", "عدة صفحات"])
        self.mode_combo.setCurrentIndex(1)
        self.mode_combo.currentIndexChanged.connect(self.change_page_mode)
        mode_layout.addWidget(self.mode_combo)
        mode_layout.addStretch()

        layout.addLayout(mode_layout)

        # Create a horizontal layout for the buttons
        buttons_layout = QHBoxLayout()
        
        # Print button
        print_button = QPushButton("طباعة PDF")
        print_button.setStyleSheet("""
            QPushButton {
                background-color: #2F3337;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 5px 15px;
                font-size: 12px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #454D55;
            }
        """)
        print_button.setCursor(Qt.CursorShape.PointingHandCursor)
        print_button.clicked.connect(self.print_pdf)
        buttons_layout.addWidget(print_button)

        # Save button
        save_button = QPushButton("حفظ PDF")
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #FF5252;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 5px 15px;
                font-size: 12px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #FF6B6B;
            }
        """)
        save_button.setCursor(Qt.CursorShape.PointingHandCursor)
        save_button.clicked.connect(self.save_pdf)
        buttons_layout.addWidget(save_button)

        # Add buttons layout to main layout
        buttons_layout.addStretch()  # Push buttons to the center
        layout.addLayout(buttons_layout)

        # Add page navigation
        nav_layout = QHBoxLayout()
        self.prev_button = QPushButton("السابق")
        self.prev_button.clicked.connect(self.previous_page)
        nav_layout.addWidget(self.prev_button)

        self.page_label = QLabel()
        self.update_page_label()
        nav_layout.addWidget(self.page_label)

        self.next_button = QPushButton("التالي")
        self.next_button.clicked.connect(self.next_page)
        nav_layout.addWidget(self.next_button)

        layout.addLayout(nav_layout)

    # The rest of the methods remain the same as in your original code
    def zoom_out(self):
        current_zoom = self.zoom_slider.value()
        new_zoom = max(50, current_zoom - 25)
        self.zoom_slider.setValue(new_zoom) 

    def zoom_in(self):
        current_zoom = self.zoom_slider.value()
        new_zoom = min(200, current_zoom + 25)
        self.zoom_slider.setValue(new_zoom)

    def zoom_changed(self, value):
        zoom_factor = value / 100.0
        self.pdf_view.setZoomFactor(zoom_factor)
        self.zoom_label.setText(f"{value}%")

    def change_page_mode(self, index):
        if index == 0:
            self.pdf_view.setPageMode(QPdfView.PageMode.SinglePage)
        else:
            self.pdf_view.setPageMode(QPdfView.PageMode.MultiPage)

    def update_page_label(self):
        current_page = self.pdf_view.pageNavigator().currentPage() + 1
        total_pages = self.pdf_document.pageCount()
        self.page_label.setText(f"صفحة {current_page} من {total_pages}")

    def previous_page(self):
        navigator = self.pdf_view.pageNavigator()
        if navigator.currentPage() > 0:
            navigator.jump(navigator.currentPage() - 1, QPointF())
        self.update_page_label()

    def next_page(self):
        navigator = self.pdf_view.pageNavigator()
        if navigator.currentPage() < self.pdf_document.pageCount() - 1:
            navigator.jump(navigator.currentPage() + 1, QPointF())
        self.update_page_label()

    def save_pdf(self):
        # Generate the filename
        current_datetime = QDateTime.currentDateTime()
        filename = f"{self.report_name}_{current_datetime.toString('yyyy_MM_dd_HH_mm')}.pdf"

        # Open file dialog with the generated filename
        file_dialog = QFileDialog(self)
        file_dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        file_dialog.setNameFilter("PDF Files (*.pdf)")
        file_dialog.selectFile(filename)
        
        if file_dialog.exec() == QFileDialog.DialogCode.Accepted:
            save_path = file_dialog.selectedFiles()[0]
            try:
                shutil.copy2(self.pdf_path, save_path)
                QMessageBox.information(self, "تمت العملية بنجاح", f"PDF حفظ بنجاح الى {save_path}")
            except Exception as e:
                QMessageBox.critical(self, "خطأ", f"فشل حفظ PDF: {str(e)}")


    def print_pdf(self):
        if not self.pdf_path:
            QMessageBox.warning(self, "خطأ", " PDF لم يتم التحميل")
            return

        self.pdf_printer = PdfPrinter(self.pdf_path)
        self.pdf_printer.show()
