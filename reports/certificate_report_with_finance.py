import arabic_reshaper
from bidi import get_display
from app.utils.tafqeet import Tafqit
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
margin = 18 * mm
content_width = page_width - 2*margin

tf = Tafqit()



# Reuse the PageNumCanvas, px_to_pt, and format_cell_content_arabic functions from the official book report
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



def create_certificate_report_with_finance(
    progress_callback, status_callback,
    output_filename,
    school_name,
    report_id,
    report_data,
    report_date,
    student_name,
    report_details,
    footer_text,
    background_image=None,
    top_margin=None,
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
    normal_style = ParagraphStyle(
        'ArabicNormal',
        parent=styles['Normal'],
        fontName='ARIAL',
        alignment=TA_RIGHT,
        fontSize=12,
    )
    heading_style = ParagraphStyle(
        'ArabicHeading',
        parent=styles['Heading1'],
        fontName='ARIALBOLD1',
        alignment=TA_CENTER,
        fontSize=12,
        leading=15
    )
    right_notes_style = ParagraphStyle(
        'ArabicNotes',
        parent=styles['Normal'],
        fontName='ARIAL',
        alignment=2,  # Right alignment
        fontSize=9,
        leading=15,
        rightIndent=10 
    )
    
    status_callback("Adding technical report details...")
    progress_callback(20)

    # Technical Report details
    if settings_manager.get_setting("report", "company_name_header_report_visible", COMPANY_NAME_HEADER_REPORT_VISIBLE):
        story.append(Paragraph(format_cell_content_arabic(school_name), doc_title_style))
        story.append(Spacer(1, 5*mm))

    header_lines = [
        "وكالة الأمم المتحدة لإغاثة وتشغيل اللاجئين",
        "الفلسطينيين في الشرق الأدنى",
        "دائرة التربية والتعليم",
        f"الصف {report_data.class_name}",
        f"النتيجة السنوية للعام الدراسي {report_data.academic_year}",
    ]
    header_text = "<br/>".join([format_cell_content_arabic(line) for line in header_lines])
    story.append(Paragraph(header_text, heading_style))
    # story.append(Spacer(1, 1*mm))

    # Report details table
    # Safely convert date parts to int if possible, else fallback to string
    def safe_int(val):
        try:
            return int(float(val))
        except (ValueError, TypeError):
            return str(val)

    report_details_data = [
        [
            Paragraph(format_cell_content_arabic(f"{school_name}"), ParagraphStyle(
                'ArabicBold',
                parent=normal_style,
                fontName='ARIALBOLD1',
                alignment=TA_CENTER,
                fontSize=12,
                leading=10
            )),
            format_cell_content_arabic(f"المدرسة:"),
            Paragraph(format_cell_content_arabic(f"{student_name}"), ParagraphStyle(
                'ArabicBold',
                parent=normal_style,
                fontName='ARIALBOLD1',
                alignment=TA_CENTER,
                fontSize=12,
                leading=10
            )),
            format_cell_content_arabic(f"الاسم: "),
        ],
        [
            Paragraph(format_cell_content_arabic(f"{report_data.section}"), ParagraphStyle(
                'ArabicBold',
                parent=normal_style,
                fontName='ARIALBOLD1',
                alignment=TA_CENTER,
                fontSize=12,
                leading=10
            )),
            format_cell_content_arabic(f"الشعبة:"),
            Paragraph(format_cell_content_arabic(f"{report_data.nationality}"), ParagraphStyle(
                'ArabicBold',
                parent=normal_style,
                fontName='ARIALBOLD1',
                alignment=TA_CENTER,
                fontSize=12,
                leading=10
            )),
            format_cell_content_arabic(f"الجنسية:"),
        ],
        [
            Paragraph(format_cell_content_arabic("لواء قصبة عمان"), ParagraphStyle(
                'ArabicBold',
                parent=normal_style,
                fontName='ARIALBOLD1',
                alignment=TA_CENTER,
                fontSize=12,
                leading=10
            )),
            format_cell_content_arabic(f"المدينة\القرية\المخيم:"),
            Paragraph(format_cell_content_arabic(f"{report_data.place_of_birth}"), ParagraphStyle(
                'ArabicBold',
                parent=normal_style,
                fontName='ARIALBOLD1',
                alignment=TA_CENTER,
                fontSize=12,
                leading=10
            )),
            format_cell_content_arabic(f"مكان الولادة:"),
        ],
        [
            Paragraph(format_cell_content_arabic("جنوب عمان"), ParagraphStyle(
                'ArabicBold',
                parent=normal_style,
                fontName='ARIALBOLD1',
                alignment=TA_CENTER,
                fontSize=12,
                leading=10
            )),
            format_cell_content_arabic(f"المنطقة التعليمية:"),
            Paragraph(format_cell_content_arabic(
                f"{safe_int(report_data.date_of_birth_year)}/"
                f"{safe_int(report_data.date_of_birth_month)}/"
                f"{safe_int(report_data.date_of_birth_day)}"
            ), ParagraphStyle(
                'ArabicBold',
                parent=normal_style,
                fontName='ARIALBOLD1',
                alignment=TA_CENTER,
                fontSize=12,
                leading=10
            )),
            Paragraph(format_cell_content_arabic(f"تاريخ الولادة:"), ParagraphStyle(
                'ArabicNormal',
                parent=normal_style,
                fontName='ARIAL',
                alignment=TA_RIGHT,
                fontSize=12,
            )),
        ],
    ]
    report_details_table = Table(report_details_data, colWidths=[content_width*0.35, content_width*0.15, content_width*0.37, content_width*0.13])
    report_details_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),    # First column: center
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),     # Second column: right
        ('ALIGN', (2, 0), (2, -1), 'CENTER'),    # Third column: center
        ('ALIGN', (3, 0), (3, -1), 'RIGHT'),     # Fourth column: right
        ('VALIGN', (0, 0), (0, -1), 'BOTTOM'),   # First column: vertical bottom
        ('VALIGN', (1, 0), (1, -1), 'BOTTOM'),   # Second column: vertical bottom
        ('VALIGN', (2, 0), (2, -1), 'BOTTOM'),   # Third column: vertical bottom
        ('VALIGN', (3, 0), (3, -1), 'BOTTOM'),   # Fourth column: vertical bottom
        ('FONTNAME', (0, 0), (-1, -1), 'ARIAL'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
    ]))
    story.append(report_details_table)
    story.append(Spacer(1, 21*mm))

    report_grades_table_data = [
        [format_cell_content_arabic(tf.convert(report_data.islamic_edu_avg)), safe_int(report_data.islamic_edu_avg), safe_int(report_data.islamic_edu_sem2), safe_int(report_data.islamic_edu_sem1), safe_int(report_data.islamic_max), format_cell_content_arabic("التربية الإسلامية")],
        [format_cell_content_arabic(tf.convert(report_data.arabic_lang_avg)), safe_int(report_data.arabic_lang_avg), safe_int(report_data.arabic_lang_sem2), safe_int(report_data.arabic_lang_sem1), safe_int(report_data.arabic_max), format_cell_content_arabic("اللغة العربية")],
        [format_cell_content_arabic(tf.convert(report_data.english_lang_avg)), safe_int(report_data.english_lang_avg), safe_int(report_data.english_lang_sem2), safe_int(report_data.english_lang_sem1), safe_int(report_data.english_max), format_cell_content_arabic("اللغة الإنجليزية")],
        [format_cell_content_arabic(tf.convert(report_data.math_avg)), safe_int(report_data.math_avg), safe_int(report_data.math_sem2), safe_int(report_data.math_sem1), safe_int(report_data.math_max), format_cell_content_arabic("الرياضيات")],
        [format_cell_content_arabic(tf.convert(report_data.social_studies_avg)), safe_int(report_data.social_studies_avg), safe_int(report_data.social_studies_sem2), safe_int(report_data.social_studies_sem1), safe_int(report_data.social_studies_max), format_cell_content_arabic("التربية الاجتماعية والوطنية")],
        [format_cell_content_arabic(tf.convert(report_data.science_avg)), safe_int(report_data.science_avg), safe_int(report_data.science_sem2), safe_int(report_data.science_sem1), safe_int(report_data.science_max), format_cell_content_arabic("العلوم")],
        [format_cell_content_arabic(tf.convert(report_data.sports_avg)), safe_int(report_data.sports_avg), safe_int(report_data.sports_sem2), safe_int(report_data.sports_sem1), safe_int(report_data.sports_max), format_cell_content_arabic("التربية الرياضية")],
        [format_cell_content_arabic(tf.convert(report_data.art_avg)), safe_int(report_data.art_avg), safe_int(report_data.art_sem2), safe_int(report_data.art_sem1), safe_int(report_data.art_max), format_cell_content_arabic("التربية الفنية")],
        ["","","","","", format_cell_content_arabic("موسيقى واناشيد")],
        [format_cell_content_arabic(tf.convert(report_data.craft_avg)), safe_int(report_data.craft_avg), safe_int(report_data.craft_sem2), safe_int(report_data.craft_sem1), safe_int(report_data.craft_max), format_cell_content_arabic("التربية المهنية")],
        ["","","","","", format_cell_content_arabic("الحاسوب")] if "دس" in report_data.class_name or "مس" in report_data.class_name else [format_cell_content_arabic(tf.convert(report_data.computer_avg)), safe_int(report_data.computer_avg), safe_int(report_data.computer_sem2), safe_int(report_data.computer_sem1), safe_int(report_data.computer_max), format_cell_content_arabic(" الحاسوب")],
        ["","","","","", format_cell_content_arabic("الثقافة المالية")] if "دس" in report_data.class_name or "مس" in report_data.class_name else [format_cell_content_arabic(tf.convert(report_data.finance_avg)), safe_int(report_data.finance_avg), safe_int(report_data.finance_sem2), safe_int(report_data.finance_sem1), safe_int(report_data.finance_max), format_cell_content_arabic(" الثقافة المالية")],
    ]
    report_grades_table = Table(report_grades_table_data, colWidths=[content_width*0.29, content_width*0.10, content_width*0.10, content_width*0.10, content_width*0.11, content_width*0.30])
    report_grades_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
        ('ALIGN', (2, 0), (2, -1), 'CENTER'),
        ('ALIGN', (3, 0), (3, -1), 'CENTER'),
        ('ALIGN', (4, 0), (4, -1), 'CENTER'),
        ('ALIGN', (5, 0), (5, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (0, -1), 'MIDDLE'),
        ('VALIGN', (1, 0), (1, -1), 'MIDDLE'),
        ('VALIGN', (2, 0), (2, -1), 'MIDDLE'),
        ('VALIGN', (3, 0), (3, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, -1), 'ARIAL'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
    ]))
    story.append(report_grades_table)
    story.append(Spacer(1, 1.5*mm))

    result_table_data = [
        [
            "",
            "",
            format_cell_content_arabic(report_data.result),
            format_cell_content_arabic("النتيجة السنوية:"),
            
        ],
        [
            format_cell_content_arabic(tf.convert(report_data.average)) if report_data.average else "",
            format_cell_content_arabic("بالحروف:"),
            format_cell_content_arabic(report_data.average) if report_data.average else "",
            format_cell_content_arabic("المعدل المئوي بالأرقام:"),
        ],
    ]

    result_table = Table(result_table_data, colWidths=[content_width*0.53, content_width*0.10, content_width*0.18, content_width*0.19,])
    result_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'), 
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
        ('ALIGN', (3, 0), (3, -1), 'RIGHT'),
        ('ALIGN', (4, 0), (4, -1), 'RIGHT'),
        ('ALIGN', (5, 0), (5, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (0, -1), 'MIDDLE'),
        ('VALIGN', (1, 0), (1, -1), 'MIDDLE'),
        ('VALIGN', (2, 0), (2, -1), 'MIDDLE'),
        ('VALIGN', (3, 0), (3, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, -1), 'ARIALBOLD1'),  # Changed from ARIAL to ARIALBOLD1
        ('FONTSIZE', (0, 0), (-1, -1), 11),
    ]))
    story.append(result_table)
    story.append(Spacer(1, 3.4*mm))

    absence_table_data = [
        [
            format_cell_content_arabic(f"عدد أيام الدوام الرسمي الكامل: ({safe_int(report_data.total_year_days)})"),
            format_cell_content_arabic(f"عدد أيام غياب الطالب \ ة: ({safe_int(report_data.absence_days)})"),
        ],
    ]

    absence_table = Table(absence_table_data, colWidths=[content_width*0.50, content_width*0.50])
    absence_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'), 
        ('VALIGN', (0, 0), (0, -1), 'MIDDLE'),
        ('VALIGN', (1, 0), (1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, -1), 'ARIAL'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
    ]))
    story.append(absence_table)
    story.append(Spacer(1, 0.9*mm))


    teacher_notes_table_data = [
        [
            format_cell_content_arabic(report_data.teacher_notes if report_data.teacher_notes else ""),
            format_cell_content_arabic("ملحوظات مربي الصف:"),
        ],
    ]

    teacher_notes_table = Table(teacher_notes_table_data, colWidths=[content_width*0.80, content_width*0.20])
    teacher_notes_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'), 
        ('VALIGN', (0, 0), (0, -1), 'MIDDLE'),
        ('VALIGN', (1, 0), (1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, -1), 'ARIAL'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
    ]))
    story.append(teacher_notes_table)
    story.append(Spacer(1, 9*mm))

    teacher_and_principal_table_data = [
        [
            format_cell_content_arabic(report_data.principal_sem2 if report_data.principal_sem2 else ""),
            format_cell_content_arabic(""),
        ],
        [
            format_cell_content_arabic(""),
            format_cell_content_arabic(""),
        ],
        [
            format_cell_content_arabic(report_data.sem2_date.split(" ")[0] if report_data.sem2_date else ""),
            format_cell_content_arabic(report_data.teacher_sem2 if report_data.teacher_sem2 else ""),
        ],
        
    ]

    teacher_and_principal_table = Table(teacher_and_principal_table_data, colWidths=[content_width*0.50, content_width*0.50])
    teacher_and_principal_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'), 
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'), 
        ('VALIGN', (0, 0), (0, -1), 'TOP'),
        ('VALIGN', (1, 0), (1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, -1), 'ARIAL'),
        ('FONTSIZE', (0, 0), (-1, -1), 13),
    ]))
    story.append(teacher_and_principal_table)
    story.append(Spacer(1, 22*mm))

    status_callback("Adding report details...")
    progress_callback(60)

    if report_data.repeat_date:
        repeat_info = format_cell_content_arabic(f" يجري إمتحان الإكمال بتاريخ {report_data.repeat_date}")
        story.append(Paragraph(repeat_info, right_notes_style))
    if report_data.next_year_start_date:
        next_year_info = format_cell_content_arabic(f"تبدأ الدراسة للعام الدراسي {report_data.next_academic_year} في {report_data.next_year_start_date}")
        story.append(Paragraph(next_year_info, right_notes_style))


    status_callback("Finalizing document...")
    progress_callback(80)

    def add_header_footer(canvas, doc):
        canvas.saveState()
        # Set Background of Pages
        if background_image:
            logo = Image(background_image, width=page_width, height=page_height)
            logo.drawOn(canvas, 0 , 0)

        # اخفاء النقطة الثالة والرابعة في معلومات الاكمال والسنة القادمة برسم مربع 
        if not report_data.repeat_date and not report_data.next_year_start_date:
            canvas.setFillColor(colors.white)
            canvas.setStrokeColor(colors.white)
            rect_x = 150
            # Invert Y because PDF coordinates start from bottom-left
            rect_y = 30
            # Assessing size - using 50px square as a default
            x_side = 400
            y_side = 37
            canvas.rect(rect_x, rect_y, x_side, y_side, fill=1, stroke=0)
        canvas.restoreState()

    PageNumCanvas._footer_text = footer_text
    # Build the document
    doc.build(story, onFirstPage=add_header_footer, onLaterPages=add_header_footer, canvasmaker=PageNumCanvas)
    
    status_callback("Done!")
    progress_callback(100)

