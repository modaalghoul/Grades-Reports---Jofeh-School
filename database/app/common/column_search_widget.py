from PyQt6.QtWidgets import QWidget, QHBoxLayout, QCheckBox, QLabel, QGroupBox, QVBoxLayout, QScrollArea, QGridLayout
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon

class ColumnSearchWidget(QWidget):
    """Widget that allows selecting which columns to search in."""
    
    searchColumnsChanged = pyqtSignal(list)  # Signal emitted when selected columns change
    
    def __init__(self, header_data, searchable_columns, parent=None):
        """
        Initialize the column search widget.
        
        Args:
            header_data (dict): Dictionary mapping column names to display names
            searchable_columns (list): List of column names that can be searched
            parent: Parent widget
        """
        super().__init__(parent)
        self.header_data = header_data
        self.searchable_columns = searchable_columns
        self.checkboxes = {}
        self.selected_columns = searchable_columns.copy()  # Start with all columns selected
        
        self.setup_ui()
    
    def setup_ui(self):
        """Set up the UI components."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create a group box for the search options
        group_box = QGroupBox("البحث في الأعمدة:")
        group_layout = QVBoxLayout(group_box)
        
        # Create a scroll area for the checkboxes
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Create a widget to hold the checkboxes
        checkbox_widget = QWidget()
        checkbox_layout = QVBoxLayout(checkbox_widget)
        checkbox_layout.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        # Add a "Select All" checkbox
        select_all_layout = QHBoxLayout()
        self.select_all_checkbox = QCheckBox("تحديد الكل")
        self.select_all_checkbox.setChecked(True)
        self.select_all_checkbox.stateChanged.connect(self.on_select_all_changed)
        select_all_layout.addWidget(self.select_all_checkbox)
        select_all_layout.addStretch()
        checkbox_layout.addLayout(select_all_layout)
        
        # Add a separator line
        separator = QWidget()
        separator.setFixedHeight(1)
        separator.setStyleSheet("background-color: #cccccc;")
        checkbox_layout.addWidget(separator)
        
        # Create a horizontal layout for checkboxes
        horiz_checkbox_layout = QHBoxLayout()
        horiz_checkbox_layout.setSpacing(15)  # Set spacing between checkboxes
        
        # Create a checkbox for each searchable column
        for col_name in self.searchable_columns:
            if col_name in self.header_data:
                display_name = self.header_data[col_name]
                checkbox = QCheckBox(display_name)
                checkbox.setChecked(True)  # Initially all columns are selected
                checkbox.stateChanged.connect(self.on_checkbox_changed)
                self.checkboxes[col_name] = checkbox
                
                # Add checkbox directly to horizontal layout
                horiz_checkbox_layout.addWidget(checkbox)
        
        # Add stretch to the end to push checkboxes to the right
        horiz_checkbox_layout.addStretch()
        
        # Add the horizontal layout to the main checkbox layout
        checkbox_layout.addLayout(horiz_checkbox_layout)
        
        # Set the checkbox widget as the scroll area's widget
        scroll_area.setWidget(checkbox_widget)
        
        # Add the scroll area to the group box
        group_layout.addWidget(scroll_area)
        
        # Add the group box to the main layout
        main_layout.addWidget(group_box)
        
        # Set the layout
        self.setLayout(main_layout)
        
        # Set a fixed height for the widget (can be smaller since checkboxes are horizontal)
        self.setMaximumHeight(120)
    
    def on_checkbox_changed(self):
        """Handle checkbox state changes."""
        self.selected_columns = []
        all_checked = True
        
        for col_name, checkbox in self.checkboxes.items():
            if checkbox.isChecked():
                self.selected_columns.append(col_name)
            else:
                all_checked = False
        
        # Update the "Select All" checkbox without triggering its signal
        self.select_all_checkbox.blockSignals(True)
        self.select_all_checkbox.setChecked(all_checked)
        self.select_all_checkbox.blockSignals(False)
        
        # Emit the signal with the updated list of selected columns
        self.searchColumnsChanged.emit(self.selected_columns)
    
    def on_select_all_changed(self, state):
        """Handle "Select All" checkbox state changes."""
        is_checked = state == Qt.CheckState.Checked.value
        
        # Update all checkboxes
        for checkbox in self.checkboxes.values():
            checkbox.setChecked(is_checked)
    
    def get_selected_columns(self):
        """Get the list of currently selected columns."""
        return self.selected_columns 



