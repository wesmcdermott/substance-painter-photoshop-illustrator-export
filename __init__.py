# Main imports
from PySide6 import QtWidgets, QtCore, QtGui
import substance_painter.export
import substance_painter.project
import substance_painter.textureset
import substance_painter.ui
import substance_painter.logging
import substance_painter.layerstack
import substance_painter.resource
import os
import subprocess
import sys
import platform
import json

# Global widgets list - Adobe pattern
WIDGETS = []
MAIN_WINDOW = None

class PSPBridgeSettings:
    """Settings manager for Photoshop & Illustrator Export plugin"""
    
    def __init__(self):
        self.settings_file = os.path.join(os.path.expanduser("~"), ".photoshop_illustrator_export_settings.json")
        self.default_settings = {
            "photoshop_path": "",
            "auto_detect_photoshop": True,
            "illustrator_path": "",
            "auto_detect_illustrator": True,
            "export_app": "photoshop",  # "photoshop" or "illustrator"
            "default_save_location": os.path.expanduser("~/Desktop"),
            "psd_width": 1024,
            "psd_height": 1024,
            "link_dimensions": True
        }
        self.settings = self.load_settings()
    
    def load_settings(self):
        """Load settings from file, create with defaults if not found"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    settings = json.load(f)
                # Merge with defaults for new settings
                for key, value in self.default_settings.items():
                    if key not in settings:
                        settings[key] = value
                return settings
            else:
                return self.default_settings.copy()
        except Exception as e:
            substance_painter.logging.warning(f"Failed to load settings: {e}")
            return self.default_settings.copy()
    
    def save_settings(self):
        """Save current settings to file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
            return True
        except Exception as e:
            substance_painter.logging.error(f"Failed to save settings: {e}")
            return False
    
    def get(self, key, default=None):
        """Get setting value"""
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """Set setting value"""
        self.settings[key] = value
    
    def get_photoshop_path(self):
        """Get Photoshop executable path, auto-detect if needed"""
        if self.get("auto_detect_photoshop", True):
            detected_path = self.detect_photoshop_path()
            if detected_path and os.path.exists(detected_path):
                return detected_path
        
        custom_path = self.get("photoshop_path", "")
        if custom_path and os.path.exists(custom_path):
            return custom_path
        
        # Fallback to auto-detection
        return self.detect_photoshop_path()
    
    def get_illustrator_path(self):
        """Get Illustrator executable path, auto-detect if needed"""
        if self.get("auto_detect_illustrator", True):
            detected_path = self.detect_illustrator_path()
            if detected_path and os.path.exists(detected_path):
                return detected_path
        
        custom_path = self.get("illustrator_path", "")
        if custom_path and os.path.exists(custom_path):
            return custom_path
        
        # Fallback to auto-detection
        return self.detect_illustrator_path()
    
    def detect_photoshop_path(self):
        """Auto-detect Photoshop installation path"""
        system = platform.system()
        
        if system == "Darwin":  # macOS
            mac_paths = [
                "/Applications/Adobe Photoshop 2025/Adobe Photoshop 2025.app",
                "/Applications/Adobe Photoshop 2024/Adobe Photoshop 2024.app", 
                "/Applications/Adobe Photoshop 2023/Adobe Photoshop 2023.app",
                "/Applications/Adobe Photoshop 2022/Adobe Photoshop 2022.app",
                "/Applications/Adobe Photoshop (Beta)/Adobe Photoshop (Beta).app",
                "/Applications/Adobe Photoshop/Adobe Photoshop.app"
            ]
            
            for path in mac_paths:
                if os.path.exists(path):
                    return path
        
        elif system == "Windows":
            try:
                import winreg
            except ImportError:
                # Fallback if winreg is not available
                return self._detect_windows_fallback()
            
            # Try registry first
            registry_paths = [
                r"SOFTWARE\Adobe\Photoshop",
                r"SOFTWARE\WOW6432Node\Adobe\Photoshop"
            ]
            
            for reg_path in registry_paths:
                try:
                    key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path)
                    i = 0
                    while True:
                        try:
                            version = winreg.EnumKey(key, i)
                            version_key = winreg.OpenKey(key, version)
                            install_path = winreg.QueryValueEx(version_key, "ApplicationPath")[0]
                            exe_path = os.path.join(install_path, "Photoshop.exe")
                            if os.path.exists(exe_path):
                                winreg.CloseKey(version_key)
                                winreg.CloseKey(key)
                                return exe_path
                            winreg.CloseKey(version_key)
                            i += 1
                        except WindowsError:
                            break
                    winreg.CloseKey(key)
                except Exception:
                    continue
            
            # Fallback to common Windows paths
            windows_paths = [
                r"C:\Program Files\Adobe\Adobe Photoshop 2025\Photoshop.exe",
                r"C:\Program Files\Adobe\Adobe Photoshop 2024\Photoshop.exe",
                r"C:\Program Files\Adobe\Adobe Photoshop 2023\Photoshop.exe",
                r"C:\Program Files\Adobe\Adobe Photoshop 2022\Photoshop.exe",
                r"C:\Program Files (x86)\Adobe\Adobe Photoshop 2025\Photoshop.exe",
                r"C:\Program Files (x86)\Adobe\Adobe Photoshop 2024\Photoshop.exe",
                r"C:\Program Files (x86)\Adobe\Adobe Photoshop 2023\Photoshop.exe",
                r"C:\Program Files (x86)\Adobe\Adobe Photoshop 2022\Photoshop.exe"
            ]
            
            for path in windows_paths:
                if os.path.exists(path):
                    return path
        
        elif system == "Linux":
            # Linux paths for Wine installations or native builds
            linux_paths = [
                os.path.expanduser("~/.wine/drive_c/Program Files/Adobe/Adobe Photoshop*/Photoshop.exe"),
                "/opt/Adobe/Photoshop/photoshop",
                "/usr/local/bin/photoshop"
            ]
            
            import glob
            for pattern in linux_paths:
                matches = glob.glob(pattern)
                if matches:
                    for match in matches:
                        if os.path.exists(match):
                            return match
        
        return None
    
    def _detect_windows_fallback(self):
        """Fallback Windows detection when winreg is not available"""
        windows_paths = [
            r"C:\Program Files\Adobe\Adobe Photoshop 2025\Photoshop.exe",
            r"C:\Program Files\Adobe\Adobe Photoshop 2024\Photoshop.exe",
            r"C:\Program Files\Adobe\Adobe Photoshop 2023\Photoshop.exe",
            r"C:\Program Files\Adobe\Adobe Photoshop 2022\Photoshop.exe",
            r"C:\Program Files (x86)\Adobe\Adobe Photoshop 2025\Photoshop.exe",
            r"C:\Program Files (x86)\Adobe\Adobe Photoshop 2024\Photoshop.exe",
            r"C:\Program Files (x86)\Adobe\Adobe Photoshop 2023\Photoshop.exe",
            r"C:\Program Files (x86)\Adobe\Adobe Photoshop 2022\Photoshop.exe"
        ]
        
        for path in windows_paths:
            if os.path.exists(path):
                return path
        
        return None
    
    def detect_illustrator_path(self):
        """Auto-detect Illustrator installation path"""
        system = platform.system()
        
        if system == "Darwin":  # macOS
            mac_paths = [
                "/Applications/Adobe Illustrator 2025/Adobe Illustrator.app",
                "/Applications/Adobe Illustrator 2024/Adobe Illustrator.app",
                "/Applications/Adobe Illustrator 2023/Adobe Illustrator.app",
                "/Applications/Adobe Illustrator 2022/Adobe Illustrator.app",
                "/Applications/Adobe Illustrator (Beta)/Adobe Illustrator (Beta).app",
                "/Applications/Adobe Illustrator/Adobe Illustrator.app"
            ]
            
            for path in mac_paths:
                if os.path.exists(path):
                    return path
        
        elif system == "Windows":
            try:
                import winreg
            except ImportError:
                # Fallback if winreg is not available
                return self._detect_illustrator_windows_fallback()
            
            # Try registry first
            registry_paths = [
                r"SOFTWARE\Adobe\Illustrator",
                r"SOFTWARE\WOW6432Node\Adobe\Illustrator"
            ]
            
            for reg_path in registry_paths:
                try:
                    key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path)
                    i = 0
                    while True:
                        try:
                            version = winreg.EnumKey(key, i)
                            version_key = winreg.OpenKey(key, version)
                            install_path = winreg.QueryValueEx(version_key, "ApplicationPath")[0]
                            exe_path = os.path.join(install_path, "Illustrator.exe")
                            if os.path.exists(exe_path):
                                winreg.CloseKey(version_key)
                                winreg.CloseKey(key)
                                return exe_path
                            winreg.CloseKey(version_key)
                            i += 1
                        except WindowsError:
                            break
                    winreg.CloseKey(key)
                except Exception:
                    continue
            
            # Fallback to common Windows paths
            return self._detect_illustrator_windows_fallback()
        
        elif system == "Linux":
            # Linux paths for Wine installations or native builds
            linux_paths = [
                os.path.expanduser("~/.wine/drive_c/Program Files/Adobe/Adobe Illustrator*/Illustrator.exe"),
                "/opt/Adobe/Illustrator/illustrator",
                "/usr/local/bin/illustrator"
            ]
            
            import glob
            for pattern in linux_paths:
                matches = glob.glob(pattern)
                if matches:
                    for match in matches:
                        if os.path.exists(match):
                            return match
        
        return None
    
    def _detect_illustrator_windows_fallback(self):
        """Fallback Illustrator Windows detection when winreg is not available"""
        windows_paths = [
            r"C:\Program Files\Adobe\Adobe Illustrator 2025\Support Files\Contents\Windows\Illustrator.exe",
            r"C:\Program Files\Adobe\Adobe Illustrator 2024\Support Files\Contents\Windows\Illustrator.exe",
            r"C:\Program Files\Adobe\Adobe Illustrator 2023\Support Files\Contents\Windows\Illustrator.exe",
            r"C:\Program Files\Adobe\Adobe Illustrator 2022\Support Files\Contents\Windows\Illustrator.exe",
            r"C:\Program Files (x86)\Adobe\Adobe Illustrator 2025\Support Files\Contents\Windows\Illustrator.exe",
            r"C:\Program Files (x86)\Adobe\Adobe Illustrator 2024\Support Files\Contents\Windows\Illustrator.exe",
            r"C:\Program Files (x86)\Adobe\Adobe Illustrator 2023\Support Files\Contents\Windows\Illustrator.exe",
            r"C:\Program Files (x86)\Adobe\Adobe Illustrator 2022\Support Files\Contents\Windows\Illustrator.exe"
        ]
        
        for path in windows_paths:
            if os.path.exists(path):
                return path
        
        return None


