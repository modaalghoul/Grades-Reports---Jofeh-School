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
from reportlab.pdfbase import pdfmetrics
import io

styles = getSampleStyleSheet()
doc_title_style = ParagraphStyle(
    'ArabicHeading',
    parent=styles['Heading1'],
    fontName='ArabicMedium',
    alignment=TA_CENTER,
    fontSize=17,
    leading=20
    )

normal_style = ParagraphStyle(
    'ArabicNormal',
    parent=styles['Normal'],
    fontName='Arabic',
    alignment=TA_RIGHT,
    fontSize=12,
    leading=15
)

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
        self.setFont("Arabic", 10)
        current_datetime = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        footer = format_cell_content_arabic(f"{self._footer_text} {current_datetime} - الصفحة {self._pageNumber} من {page_count}")
        self.drawString(20*mm, 28*mm, footer)  # 20mm from the left edge, 10mm from the bottom

def px_to_pt(px):
    return px * 72 / 96  # Convert pixels to points (assuming 96 DPI)


def format_cell_content_arabic(content):
    """
    Reshapes and formats Arabic text, ensuring symbols like () and [] are not reflected.
    """
    if isinstance(content, (int, float)):
        return f"{content:.2f}"  # Format numbers to 2 decimal places
    if not isinstance(content, str):
        return str(content)

    reshaped_text = arabic_reshaper.reshape(content)
    display_text = get_display(reshaped_text)

    # Fix for reflected symbols in Arabic text to ensure proper display
    # Arabic text can cause symbols like parentheses and brackets to appear in reverse order
    # This fix ensures that such symbols are displayed correctly
    display_text = (
        display_text.replace(")", "{TEMP_CLOSE}")
        .replace("(", "{TEMP_OPEN}")
        .replace("{TEMP_CLOSE}", "(")
        .replace("{TEMP_OPEN}", ")")
        .replace("]", "{TEMP_CLOSE_SQUARE}")
        .replace("[", "{TEMP_OPEN_SQUARE}")
        .replace("{TEMP_CLOSE_SQUARE}", "[")
        .replace("{TEMP_OPEN_SQUARE}", "]")
        .replace(">", "{TEMP_CLOSE_ANGLE}")
        .replace("<", "{TEMP_OPEN_ANGLE}")
        .replace("{TEMP_CLOSE_ANGLE}", "<")
        .replace("{TEMP_OPEN_ANGLE}", ">")
        .replace("«", "{TEMP_OPEN_DOUBLE_ANGLE}")
        .replace("»", "{TEMP_CLOSE_DOUBLE_ANGLE}")
        .replace("{TEMP_OPEN_DOUBLE_ANGLE}", "»")
        .replace("{TEMP_CLOSE_DOUBLE_ANGLE}", "«")
    )
    return display_text

def wrap_long_lines(text, max_chars):
    """
    Wraps a long Arabic text into lines of a specific character limit.
    Ensures reshaped and bidirectional handling for Arabic.
    """
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        if len(current_line) + len(word) + 1 <= max_chars:  # +1 for space
            current_line += (word + " ")
        else:
            lines.append(current_line.strip())
            current_line = word + " "

    if current_line:
        lines.append(current_line.strip())

    return lines


def format_as_table_in_story(story, tabel_data, content_width, spacing=3):
    tabel_data = [
        [
            format_cell_content_arabic(f"{tabel_data[0]}"),
            format_cell_content_arabic(f"{tabel_data[1]}"),
            format_cell_content_arabic(f"{tabel_data[2]}"),
            format_cell_content_arabic(f"{tabel_data[3]}"),
        ],
    ]
    table = Table(tabel_data, colWidths=[content_width*0.35, content_width*0.15, content_width*0.35, content_width*0.15])
    table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Arabic'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
    ]))
    story.append(table)
    story.append(Spacer(1, spacing*mm))

