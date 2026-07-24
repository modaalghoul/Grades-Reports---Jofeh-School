"""
Application Configuration
------------------------
Contains settings and configuration for the application.
"""

# Company and Application Information
SCHOOL_NAME = 'ذكور الجوفة الاعدادية'
SCHOOL_NAME_WITH_APP_NAME = 'ذكور الجوفة الاعدادية - نظام كشوف العلامات 2008-2016'
APP_NAME = 'Grades Reports 2008-2016 - Jofeh School'
COPYRIGHT_TEXT = "Mohammad ALGhoul Grades Reports 2008-2016 - Jofeh School"
LOGO_PATH = "resources/logo2.bmp"

# Database Connection Settings
DB_TYPE = 'sqlite'  # Using SQLite for local database
DB_NAME = 'jofehdb'
DATABASE_NAME = 'jofehdb'

# PostgreSQL settings (kept for reference, not used with SQLite)
DB_HOST = 'localhost'
DB_PORT = '5432'
DATABASE_USER = 'postgres'

# Paths and External Tools
POSTGRES_BIN_PATH = r"C:\Program Files\PostgreSQL\17\bin"

# Document and Printing Settings
TOP_MARGIN = 39.5
BOTTOM_MARGIN = 10
FOOTER_BOTTOM_MARGIN = 5  # Distance from bottom of page to footer in mm
FOOTER_LEFT_MARGIN = 20    # Distance from left edge of page to footer in mm
QR_CODE_LEFT_MARGIN = 20 # Distance from left edge of page to QR code in mm
QR_CODE_BOTTOM_MARGIN = 35 # Distance from bottom edge of page to QR code in mm
QR_CODE_IMAGE_SIZE = 25 # Size of QR code in mm
QR_CODE_BOX_SIZE = 10 # Size of QR code box
QR_CODE_BORDER_SIZE = 4 # Size of QR code border
COMPANY_NAME_HEADER_REPORT_VISIBLE = False # if true, the company name will be displayed in the header of the report