class SettingsDialog(QtWidgets.QDialog):
    """Settings dialog for Photoshop & Illustrator Export"""
    
    def __init__(self, settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.setWindowTitle("Photoshop & Illustrator Export Settings")
        self.setModal(True)
        self.resize(600, 400)
        self.setup_ui()
        self.load_current_settings()
    
    def setup_ui(self):
        """Setup the settings UI"""
        self.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
                font-size: 12px;
            }
            QLineEdit {
                background-color: #404040;
                border: 1px solid #666;
                color: white;
                padding: 4px;
                border-radius: 2px;
            }
            QCheckBox {
                color: #ffffff;
                font-size: 12px;
            }
            QPushButton {
                background-color: #404040;
                border: 1px solid #666;
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #505050;
            }
            QGroupBox {
                color: white;
                font-weight: bold;
                border: 1px solid #666;
                border-radius: 4px;
                margin-top: 15px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 10px;
                padding: 2px 8px 2px 8px;
                background-color: #2b2b2b;
                border-radius: 3px;
            }
        """)
        
        layout = QtWidgets.QVBoxLayout(self)
        
        # Title
        title_label = QtWidgets.QLabel("Photoshop & Illustrator Export Settings")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title_label)
        
        # Export Application Choice
        app_group = QtWidgets.QGroupBox("Export Application")
        app_layout = QtWidgets.QVBoxLayout(app_group)
        
        self.app_choice_layout = QtWidgets.QHBoxLayout()
        
        self.ps_radio = QtWidgets.QRadioButton("🎨 Adobe Photoshop")
        self.ps_radio.setChecked(True)
        self.ps_radio.setStyleSheet("color: #007ACC; font-weight: bold;")
        self.ps_radio.toggled.connect(self.on_app_choice_changed)
        
        self.ai_radio = QtWidgets.QRadioButton("🎯 Adobe Illustrator") 
        self.ai_radio.setStyleSheet("color: #FF9500; font-weight: bold;")
        self.ai_radio.toggled.connect(self.on_app_choice_changed)
        
        self.app_choice_layout.addWidget(self.ps_radio)
        self.app_choice_layout.addWidget(self.ai_radio)
        self.app_choice_layout.addStretch()
        
        app_layout.addLayout(self.app_choice_layout)
        
        # Usage info
        self.app_info_label = QtWidgets.QLabel("Photoshop: Raster textures, photo-realistic materials")
        self.app_info_label.setStyleSheet("color: #888; font-size: 10px; font-style: italic;")
        app_layout.addWidget(self.app_info_label)
        
        layout.addWidget(app_group)
        
        # Photoshop settings group
        ps_group = QtWidgets.QGroupBox("Photoshop Settings")
        ps_layout = QtWidgets.QVBoxLayout(ps_group)
        
        # Auto-detect checkbox
        self.auto_detect_cb = QtWidgets.QCheckBox("Auto-detect Photoshop installation")
        self.auto_detect_cb.toggled.connect(self.on_auto_detect_toggled)
        ps_layout.addWidget(self.auto_detect_cb)
        
        # Manual path selection
        path_layout = QtWidgets.QHBoxLayout()
        path_layout.addWidget(QtWidgets.QLabel("Photoshop Path:"))
        
        self.path_edit = QtWidgets.QLineEdit()
        self.path_edit.setPlaceholderText("Select Photoshop executable...")
        path_layout.addWidget(self.path_edit)
        
        self.browse_btn = QtWidgets.QPushButton("Browse...")
        self.browse_btn.clicked.connect(self.browse_photoshop)
        path_layout.addWidget(self.browse_btn)
        
        ps_layout.addLayout(path_layout)
        
        # Detected path info
        self.detected_label = QtWidgets.QLabel("")
        self.detected_label.setStyleSheet("color: #4CAF50; font-style: italic;")
        ps_layout.addWidget(self.detected_label)
        
        layout.addWidget(ps_group)
        
        # Illustrator settings group
        ai_group = QtWidgets.QGroupBox("Illustrator Settings")
        ai_layout = QtWidgets.QVBoxLayout(ai_group)
        
        # Auto-detect checkbox
        self.auto_detect_ai_cb = QtWidgets.QCheckBox("Auto-detect Illustrator installation")
        self.auto_detect_ai_cb.toggled.connect(self.on_auto_detect_ai_toggled)
        ai_layout.addWidget(self.auto_detect_ai_cb)
        
        # Manual path selection
        ai_path_layout = QtWidgets.QHBoxLayout()
        ai_path_layout.addWidget(QtWidgets.QLabel("Illustrator Path:"))
        
        self.ai_path_edit = QtWidgets.QLineEdit()
        self.ai_path_edit.setPlaceholderText("Select Illustrator executable...")
        ai_path_layout.addWidget(self.ai_path_edit)
        
        self.ai_browse_btn = QtWidgets.QPushButton("Browse...")
        self.ai_browse_btn.clicked.connect(self.browse_illustrator)
        ai_path_layout.addWidget(self.ai_browse_btn)
        
        ai_layout.addLayout(ai_path_layout)
        
        # Detected path info
        self.ai_detected_label = QtWidgets.QLabel("")
        self.ai_detected_label.setStyleSheet("color: #4CAF50; font-style: italic;")
        ai_layout.addWidget(self.ai_detected_label)
        
        layout.addWidget(ai_group)
        
        # Export settings group  
        export_group = QtWidgets.QGroupBox("Export Settings")
        export_layout = QtWidgets.QFormLayout(export_group)
        
        # Default save location
        save_layout = QtWidgets.QHBoxLayout()
        self.save_location_edit = QtWidgets.QLineEdit()
        save_layout.addWidget(self.save_location_edit)
        
        save_browse_btn = QtWidgets.QPushButton("Browse...")
        save_browse_btn.clicked.connect(self.browse_save_location)
        save_layout.addWidget(save_browse_btn)
        
        export_layout.addRow("Default Save Location:", save_layout)
        
        # PSD dimensions - custom controls
        width_layout = QtWidgets.QHBoxLayout()
        self.width_edit = QtWidgets.QLineEdit()
        self.width_edit.setFixedWidth(80)
        self.width_edit.setText("1024")
        self.width_edit.textChanged.connect(lambda: self._on_dimension_typed(True))
        width_minus_btn = QtWidgets.QPushButton("-")
        width_minus_btn.setFixedSize(25, 25)
        width_plus_btn = QtWidgets.QPushButton("+")
        width_plus_btn.setFixedSize(25, 25)
        
        width_minus_btn.clicked.connect(lambda: self._adjust_dimension(self.width_edit, -256, is_width=True))
        width_plus_btn.clicked.connect(lambda: self._adjust_dimension(self.width_edit, 256, is_width=True))
        
        width_layout.addWidget(self.width_edit)
        width_layout.addWidget(width_minus_btn)
        width_layout.addWidget(width_plus_btn)
        width_layout.addStretch()
        export_layout.addRow("PSD Width:", width_layout)
        
        # Resolution source info
        self.resolution_info_label = QtWidgets.QLabel("")
        self.resolution_info_label.setStyleSheet("color: #4CAF50; font-size: 10px; font-style: italic;")
        export_layout.addRow("", self.resolution_info_label)
        
        # Link dimensions checkbox
        self.link_dimensions_cb = QtWidgets.QCheckBox("🔗 Link Width & Height (Square)")
        self.link_dimensions_cb.setChecked(True)  # Default to linked
        self.link_dimensions_cb.setStyleSheet("color: #4CAF50; font-weight: bold;")
        
        # Refresh button for project resolution
        link_layout = QtWidgets.QHBoxLayout()
        link_layout.addWidget(self.link_dimensions_cb)
        
        self.refresh_resolution_btn = QtWidgets.QPushButton("🔄 Refresh from Project")
        self.refresh_resolution_btn.setFixedSize(120, 25)
        self.refresh_resolution_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 3px;
                font-size: 9px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.refresh_resolution_btn.clicked.connect(self.refresh_project_resolution)
        link_layout.addWidget(self.refresh_resolution_btn)
        link_layout.addStretch()
        
        export_layout.addRow("", link_layout)
        
        height_layout = QtWidgets.QHBoxLayout()
        self.height_edit = QtWidgets.QLineEdit()
        self.height_edit.setFixedWidth(80)
        self.height_edit.setText("1024")
        self.height_edit.textChanged.connect(lambda: self._on_dimension_typed(False))
        height_minus_btn = QtWidgets.QPushButton("-")
        height_minus_btn.setFixedSize(25, 25)
        height_plus_btn = QtWidgets.QPushButton("+")
        height_plus_btn.setFixedSize(25, 25)
        
        height_minus_btn.clicked.connect(lambda: self._adjust_dimension(self.height_edit, -256, is_width=False))
        height_plus_btn.clicked.connect(lambda: self._adjust_dimension(self.height_edit, 256, is_width=False))
        
        height_layout.addWidget(self.height_edit)
        height_layout.addWidget(height_minus_btn)
        height_layout.addWidget(height_plus_btn)
        height_layout.addStretch()
        export_layout.addRow("PSD Height:", height_layout)
        
        layout.addWidget(export_group)
        
        layout.addStretch()
        
        # Buttons
        button_layout = QtWidgets.QHBoxLayout()
        
        test_ps_btn = QtWidgets.QPushButton("Test Photoshop")
        test_ps_btn.clicked.connect(self.test_photoshop)
        button_layout.addWidget(test_ps_btn)
        
        test_ai_btn = QtWidgets.QPushButton("Test Illustrator")
        test_ai_btn.clicked.connect(self.test_illustrator)
        button_layout.addWidget(test_ai_btn)
        
        button_layout.addStretch()
        
        cancel_btn = QtWidgets.QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        save_btn = QtWidgets.QPushButton("Save")
        save_btn.clicked.connect(self.save_settings)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
    
    def _adjust_dimension(self, line_edit, adjustment, is_width=True):
        """Helper method to adjust dimension values with +/- buttons"""
        try:
            current_value = int(line_edit.text())
            new_value = max(256, min(8192, current_value + adjustment))
            line_edit.setText(str(new_value))
            
            # If dimensions are linked, update the other field too
            if hasattr(self, 'link_dimensions_cb') and self.link_dimensions_cb.isChecked():
                if is_width:
                    # Width changed, update height
                    self.height_edit.setText(str(new_value))
                else:
                    # Height changed, update width
                    self.width_edit.setText(str(new_value))
                    
        except ValueError:
            # If text is invalid, reset to default
            line_edit.setText("1024")
            if hasattr(self, 'link_dimensions_cb') and self.link_dimensions_cb.isChecked():
                # Also reset the other field if linked
                if is_width and hasattr(self, 'height_edit'):
                    self.height_edit.setText("1024")
                elif not is_width and hasattr(self, 'width_edit'):
                    self.width_edit.setText("1024")
    
    def _on_dimension_typed(self, is_width):
        """Handle manual typing in dimension fields"""
        if not (hasattr(self, 'link_dimensions_cb') and self.link_dimensions_cb.isChecked()):
            return
            
        # Prevent recursive updates
        if hasattr(self, '_updating_dimensions') and self._updating_dimensions:
            return
            
        try:
            self._updating_dimensions = True
            
            if is_width:
                # Width was typed, update height
                value = self.width_edit.text()
                if value.isdigit() and int(value) >= 256 and int(value) <= 8192:
                    self.height_edit.setText(value)
            else:
                # Height was typed, update width
                value = self.height_edit.text()
                if value.isdigit() and int(value) >= 256 and int(value) <= 8192:
                    self.width_edit.setText(value)
        except Exception:
            # Ignore errors during typing (incomplete input, etc.)
            pass
        finally:
            self._updating_dimensions = False
    
    def load_current_settings(self):
        """Load current settings into the UI"""
        self.auto_detect_cb.setChecked(self.settings.get("auto_detect_photoshop", True))
        self.path_edit.setText(self.settings.get("photoshop_path", ""))
        self.save_location_edit.setText(self.settings.get("default_save_location", os.path.expanduser("~/Desktop")))
        
        # Try to get resolution from current project, fallback to saved settings
        project_width, project_height = self.get_project_resolution()
        if project_width and project_height:
            self.width_edit.setText(str(project_width))
            self.height_edit.setText(str(project_height))
            # Update the settings with project resolution
            self.settings.set("psd_width", project_width)
            self.settings.set("psd_height", project_height)
            self.resolution_info_label.setText(f"📊 Using project resolution: {project_width}x{project_height}")
            self.resolution_info_label.setStyleSheet("color: #4CAF50; font-size: 10px; font-style: italic;")
        else:
            # Fallback to saved settings
            self.width_edit.setText(str(self.settings.get("psd_width", 1024)))
            self.height_edit.setText(str(self.settings.get("psd_height", 1024)))
            self.resolution_info_label.setText("⚠️ No project open - using saved settings")
            self.resolution_info_label.setStyleSheet("color: #FF9800; font-size: 10px; font-style: italic;")
            
        self.link_dimensions_cb.setChecked(self.settings.get("link_dimensions", True))
        
        self.on_auto_detect_toggled(self.auto_detect_cb.isChecked())
        self.update_detected_path()
        
        # Load Illustrator settings
        self.auto_detect_ai_cb.setChecked(self.settings.get("auto_detect_illustrator", True))
        self.ai_path_edit.setText(self.settings.get("illustrator_path", ""))
        
        # Set app choice
        export_app = self.settings.get("export_app", "photoshop")
        if export_app == "illustrator":
            self.ai_radio.setChecked(True)
        else:
            self.ps_radio.setChecked(True)
        
        self.on_auto_detect_ai_toggled(self.auto_detect_ai_cb.isChecked())
        self.update_ai_detected_path()
        self.on_app_choice_changed()
    
    def on_app_choice_changed(self):
        """Handle application choice change"""
        if self.ps_radio.isChecked():
            self.app_info_label.setText("Photoshop: Raster textures, photo-realistic materials")
            self.app_info_label.setStyleSheet("color: #007ACC; font-size: 10px; font-style: italic;")
        else:
            self.app_info_label.setText("Illustrator: Vector graphics, logos, patterns, clean designs")  
            self.app_info_label.setStyleSheet("color: #FF9500; font-size: 10px; font-style: italic;")
    
    def on_auto_detect_ai_toggled(self, checked):
        """Handle Illustrator auto-detect toggle"""
        self.ai_path_edit.setEnabled(not checked)
        self.ai_browse_btn.setEnabled(not checked)
        self.update_ai_detected_path()
    
    def update_ai_detected_path(self):
        """Update the detected Illustrator path label"""
        if self.auto_detect_ai_cb.isChecked():
            detected = self.settings.detect_illustrator_path()
            if detected:
                self.ai_detected_label.setText(f"Detected: {detected}")
                self.ai_detected_label.setStyleSheet("color: #4CAF50; font-style: italic;")
            else:
                self.ai_detected_label.setText("No Illustrator installation detected")
                self.ai_detected_label.setStyleSheet("color: #FF5722; font-style: italic;")
        else:
            self.ai_detected_label.setText("")
    
    def get_project_resolution(self):
        """Get the resolution from the current Substance Painter project"""
        try:
            import substance_painter.project
            import substance_painter.textureset
            
            # Check if a project is open
            if not substance_painter.project.is_open():
                return None, None
            
            # Get texture sets
            texture_sets = substance_painter.textureset.all_texture_sets()
            if not texture_sets:
                return None, None
            
            # Use the first texture set (most common case)
            texture_set = texture_sets[0]
            
            # Try different methods to get resolution
            try:
                # Method 1: Direct resolution attribute
                if hasattr(texture_set, 'resolution'):
                    res = texture_set.resolution
                    if hasattr(res, 'width') and hasattr(res, 'height'):
                        return res.width, res.height
                        
                # Method 2: get_resolution method
                if hasattr(texture_set, 'get_resolution'):
                    res = texture_set.get_resolution()
                    if hasattr(res, 'width') and hasattr(res, 'height'):
                        return res.width, res.height
                        
                # Method 3: Check if resolution is a tuple/list
                if hasattr(texture_set, 'resolution'):
                    res = texture_set.resolution
                    if isinstance(res, (list, tuple)) and len(res) >= 2:
                        return int(res[0]), int(res[1])
                        
            except Exception as e:
                substance_painter.logging.warning(f"Error getting texture set resolution: {e}")
            
            return None, None
            
        except Exception as e:
            substance_painter.logging.warning(f"Error accessing project resolution: {e}")
            return None, None
    
    def refresh_project_resolution(self):
        """Manually refresh resolution from the current project"""
        project_width, project_height = self.get_project_resolution()
        if project_width and project_height:
            self.width_edit.setText(str(project_width))
            self.height_edit.setText(str(project_height))
            self.resolution_info_label.setText(f"📊 Updated from project: {project_width}x{project_height}")
            self.resolution_info_label.setStyleSheet("color: #4CAF50; font-size: 10px; font-style: italic;")
        else:
            self.resolution_info_label.setText("⚠️ No project open or resolution not found")
            self.resolution_info_label.setStyleSheet("color: #FF5722; font-size: 10px; font-style: italic;")
    
    def on_auto_detect_toggled(self, checked):
        """Handle auto-detect toggle"""
        self.path_edit.setEnabled(not checked)
        self.browse_btn.setEnabled(not checked)
        self.update_detected_path()
    
    def update_detected_path(self):
        """Update the detected path label"""
        if self.auto_detect_cb.isChecked():
            detected = self.settings.detect_photoshop_path()
            if detected:
                self.detected_label.setText(f"Detected: {detected}")
                self.detected_label.setStyleSheet("color: #4CAF50; font-style: italic;")
            else:
                self.detected_label.setText("No Photoshop installation detected")
                self.detected_label.setStyleSheet("color: #FF5722; font-style: italic;")
        else:
            self.detected_label.setText("")
    
    def browse_photoshop(self):
        """Browse for Photoshop executable"""
        system = platform.system()
        
        if system == "Darwin":  # macOS
            file_filter = "Applications (*.app);;All Files (*)"
            file_path = QtWidgets.QFileDialog.getOpenFileName(
                self, "Select Photoshop", "/Applications", file_filter
            )[0]
        elif system == "Windows":
            file_filter = "Executables (*.exe);;All Files (*.*)"
            file_path = QtWidgets.QFileDialog.getOpenFileName(
                self, "Select Photoshop", "C:\\Program Files\\Adobe", file_filter
            )[0]
        else:  # Linux
            file_filter = "All Files (*)"
            file_path = QtWidgets.QFileDialog.getOpenFileName(
                self, "Select Photoshop", "/usr/local/bin", file_filter
            )[0]
        
        if file_path:
            self.path_edit.setText(file_path)
    
    def browse_illustrator(self):
        """Browse for Illustrator executable"""
        system = platform.system()
        
        if system == "Darwin":  # macOS
            file_filter = "Applications (*.app);;All Files (*)"
            file_path = QtWidgets.QFileDialog.getOpenFileName(
                self, "Select Illustrator", "/Applications", file_filter
            )[0]
        elif system == "Windows":
            file_filter = "Executables (*.exe);;All Files (*.*)"
            file_path = QtWidgets.QFileDialog.getOpenFileName(
                self, "Select Illustrator", "C:\\Program Files\\Adobe", file_filter
            )[0]
        else:  # Linux
            file_filter = "All Files (*)"
            file_path = QtWidgets.QFileDialog.getOpenFileName(
                self, "Select Illustrator", "/usr/local/bin", file_filter
            )[0]
        
        if file_path:
            self.ai_path_edit.setText(file_path)
    
    def browse_save_location(self):
        """Browse for default save location"""
        directory = QtWidgets.QFileDialog.getExistingDirectory(
            self, "Select Default Save Location", self.save_location_edit.text()
        )
        if directory:
            self.save_location_edit.setText(directory)
    
    def test_photoshop(self):
        """Test Photoshop connection"""
        if self.auto_detect_cb.isChecked():
            ps_path = self.settings.detect_photoshop_path()
        else:
            ps_path = self.path_edit.text()
        
        if not ps_path or not os.path.exists(ps_path):
            QtWidgets.QMessageBox.warning(self, "Test Failed", "Photoshop path not found!")
            return
        
        try:
            if platform.system() == "Darwin":
                subprocess.run(['open', '-a', ps_path], timeout=10, check=True)
            elif platform.system() == "Windows":
                subprocess.run([ps_path], timeout=10, check=True)
            else:  # Linux
                subprocess.run([ps_path], timeout=10, check=True)
            
            QtWidgets.QMessageBox.information(self, "Test Successful", "Photoshop launched successfully!")
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Test Failed", f"Failed to launch Photoshop: {e}")
    
    def test_illustrator(self):
        """Test Illustrator connection"""
        if self.auto_detect_ai_cb.isChecked():
            ai_path = self.settings.detect_illustrator_path()
        else:
            ai_path = self.ai_path_edit.text()
        
        if not ai_path or not os.path.exists(ai_path):
            QtWidgets.QMessageBox.warning(self, "Test Failed", "Illustrator path not found!")
            return
        
        try:
            if platform.system() == "Darwin":
                subprocess.run(['open', '-a', ai_path], timeout=10, check=True)
            elif platform.system() == "Windows":
                subprocess.run([ai_path], timeout=10, check=True)
            else:  # Linux
                subprocess.run([ai_path], timeout=10, check=True)
            
            QtWidgets.QMessageBox.information(self, "Test Successful", "Illustrator launched successfully!")
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Test Failed", f"Failed to launch Illustrator: {e}")
    
    def save_settings(self):
        """Save settings and close dialog"""
        self.settings.set("auto_detect_photoshop", self.auto_detect_cb.isChecked())
        self.settings.set("photoshop_path", self.path_edit.text())
        self.settings.set("auto_detect_illustrator", self.auto_detect_ai_cb.isChecked())
        self.settings.set("illustrator_path", self.ai_path_edit.text())
        self.settings.set("export_app", "illustrator" if self.ai_radio.isChecked() else "photoshop")
        self.settings.set("default_save_location", self.save_location_edit.text())
        self.settings.set("link_dimensions", self.link_dimensions_cb.isChecked())
        try:
            self.settings.set("psd_width", int(self.width_edit.text()))
        except ValueError:
            self.settings.set("psd_width", 1024)
        
        try:
            self.settings.set("psd_height", int(self.height_edit.text()))
        except ValueError:
            self.settings.set("psd_height", 1024)
        
        if self.settings.save_settings():
            self.accept()
        else:
            QtWidgets.QMessageBox.warning(self, "Save Failed", "Failed to save settings!")

class ChannelSelectionDialog(QtWidgets.QDialog):
    def __init__(self, settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.export_app = settings.get("export_app", "photoshop")
        self.file_ext = ".ai" if self.export_app == "illustrator" else ".psd"
        self.app_name = "Illustrator" if self.export_app == "illustrator" else "Photoshop"
        
        self.setWindowTitle(f"Export Channels to {self.file_ext.upper()}")
        # Use Tool window flags for non-modal behavior
        self.setWindowFlags(
            QtCore.Qt.WindowType.Tool | 
            QtCore.Qt.WindowType.WindowStaysOnTopHint |
            QtCore.Qt.WindowType.WindowCloseButtonHint
        )
        self.setModal(False)
        self.resize(450, 600)
        self.channel_checkboxes = []
        self.texture_set = None
        self.fill_layer = None
        self.setup_ui()
        
    def setup_ui(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
                font-size: 12px;
            }
            QCheckBox {
                color: #ffffff;
                font-size: 12px;
            }
            QPushButton {
                background-color: #404040;
                border: 1px solid #666;
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #505050;
            }
        """)
        
        layout = QtWidgets.QVBoxLayout(self)
        
        title_label = QtWidgets.QLabel(f"Export Channels to {self.file_ext.upper()}")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title_label)
        
        self.status_label = QtWidgets.QLabel("")
        layout.addWidget(self.status_label)
        
        # Add info label with dynamic text
        if self.export_app == "illustrator":
            info_text = "AI files will be created and applied to active channels"
            info_color = "#FF9500"  # Orange for Illustrator
            icon = "🎯"
        else:
            info_text = "PSDs will be created and applied to active channels"
            info_color = "#4CAF50"  # Green for Photoshop
            icon = "🎨"
            
        info_label = QtWidgets.QLabel(f"{icon} {info_text}")
        info_label.setStyleSheet(f"color: {info_color}; font-style: italic;")
        layout.addWidget(info_label)
        
        # Add workflow hint
        if self.export_app == "illustrator":
            hint_text = "Perfect for: Logos, patterns, typography, clean vector graphics"
        else:
            hint_text = "Perfect for: Photo-realistic textures, digital painting, complex materials"
            
        hint_label = QtWidgets.QLabel(f"💡 {hint_text}")
        hint_label.setStyleSheet("color: #888; font-size: 10px; font-style: italic; margin-bottom: 10px;")
        layout.addWidget(hint_label)
        
        self.scroll_area = QtWidgets.QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setMaximumHeight(280)
        
        self.scroll_widget = QtWidgets.QWidget()
        self.scroll_layout = QtWidgets.QVBoxLayout(self.scroll_widget)
        self.scroll_area.setWidget(self.scroll_widget)
        layout.addWidget(self.scroll_area)
        
        button_layout = QtWidgets.QHBoxLayout()
        
        refresh_btn = QtWidgets.QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_channels)
        
        export_btn_text = f"Export {self.file_ext.upper()} Files"
        create_btn = QtWidgets.QPushButton(export_btn_text)
        create_btn.clicked.connect(self.accept)
        
        # Style the export button based on app
        if self.export_app == "illustrator":
            create_btn.setStyleSheet("""
                QPushButton {
                    background-color: #FF9500;
                    color: white;
                    font-weight: bold;
                    padding: 8px 16px;
                    border: none;
                    border-radius: 4px;
                }
                QPushButton:hover {
                    background-color: #e8840d;
                }
            """)
        else:
            create_btn.setStyleSheet("""
                QPushButton {
                    background-color: #007ACC;
                    color: white;
                    font-weight: bold;
                    padding: 8px 16px;
                    border: none;
                    border-radius: 4px;
                }
                QPushButton:hover {
                    background-color: #005a9e;
                }
            """)
        
        cancel_btn = QtWidgets.QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(refresh_btn)
        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(create_btn)
        
        layout.addLayout(button_layout)
        self.refresh_channels()
    
    def refresh_channels(self):
        try:
            # Clear existing
            for checkbox in self.channel_checkboxes:
                checkbox.setParent(None)
                checkbox.deleteLater()
            self.channel_checkboxes.clear()
            
            while self.scroll_layout.count():
                child = self.scroll_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()
            
            # Get current selection
            self.texture_set, self.fill_layer = self.get_selected_fill_layer()
            
            if not self.texture_set or not self.fill_layer:
                self.status_label.setText("ERROR: No fill layer selected")
                return
            
            # Discover channels
            all_channels = self.discover_channels()
            
            if not all_channels:
                self.status_label.setText("No channels found")
                return
            
            # Separate active and inactive
            active_channels = [ch for ch in all_channels if ch[2]]
            inactive_channels = [ch for ch in all_channels if not ch[2]]
            
            self.status_label.setText(f"Found {len(all_channels)} channels ({len(active_channels)} active)")
            
            # Add active channels
            if active_channels:
                active_label = QtWidgets.QLabel("✓ Active Channels:")
                active_label.setStyleSheet("font-weight: bold; color: #4CAF50;")
                self.scroll_layout.addWidget(active_label)
                
                for channel_obj, channel_name, is_active in active_channels:
                    checkbox = QtWidgets.QCheckBox(f"✓ {channel_name}")
                    checkbox.setChecked(True)
                    checkbox.setStyleSheet("color: #4CAF50;")
                    checkbox.channel = channel_obj
                    checkbox.channel_name = channel_name
                    self.channel_checkboxes.append(checkbox)
                    self.scroll_layout.addWidget(checkbox)
            
            # Add inactive channels
            if inactive_channels:
                inactive_label = QtWidgets.QLabel("○ Available Channels:")
                inactive_label.setStyleSheet("font-weight: bold; color: #FF9800;")
                self.scroll_layout.addWidget(inactive_label)
                
                for channel_obj, channel_name, is_active in inactive_channels:
                    checkbox = QtWidgets.QCheckBox(f"○ {channel_name}")
                    checkbox.setChecked(False)
                    checkbox.setStyleSheet("color: #FF9800;")
                    checkbox.channel = channel_obj
                    checkbox.channel_name = channel_name
                    self.channel_checkboxes.append(checkbox)
                    self.scroll_layout.addWidget(checkbox)
            
        except Exception as e:
            substance_painter.logging.error(f"Error refreshing channels: {e}")
            self.status_label.setText("Error refreshing channels")
    
    def discover_channels(self):
        try:
            # Get active channels from fill layer
            active_channels = set()
            try:
                if hasattr(self.fill_layer, 'active_channels'):
                    active_channels = self.fill_layer.active_channels
            except:
                pass
            
            discovered = []
            
            # Get all channels from texture set
            stack = self.texture_set.get_stack()
            if stack:
                try:
                    all_texture_channels = stack.all_channels()
                    
                    for channel in all_texture_channels:
                        name = self.get_channel_name(channel)
                        is_active = self.is_channel_active(channel, name, active_channels)
                        discovered.append((channel, name, is_active))
                        
                except Exception as e:
                    substance_painter.logging.error(f"Error getting channels: {e}")
            
            # Fallback to standard channels if none found
            if not discovered:
                discovered = self.get_standard_channels(active_channels)
            
            # Sort: active first, then by name
            discovered.sort(key=lambda x: (not x[2], x[1].lower()))
            return discovered
            
        except Exception as e:
            substance_painter.logging.error(f"Error discovering channels: {e}")
            return []
    
    def get_channel_name(self, channel):
        try:
            if hasattr(channel, 'name') and channel.name:
                return str(channel.name)
            elif hasattr(channel, 'get_name'):
                name = channel.get_name()
                if name:
                    return str(name)
            else:
                channel_str = str(channel)
                if 'ChannelType.' in channel_str:
                    return channel_str.split('ChannelType.')[-1]
                return channel_str
        except:
            return "Unknown Channel"
    
    def is_channel_active(self, channel, channel_name, active_channels):
        try:
            if not active_channels:
                return False
            
            # Direct comparison
            if channel in active_channels:
                return True
            
            # Compare with each active channel
            for active_channel in active_channels:
                try:
                    if str(active_channel) == str(channel):
                        return True
                    if hasattr(active_channel, 'name') and active_channel.name == channel_name:
                        return True
                    if hasattr(active_channel, 'get_name'):
                        try:
                            if active_channel.get_name() == channel_name:
                                return True
                        except:
                            pass
                except:
                    continue
            
            return False
        except:
            return False
    
    def get_standard_channels(self, active_channels):
        try:
            standard = []
            
            if hasattr(substance_painter.layerstack, 'ChannelType'):
                channels = [
                    (substance_painter.layerstack.ChannelType.BaseColor, "Base Color"),
                    (substance_painter.layerstack.ChannelType.Roughness, "Roughness"),
                    (substance_painter.layerstack.ChannelType.Metallic, "Metallic"),
                    (substance_painter.layerstack.ChannelType.Normal, "Normal"),
                    (substance_painter.layerstack.ChannelType.Height, "Height"),
                    (substance_painter.layerstack.ChannelType.Opacity, "Opacity"),
                    (substance_painter.layerstack.ChannelType.Emissive, "Emissive"),
                ]
                
                for channel_type, channel_name in channels:
                    is_active = self.is_channel_active(channel_type, channel_name, active_channels)
                    standard.append((channel_type, channel_name, is_active))
            
            return standard
        except:
            return []
    
    def get_selected_channels(self):
        selected = []
        for checkbox in self.channel_checkboxes:
            if checkbox.isChecked():
                selected.append((checkbox.channel, checkbox.channel_name))
        return selected
    
    def get_selected_fill_layer(self):
        try:
            # Get active texture set
            texture_sets = substance_painter.textureset.all_texture_sets()
            if not texture_sets:
                return None, None
            
            active_set = texture_sets[0]  # Use first texture set
            
            # Get layer stack
            stack = active_set.get_stack()
            if not stack:
                return None, None
            
            # Get selected nodes
            selected_nodes = substance_painter.layerstack.get_selected_nodes(stack)
            
            # Find fill layer
            for node in selected_nodes:
                if self.is_fill_layer(node):
                    return active_set, node
                    
            return None, None
            
        except Exception as e:
            substance_painter.logging.error(f"Error getting fill layer: {e}")
            return None, None
    
    def is_fill_layer(self, node):
        try:
            if hasattr(node, 'get_type'):
                node_type = node.get_type()
                if hasattr(substance_painter.layerstack, 'NodeType'):
                    if node_type == substance_painter.layerstack.NodeType.FillLayer:
                        return True
            
            class_name = str(type(node))
            if 'Fill' in class_name:
                return True
            
            return False
        except:
            return False


