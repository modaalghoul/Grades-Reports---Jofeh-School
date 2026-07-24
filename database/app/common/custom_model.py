from PyQt6.QtSql import QSqlRelationalTableModel, QSqlRelation
from PyQt6.QtCore import Qt, QModelIndex, pyqtSignal
from controllers.data_manager import data_manager
import re

def normalize_arabic_text(text):
    """Normalize Arabic text for better search matching"""
    if not text:
        return text
    
    # Remove diacritics (tashkeel)
    text = re.sub(r'[\u064B-\u065F\u0670\u0640]', '', text)
    
    # Normalize common Arabic character variations
    replacements = {
        'أ': 'ا',  # Alif with hamza above -> Alif
        'إ': 'ا',  # Alif with hamza below -> Alif
        'آ': 'ا',  # Alif with madda -> Alif
        'ة': 'ه',  # Taa marbouta -> Haa
        'ى': 'ي',  # Alif maksura -> Yaa
    }
    
    for old_char, new_char in replacements.items():
        text = text.replace(old_char, new_char)
    
    # Remove spaces for flexible matching (ابو عزب = ابوعزب)
    text = re.sub(r'\s+', '', text)
    
    return text.strip()

# Add this new function at the top level with other utility functions
def normalize_academic_year(text):
    """Normalize academic year format to handle both / and - separators"""
    if not text:
        return text
    # Replace / with - for consistency
    text = text.replace('/', '-')
    return text.strip()

class CustomSqlModel(QSqlRelationalTableModel):
    buttonClicked = pyqtSignal(str, int)  # Emits button name and item ID

    def __init__(self, parent=None, header_data={}):
        # Get DB connection from DataManager directly
        super().__init__(parent, data_manager.get_qt_db())
        
        self.header_data = header_data
        self.virtual_column_name = ""
        self.searchable_columns = list(header_data.keys())
        self.id_column_index = 0
        self.buttons = []  # List to store button configurations
        self.relations = {}  # Dictionary to store relation information
        self.relation_aliases = {}  # Dictionary to store relation aliases

    def setButtons(self, buttons):
        self.buttons = buttons
        self.layoutChanged.emit()

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if index.column() == self.columnCount() - 1:
            if role == Qt.ItemDataRole.UserRole:
                return self.buttons
        return super().data(index, role)

    def setData(self, index, value, role=Qt.ItemDataRole.EditRole):
        return super().setData(index, value, role)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            if section == self.columnCount() - 1:
                return self.virtual_column_name or "الإجراءات"
            field_name = self.record().fieldName(section)
            return self.header_data.get(field_name, field_name)
        return super().headerData(section, orientation, role)

    def columnCount(self, parent=QModelIndex()):
        return super().columnCount(parent) + 1

    def setVirtualColumnName(self, name):
        self.virtual_column_name = name

    def emitButtonClicked(self, button_name, row):
        item_id = self.data(self.index(row, self.id_column_index), Qt.ItemDataRole.DisplayRole)
        self.buttonClicked.emit(button_name, item_id)

    def setSearchableColumns(self, columns):
        self.searchable_columns = columns

    def setRelation(self, column, relation):
        super().setRelation(column, relation)
        field_name = self.record().fieldName(column)
        self.relations[field_name] = relation
        self.relation_aliases[field_name] = f"relTblAl_{column}"

    def filter(self, search_text):
        if not search_text:
            super().setFilter("")
            return

        conditions = []
        normalized_search = normalize_arabic_text(search_text)
        normalized_year_search = normalize_academic_year(search_text)
        
        for column in self.searchable_columns:
            if column == 'academic_year':
                # Handle academic year search with both formats
                conditions.append(
                    f"(REPLACE({self.tableName()}.{column}, '/', '-') LIKE '%{normalized_year_search}%')"
                )
            elif column.lower().endswith('date'):
                # Simple date search - just search the text representation
                conditions.append(f"{self.tableName()}.{column} LIKE '%{search_text}%'")
            elif column in self.relations:
                # Handle related table searches (if any)
                relation = self.relations[column]
                related_table = relation.tableName()
                related_column = relation.displayColumn()
                alias = self.relation_aliases[column]
                conditions.append(f"{alias}.{related_column} LIKE '%{search_text}%'")
            elif column == 'full_name':
                # Enhanced Arabic search for full_name column
                # Search both original and normalized versions (including space removal)
                conditions.append(f"({self.tableName()}.{column} LIKE '%{search_text}%' OR "
                                f"REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE("
                                f"REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE("
                                f"{self.tableName()}.{column}, "
                                f"' ', ''), 'أ', 'ا'), 'إ', 'ا'), 'آ', 'ا'), 'ة', 'ه'), 'ى', 'ي'), "
                                f"'ً', ''), 'ٌ', ''), 'ٍ', ''), 'َ', ''), 'ُ', ''), 'ِ', '') "
                                f"LIKE '%{normalized_search}%')")
            else:
                # Standard text search using SQLite LIKE (case-insensitive)
                conditions.append(f"{self.tableName()}.{column} LIKE '%{search_text}%'")
        
        filter_string = " OR ".join(conditions)
        print(f"Filter string: {filter_string}")  # Debug print
        super().setFilter(filter_string)

    def flags(self, index):
        if index.column() == self.columnCount() - 1:
            return Qt.ItemFlag.ItemIsEnabled
        return super().flags(index)  # Return default flags for other columns
