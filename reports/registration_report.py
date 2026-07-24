import arabic_reshaper
from bidi import get_display
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from datetime import datetime

from reports.pdf_utils import format_cell_content_arabic, wrap_long_lines, doc_title_style
from config import TOP_MARGIN, BOTTOM_MARGIN, FOOTER_BOTTOM_MARGIN, FOOTER_LEFT_MARGIN, COMPANY_NAME_HEADER_REPORT_VISIBLE
from controllers.settings_manager import settings_manager
page_width, page_height = A4
margin = 20 * mm
content_width = page_width - 2*margin

class PageNumCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

        # Get footer margin settings
        self._footer_bottom_margin = settings_manager.get_setting(
            "report", "footer_bottom_margin_mm", FOOTER_BOTTOM_MARGIN) * mm
        self._footer_left_margin = settings_manager.get_setting(
            "report", "footer_left_margin_mm", FOOTER_LEFT_MARGIN) * mm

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
        self.setFont("ARIAL", 10)
        current_datetime = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        footer = format_cell_content_arabic(f"{self._footer_text} {current_datetime}")
        # Use the configurable footer margins
        self.drawString(self._footer_left_margin, self._footer_bottom_margin, footer)

def px_to_pt(px):
    return px * 72 / 96  # Convert pixels to points (assuming 96 DPI)



def create_registration_report(
    progress_callback, status_callback,
    output_filename,
    school_name,
    report_data,
    report_date,
    footer_text,
    background_image=None,
    top_margin=70,
    bottom_margin=None  # Add bottom margin parameter
):
    status_callback("Initializing document...")
    progress_callback(0)
    # Get top margin from settings if not provided
    if top_margin is None:
        top_margin_mm = settings_manager.get_setting("report", "top_margin_mm", TOP_MARGIN)
        top_margin = top_margin_mm * mm
    
    # Get bottom margin from settings if not provided
    if bottom_margin is None:
        bottom_margin_mm = settings_manager.get_setting("report", "bottom_margin_mm", BOTTOM_MARGIN)
        bottom_margin = bottom_margin_mm * mm
    
    # Register Arabic font
    pdfmetrics.registerFont(TTFont('ARIAL', 'resources/ARIAL.ttf'))
    pdfmetrics.registerFont(TTFont('ARIALBOLD1', 'resources/ARIALBOLD1.ttf'))

    doc = SimpleDocTemplate(output_filename, pagesize=A4,
                        rightMargin=margin, leftMargin=margin,
                        topMargin=top_margin, bottomMargin=bottom_margin)
    
    story = []

    # Styles
    styles = getSampleStyleSheet()
    to_whom_style = ParagraphStyle(
        'ArabicHeading2',
        parent=styles['Heading2'],
        fontName='ARIAL',
        alignment=TA_RIGHT,
        fontSize=14,
        leading=16
    )

    normal_style = ParagraphStyle(
        'ArabicNormal',
        parent=styles['Normal'],
        fontName='ARIAL',
        alignment=TA_CENTER,
        fontSize=14,
        leading=16
    )
    heading_style = ParagraphStyle(
        'ArabicHeading',
        parent=styles['Heading1'],
        fontName='ARIAL',
        alignment=TA_CENTER,
        fontSize=16,
        leading=20
    )
    right_notes_style = ParagraphStyle(
        'ArabicNotes',
        parent=styles['Normal'],
        fontName='ARIAL',
        alignment=2,  # Right alignment
        fontSize=12,
        leading=16,
        rightIndent=10 
    )
    
    status_callback("Adding reg book details...")
    progress_callback(20)

    story.append(Spacer(1, 1*mm))

    # Book details table
    book_details_data = [
        [
            format_cell_content_arabic(f"التاريخ: {str(report_date)}"),
            "",
        ],
    ]
    book_details_table = Table(book_details_data, colWidths=[content_width*0.23, content_width*0.77])
    book_details_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'ARIAL'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
    ]))
    story.append(book_details_table)

    story.append(Spacer(1, 77.5*mm))

    status_callback("Adding book details...")
    progress_callback(60)

    # Get registration type from report_data, default to "ضمن" if not provided
    registration_type = getattr(report_data, 'registration_type', 'ضمن')
    name_text = f"بأن الطالب: {report_data.full_name}  {registration_type} الطلاب النظاميين والمسجلين "

    story.append(Paragraph(format_cell_content_arabic(name_text), normal_style))
    
    story.append(Spacer(1, 2.77 * mm))


    class_year_text = f"لدينا بالصف: {report_data.class_name}  في العام الدراسي: {report_data.academic_year}"

    story.append(Paragraph(format_cell_content_arabic(class_year_text), normal_style))
    story.append(Spacer(1, 2.77 * mm))

    # Add notes if "كان أحد" is selected and notes are provided
    kana_notes = getattr(report_data, 'kana_notes', '')
    if registration_type == 'كان أحد' and kana_notes:
        story.append(Spacer(1, 1 * mm))
        notes_text = f"({kana_notes})"
        story.append(Paragraph(format_cell_content_arabic(notes_text), normal_style))
    
    story.append(Spacer(1, 2.77 * mm))

        # Add principal name if present
    # Calculate spacers to position roughly at y=155 (approx 55mm from top)
    # Content starts at top_margin (~25mm) + book_details (~5mm) = ~30mm
    # Need ~25mm more to reach 55mm from top
    principal_name = getattr(report_data, 'principal_name', 'رامي شعبان')
    if principal_name:
        story.append(Spacer(1, 75*mm))
        
        # Style to position text at approx x=400 (relative to left margin)
        # Margin is 20mm (~57pt). 400 - 57 = 343pt indent
        principal_style = ParagraphStyle(
            'PrincipalStyle',
            parent=normal_style,
            alignment=0, # Left alignment (0=Left, 1=Center, 2=Right)
            leftIndent= 70 - len(principal_name),
            fontSize=12
        )
        story.append(Paragraph(format_cell_content_arabic(principal_name), principal_style))


    status_callback("Finalizing document...")
    progress_callback(80)

    def add_header_footer(canvas, doc):
        canvas.saveState()
        # Set Background of Pages
        if background_image:
            logo = Image(background_image, width=page_width, height=page_height)
            logo.drawOn(canvas, 0 , 0)
        
        canvas.restoreState()

    PageNumCanvas._footer_text = footer_text
    # Build the document
    doc.build(story, onFirstPage=add_header_footer, onLaterPages=add_header_footer, canvasmaker=PageNumCanvas)
    
    status_callback("Done!")
    progress_callback(100)