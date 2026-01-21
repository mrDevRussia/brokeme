#!/usr/bin/env python3
"""
brokeme - Cross-Platform Local File Sharing CLI Tool
Send files/folders at maximum speed on your local network
"""

import os
import sys
import socket
import qrcode
import zipfile
import questionary
from pathlib import Path
from colorama import init, Fore, Style
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import shutil
from datetime import datetime
import io
import email
from email import message_from_bytes

# Initialize colorama for cross-platform colored output
init(autoreset=True)

# ASCII Art Banner
BANNER = f"""{Fore.CYAN}
██████╗ ██████╗  ██████╗ ██╗  ██╗███████╗███████╗███╗   ███╗███████╗
██╔══██╗██╔══██╗██╔═══██╗██║ ██╔╝██╔════╝██╔════╝████╗ ████║██╔════╝
██████╔╝██████╔╝██║   ██║█████╔╝ █████╗  █████╗  ██╔████╔██║█████╗  
██╔══██╗██╔══██╗██║   ██║██╔═██╗ ██╔══╝  ██╔══╝  ██║╚██╔╝██║██╔══╝  
██████╔╝██║  ██║╚██████╔╝██║  ██╗███████╗███████╗██║ ╚═╝ ██║███████╗
╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝╚══════╝╚═╝     ╚═╝╚══════╝
{Style.RESET_ALL}
{Fore.YELLOW}        ⚡ Lightning Fast Local File Transfer ⚡{Style.RESET_ALL}
{Fore.GREEN}            No Internet • No Apps • Pure Speed{Style.RESET_ALL}
"""


