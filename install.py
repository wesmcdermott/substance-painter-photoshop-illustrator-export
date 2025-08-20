#!/usr/bin/env python3
"""
Photoshop & Illustrator Export Plugin Installer
Helps users install the Photoshop & Illustrator Export plugin for Substance Painter
"""

import os
import sys
import shutil
import platform
from pathlib import Path

def get_substance_painter_plugins_dir():
    """Get the Substance Painter plugins directory based on OS"""
    system = platform.system()
    
    if system == "Windows":
        base_path = os.path.expandvars(r"%USERPROFILE%\Documents\Adobe\Adobe Substance 3D Painter\python\plugins")
    elif system == "Darwin":  # macOS
        base_path = os.path.expanduser("~/Documents/Adobe/Adobe Substance 3D Painter/python/plugins")
    else:  # Linux
        base_path = os.path.expanduser("~/Documents/Adobe/Adobe Substance 3D Painter/python/plugins")
    
    return Path(base_path)

def create_plugins_directory(plugins_dir):
    """Create the plugins directory if it doesn't exist"""
    try:
        plugins_dir.mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        print(f"❌ Error creating plugins directory: {e}")
        return False

def install_plugin(source_dir, target_dir):
    """Install the plugin by copying files"""
    try:
        # Remove existing installation if it exists
        if target_dir.exists():
            print(f"🔄 Removing existing installation at {target_dir}")
            shutil.rmtree(target_dir)
        
        # Copy the plugin files
        print(f"📁 Copying plugin files to {target_dir}")
        shutil.copytree(source_dir, target_dir)
        
        # Verify installation
        required_files = ["__init__.py", "README.md", "LICENSE"]
        for file in required_files:
            if not (target_dir / file).exists():
                print(f"⚠️  Warning: {file} not found in installation")
        
        return True
        
    except Exception as e:
        print(f"❌ Error installing plugin: {e}")
        return False

def main():
    print("🎨 Photoshop & Illustrator Export Plugin Installer")
    print("=" * 55)
    print()
    
    # Get current directory (should contain the plugin files)
    source_dir = Path(__file__).parent
    
    # Check if we're in the right directory
    if not (source_dir / "__init__.py").exists():
        print("❌ Error: __init__.py not found in current directory")
        print("Please run this installer from the photoshop_illustrator_export plugin directory")
        sys.exit(1)
    
    # Get target directory
    plugins_dir = get_substance_painter_plugins_dir()
    target_dir = plugins_dir / "photoshop_illustrator_export"
    
    print(f"📂 Source: {source_dir}")
    print(f"📂 Target: {target_dir}")
    print()
    
    # Create plugins directory if needed
    if not plugins_dir.exists():
        print("📁 Creating Substance Painter plugins directory...")
        if not create_plugins_directory(plugins_dir):
            sys.exit(1)
    
    # Install the plugin
    print("🚀 Installing Photoshop & Illustrator Export plugin...")
    if install_plugin(source_dir, target_dir):
        print()
        print("✅ Installation successful!")
        print()
        print("Next steps:")
        print("1. Restart Adobe Substance 3D Painter")
        print("2. Look for the 'PS & AI' button in the toolbar")
        print("3. Click ⚙️ Settings to configure Adobe app paths")
        print("4. Test the connection and start creating!")
        print()
        print("📖 For detailed usage instructions, see README.md")
        
    else:
        print()
        print("❌ Installation failed!")
        print("Please check the error messages above and try manual installation.")
        print("See README.md for manual installation instructions.")
        sys.exit(1)

if __name__ == "__main__":
    main()