class PSPBridgeWidget(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(QtCore.Qt.WindowType.Tool)
        self.setWindowTitle("Photoshop & Illustrator Export")
        
        # Set size policies to allow flexible resizing like other SP panels
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Preferred, QtWidgets.QSizePolicy.Policy.Preferred)
        
        # Set minimum size instead of fixed size
        self.setMinimumSize(QtCore.QSize(320, 300))
        
        # Set initial preferred size
        self.resize(450, 380)
        
        # Initialize settings
        self.settings = PSPBridgeSettings()
        
        # Project monitoring
        self.last_project_state = None
        self.last_project_name = None
        
        # Simple layout - following Adobe pattern
        layout = QtWidgets.QVBoxLayout()
        
        # Header with title and settings
        header_layout = QtWidgets.QHBoxLayout()
        
        title_label = QtWidgets.QLabel("Photoshop & Illustrator Export")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 10px;")
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        settings_btn = QtWidgets.QPushButton("⚙️ Settings")
        settings_btn.setFixedSize(80, 25)
        settings_btn.clicked.connect(self.show_settings)
        settings_btn.setStyleSheet("""
            QPushButton {
                background-color: #666;
                color: white;
                border: none;
                border-radius: 3px;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: #777;
            }
        """)
        header_layout.addWidget(settings_btn)
        
        layout.addLayout(header_layout)
        
        self.status_label = QtWidgets.QLabel("Plugin loaded")
        self.status_label.setStyleSheet("color: green; margin-bottom: 10px;")
        layout.addWidget(self.status_label)
        
        # Export app status
        self.app_status_label = QtWidgets.QLabel("")
        self.app_status_label.setStyleSheet("color: #4CAF50; font-size: 10px; margin-bottom: 5px;")
        layout.addWidget(self.app_status_label)
        self.update_app_status()
        
        # Simple log area - minimal and safe
        self.log_area = QtWidgets.QTextEdit()
        self.log_area.setReadOnly(True)
        
        # Set flexible size policy for better resizing
        self.log_area.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Expanding)
        self.log_area.setMinimumHeight(100)  # Minimum height instead of maximum
        
        self.log_area.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #ffffff;
                font-family: monospace;
                font-size: 10px;
                border: 1px solid #444;
            }
        """)
        # Limit to prevent memory issues
        self.log_area.document().setMaximumBlockCount(50)
        layout.addWidget(self.log_area)
        
        # Button layout
        button_layout = QtWidgets.QVBoxLayout()
        
        self.export_btn = QtWidgets.QPushButton("🎨 Export Channels to PSD")
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #007ACC;
                color: white;
                font-weight: bold;
                padding: 10px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #005a9e;
            }
        """)
        self.export_btn.clicked.connect(self.show_channel_dialog)
        button_layout.addWidget(self.export_btn)
        
        # Bottom button row
        bottom_layout = QtWidgets.QHBoxLayout()
        
        test_btn = QtWidgets.QPushButton("🔍 Test Connection")
        test_btn.clicked.connect(self.test_connection)
        bottom_layout.addWidget(test_btn)
        
        self.app_test_btn = QtWidgets.QPushButton("📷 Test App")
        self.app_test_btn.clicked.connect(self.test_current_app)
        bottom_layout.addWidget(self.app_test_btn)
        
        button_layout.addLayout(bottom_layout)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        # Initial log and start monitoring
        self.log("Photoshop & Illustrator Export loaded successfully")
        self.update_export_ui()  # Set initial UI state
        self.start_project_monitoring()
    
    def show_settings(self):
        """Show the settings dialog"""
        try:
            dialog = SettingsDialog(self.settings, self)
            if dialog.exec() == QtWidgets.QDialog.DialogCode.Accepted:
                self.log("Settings saved")
                self.update_app_status()
                self.update_export_ui()
            else:
                self.log("Settings cancelled")
        except Exception as e:
            self.log(f"Settings dialog error: {e}")
    
    def update_app_status(self):
        """Update the export app status label"""
        try:
            export_app = self.settings.get("export_app", "photoshop")
            
            if export_app == "illustrator":
                ai_path = self.settings.get_illustrator_path()
                if ai_path and os.path.exists(ai_path):
                    short_path = os.path.basename(ai_path)
                    self.app_status_label.setText(f"✓ Illustrator: {short_path}")
                    self.app_status_label.setStyleSheet("color: #FF9500; font-size: 10px; margin-bottom: 5px;")
                else:
                    self.app_status_label.setText("⚠ Illustrator not configured")
                    self.app_status_label.setStyleSheet("color: #FF9800; font-size: 10px; margin-bottom: 5px;")
            else:
                ps_path = self.settings.get_photoshop_path()
                if ps_path and os.path.exists(ps_path):
                    short_path = os.path.basename(ps_path)
                    self.app_status_label.setText(f"✓ Photoshop: {short_path}")
                    self.app_status_label.setStyleSheet("color: #007ACC; font-size: 10px; margin-bottom: 5px;")
                else:
                    self.app_status_label.setText("⚠ Photoshop not configured")
                    self.app_status_label.setStyleSheet("color: #FF9800; font-size: 10px; margin-bottom: 5px;")
        except Exception as e:
            self.app_status_label.setText("✗ App detection error")
            self.app_status_label.setStyleSheet("color: #FF5722; font-size: 10px; margin-bottom: 5px;")
    
    def update_export_ui(self):
        """Update UI based on selected export app"""
        try:
            export_app = self.settings.get("export_app", "photoshop")
            
            if export_app == "illustrator":
                self.export_btn.setText("🎯 Export Channels to AI")
                self.export_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #FF9500;
                        color: white;
                        font-weight: bold;
                        padding: 10px;
                        border: none;
                        border-radius: 4px;
                    }
                    QPushButton:hover {
                        background-color: #e8840d;
                    }
                """)
                self.app_test_btn.setText("🎯 Test Illustrator")
            else:
                self.export_btn.setText("🎨 Export Channels to PSD")
                self.export_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #007ACC;
                        color: white;
                        font-weight: bold;
                        padding: 10px;
                        border: none;
                        border-radius: 4px;
                    }
                    QPushButton:hover {
                        background-color: #005a9e;
                    }
                """)
                self.app_test_btn.setText("📷 Test Photoshop")
        except Exception as e:
            self.log(f"Error updating export UI: {e}")
    
    def test_current_app(self):
        """Test the currently selected export app"""
        try:
            export_app = self.settings.get("export_app", "photoshop")
            
            if export_app == "illustrator":
                self.test_illustrator_app()
            else:
                self.test_photoshop_app()
        except Exception as e:
            self.log(f"App test error: {e}")
    
    def test_illustrator_app(self):
        """Test Illustrator connection from main widget"""
        try:
            ai_path = self.settings.get_illustrator_path()
            if not ai_path or not os.path.exists(ai_path):
                self.log("⚠ Illustrator not found - check settings")
                return
            
            self.log(f"Testing Illustrator at: {ai_path}")
            
            if platform.system() == "Darwin":
                subprocess.run(['open', '-a', ai_path], timeout=10, check=True)
            elif platform.system() == "Windows":
                subprocess.run([ai_path], timeout=10, check=True)
            else:  # Linux
                subprocess.run([ai_path], timeout=10, check=True)
            
            self.log("✓ Illustrator launched successfully!")
        except subprocess.TimeoutExpired:
            self.log("⚠ Illustrator launch timeout")
        except Exception as e:
            self.log(f"✗ Illustrator test failed: {e}")
    
    def test_photoshop_app(self):
        """Test Photoshop connection from main widget"""
        try:
            ps_path = self.settings.get_photoshop_path()
            if not ps_path or not os.path.exists(ps_path):
                self.log("⚠ Photoshop not found - check settings")
                return
            
            self.log(f"Testing Photoshop at: {ps_path}")
            
            if platform.system() == "Darwin":
                subprocess.run(['open', '-a', ps_path], timeout=10, check=True)
            elif platform.system() == "Windows":
                subprocess.run([ps_path], timeout=10, check=True)
            else:  # Linux
                subprocess.run([ps_path], timeout=10, check=True)
            
            self.log("✓ Photoshop launched successfully!")
        except subprocess.TimeoutExpired:
            self.log("⚠ Photoshop launch timeout")
        except Exception as e:
            self.log(f"✗ Photoshop test failed: {e}")
    
    def test_photoshop(self):
        """Test Photoshop connection"""
        try:
            ps_path = self.settings.get_photoshop_path()
            if not ps_path or not os.path.exists(ps_path):
                self.log("⚠ Photoshop not found - check settings")
                return
            
            self.log(f"Testing Photoshop at: {ps_path}")
            
            if platform.system() == "Darwin":
                subprocess.run(['open', '-a', ps_path], timeout=10, check=True)
            elif platform.system() == "Windows":
                subprocess.run([ps_path], timeout=10, check=True)
            else:  # Linux
                subprocess.run([ps_path], timeout=10, check=True)
            
            self.log("✓ Photoshop launched successfully!")
        except subprocess.TimeoutExpired:
            self.log("⚠ Photoshop launch timeout")
        except Exception as e:
            self.log(f"✗ Photoshop test failed: {e}")
    
    def start_project_monitoring(self):
        """Start monitoring project state changes"""
        try:
            # Create timer for project monitoring
            self.project_timer = QtCore.QTimer()
            self.project_timer.timeout.connect(self.check_project_status)
            self.project_timer.start(2000)  # Check every 2 seconds
            
            # Initial check
            self.check_project_status()
            
        except Exception as e:
            self.log(f"Error starting project monitoring: {e}")
    
    def check_project_status(self):
        """Check for project state changes"""
        try:
            current_state = substance_painter.project.is_open()
            current_name = None
            
            # Get project name if open
            if current_state:
                try:
                    project_url = substance_painter.project.file_path()
                    if project_url:
                        current_name = os.path.basename(project_url)
                        if current_name.endswith('.spp'):
                            current_name = current_name[:-4]  # Remove .spp extension
                    else:
                        current_name = "Untitled Project"
                except:
                    current_name = "Unknown Project"
            
            # Check for state changes
            if self.last_project_state != current_state:
                if current_state:
                    self.log(f"📂 Project opened: {current_name}")
                    self.status_label.setText(f"Project: {current_name}")
                    self.status_label.setStyleSheet("color: green; margin-bottom: 10px;")
                    
                    # Log additional project info
                    self.log_project_info()
                else:
                    self.log("📂 Project closed")
                    self.status_label.setText("No project open")
                    self.status_label.setStyleSheet("color: orange; margin-bottom: 10px;")
                
                self.last_project_state = current_state
                self.last_project_name = current_name
            
            # Check for project name changes (Save As, etc.)
            elif current_state and self.last_project_name != current_name:
                self.log(f"📂 Project renamed: {current_name}")
                self.status_label.setText(f"Project: {current_name}")
                self.last_project_name = current_name
        
        except Exception as e:
            # Don't log monitoring errors as they're not critical
            pass
    
    def log_project_info(self):
        """Log detailed project information when a project is opened"""
        try:
            if not substance_painter.project.is_open():
                return
            
            # Get texture sets
            texture_sets = substance_painter.textureset.all_texture_sets()
            self.log(f"  └─ {len(texture_sets)} texture sets found")
            
            # Log texture set names and info
            for i, ts in enumerate(texture_sets):
                try:
                    ts_name = ts.name if hasattr(ts, 'name') else f"TextureSet_{i+1}"
                    
                    # Get channel count
                    stack = ts.get_stack()
                    channel_count = 0
                    if stack:
                        try:
                            channels = stack.all_channels()
                            channel_count = len(channels)
                        except:
                            pass
                    
                    # Get resolution
                    resolution = "Unknown"
                    try:
                        if hasattr(ts, 'resolution'):
                            res = ts.resolution
                            if hasattr(res, 'width') and hasattr(res, 'height'):
                                resolution = f"{res.width}x{res.height}"
                        elif hasattr(ts, 'get_resolution'):
                            res = ts.get_resolution()
                            if hasattr(res, 'width') and hasattr(res, 'height'):
                                resolution = f"{res.width}x{res.height}"
                    except:
                        pass
                    
                    self.log(f"    • {ts_name} ({resolution}, {channel_count} channels)")
                    
                except Exception as e:
                    self.log(f"    • TextureSet_{i+1} (info unavailable)")
            
        except Exception as e:
            self.log(f"  └─ Error getting project info: {e}")
    
    def log(self, message):
        """Simple logging method"""
        try:
            print(f"Photoshop & Illustrator Export: {message}")
            
            # Simple UI logging
            if hasattr(self, 'log_area') and self.log_area:
                try:
                    self.log_area.append(f"[{QtCore.QTime.currentTime().toString()}] {message}")
                except:
                    pass  # Ignore UI logging errors
            
            # SP logging
            try:
                substance_painter.logging.info(f"Photoshop & Illustrator Export: {message}")
            except:
                pass
        except:
            pass
    
    def test_connection(self):
        try:
            self.log("=== Testing Connection ===")
            
            if substance_painter.project.is_open():
                self.log("✓ Project is open")
                self.status_label.setText("Project loaded - Ready!")
                self.status_label.setStyleSheet("color: green; margin-bottom: 10px;")
                
                texture_sets = substance_painter.textureset.all_texture_sets()
                self.log(f"✓ Found {len(texture_sets)} texture sets")
                
                if texture_sets:
                    stack = texture_sets[0].get_stack()
                    if stack:
                        channels = stack.all_channels()
                        self.log(f"✓ Found {len(channels)} channels in first texture set")
            else:
                self.log("✗ No project open")
                self.status_label.setText("No project open")
                self.status_label.setStyleSheet("color: orange; margin-bottom: 10px;")
            
            self.log("=== Test Complete ===")
            
        except Exception as e:
            self.log(f"Test failed: {e}")
    
    def show_channel_dialog(self):
        try:
            if not substance_painter.project.is_open():
                self.log("ERROR: No project open")
                return
            
            self.log("Opening channel selection dialog...")
            
            # Create non-modal dialog with no parent for true independence
            dialog = ChannelSelectionDialog(self.settings, None)
            
            # Store reference to prevent garbage collection
            if not hasattr(self, 'active_dialogs'):
                self.active_dialogs = []
            self.active_dialogs.append(dialog)
            
            # Connect signals for when dialog closes
            def handle_accepted():
                try:
                    selected = dialog.get_selected_channels()
                    
                    if selected:
                        self.log(f"Creating PSDs for {len(selected)} channels...")
                        self.create_psds(dialog.texture_set, dialog.fill_layer, selected)
                    else:
                        self.log("No channels selected")
                except Exception as e:
                    self.log(f"Dialog result error: {e}")
                finally:
                    # Clean up reference
                    if dialog in self.active_dialogs:
                        self.active_dialogs.remove(dialog)
                    dialog.deleteLater()
            
            def handle_rejected():
                try:
                    self.log("Dialog cancelled")
                except Exception as e:
                    self.log(f"Dialog cancel error: {e}")
                finally:
                    # Clean up reference
                    if dialog in self.active_dialogs:
                        self.active_dialogs.remove(dialog)
                    dialog.deleteLater()
            
            # Connect signals
            dialog.accepted.connect(handle_accepted)
            dialog.rejected.connect(handle_rejected)
            
            # Show non-modal dialog
            dialog.show()
            dialog.raise_()
            dialog.activateWindow()
                
        except Exception as e:
            self.log(f"Dialog error: {e}")
    
    def create_psds(self, texture_set, fill_layer, selected_channels):
        try:
            export_app = self.settings.get("export_app", "photoshop")
            file_ext = ".ai" if export_app == "illustrator" else ".psd"
            app_name = "Illustrator" if export_app == "illustrator" else "Photoshop"
            
            # Get save directory using settings default
            default_location = self.settings.get("default_save_location", os.path.expanduser("~/Desktop"))
            save_dir = QtWidgets.QFileDialog.getExistingDirectory(
                self, f"Save {file_ext.upper()} Files", default_location
            )
            
            if not save_dir:
                self.log("Save cancelled")
                return
            
            created_files = []
            
            # Create files and immediately apply to active channels
            for channel, channel_name in selected_channels:
                try:
                    # Create filename
                    safe_name = channel_name.replace(" ", "").replace("/", "_")
                    filename = f"{texture_set.name}_{safe_name}{file_ext}"
                    filepath = os.path.join(save_dir, filename)
                    
                    # Create file using settings dimensions
                    width = self.settings.get("psd_width", 1024)
                    height = self.settings.get("psd_height", 1024)
                    
                    if export_app == "illustrator":
                        success = self.create_ai_file(filepath, width, height)
                    else:
                        success = self.create_psd(filepath, width, height)
                    
                    if success:
                        self.log(f"Created: {filename}")
                        created_files.append(filepath)
                        
                        # Import and apply to the specific channel
                        if self.import_and_apply_to_channel(fill_layer, channel, channel_name, filepath):
                            self.log(f"✓ Applied {channel_name} to fill layer")
                        else:
                            self.log(f"✗ Failed to apply {channel_name}")
                    else:
                        self.log(f"Failed to create: {filename}")
                        
                except Exception as e:
                    self.log(f"Error processing {channel_name}: {e}")
            
            self.log(f"Created {len(created_files)} {file_ext.upper()} files")
            
            # Open in selected app - Painter will auto-reload when they're saved
            if created_files:
                if export_app == "illustrator":
                    self.open_in_illustrator(created_files)
                    self.log("🎯 AI files opened in Illustrator - edit and save to see changes in Painter!")
                else:
                    self.open_in_photoshop(created_files)
                    self.log("🎨 PSDs opened in Photoshop - edit and save to see changes in Painter!")
            
        except Exception as e:
            self.log(f"File creation error: {e}")
    
    def import_and_apply_to_channel(self, fill_layer, channel, channel_name, filepath):
        """Import file and apply it using the correct API signature"""
        try:
            self.log(f"Importing {filepath} for channel {channel_name}")
            
            # Check file type and handle accordingly
            file_ext = os.path.splitext(filepath)[1].lower()
            self.log(f"File extension: {file_ext}")
            
            # Add specific handling for AI files
            if file_ext == '.ai':
                self.log("Importing AI file - using Substance Painter's AI import capabilities")
                
            # Import as BASE_MATERIAL since that's working
            self.log(f"Starting import_project_resource for {file_ext} file...")
            resource = substance_painter.resource.import_project_resource(
                filepath, 
                substance_painter.resource.Usage.BASE_MATERIAL
            )
            self.log(f"Import_project_resource completed for {file_ext} file")
            
            if not resource:
                self.log(f"Failed to import {filepath}")
                return False
            
            resource_id = resource.identifier()
            self.log(f"✓ Imported resource: {resource_id}")
            
            success = False
            
            # The correct method based on the error messages:
            # set_source() accepts ResourceID directly (not string)
            # and needs the channel type enum (not string)
            
            try:
                # Use the channel object (ChannelType enum) and ResourceID object
                self.log(f"Trying set_source with channel={channel}, resource_id={resource_id}")
                fill_layer.set_source(channel, resource_id)
                self.log(f"✓ Applied {channel_name} using set_source with correct types")
                success = True
            except Exception as e:
                self.log(f"set_source with correct types failed: {e}")
            
            # Alternative: Try with the source mode approach
            if not success:
                try:
                    # Some fill layers might need to be in the right source mode first
                    current_mode = fill_layer.source_mode()
                    self.log(f"Current source mode: {current_mode}")
                    
                    # Try setting source again
                    fill_layer.set_source(channel, resource_id)
                    self.log(f"✓ Applied {channel_name} after checking source mode")
                    success = True
                except Exception as e:
                    self.log(f"Source mode approach failed: {e}")
            
            if success:
                # Force UI refresh
                try:
                    substance_painter.ui.update()
                except:
                    pass
                return True
            else:
                self.log(f"✗ Failed to apply {channel_name}")
                self.log(f"Resource {resource_id} imported but not applied to layer")
                return False
                
        except Exception as e:
            self.log(f"Error in import_and_apply_to_channel: {e}")
            import traceback
            self.log(f"Traceback: {traceback.format_exc()}")
            return False
    
    def get_channel_key(self, channel_name):
        """Convert channel name to the key expected by the API"""
        # Map common channel names to their API keys
        channel_mapping = {
            "Base Color": "baseColor",
            "BaseColor": "baseColor", 
            "Normal": "normal",
            "Roughness": "roughness",
            "Metallic": "metallic",
            "Height": "height",
            "Opacity": "opacity",
            "Emissive": "emissive",
            "Scattering": "scattering"
        }
        
        # Return mapped key or fallback to lowercase version
        return channel_mapping.get(channel_name, channel_name.lower())
    
    def create_psd(self, filepath, width=1024, height=1024):
        """Create a PSD file, with fallback to PNG if ImageMagick is not available"""
        try:
            # Try ImageMagick first (if available)
            try:
                cmd = ['magick', '-size', f'{width}x{height}', 'xc:white', filepath]
                result = subprocess.run(cmd, capture_output=True, timeout=30, check=False)
                if result.returncode == 0 and os.path.exists(filepath):
                    return True
            except (subprocess.TimeoutExpired, FileNotFoundError):
                # ImageMagick not available or timed out
                pass
            
            # Fallback: create simple PNG (Photoshop can open PNG files)
            png_path = filepath.replace('.psd', '.png') if filepath.endswith('.psd') else filepath
            self.create_png(png_path, width, height)
            
            # If we created a PNG instead of PSD, update the filepath reference
            if png_path != filepath:
                # Rename to .psd extension so Photoshop treats it properly
                if os.path.exists(png_path):
                    os.rename(png_path, filepath)
            
            return os.path.exists(filepath)
            
        except Exception as e:
            self.log(f"PSD creation error: {e}")
            return False
    
    def create_png(self, filepath, width, height):
        import struct
        import zlib
        
        # Simple PNG creation
        def write_png(filename, w, h):
            png_sig = b'\x89PNG\r\n\x1a\n'
            ihdr_data = struct.pack('>2I5B', w, h, 8, 2, 0, 0, 0)
            ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data) & 0xffffffff
            ihdr = struct.pack('>I', len(ihdr_data)) + b'IHDR' + ihdr_data + struct.pack('>I', ihdr_crc)
            
            row_data = b'\x00' + b'\xff\xff\xff' * w
            raw_data = row_data * h
            compressed = zlib.compress(raw_data)
            idat_crc = zlib.crc32(b'IDAT' + compressed) & 0xffffffff
            idat = struct.pack('>I', len(compressed)) + b'IDAT' + compressed + struct.pack('>I', idat_crc)
            
            iend_crc = zlib.crc32(b'IEND') & 0xffffffff
            iend = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', iend_crc)
            
            with open(filename, 'wb') as f:
                f.write(png_sig + ihdr + idat + iend)
        
        write_png(filepath, width, height)
    
    def create_ai_file(self, filepath, width=1024, height=1024):
        """Create a very simple AI file that Substance Painter can import without hanging"""
        try:
            # Create an extremely minimal but valid AI file
            # This is the simplest possible AI format that Illustrator can open
            minimal_ai_content = f'''%!PS-Adobe-3.0
%%Creator: Photoshop & Illustrator Export
%%BoundingBox: 0 0 {width} {height}
%%HiResBoundingBox: 0 0 {width} {height}
%%DocumentData: Clean7Bit
%%EndComments

% Simple white background
newpath
0 0 moveto
{width} 0 lineto
{width} {height} lineto
0 {height} lineto
closepath
1 1 1 setrgbcolor
fill

% End document
showpage
%%EOF'''
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(minimal_ai_content)
            
            return os.path.exists(filepath)
            
        except Exception as e:
            self.log(f"AI file creation error: {e}")
            # Ultimate fallback: create an even simpler file
            try:
                ultra_minimal = f'''%!PS-Adobe-3.0
%%BoundingBox: 0 0 {width} {height}
%%EOF'''
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(ultra_minimal)
                return os.path.exists(filepath)
            except Exception as e2:
                self.log(f"Fallback AI creation also failed: {e2}")
                return False
    
    def open_in_illustrator(self, files):
        try:
            ai_path = self.settings.get_illustrator_path()
            
            if not ai_path or not os.path.exists(ai_path):
                self.log("⚠ Illustrator not found - check settings")
                return
            
            self.log(f"Opening {len(files)} files in Illustrator...")
            
            system = platform.system()
            if system == "Darwin":  # macOS
                cmd = ['open', '-a', ai_path] + files
                subprocess.run(cmd, timeout=30)
            elif system == "Windows":  # Windows
                # On Windows, we need to pass files as arguments to Illustrator.exe
                cmd = [ai_path] + files
                subprocess.run(cmd, timeout=30)
            else:  # Linux
                # Linux approach - might vary depending on installation
                for file_path in files:
                    cmd = [ai_path, file_path]
                    subprocess.run(cmd, timeout=30)
            
            self.log(f"✓ Opened {len(files)} files in Illustrator")
                
        except subprocess.TimeoutExpired:
            self.log("⚠ Illustrator open timeout")
        except Exception as e:
            self.log(f"✗ Illustrator open error: {e}")
    
    def open_in_photoshop(self, files):
        try:
            ps_path = self.settings.get_photoshop_path()
            
            if not ps_path or not os.path.exists(ps_path):
                self.log("⚠ Photoshop not found - check settings")
                return
            
            self.log(f"Opening {len(files)} files in Photoshop...")
            
            system = platform.system()
            if system == "Darwin":  # macOS
                cmd = ['open', '-a', ps_path] + files
                subprocess.run(cmd, timeout=30)
            elif system == "Windows":  # Windows
                # On Windows, we need to pass files as arguments to Photoshop.exe
                cmd = [ps_path] + files
                subprocess.run(cmd, timeout=30)
            else:  # Linux
                # Linux approach - might vary depending on installation
                for file_path in files:
                    cmd = [ps_path, file_path]
                    subprocess.run(cmd, timeout=30)
            
            self.log(f"✓ Opened {len(files)} files in Photoshop")
                
        except subprocess.TimeoutExpired:
            self.log("⚠ Photoshop open timeout")
        except Exception as e:
            self.log(f"✗ Photoshop open error: {e}")


