from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QLabel, 
                            QPushButton, QMessageBox, QHBoxLayout, QGroupBox,
                            QScrollArea, QWidget, QLineEdit)
from controllers.data_manager import data_manager
from controllers.settings_manager import settings_manager


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_school = data_manager.get_school()
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Settings")

        # Create main layout for the dialog
        main_layout = QVBoxLayout(self)
        
        # Create widget for content
        # No scroll area needed for just two fields, but keeping clean layout
        container = QWidget()
        layout = QVBoxLayout(container)

        # -------------------------------------------------------------------------
        # School Settings Group
        # -------------------------------------------------------------------------
        school_group = QGroupBox("School Settings")
        school_layout = QVBoxLayout(school_group)

        # School Name
        school_name_layout = QHBoxLayout()
        school_name_label = QLabel("School Name:")
        self.school_name_input = QLineEdit()
        if self.current_school:
            self.school_name_input.setText(self.current_school.name)
        school_name_layout.addWidget(school_name_label)
        school_name_layout.addWidget(self.school_name_input)
        school_layout.addLayout(school_name_layout)

        # Principal Name
        principal_name_layout = QHBoxLayout()
        principal_name_label = QLabel("Principal Name:")
        self.principal_name_input = QLineEdit()
        # Load principal name from settings, default to empty string
        current_principal = settings_manager.get_setting("school", "principal_name", "")
        self.principal_name_input.setText(current_principal)
        principal_name_layout.addWidget(principal_name_label)
        principal_name_layout.addWidget(self.principal_name_input)
        school_layout.addLayout(principal_name_layout)

        layout.addWidget(school_group)
        
        # Add stretch to push content up
        layout.addStretch()

        # Button layout
        btn_layout = QHBoxLayout()
        
        # Save button
        self.save_settings_btn = QPushButton("Save Settings")
        self.save_settings_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(self.save_settings_btn)

        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        
        # Add container and buttons to main layout
        main_layout.addWidget(container)
        main_layout.addLayout(btn_layout)
        
        # Set size
        self.setMinimumWidth(400)
        self.setMinimumHeight(250)

    def save_settings(self):
        """Save settings to the settings file and database"""
        # Save School Settings
        school_name = self.school_name_input.text()
        principal_name = self.principal_name_input.text()
        
        if school_name:
            # edit_school requires both name and region. We preserve the existing region.
            current_school = data_manager.get_school()
            current_region = current_school.region if current_school else ""
            
            if not data_manager.edit_school(name=school_name, region=current_region):
                QMessageBox.warning(self, "Error", "Failed to save school name.")
                return
        
        # Save Principal Name
        success = settings_manager.set_setting("school", "principal_name", principal_name)

        if success:
            QMessageBox.information(
                self,
                "Success",
                "Settings saved successfully."
            )
        else:
            QMessageBox.warning(
                self,
                "Error",
                "Failed to save settings. Please check file permissions."
            )