class BrokeMeServer:
    """Main server class for handling file transfers"""
    
    def __init__(self):
        self.local_ip = self.get_local_ip()
        self.port = self.find_available_port()
        self.server = None
        self.file_path = None
        self.is_folder = False
        self.temp_zip = None
        
    def get_local_ip(self):
        """Automatically detect local IP address"""
        try:
            # Create a socket to get the local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"
    
    def find_available_port(self):
        """Find an available port, trying common ports first"""
        ports_to_try = [8000, 8080, 5000, 3000, 9000]
        
        for port in ports_to_try:
            try:
                # Try to bind to the port
                test_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                test_socket.bind(('0.0.0.0', port))
                test_socket.close()
                return port
            except:
                continue
        
        # If all common ports are taken, find any available port
        test_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        test_socket.bind(('0.0.0.0', 0))
        port = test_socket.getsockname()[1]
        test_socket.close()
        return port
    
    def get_all_local_ips(self):
        """Get all local IP addresses"""
        ips = []
        try:
            import socket
            hostname = socket.gethostname()
            # Get all IP addresses for this host
            for info in socket.getaddrinfo(hostname, None):
                ip = info[4][0]
                if ip not in ips and not ip.startswith('127.') and ':' not in ip:
                    ips.append(ip)
        except:
            pass
        
        if not ips:
            ips.append(self.local_ip)
        
        return ips
    
    def generate_qr_code(self, url):
        """Generate QR code in terminal"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=1,
            border=2,
        )
        qr.add_data(url)
        qr.make(fit=True)
        
        # Print QR code to terminal
        qr.print_ascii(invert=True)
    
    def compress_folder(self, folder_path):
        """Compress folder to ZIP on-the-fly"""
        folder_name = os.path.basename(folder_path)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"{folder_name}_{timestamp}.zip"
        zip_path = os.path.join(os.path.dirname(__file__), zip_filename)
        
        print(f"\n{Fore.YELLOW}📦 Compressing folder...{Style.RESET_ALL}")
        
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                total_files = sum([len(files) for _, _, files in os.walk(folder_path)])
                current_file = 0
                
                for root, dirs, files in os.walk(folder_path):
                    for file in files:
                        current_file += 1
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, os.path.dirname(folder_path))
                        zipf.write(file_path, arcname)
                        
                        # Progress indicator
                        progress = int((current_file / total_files) * 100)
                        print(f"\r{Fore.CYAN}Progress: {progress}% ({current_file}/{total_files} files){Style.RESET_ALL}", end='')
                
                print()  # New line after progress
            
            print(f"{Fore.GREEN}✓ Compression complete!{Style.RESET_ALL}")
            return zip_path
        except Exception as e:
            print(f"{Fore.RED}✗ Error compressing folder: {e}{Style.RESET_ALL}")
            return None
    
    def send_file(self):
        """Send a single file"""
        try:
            import tkinter as tk
            from tkinter import filedialog
            
            # Hide the main tkinter window
            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            
            file_path = filedialog.askopenfilename(
                title="Select a file to send"
            )
            
            root.destroy()
            
            if not file_path:
                print(f"{Fore.YELLOW}⚠ No file selected{Style.RESET_ALL}")
                return
            
            self.file_path = file_path
            self.is_folder = False
            self.start_server()
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error: {e}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Note: tkinter might not be available. Please install it.{Style.RESET_ALL}")
    
    def send_folder(self):
        """Send a folder (compressed as ZIP)"""
        try:
            import tkinter as tk
            from tkinter import filedialog
            
            # Hide the main tkinter window
            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            
            folder_path = filedialog.askdirectory(
                title="Select a folder to send"
            )
            
            root.destroy()
            
            if not folder_path:
                print(f"{Fore.YELLOW}⚠ No folder selected{Style.RESET_ALL}")
                return
            
            # Compress the folder
            zip_path = self.compress_folder(folder_path)
            
            if zip_path:
                self.file_path = zip_path
                self.is_folder = True
                self.temp_zip = zip_path
                self.start_server()
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error: {e}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Note: tkinter might not be available. Please install it.{Style.RESET_ALL}")
    
    def start_server(self):
        """Start HTTP server for file sharing"""
        if not self.file_path:
            return
        
        file_name = os.path.basename(self.file_path)
        file_size = os.path.getsize(self.file_path)
        file_size_mb = file_size / (1024 * 1024)
        
        # Create custom handler
        handler = self.create_handler(self.file_path, file_name)
        
        try:
            self.server = HTTPServer(('0.0.0.0', self.port), handler)
            
            # Get all possible URLs
            all_ips = self.get_all_local_ips()
            primary_url = f"http://{self.local_ip}:{self.port}"
            
            print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}📡 Server Started!{Style.RESET_ALL}")
            print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
            print(f"\n{Fore.YELLOW}📄 File:{Style.RESET_ALL} {file_name}")
            print(f"{Fore.YELLOW}📊 Size:{Style.RESET_ALL} {file_size_mb:.2f} MB")
            print(f"{Fore.YELLOW}🔌 Port:{Style.RESET_ALL} {self.port}")
            
            # Show primary URL
            print(f"\n{Fore.YELLOW}🌐 Primary URL:{Style.RESET_ALL}  {Fore.CYAN}{primary_url}{Style.RESET_ALL}")
            
            # Show alternative URLs if available
            if len(all_ips) > 1:
                print(f"\n{Fore.YELLOW}📱 Alternative URLs (try these if primary doesn't work):{Style.RESET_ALL}")
                for ip in all_ips:
                    if ip != self.local_ip:
                        print(f"   {Fore.CYAN}http://{ip}:{self.port}{Style.RESET_ALL}")
            
            print(f"\n{Fore.MAGENTA}📱 Scan this QR Code with your mobile device:{Style.RESET_ALL}\n")
            
            self.generate_qr_code(primary_url)
            
            print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}💡 TROUBLESHOOTING:{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}   - If QR doesn't work, try typing the URL manually{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}   - Make sure both devices are on the SAME WiFi{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}   - Try the alternative URLs above{Style.RESET_ALL}")
            print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}⚡ Server is running... Press Ctrl+C to stop{Style.RESET_ALL}")
            print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}\n")
            
            self.server.serve_forever()
            
        except KeyboardInterrupt:
            print(f"\n\n{Fore.YELLOW}🛑 Shutting down server...{Style.RESET_ALL}")
            if self.server:
                self.server.shutdown()
            
            # Clean up temporary ZIP file if it exists
            if self.temp_zip and os.path.exists(self.temp_zip):
                try:
                    os.remove(self.temp_zip)
                    print(f"{Fore.GREEN}✓ Cleaned up temporary files{Style.RESET_ALL}")
                except:
                    pass
        
        except Exception as e:
            print(f"{Fore.RED}✗ Server error: {e}{Style.RESET_ALL}")
    
    def create_handler(self, file_path, file_name):
        """Create a custom HTTP request handler for streaming files"""
        
        class StreamingHandler(SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                self.target_file = file_path
                self.target_name = file_name
                # Create safe filename for headers (ASCII only)
                import re
                from datetime import datetime
                
                # Extract extension
                ext = ''
                if '.' in file_name:
                    ext = file_name.rsplit('.', 1)[1]
                    # Keep only ASCII characters from extension
                    ext = re.sub(r'[^\x00-\x7F]+', '', ext)
                
                # Remove non-ASCII characters from filename
                clean_name = re.sub(r'[^\x00-\x7F]+', '', file_name)
                
                # If filename is completely non-ASCII or empty after cleaning
                if not clean_name or clean_name.strip() == '' or clean_name.strip() == f'.{ext}':
                    # Generate name as file_YYYYMMDD_HHMMSS.ext
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    self.safe_name = f"file_{timestamp}.{ext}" if ext else f"file_{timestamp}"
                else:
                    # Use cleaned name
                    self.safe_name = clean_name
                
                super().__init__(*args, **kwargs)
            
            def do_GET(self):
                """Handle GET requests - serve the file with streaming"""
                if self.path == '/' or self.path == '':
                    # Serve download page
                    self.send_response(200)
                    self.send_header('Content-type', 'text/html; charset=utf-8')
                    self.end_headers()
                    
                    file_size_mb = os.path.getsize(self.target_file) / (1024*1024)
                    
                    # Simple safe display name
                    display_name = self.safe_name if self.safe_name else "Your File"
                    
                    html_content = """
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <meta charset="UTF-8">
                        <meta name="viewport" content="width=device-width, initial-scale=1.0">
                        <title>brokeme - Download</title>
                        <style>
                            * { margin: 0; padding: 0; box-sizing: border-box; }
                            body {
                                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                                min-height: 100vh;
                                display: flex;
                                justify-content: center;
                                align-items: center;
                                padding: 20px;
                            }
                            .container {
                                background: white;
                                padding: 40px;
                                border-radius: 20px;
                                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                                max-width: 500px;
                                width: 100%;
                                text-align: center;
                            }
                            h1 {
                                color: #667eea;
                                margin-bottom: 10px;
                                font-size: 2.5em;
                            }
                            .subtitle {
                                color: #666;
                                margin-bottom: 30px;
                                font-size: 0.9em;
                            }
                            .file-info {
                                background: #f7f7f7;
                                padding: 20px;
                                border-radius: 10px;
                                margin-bottom: 30px;
                            }
                            .file-name {
                                font-size: 1.2em;
                                color: #333;
                                word-break: break-all;
                                margin-bottom: 10px;
                            }
                            .file-size {
                                color: #666;
                                font-size: 0.9em;
                            }
                            .download-btn {
                                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                                color: white;
                                border: none;
                                padding: 15px 40px;
                                font-size: 1.1em;
                                border-radius: 50px;
                                cursor: pointer;
                                transition: transform 0.2s;
                                text-decoration: none;
                                display: inline-block;
                            }
                            .download-btn:hover {
                                transform: scale(1.05);
                            }
                            .footer {
                                margin-top: 30px;
                                color: #999;
                                font-size: 0.8em;
                            }
                        </style>
                    </head>
                    <body>
                        <div class="container">
                            <h1>🚀 brokeme</h1>
                            <div class="subtitle">Lightning Fast File Transfer</div>
                            
                            <div class="file-info">
                                <div class="file-name">📄 """ + display_name + """</div>
                                <div class="file-size">Size: """ + f"{file_size_mb:.2f}" + """ MB</div>
                            </div>
                            
                            <a href="/download" class="download-btn">⬇️ Download File</a>
                            
                            <div class="footer">
                                Powered by brokeme • Secure Local Transfer
                            </div>
                        </div>
                    </body>
                    </html>
                    """
                    self.wfile.write(html_content.encode('utf-8'))
                
                elif self.path == '/download':
                    # Stream the actual file
                    try:
                        file_size = os.path.getsize(self.target_file)
                        
                        self.send_response(200)
                        self.send_header('Content-Type', 'application/octet-stream')
                        self.send_header('Content-Disposition', f'attachment; filename="{self.safe_name}"')
                        self.send_header('Content-Length', str(file_size))
                        self.end_headers()
                        
                        # Stream file in chunks to handle large files
                        chunk_size = 1024 * 1024  # 1MB chunks
                        with open(self.target_file, 'rb') as f:
                            while True:
                                chunk = f.read(chunk_size)
                                if not chunk:
                                    break
                                self.wfile.write(chunk)
                        
                        print(f"{Fore.GREEN}✓ File downloaded successfully!{Style.RESET_ALL}")
                    
                    except Exception as e:
                        print(f"{Fore.RED}✗ Download error: {e}{Style.RESET_ALL}")
                        self.send_error(500, f"Error serving file: {str(e)}")
                
                else:
                    self.send_error(404, "File not found")
            
            def log_message(self, format, *args):
                """Custom logging"""
                return  # Suppress default logging
        
        return StreamingHandler
    
    def receive_mode(self):
        """Start server in receive mode - accept file uploads"""
        
        class UploadHandler(SimpleHTTPRequestHandler):
            def do_GET(self):
                """Serve upload page"""
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                
                html = """
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="UTF-8">
                    <meta name="viewport" content="width=device-width, initial-scale=1.0">
                    <title>brokeme - Upload</title>
                    <style>
                        * { margin: 0; padding: 0; box-sizing: border-box; }
                        body {
                            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                            min-height: 100vh;
                            display: flex;
                            justify-content: center;
                            align-items: center;
                            padding: 20px;
                        }
                        .container {
                            background: white;
                            padding: 40px;
                            border-radius: 20px;
                            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                            max-width: 500px;
                            width: 100%;
                            text-align: center;
                        }
                        h1 {
                            color: #667eea;
                            margin-bottom: 10px;
                            font-size: 2.5em;
                        }
                        .subtitle {
                            color: #666;
                            margin-bottom: 30px;
                            font-size: 0.9em;
                        }
                        .upload-area {
                            border: 3px dashed #667eea;
                            border-radius: 10px;
                            padding: 40px;
                            margin-bottom: 20px;
                            cursor: pointer;
                            transition: all 0.3s;
                        }
                        .upload-area:hover {
                            background: #f7f7f7;
                            border-color: #764ba2;
                        }
                        .upload-area.dragging {
                            background: #e8eaf6;
                            border-color: #764ba2;
                        }
                        input[type="file"] {
                            display: none;
                        }
                        .upload-btn {
                            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                            color: white;
                            border: none;
                            padding: 15px 40px;
                            font-size: 1.1em;
                            border-radius: 50px;
                            cursor: pointer;
                            transition: transform 0.2s;
                        }
                        .upload-btn:hover {
                            transform: scale(1.05);
                        }
                        .progress {
                            display: none;
                            margin-top: 20px;
                        }
                        .progress-bar {
                            width: 100%;
                            height: 30px;
                            background: #f0f0f0;
                            border-radius: 15px;
                            overflow: hidden;
                        }
                        .progress-fill {
                            height: 100%;
                            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                            width: 0%;
                            transition: width 0.3s;
                        }
                        .status {
                            margin-top: 10px;
                            color: #666;
                        }
                    </style>
                </head>
                <body>
                    <div class="container">
                        <h1>📤 brokeme</h1>
                        <div class="subtitle">Upload Files</div>
                        
                        <form id="uploadForm" enctype="multipart/form-data">
                            <div class="upload-area" id="uploadArea">
                                <div style="font-size: 3em; margin-bottom: 10px;">☁️</div>
                                <div style="font-size: 1.2em; color: #667eea; margin-bottom: 10px;">
                                    Click or drag files here
                                </div>
                                <div style="color: #999; font-size: 0.9em;">
                                    Any file type supported
                                </div>
                            </div>
                            <input type="file" id="fileInput" name="file" multiple>
                            <button type="submit" class="upload-btn">Upload Selected Files</button>
                        </form>
                        
                        <div class="progress" id="progress">
                            <div class="progress-bar">
                                <div class="progress-fill" id="progressFill"></div>
                            </div>
                            <div class="status" id="status">Uploading...</div>
                        </div>
                    </div>
                    
                    <script>
                        const uploadArea = document.getElementById('uploadArea');
                        const fileInput = document.getElementById('fileInput');
                        const uploadForm = document.getElementById('uploadForm');
                        const progress = document.getElementById('progress');
                        const progressFill = document.getElementById('progressFill');
                        const status = document.getElementById('status');
                        
                        uploadArea.addEventListener('click', () => fileInput.click());
                        
                        uploadArea.addEventListener('dragover', (e) => {
                            e.preventDefault();
                            uploadArea.classList.add('dragging');
                        });
                        
                        uploadArea.addEventListener('dragleave', () => {
                            uploadArea.classList.remove('dragging');
                        });
                        
                        uploadArea.addEventListener('drop', (e) => {
                            e.preventDefault();
                            uploadArea.classList.remove('dragging');
                            fileInput.files = e.dataTransfer.files;
                        });
                        
                        uploadForm.addEventListener('submit', async (e) => {
                            e.preventDefault();
                            
                            if (fileInput.files.length === 0) {
                                alert('Please select files to upload');
                                return;
                            }
                            
                            progress.style.display = 'block';
                            
                            for (let i = 0; i < fileInput.files.length; i++) {
                                const file = fileInput.files[i];
                                const formData = new FormData();
                                formData.append('file', file);
                                
                                status.textContent = `Uploading ${file.name}... (${i + 1}/${fileInput.files.length})`;
                                
                                try {
                                    const xhr = new XMLHttpRequest();
                                    
                                    xhr.upload.addEventListener('progress', (e) => {
                                        const percent = (e.loaded / e.total) * 100;
                                        progressFill.style.width = percent + '%';
                                    });
                                    
                                    xhr.open('POST', '/upload');
                                    xhr.send(formData);
                                    
                                    await new Promise((resolve, reject) => {
                                        xhr.onload = () => resolve();
                                        xhr.onerror = () => reject();
                                    });
                                    
                                } catch (error) {
                                    status.textContent = 'Upload failed!';
                                    console.error(error);
                                    return;
                                }
                            }
                            
                            status.textContent = 'All files uploaded successfully!';
                            progressFill.style.width = '100%';
                            setTimeout(() => {
                                progress.style.display = 'none';
                                fileInput.value = '';
                                progressFill.style.width = '0%';
                            }, 2000);
                        });
                    </script>
                </body>
                </html>
                """
                self.wfile.write(html.encode())
            
            def do_POST(self):
                """Handle file upload"""
                if self.path == '/upload':
                    try:
                        content_type = self.headers.get('Content-Type', '')
                        
                        if not content_type.startswith('multipart/form-data'):
                            self.send_error(400, "Invalid content type")
                            return
                        
                        # Get boundary from content-type
                        boundary = content_type.split('boundary=')[-1].strip()
                        if boundary.startswith('"') and boundary.endswith('"'):
                            boundary = boundary[1:-1]
                        
                        # Read the content
                        content_length = int(self.headers.get('Content-Length', 0))
                        body = self.rfile.read(content_length)
                        
                        # Parse multipart data
                        parts = body.split(('--' + boundary).encode())
                        
                        for part in parts:
                            if b'Content-Disposition' in part and b'filename=' in part:
                                # Extract filename
                                lines = part.split(b'\r\n')
                                filename = None
                                
                                for line in lines:
                                    if b'filename=' in line:
                                        # Extract filename from Content-Disposition header
                                        line_str = line.decode('utf-8', errors='ignore')
                                        filename_start = line_str.find('filename="') + 10
                                        filename_end = line_str.find('"', filename_start)
                                        if filename_start > 9 and filename_end > filename_start:
                                            filename = line_str[filename_start:filename_end]
                                        break
                                
                                if filename:
                                    # Find the file content (after double CRLF)
                                    content_start = part.find(b'\r\n\r\n') + 4
                                    content_end = len(part) - 2  # Remove trailing CRLF
                                    file_content = part[content_start:content_end]
                                    
                                    # Create downloads directory
                                    downloads_dir = os.path.join(os.path.expanduser('~'), 'Downloads', 'brokeme_received')
                                    os.makedirs(downloads_dir, exist_ok=True)
                                    
                                    # Save file
                                    filepath = os.path.join(downloads_dir, filename)
                                    
                                    # Handle duplicate filenames
                                    counter = 1
                                    base_name, ext = os.path.splitext(filepath)
                                    while os.path.exists(filepath):
                                        filepath = f"{base_name}_{counter}{ext}"
                                        counter += 1
                                    
                                    with open(filepath, 'wb') as f:
                                        f.write(file_content)
                                    
                                    print(f"{Fore.GREEN}✓ Received: {filename}{Style.RESET_ALL}")
                                    print(f"{Fore.CYAN}  Saved to: {filepath}{Style.RESET_ALL}")
                                    
                                    self.send_response(200)
                                    self.send_header('Content-type', 'text/plain')
                                    self.end_headers()
                                    self.wfile.write(b'Upload successful')
                                    return
                        
                        self.send_error(400, "No file uploaded")
                    
                    except Exception as e:
                        print(f"{Fore.RED}✗ Upload error: {e}{Style.RESET_ALL}")
                        self.send_error(500, f"Upload failed: {str(e)}")
            
            def log_message(self, format, *args):
                """Custom logging"""
                return
        
        try:
            self.server = HTTPServer(('0.0.0.0', self.port), UploadHandler)
            
            # Get all possible URLs
            all_ips = self.get_all_local_ips()
            primary_url = f"http://{self.local_ip}:{self.port}"
            
            print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}📡 Receive Mode Active!{Style.RESET_ALL}")
            print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
            print(f"\n{Fore.YELLOW}🔌 Port:{Style.RESET_ALL} {self.port}")
            print(f"\n{Fore.YELLOW}🌐 Primary URL:{Style.RESET_ALL}  {Fore.CYAN}{primary_url}{Style.RESET_ALL}")
            
            # Show alternative URLs if available
            if len(all_ips) > 1:
                print(f"\n{Fore.YELLOW}📱 Alternative URLs (try these if primary doesn't work):{Style.RESET_ALL}")
                for ip in all_ips:
                    if ip != self.local_ip:
                        print(f"   {Fore.CYAN}http://{ip}:{self.port}{Style.RESET_ALL}")
            
            print(f"\n{Fore.MAGENTA}📱 Scan this QR Code to upload files:{Style.RESET_ALL}\n")
            
            self.generate_qr_code(primary_url)
            
            print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}📥 Files will be saved to: ~/Downloads/brokeme_received/{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}💡 Try alternative URLs above if QR doesn't work{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}⚡ Server is running... Press Ctrl+C to stop{Style.RESET_ALL}")
            print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}\n")
            
            self.server.serve_forever()
        
        except KeyboardInterrupt:
            print(f"\n\n{Fore.YELLOW}🛑 Shutting down server...{Style.RESET_ALL}")
            if self.server:
                self.server.shutdown()
        
        except Exception as e:
            print(f"{Fore.RED}✗ Server error: {e}{Style.RESET_ALL}")


def main():
    """Main entry point"""
    print(BANNER)
    
    server = BrokeMeServer()
    
    while True:
        try:
            print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
            choice = questionary.select(
                "What would you like to do?",
                choices=[
                    "📤 SEND FILE",
                    "📦 SEND FOLDER",
                    "📥 RECEIVE MODE",
                    "❌ EXIT"
                ],
                style=questionary.Style([
                    ('question', 'fg:cyan bold'),
                    ('pointer', 'fg:yellow bold'),
                    ('highlighted', 'fg:green bold'),
                    ('selected', 'fg:green'),
                ])
            ).ask()
            
            if choice is None or choice == "❌ EXIT":
                print(f"\n{Fore.YELLOW}👋 Thanks for using brokeme!{Style.RESET_ALL}\n")
                break
            
            if choice == "📤 SEND FILE":
                server.send_file()
            
            elif choice == "📦 SEND FOLDER":
                server.send_folder()
            
            elif choice == "📥 RECEIVE MODE":
                server.receive_mode()
        
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}👋 Thanks for using brokeme!{Style.RESET_ALL}\n")
            break
        
        except Exception as e:
            print(f"{Fore.RED}✗ Error: {e}{Style.RESET_ALL}")


if __name__ == "__main__":
    main()