def start_plugin():
    """Start Photoshop & Illustrator Export plugin using Adobe pattern"""
    global MAIN_WINDOW
    
    try:
        # Create main window with proper parent
        MAIN_WINDOW = PSPBridgeWidget(substance_painter.ui.get_main_window())
        
        # Add to Substance Painter UI
        substance_painter.ui.add_dock_widget(MAIN_WINDOW)
        WIDGETS.append(MAIN_WINDOW)
        
        # Add toolbar button
        button = QtWidgets.QToolButton()
        button.setText("PS & AI")
        button.setToolTip("Photoshop & Illustrator Export")
        button.clicked.connect(lambda: MAIN_WINDOW.show())
        
        substance_painter.ui.add_plugins_toolbar_widget(button)
        WIDGETS.append(button)
        
        substance_painter.logging.info("Photoshop & Illustrator Export started")
        
    except Exception as e:
        substance_painter.logging.error(f"Failed to start Photoshop & Illustrator Export: {e}")


def close_plugin():
    """Close Photoshop & Illustrator Export plugin using Adobe pattern"""
    global MAIN_WINDOW
    
    try:
        # Stop project monitoring timer if it exists
        if MAIN_WINDOW and hasattr(MAIN_WINDOW, 'project_timer'):
            try:
                MAIN_WINDOW.project_timer.stop()
                MAIN_WINDOW.project_timer.deleteLater()
            except:
                pass
        
        # Clean up any active dialogs
        if MAIN_WINDOW and hasattr(MAIN_WINDOW, 'active_dialogs'):
            for dialog in MAIN_WINDOW.active_dialogs:
                try:
                    dialog.close()
                    dialog.deleteLater()
                except:
                    pass
        
        # Clean up all widgets
        for widget in WIDGETS:
            substance_painter.ui.delete_ui_element(widget)
        
        # Clear references
        WIDGETS.clear()
        MAIN_WINDOW = None
        
        substance_painter.logging.info("Photoshop & Illustrator Export closed")
        
    except Exception as e:
        substance_painter.logging.error(f"Error closing Photoshop & Illustrator Export: {e}")


if __name__ == "__main__":
    start_plugin()