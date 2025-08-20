# Changelog

All notable changes to PSP Bridge will be documented in this file.

## [2.0.0] - 2024-12-19

### 🎉 Major Release - Complete Rewrite

#### ✨ Added
- **Cross-platform support** for Windows, macOS, and Linux
- **Settings system** with persistent user preferences
- **Auto-detection** of Photoshop installations across all platforms  
- **Manual Photoshop path configuration** for custom installations
- **Customizable PSD dimensions** (256px to 8192px)
- **Default save location** setting
- **Test Photoshop connection** functionality
- **Modern UI** with status indicators and better feedback
- **Comprehensive error handling** with user-friendly messages
- **Plugin metadata** with version information
- **🎯 Smart Resolution Detection**: Automatically reads and uses your project's texture resolution for PSD dimensions
- **🔗 Linked Dimensions**: Option to synchronize width and height for square textures
- **🎯 Adobe Illustrator Support**: Complete integration with Adobe Illustrator for vector-based texture workflows
- **🎨 Dual Creative Workflow**: Choose between Photoshop (raster) and Illustrator (vector) workflows
- **📱 Dynamic UI**: Interface updates based on selected Creative Cloud application

#### 🔧 Changed
- **Complete UI redesign** with improved layout and accessibility
- **Enhanced project monitoring** with better status display
- **Improved channel detection** and selection system
- **Better logging system** with timestamps and categories
- **Updated plugin architecture** for better maintainability

#### ❌ Removed
- **Hardcoded Photoshop paths** (replaced with auto-detection + settings)
- **Mac-only limitations** (now works on all platforms)
- **Duplicate code** cleanup and optimization

#### 🐛 Fixed
- **Cross-platform file path handling**
- **Windows registry-based Photoshop detection**
- **Linux Wine installation support**  
- **Memory leaks** in UI components
- **Thread safety** in project monitoring
- **Resource cleanup** on plugin shutdown

---

## [1.0.0] - Previous Version

### Initial Features
- Basic PSD export functionality
- macOS support only
- Hardcoded Photoshop paths for beta version
- Channel export to PSD files
- Basic Substance Painter integration

---

### Development Notes

#### v2.0 Technical Improvements
- Refactored codebase for better maintainability
- Added comprehensive settings system with JSON persistence
- Implemented cross-platform path detection algorithms
- Enhanced error handling and user feedback systems
- Added proper resource cleanup and memory management
- Improved plugin lifecycle management

#### Platform Support Details
- **Windows**: Registry-based Photoshop detection + common install paths
- **macOS**: Application bundle detection in /Applications
- **Linux**: Wine installation support + native installation detection

#### Future Roadmap
- Plugin auto-updater
- Custom export presets
- Batch processing capabilities
- Integration with other Adobe CC applications
- Cloud storage integration for PSD files
