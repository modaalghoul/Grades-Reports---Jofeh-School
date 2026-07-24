import fitz  # PyMuPDF
from PyQt6.QtWidgets import QMainWindow, QPushButton, QVBoxLayout, QWidget, QLabel
from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QPainter, QImage, QPageSize, QPageLayout
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog

from controllers.task_manager import task_manager

class PdfPrinter(QMainWindow):
    def __init__(self, pdf_path):
        super().__init__()
        self.initUI()
        self.current_task_id = None
        self.pdf_path = pdf_path

    def initUI(self):
        self.setWindowTitle('PDF Printer')
        self.setGeometry(100, 100, 300, 150)

        layout = QVBoxLayout()

        self.print_button = QPushButton('Print PDF')
        self.print_button.clicked.connect(self.printPDF)
        self.print_button.setEnabled(True)
        layout.addWidget(self.print_button)

        self.status_label = QLabel('Ready')
        layout.addWidget(self.status_label)

        self.progress_label = QLabel('')
        layout.addWidget(self.progress_label)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def printPDF(self):
        if self.pdf_path:
            self.current_task_id = task_manager.run_task(
                self.print_task,
                self.pdf_path,
                on_result=self.onPrintResult,
                on_finished=self.onPrintFinished,
                on_error=self.onPrintError,
                on_progress=self.updateProgress,
                on_status=self.updateStatus
            )
            self.print_button.setEnabled(False)
            self.status_label.setText('Printing...')

    def print_task(self, pdf_path, progress_callback, status_callback):
        doc = fitz.open(pdf_path)
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        
        # Set paper size explicitly to A4
        printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        
        # Support for detecting and setting landscape orientation
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            page_rect = page.rect
            
            # Check if width is greater than height (landscape orientation)
            if page_rect.width > page_rect.height:
                printer.setPageOrientation(QPageLayout.Orientation.Landscape)
                status_callback(f"Detected landscape orientation on page {page_num + 1}")
                break
            else:
                printer.setPageOrientation(QPageLayout.Orientation.Portrait)
        
        print_dialog = QPrintDialog(printer)

        if print_dialog.exec() == QPrintDialog.DialogCode.Accepted:
            painter = QPainter()
            painter.begin(printer)

            for page_num in range(len(doc)):
                if page_num > 0:
                    printer.newPage()

                page = doc.load_page(page_num)
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # Increase resolution
                img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888)

                rect = QRectF(0, 0, printer.width(), printer.height())
                painter.drawImage(rect, img)

                progress_callback(int((page_num + 1) / len(doc) * 100))
                status_callback(f"Printing page {page_num + 1} of {len(doc)}")

            painter.end()
            doc.close()

        return f"Printing Job sent successfully"

    def onPrintResult(self, result):
        print(result)

    def onPrintFinished(self):
        self.print_button.setEnabled(True)
        self.status_label.setText('Printing job completed')
        self.progress_label.setText('')
        self.current_task_id = None

    def onPrintError(self, error):
        print(f"An error occurred: {error}")
        self.status_label.setText('Printing job failed')
        self.print_button.setEnabled(True)
        self.current_task_id = None

    def updateProgress(self, value):
        self.progress_label.setText(f'Progress: {value}%')

    def updateStatus(self, status):
        self.status_label.setText(status)