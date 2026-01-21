# 🚀 brokeme

**Lightning Fast Local File Transfer** - Send files/folders across devices on your local network at maximum speed without internet connection.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.7+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## ✨ Features

- 📤 **Send Files** - Share any file with a single click
- 📦 **Send Folders** - Automatically compresses and shares entire folders
- 📥 **Receive Mode** - Accept file uploads from any device via browser
- 🎯 **No Apps Required** - Recipients only need a web browser
- ⚡ **Maximum Speed** - Direct local network transfer
- 🔒 **Secure** - Files never leave your local network
- 📱 **QR Code** - Easy connection via QR code scanning
- 🎨 **Beautiful UI** - Modern, hacker-style terminal interface
- 💾 **Large File Support** - Efficient streaming handles files of any size

## 🎯 Use Cases

- Share presentations before meetings
- Transfer photos/videos between devices
- Quick file sharing without USB drives
- Collaborative work without cloud uploads
- Emergency file transfers without internet

## 📋 Requirements

- Python 3.7 or higher
- Windows/Linux/Mac OS
- **IMPORTANT:** Devices must be connected via:
  - **Mobile Hotspot** (Phone creates hotspot, PC connects to it) - **RECOMMENDED**
  - **Direct Ethernet connection** between devices
  - **Home WiFi** (only if router doesn't have AP Isolation enabled)
  
⚠️ **NOTE:** Most public WiFi, ISP routers, and guest networks have "AP Isolation" which blocks device-to-device communication. The mobile hotspot method works 100% of the time!

## 🚀 Quick Start

### Network Setup (IMPORTANT - Do This First!)

**Option 1: Mobile Hotspot (Recommended - Always Works)**
1. On your **phone**: Enable Mobile Hotspot
   - Android: Settings → Network & Internet → Hotspot & Tethering → Wi-Fi Hotspot (ON)
   - iPhone: Settings → Personal Hotspot → Allow Others to Join (ON)
2. On your **PC**: Connect to your phone's hotspot WiFi
3. Both devices are now on the same network!

**Option 2: Home WiFi (Only if AP Isolation is Disabled)**
1. Connect both PC and phone to the same home WiFi
2. If it doesn't work, your router has AP Isolation enabled
3. Access router settings (usually 192.168.0.1 or 192.168.1.1)
4. Find and disable "AP Isolation" or "Client Isolation"
5. Restart router

**Why Hotspot Works Best:**
- No router configuration needed
- No AP Isolation issues
- Works everywhere (home, office, public places)
- Fastest setup (30 seconds)

### Windows

1. **Install Dependencies**
   ```bash
   install.bat
   ```

2. **Launch Application**
   ```bash
   START.bat
   ```

### Linux/Mac

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Launch Application**
   ```bash
   python3 brokeme.py
   ```

## 📖 How to Use

### ⚠️ Before Starting - Network Setup

**CRITICAL:** Make sure your PC is connected to your **phone's hotspot** (not regular WiFi) for guaranteed connectivity. See "Network Setup" section above.

### Sending a File

1. Run `START.bat` (Windows) or `python3 brokeme.py` (Linux/Mac)
2. Select **"📤 SEND FILE"** from the menu
3. Choose your file using the file picker
4. Scan the QR code with your mobile device **OR** type the URL manually
5. Click the download button on the web page

### Sending a Folder

1. Select **"📦 SEND FOLDER"** from the menu
2. Choose your folder using the folder picker
3. Wait for automatic compression (progress shown)
4. Scan the QR code with your mobile device **OR** type the URL manually
5. Download the compressed ZIP file

### Receiving Files

1. Select **"📥 RECEIVE MODE"** from the menu
2. Scan the QR code with your mobile device **OR** type the URL manually
3. Click or drag-and-drop files to upload
4. Files are saved to `~/Downloads/brokeme_received/`

**Pro Tip:** If QR code doesn't work, manually type the URL shown on screen into your phone's browser.

## 🛠️ Technical Details

### Architecture

- **HTTP Server**: Built-in Python HTTP server for file serving
- **Streaming**: Efficient chunk-based streaming for large files
- **Compression**: On-the-fly ZIP compression for folders
- **QR Generation**: Terminal-based QR code display
- **Cross-Platform**: Works on Windows, Linux, and Mac

### Dependencies

- `qrcode[pil]` - QR code generation
- `questionary` - Interactive TUI menus
- `colorama` - Cross-platform colored terminal output
- `Pillow` - Image processing for QR codes

### Port Configuration

- Default Port: `8000`
- Automatically detects local IP address
- Binds to `0.0.0.0` for network accessibility

## 🔧 Troubleshooting

### Can't Access from Mobile (MOST COMMON ISSUE)

**Problem:** Phone shows "Can't reach this page" or "Connection timed out"

**Solution:** Use Mobile Hotspot method
1. ❌ Disconnect PC from regular WiFi
2. ✅ Enable hotspot on your **phone**
3. ✅ Connect PC to phone's hotspot
4. ✅ Run `START.bat` again
5. ✅ Access from phone's browser

**Why it happens:** Your router has "AP Isolation" enabled, which blocks device-to-device communication. This is common in:
- ISP-provided routers (Etisalat, Vodafone, etc.)
- Public WiFi networks
- Guest WiFi networks
- Work/School networks

### "tkinter not found" Error

**Windows:**
```bash
# tkinter is usually included with Python
# If missing, reinstall Python from python.org with "tcl/tk" option checked
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install python3-tk
```

**Mac:**
```bash
# tkinter is included with Python from python.org
# If using Homebrew Python:
brew install python-tk
```

### Firewall Issues (Windows)

If hotspot works on PC browser but not phone:

**Add firewall rule (Run as Administrator):**
```bash
netsh advfirewall firewall add rule name="brokeme" dir=in action=allow protocol=TCP localport=8000
```

Or use the included `fix-firewall.bat` script (run as Administrator)

### Arabic/Non-English Filenames

Files with Arabic or non-English characters will be downloaded with automatic names like `file_20260122_143000.txt` to prevent encoding errors. The file content is unchanged - you can rename after download.

## 📁 Project Structure

```
brokeme/
├── brokeme.py          # Main application
├── requirements.txt    # Python dependencies
├── install.bat        # Windows installation script
├── START.bat          # Windows launch script
└── README.md          # Documentation
```

## 🎨 Screenshots

### Main Menu
```
██████╗ ██████╗  ██████╗ ██╗  ██╗███████╗███████╗███╗   ███╗███████╗
██╔══██╗██╔══██╗██╔═══██╗██║ ██╔╝██╔════╝██╔════╝████╗ ████║██╔════╝
██████╔╝██████╔╝██║   ██║█████╔╝ █████╗  █████╗  ██╔████╔██║█████╗  
██╔══██╗██╔══██╗██║   ██║██╔═██╗ ██╔══╝  ██╔══╝  ██║╚██╔╝██║██╔══╝  
██████╔╝██║  ██║╚██████╔╝██║  ██╗███████╗███████╗██║ ╚═╝ ██║███████╗
╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝╚══════╝╚═╝     ╚═╝╚══════╝

        ⚡ Lightning Fast Local File Transfer ⚡
            No Internet • No Apps • Pure Speed
```

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## 📄 License

MIT License - feel free to use this project for personal or commercial purposes.

## 🌟 Features Roadmap

- [ ] Password protection for shared files
- [ ] Multi-file selection for sending
- [ ] Transfer history and statistics
- [ ] Custom port selection
- [ ] Drag-and-drop file sending
- [ ] Progress tracking for large files
- [ ] Resume interrupted transfers
- [ ] Mobile app companion

## ⚡ Performance Tips

1. **Large Files**: The tool uses streaming to handle files of any size efficiently
2. **Multiple Files**: Use folder mode to send multiple files at once
3. **Network Speed**: Transfer speed depends on your local network (WiFi/Ethernet)
4. **Compression**: Folder compression time depends on folder size and CPU

## 🔐 Security Notes

- Files are transferred only on your local network
- No data is sent to external servers
- No internet connection required
- Server shuts down when you close the application
- Consider using on trusted networks only

## 💡 Tips & Tricks

1. **Quick Access**: Create a desktop shortcut to `START.bat` for instant access
2. **Bookmark**: Save the server URL on your mobile for repeated use (IP may change)
3. **Batch Mode**: Keep the server running to send multiple files consecutively
4. **Organization**: Received files are automatically organized in dated folders

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check the troubleshooting section above
- Review the documentation

---

Made with ❤️ for the open-source community

**⚡ Fast • 🔒 Secure • 🎯 Simple**