import shutil
from PyQt6.QtWidgets import (QApplication, QDialog, QPushButton, QVBoxLayout, QHBoxLayout, 
                             QWidget, QSlider, QLabel, QComboBox, QFileDialog, QMessageBox)
from PyQt6.QtCore import QUrl, Qt, QPointF, QSizeF, QSize, QDateTime, QFile, QIODevice
from PyQt6.QtPdfWidgets import QPdfView
from PyQt6.QtPdf import QPdfDocument
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from PyQt6.QtGui import QPainter, QPageSize, QImage

class PdfReportDialog(QDialog):
    def __init__(self, parent=None, pdf_path="", report_name = "report"):
        super().__init__(parent)
        self.pdf_path = pdf_path
        self.report_name = report_name
        self.initUI()

    def initUI(self):
        self.setWindowTitle("PDF Preview")
        self.resize(800, 600)
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowMinimizeButtonHint)

        layout = QVBoxLayout(self)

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
        self.zoom_out_button = QPushButton("-")
        self.zoom_out_button.clicked.connect(self.zoom_out)
        zoom_layout.addWidget(self.zoom_out_button)

        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(50, 200)
        self.zoom_slider.setValue(100)
        self.zoom_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.zoom_slider.setTickInterval(25)
        self.zoom_slider.valueChanged.connect(self.zoom_changed)
        zoom_layout.addWidget(self.zoom_slider)

        self.zoom_in_button = QPushButton("+")
        self.zoom_in_button.clicked.connect(self.zoom_in)
        zoom_layout.addWidget(self.zoom_in_button)

        self.zoom_label = QLabel("100%")
        zoom_layout.addWidget(self.zoom_label)

        layout.addLayout(zoom_layout)

        # Add page mode selector
        mode_layout = QHBoxLayout()
        mode_label = QLabel("Page Mode:")
        mode_layout.addWidget(mode_label)

        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Single Page", "Multi Page"])
        self.mode_combo.setCurrentIndex(1)
        self.mode_combo.currentIndexChanged.connect(self.change_page_mode)
        mode_layout.addWidget(self.mode_combo)

        layout.addLayout(mode_layout)

        # Add print button
        print_button = QPushButton("Print PDF")
        print_button.clicked.connect(self.print_pdf)
        layout.addWidget(print_button)

        print_button = QPushButton("Save PDF")
        print_button.clicked.connect(self.save_pdf)
        layout.addWidget(print_button)

        # Add page navigation
        nav_layout = QHBoxLayout()
        self.prev_button = QPushButton("Previous")
        self.prev_button.clicked.connect(self.previous_page)
        nav_layout.addWidget(self.prev_button)

        self.page_label = QLabel()
        self.update_page_label()
        nav_layout.addWidget(self.page_label)

        self.next_button = QPushButton("Next")
        self.next_button.clicked.connect(self.next_page)
        nav_layout.addWidget(self.next_button)

        layout.addLayout(nav_layout)

    # The rest of the methods remain the same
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
        self.page_label.setText(f"Page {current_page} of {total_pages}")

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

    def print_pdf(self):
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        
        dialog = QPrintDialog(printer, self)
        if dialog.exec() == QPrintDialog.DialogCode.Accepted:
            painter = QPainter()
            painter.begin(printer)
            
            for i in range(self.pdf_document.pageCount()):
                if i > 0:
                    printer.newPage()
                
                page_size_f = self.pdf_document.pagePointSize(i)
                page_size = QSize(int(page_size_f.width()), int(page_size_f.height()))
                
                scale_factor = printer.width() / page_size.width()
                
                page = self.pdf_document.render(i, QSize(printer.width(), printer.height()))
                
                scaled_page = page.scaled(printer.width(), printer.height(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                
                x = (printer.width() - scaled_page.width()) // 2
                y = (printer.height() - scaled_page.height()) // 2
                
                painter.drawImage(x, y, scaled_page)
            
            painter.end()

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
                QMessageBox.information(self, "Success", f"PDF saved successfully to {save_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save PDF: {str(e)}")
