import os
import base64
from PyQt6.QtCore import QFile, QTextStream

def image_to_base64(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')
    
def load_stylesheet():
    # Get the styles directory relative to the project root
    styles_path = "styles/main.qss"
    
    # Read and return the stylesheet
    with open(styles_path, 'r') as f:
        return f.read()