def process_table_data_with_special_columns(table_columns, table_data, special_columns=None, max_chars=60, font_size=10, leading=12):
    """
    Process table data with special handling for specific columns like Arabic description columns.
    This function applies proper text wrapping and RTL handling for Arabic text.
    
    Args:
        table_columns (list): The column headers
        table_data (list): The data rows
        special_columns (list, optional): List of column names that need special handling.
            Default is None, which means no special handling.
        max_chars (int, optional): Maximum characters per line for special columns.
            Default is 40.
        font_size (int, optional): Font size for text in special columns. Default is 10.
        leading (int, optional): Line spacing for text in special columns. Default is 12.
    
    Returns:
        tuple: (processed_table_columns, processed_table_data)
    """
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import Paragraph
    
    styles = getSampleStyleSheet()
    
    # If no special columns specified, use default processing
    if not special_columns:
        special_columns = []
    
    # Find indices of special columns
    special_col_indices = []
    for special_col in special_columns:
        for i, col in enumerate(table_columns):
            if col == special_col:
                special_col_indices.append(i)
                break
    
    # Process table headers normally
    processed_table_columns = [format_cell_content_arabic(col) for col in table_columns]
    
    # Process table data with special handling for identified columns
    processed_table_data = []
    for row in table_data:
        processed_row = []
        for i, item in enumerate(row):
            if i in special_col_indices:
                # Special handling for the column
                special_style = ParagraphStyle(
                    'SpecialColumnStyle',
                    parent=styles['Normal'],
                    fontName='Arabic',
                    alignment=2,  # Right alignment
                    fontSize=font_size,
                    leading=leading
                )
                
                # Process multi-line content
                cell_content = str(item)
                
                # Create a list to hold paragraphs
                paragraphs = []
                
                # Split into lines (handle multiline content properly)
                content_lines = cell_content.split('\n')
                for line in content_lines:
                    if line.strip():
                        # Wrap long lines
                        wrapped_lines = wrap_long_lines(line.strip(), max_chars)
                        for wrapped_line in wrapped_lines:
                            # Format each wrapped line
                            reshaped_line = format_cell_content_arabic(wrapped_line)
                            # Create a paragraph for each line
                            paragraphs.append(Paragraph(reshaped_line, special_style))
                
                # Add the list of paragraphs to the cell
                if paragraphs:
                    processed_row.append(paragraphs)
                else:
                    processed_row.append("")
            else:
                # For other columns, process normally
                processed_row.append(format_cell_content_arabic(item))
        processed_table_data.append(processed_row)
    
    return processed_table_columns, processed_table_data

def process_arabic_text_cell(text, max_chars=80, font_size=10, leading=12):
    """
    Process Arabic text for proper display in PDF, handling multiline content
    and RTL text direction.
    
    Args:
        text (str): The text to process
        max_chars (int, optional): Maximum characters per line. Default is 80.
        font_size (int, optional): Font size for the text. Default is 10.
        leading (int, optional): Line spacing for the text. Default is 12.
    
    Returns:
        list: List of Paragraph objects with properly formatted Arabic text
    """
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import Paragraph
    
    styles = getSampleStyleSheet()
    
    # Create style for the text
    arabic_style = ParagraphStyle(
        'ArabicTextStyle',
        parent=styles['Normal'],
        fontName='Arabic',
        alignment=2,  # Right alignment
        fontSize=font_size,
        leading=leading
    )
    
    # Create a list to hold paragraphs
    paragraphs = []
    
    # Split into lines (handle multiline content properly)
    content_lines = text.split('\n')
    for line in content_lines:
        if line.strip():
            # Wrap long lines
            wrapped_lines = wrap_long_lines(line.strip(), max_chars)
            for wrapped_line in wrapped_lines:
                # Format each wrapped line
                reshaped_line = format_cell_content_arabic(wrapped_line)
                # Create a paragraph for each line
                paragraphs.append(Paragraph(reshaped_line, arabic_style))
    
    return paragraphs
