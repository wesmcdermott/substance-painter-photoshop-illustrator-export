# Substance Painter Photoshop & Illustrator Export v2.0

A powerful plugin for Adobe Substance 3D Painter that creates a seamless bridge to Adobe Creative Cloud (Photoshop & Illustrator), allowing you to export texture channels as PSD or AI files and edit them directly with live updates back to Substance Painter.

![Plugin Banner](https://img.shields.io/badge/Substance%20Painter-Plugin-blue) ![Version](https://img.shields.io/badge/version-2.0-green) ![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

## ✨ Features

### 🎨 **Dual Creative Workflow**
- **Photoshop Integration**: Export channels as PSD files for raster-based texture work
- **Illustrator Integration**: Export channels as AI files for vector graphics, logos, and patterns
- **App Switching**: Easily switch between Photoshop and Illustrator workflows

### 🔄 **Seamless Live Updates**
- Changes made in Photoshop or Illustrator automatically update in Substance Painter when saved
- No manual re-importing required - true live editing workflow

### 🎯 **Smart Features**
- **Channel Export**: Export any texture channel (Base Color, Roughness, Metallic, Normal, etc.)
- **Cross-Platform**: Works on Windows, macOS, and Linux
- **Smart Detection**: Automatically detects Adobe Creative Cloud installations
- **Project Resolution**: Automatically matches your Substance Painter project resolution
- **Flexible Export**: Customizable export location and file dimensions
- **Project Monitoring**: Real-time project status and texture set information

### 🎯 **Illustrator Workflow Benefits**
- **Vector Graphics**: Perfect for logos, decals, and clean graphic elements
- **Scalable Assets**: Vector graphics work at any resolution
- **Pattern Creation**: Use Illustrator's excellent pattern tools for tiling textures
- **Typography**: Great for text-based textures and signage
- **Clean Graphics**: Ideal for stylized, cartoon, or minimalist art styles

## 🚀 Installation

### Method 1: Automated Installation (Recommended)

1. **Download and extract** the plugin to any folder on your computer

2. **Open Terminal/Command Prompt** and navigate to the plugin folder:

   **🍎 macOS:**
   ```bash
   cd /path/to/photoshop_illustrator_export
   python3 install.py
   ```
   
   **🪟 Windows:**
   ```cmd
   cd C:\path\to\photoshop_illustrator_export
   python install.py
   ```
   
   **🐧 Linux:**
   ```bash
   cd /path/to/photoshop_illustrator_export
   python3 install.py
   ```

   **Example:**
   ```bash
   # If you downloaded to Downloads folder:
   cd ~/Downloads/photoshop_illustrator_export
   python3 install.py  # macOS/Linux
   # OR
   python install.py   # Windows
   ```

3. **What the installer does automatically:**
   - ✅ Detects your operating system
   - ✅ Finds the correct Substance Painter plugins directory
   - ✅ Creates directories if they don't exist
   - ✅ Copies all plugin files to the right location
   - ✅ Verifies installation with helpful next steps

4. **Restart Substance Painter**

### Method 2: Manual Installation

1. **Download the plugin files**:
   - Download the plugin folder containing `__init__.py`

2. **Locate your Substance Painter plugins directory**:
   - **Windows**: `%USERPROFILE%\Documents\Adobe\Adobe Substance 3D Painter\python\plugins\`
   - **macOS**: `~/Documents/Adobe/Adobe Substance 3D Painter/python/plugins/`
   - **Linux**: `~/Documents/Adobe/Adobe Substance 3D Painter/python/plugins/`

3. **Install the plugin**:
   - Copy the entire plugin folder to the plugins directory
   - The final path should look like: `[plugins directory]/photoshop_illustrator_export/__init__.py`

4. **Restart Substance Painter**

## ⚙️ First Time Setup

1. **Launch the plugin**:
   - After installation, you'll see a "PS & AI" button in the Substance Painter toolbar
   - Or find the "Photoshop & Illustrator Export" panel in the UI

2. **Configure Adobe Creative Cloud Apps**:
   - Click the **⚙️ Settings** button in the plugin window
   - **Choose Your Workflow**: Select either Photoshop or Illustrator
   - The plugin will try to auto-detect your Adobe installations
   - If auto-detection fails, uncheck "Auto-detect" and browse to your executable:
     - **Windows Photoshop**: `C:\Program Files\Adobe\Adobe Photoshop [VERSION]\Photoshop.exe`
     - **Windows Illustrator**: `C:\Program Files\Adobe\Adobe Illustrator [VERSION]\Support Files\Contents\Windows\Illustrator.exe`
     - **macOS Photoshop**: `/Applications/Adobe Photoshop [VERSION]/Adobe Photoshop [VERSION].app`
     - **macOS Illustrator**: `/Applications/Adobe Illustrator [VERSION]/Adobe Illustrator.app`
     - **Linux**: Path to your Adobe executable (Wine or native installation)

3. **Test the Connection**:
   - Click **Test Photoshop** or **Test Illustrator** to verify the connection works
   - Adjust settings as needed

## 📖 How to Use

### Basic Workflow

1. **Open a Project** in Substance Painter
2. **Select a Fill Layer** in your layer stack
3. **Launch the plugin** from the toolbar (PS & AI button)
4. **Choose Your Creative Tool**: The export button will show either:
   - **🎨 Export Channels to PSD** (for Photoshop workflow)  
   - **🎯 Export Channels to AI** (for Illustrator workflow)
5. **Select which channels** you want to export (active channels are pre-selected)
6. **Choose save location** and click export
7. **Edit in your chosen app** - files will open automatically
8. **Save in Photoshop/Illustrator** - changes appear immediately in Substance Painter!

### Choosing Between Photoshop and Illustrator

**🎨 Use Photoshop For:**
- Photo-realistic textures and materials
- Complex brush work and digital painting
- Photo manipulation and compositing
- Detailed weathering and wear effects
- Organic textures and surfaces

**🎯 Use Illustrator For:**
- Logos, decals, and graphic elements
- Clean geometric patterns and shapes
- Typography and text-based designs
- Scalable vector graphics
- Minimalist or stylized art styles

### Advanced Features

#### Settings Configuration
- **Export Application Choice**: Select between Photoshop and Illustrator workflows
- **Auto-detect Adobe Apps**: Automatically find your Creative Cloud installations
- **Custom App Paths**: Set specific paths to your Adobe executables
- **Default Save Location**: Choose where files are saved by default
- **PSD Dimensions**: Set custom width and height for generated PSDs (256-8192px)
  - **🎯 Smart Default**: Automatically reads resolution from your current Substance Painter project
  - Use +/- buttons to increment by 256px (standard texture sizes)
  - Or manually type any value between 256-8192px
  - **🔄 Refresh Button**: Update resolution if you change your project settings
- **🔗 Linked Dimensions**: Keep width and height synchronized for perfect square textures (1024x1024, 2048x2048, etc.)

#### Channel Export Options
- Export **active channels** (channels currently used by the selected fill layer)
- Export **available channels** (all channels available in the texture set)
- **Multiple channel export**: Export several channels at once
- **Smart naming**: PSDs are automatically named based on texture set and channel

#### Live Update System
- PSDs are automatically linked to the fill layer channels
- **Save in Photoshop** → **Instant update in Substance Painter**
- No need to manually re-import files

## 🔧 Supported Creative Cloud Applications

### Adobe Photoshop
- Adobe Photoshop 2025
- Adobe Photoshop 2024  
- Adobe Photoshop 2023
- Adobe Photoshop 2022
- Adobe Photoshop (Beta)
- Adobe Photoshop CC (older versions)

### Adobe Illustrator  
- Adobe Illustrator 2025
- Adobe Illustrator 2024
- Adobe Illustrator 2023
- Adobe Illustrator 2022
- Adobe Illustrator (Beta)
- Adobe Illustrator CC (older versions)

## 🖥️ System Requirements

- **Substance Painter**: 2020.1 or newer
- **Python**: 3.7+ (bundled with Substance Painter)
- **Operating System**: 
  - Windows 10/11
  - macOS 10.15+ 
  - Linux (Ubuntu 18.04+, CentOS 7+, or equivalent)
- **Adobe Creative Cloud**: Photoshop and/or Illustrator (any supported version listed above)

## ❓ Troubleshooting

### Adobe App Not Detected
- **Solution**: Use the Settings dialog to manually set your app path
- **Check**: Make sure the selected Adobe app is installed and accessible
- **Verify**: Use the "Test Photoshop" or "Test Illustrator" button to confirm the connection

### Files Don't Open in Adobe Apps
- **Check**: App path in settings (verify you selected the right executable)
- **Verify**: File permissions in the save directory
- **Try**: Using a different save location (Desktop, Documents)
- **Switch Apps**: Try the other Adobe app to isolate the issue

### Changes Don't Update in Substance Painter
- **Ensure**: The file is saved in Photoshop/Illustrator (Ctrl/Cmd+S)
- **Check**: The fill layer is still selected in Substance Painter
- **Verify**: The file wasn't moved or renamed after export
- **File Format**: Ensure Substance Painter supports the file format (.psd/.ai)

### Plugin Doesn't Start
- **Check**: Installation path is correct
- **Verify**: `__init__.py` file is present in the plugin folder
- **Restart**: Substance Painter after installation
- **Logs**: Check Substance Painter logs for error messages

### Performance Issues
- **Reduce**: PSD dimensions in settings if working with large files
- **Close**: Unused PSDs in Photoshop
- **Limit**: Number of channels exported simultaneously

## 🔄 Version History

### v2.0 (Current)
- ✅ Cross-platform support (Windows, macOS, Linux)
- ✅ Settings system with Photoshop path configuration
- ✅ Auto-detection of Photoshop installations
- ✅ Customizable PSD dimensions and save locations
- ✅ Improved error handling and user feedback
- ✅ Modern UI with status indicators

### v1.0 (Legacy)
- Basic PSD export functionality
- macOS-only hardcoded Photoshop paths
- Limited configuration options

## 🤝 Contributing

This is an open-source project! Contributions are welcome:

1. **Report Issues**: Found a bug? Please create an issue with details
2. **Feature Requests**: Have an idea? We'd love to hear it
3. **Code Contributions**: Submit pull requests for improvements
4. **Documentation**: Help improve this README or create tutorials

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Adobe for the excellent Substance Painter, Photoshop, and Illustrator APIs
- The Substance Painter community for feedback and testing
- Contributors who helped make this cross-platform

## 📞 Support

If you encounter issues or need help:

1. **Check this README** for troubleshooting tips
2. **Review the Settings** to ensure proper configuration
3. **Test connections** using the built-in test buttons
4. **Create an issue** with detailed information about your setup

---

**Happy texturing! 🎨**

Made with ❤️ for the Substance Painter community
