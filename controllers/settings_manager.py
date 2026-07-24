import json
import os
from pathlib import Path
from config import TOP_MARGIN, BOTTOM_MARGIN, FOOTER_BOTTOM_MARGIN, FOOTER_LEFT_MARGIN, COMPANY_NAME_HEADER_REPORT_VISIBLE

class SettingsManager:
    def __init__(self, settings_file_path="settings.json"):
        self.settings_file = settings_file_path
        self.settings = self._load_settings()
    
    def _load_settings(self):
        """Load settings from the settings file"""
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading settings: {e}")
                return self._get_default_settings()
        else:
            return self._get_default_settings()
    
    def _get_default_settings(self):
        """Return default settings"""
        return {
            "report": {
                "top_margin_mm": TOP_MARGIN,
                "bottom_margin_mm": BOTTOM_MARGIN,
                "footer_bottom_margin_mm": FOOTER_BOTTOM_MARGIN,
                "footer_left_margin_mm": FOOTER_LEFT_MARGIN,
                "company_name_header_report_visible": COMPANY_NAME_HEADER_REPORT_VISIBLE
            }
        }
    
    def save_settings(self):
        """Save settings to the settings file"""
        try:
            # Ensure directory exists
            Path(self.settings_file).parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
    
    def get_setting(self, section, key, default=None):
        """Get a setting value with fallback to default"""
        try:
            return self.settings.get(section, {}).get(key, default)
        except:
            return default
    
    def set_setting(self, section, key, value):
        """Set a setting value"""
        if section not in self.settings:
            self.settings[section] = {}
        
        self.settings[section][key] = value
        return self.save_settings()

# Create a global instance
settings_manager = SettingsManager()
