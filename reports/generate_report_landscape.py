import arabic_reshaper
from bidi import get_display
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


from datetime import datetime

from reports.pdf_utils import format_cell_content_arabic

def px_to_pt(px):
    return px * 72 / 96  # Convert pixels to points (assuming 96 DPI)

class PageNumCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.setFont("Arabic", 9)
        current_datetime = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        footer = format_cell_content_arabic(f"{self._footer_text} {current_datetime} - الصفحة {self._pageNumber} من {page_count}")
        self.drawString(20*mm, 10*mm, footer)  # 20mm from the left edge, 10mm from the bottom

def create_document(
    progress_callback, status_callback,
    output_filename,
    document_title,
    logo_path,
    logo_size,
    company_name,
    table_columns,
    table_data,
    column_widths,
    totals=None,
    footer_text="",
    column_alignments=None,
):
    status_callback("Initializing document...")
    progress_callback(0)
    
    # Register Arabic font
    pdfmetrics.registerFont(TTFont('Arabic', 'resources/Arabic.ttf'))  # Replace with path to your Arabic font

    # Define the page size and margins
    landscape_A4 = landscape(A4)
    page_width, page_height = landscape_A4
    margin = 20 * mm  # 20mm margins
    content_width = page_width - 2*margin

    doc = SimpleDocTemplate(output_filename, pagesize=landscape_A4,  # Modify this line
                            rightMargin=margin, leftMargin=margin,
                            topMargin=margin + px_to_pt(logo_size[1]), bottomMargin=margin)
    story = []

    # Styles
    styles = getSampleStyleSheet()
    heading_style = ParagraphStyle(
        'ArabicHeading',
        parent=styles['Heading1'],
        fontName='Arabic',
        alignment=2  # 2 is right alignment
    )
    
    status_callback("Adding logo and title...")
    progress_callback(20)

    # Main document header
    header = Paragraph(format_cell_content_arabic(document_title), heading_style)
    story.append(header)
    story.append(Spacer(1, 5*mm))

    status_callback("Creating table...")
    progress_callback(40)
    # Prepare table data
    processed_table_columns = [format_cell_content_arabic(col) for col in table_columns]
    processed_table_data = [[format_cell_content_arabic(item) for item in row] for row in table_data]
    
    data = [processed_table_columns] + processed_table_data

    status_callback("Adding data to table...")
    progress_callback(60)
    # If totals are provided, add them to the table
    if totals:
        totals_row = [format_cell_content_arabic(item) for item in totals]
        data.append(totals_row)

    # Process column alignments
    if column_alignments is None:
        column_alignments = ['CENTER'] * len(table_columns)
    else:
        # Extend or truncate to match column count
        column_alignments = list(column_alignments)
        if len(column_alignments) < len(table_columns):
            column_alignments += ['CENTER'] * (len(table_columns) - len(column_alignments))
        else:
            column_alignments = column_alignments[:len(table_columns)]
        
    
    # Calculate column widths
    if column_widths:
        # Convert percentages to actual widths
        col_widths = [content_width * width for width in column_widths]
    else:
        # Default to equal widths if not specified
        col_widths = [content_width / len(table_columns)] * len(table_columns)
    
    # Create table
    table = Table(data, repeatRows=1, colWidths=col_widths)
    table_style = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        # ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Arabic'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('TOPPADDING', (0, 1), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 5),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]

    # Add per-column alignment
    for col_idx, align in enumerate(column_alignments):
        table_style.append(('ALIGN', (col_idx, 0), (col_idx, -1), align))
    
    if totals:
        table_style.extend([
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('FONTNAME', (0, -1), (-1, -1), 'Arabic'),
            ('TOPPADDING', (0, -1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, -1), (-1, -1), 6),
        ])
    
    table.setStyle(TableStyle(table_style))
    story.append(table)


    status_callback("Finalizing document...")
    progress_callback(80)
    # Header and Footer function
    def add_header_footer(canvas, doc):
        canvas.saveState()
        
        # Header with logo and text
        logo_width, logo_height = px_to_pt(logo_size[0]), px_to_pt(logo_size[1])
        logo = Image(logo_path, width=logo_width, height=logo_height)
        logo.drawOn(canvas, page_width - margin - logo_width, page_height - margin - logo_height)
        
        # Header text next to logo
        canvas.setFont('Arabic', 12)
        company_name_width = canvas.stringWidth(format_cell_content_arabic(company_name))
        canvas.drawString(page_width - margin - logo_width - company_name_width - 10, 
                          page_height - margin - logo_height + 10, 
                          format_cell_content_arabic(company_name))
        
        canvas.restoreState()

    status_callback("Saving document...")
    progress_callback(90)
    # Set footer text for PageNumCanvas
    PageNumCanvas._footer_text = footer_text
    
    # Build the document
    doc.build(story, onFirstPage=add_header_footer, onLaterPages=add_header_footer, canvasmaker=PageNumCanvas)
    
    status_callback("Done!")
    progress_callback(100)
