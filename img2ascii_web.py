#!/usr/bin/env python3
"""
Image to ASCII Web Interface
A web-based GUI for converting images to ASCII art
"""

from flask import Flask, render_template_string, request, jsonify, send_from_directory
import os
from pathlib import Path
from PIL import Image

app = Flask(__name__)
VERSION = "1.0.0-web"

# ASCII characters from darkest to lightest
ASCII_CHARS = "@%#*+=-:. "

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
    <meta http-equiv="Pragma" content="no-cache">
    <meta http-equiv="Expires" content="0">
    <title>img to ascii v{{ version }}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background: #FFFEF9;
            min-height: 100vh;
            padding: 40px 20px;
        }
        .container {
            max-width: 920px;
            margin: 0 auto;
        }
        .header {
            background: white;
            border: 3px solid black;
            border-radius: 24px;
            padding: 40px;
            text-align: center;
            box-shadow: 6px 6px 0px 0px rgba(0,0,0,1);
            margin-bottom: 30px;
        }
        .header h1 { 
            font-size: 3em; 
            font-weight: 800;
            margin-bottom: 8px;
            text-transform: lowercase;
            letter-spacing: -1px;
        }
        .header p { 
            color: #666;
            font-weight: 600;
            font-size: 0.9em;
        }
        .card {
            background: white;
            border: 3px solid black;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 6px 6px 0px 0px rgba(0,0,0,1);
            margin-bottom: 20px;
        }
        .form-group {
            margin-bottom: 24px;
        }
        label {
            display: block;
            font-weight: 700;
            margin-bottom: 10px;
            color: black;
            font-size: 0.95em;
        }
        .label-hint {
            color: #999;
            font-weight: 400;
            font-size: 0.9em;
        }
        input[type="text"], input[type="number"], select {
            width: 100%;
            padding: 14px 18px;
            border: 3px solid black;
            border-radius: 16px;
            font-size: 15px;
            font-family: 'Inter', sans-serif;
            font-weight: 500;
            background: white;
            transition: all 0.15s ease;
        }
        input[type="text"]:focus, input[type="number"]:focus, select:focus {
            outline: none;
            box-shadow: 4px 4px 0px 0px rgba(0,0,0,1);
            transform: translate(-2px, -2px);
        }
        select {
            cursor: pointer;
        }
        .input-with-button {
            display: flex;
            gap: 12px;
            align-items: stretch;
        }
        .input-with-button input {
            flex: 1;
        }
        .input-with-button .btn {
            white-space: nowrap;
            padding: 14px 24px;
        }
        .file-list-container {
            background: white;
            border: 3px solid black;
            border-radius: 20px;
            padding: 20px;
            box-shadow: 4px 4px 0px 0px rgba(0,0,0,1);
            position: relative;
        }
        .file-list {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
            gap: 16px;
            max-height: 500px;
            overflow-y: auto;
            padding: 4px;
        }
        .file-list.empty {
            display: block;
        }
        .file-list::-webkit-scrollbar {
            width: 10px;
        }
        .file-list::-webkit-scrollbar-track {
            background: #f1f1f1;
            border-radius: 10px;
        }
        .file-list::-webkit-scrollbar-thumb {
            background: black;
            border-radius: 10px;
        }
        .file-item {
            background: #FFFEF9;
            border: 2px solid black;
            border-radius: 12px;
            overflow: hidden;
            transition: all 0.15s ease;
            cursor: pointer;
            position: relative;
        }
        .file-item:hover {
            background: #FCD34D;
            transform: translate(-2px, -2px);
            box-shadow: 3px 3px 0px 0px rgba(0,0,0,1);
        }
        .file-item.selected {
            border-color: #FCD34D;
            border-width: 3px;
        }
        .file-item-image {
            width: 100%;
            height: 100px;
            object-fit: cover;
            display: block;
            background: #e0e0e0;
        }
        .file-item-name {
            padding: 8px;
            font-weight: 500;
            font-size: 0.75em;
            text-align: center;
            word-break: break-word;
            line-height: 1.2;
        }
        .file-item-radio {
            position: absolute;
            top: 8px;
            left: 8px;
            width: 24px;
            height: 24px;
            cursor: pointer;
            accent-color: black;
            z-index: 10;
        }
        .btn {
            padding: 14px 28px;
            border: 3px solid black;
            border-radius: 16px;
            font-size: 15px;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.15s ease;
            font-family: 'Inter', sans-serif;
            box-shadow: 4px 4px 0px 0px rgba(0,0,0,1);
            background: white;
            color: black;
        }
        .btn:hover:not(:disabled) {
            transform: translate(2px, 2px);
            box-shadow: none;
        }
        .btn-primary {
            background: #FCD34D;
            color: black;
        }
        .btn:disabled {
            opacity: 0.4;
            cursor: not-allowed;
        }
        .button-group {
            display: flex;
            gap: 12px;
            margin-top: 24px;
            flex-wrap: wrap;
        }
        .status {
            padding: 20px 24px;
            border-radius: 16px;
            margin-top: 20px;
            display: none;
            border: 3px solid black;
            font-weight: 600;
            box-shadow: 4px 4px 0px 0px rgba(0,0,0,1);
        }
        .status.success { background: #86efac; color: black; }
        .status.error { background: #fca5a5; color: black; }
        .status.info { background: #93c5fd; color: black; }
        .output-container {
            background: black;
            color: #00ff00;
            padding: 20px;
            border-radius: 16px;
            max-height: 600px;
            overflow: auto;
            font-family: 'Courier New', monospace;
            font-size: 10px;
            line-height: 1.1;
            margin-top: 20px;
            display: none;
            border: 3px solid black;
            box-shadow: 4px 4px 0px 0px rgba(0,0,0,1);
            white-space: pre;
        }
        .color-scheme-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
            gap: 12px;
            margin-top: 12px;
        }
        .color-scheme-option {
            background: black;
            border: 3px solid black;
            border-radius: 12px;
            padding: 12px;
            cursor: pointer;
            transition: all 0.15s ease;
            position: relative;
            overflow: hidden;
        }
        .color-scheme-option:hover {
            transform: translate(-2px, -2px);
            box-shadow: 3px 3px 0px 0px rgba(0,0,0,1);
        }
        .color-scheme-option.selected {
            border-color: #FCD34D;
            border-width: 4px;
        }
        .color-scheme-preview {
            font-family: 'Courier New', monospace;
            font-size: 8px;
            line-height: 1;
            white-space: pre;
            margin-bottom: 8px;
            height: 60px;
            overflow: hidden;
        }
        .color-scheme-name {
            text-align: center;
            font-weight: 600;
            font-size: 0.85em;
            color: white;
            text-transform: lowercase;
        }
        .color-scheme-radio {
            position: absolute;
            top: 8px;
            right: 8px;
            width: 20px;
            height: 20px;
            cursor: pointer;
            z-index: 10;
        }
        .output-container::-webkit-scrollbar {
            width: 10px;
            height: 10px;
        }
        .output-container::-webkit-scrollbar-track {
            background: #222;
        }
        .output-container::-webkit-scrollbar-thumb {
            background: #00ff00;
            border-radius: 5px;
        }
        .empty-state {
            text-align: center;
            padding: 60px 20px;
            color: #999;
            font-weight: 600;
            font-size: 1.1em;
        }
        .section-title {
            font-weight: 700;
            font-size: 1.1em;
            margin-bottom: 16px;
            text-transform: lowercase;
        }
        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.5);
            z-index: 1000;
            align-items: center;
            justify-content: center;
        }
        .modal.active {
            display: flex;
        }
        .modal-content {
            background: white;
            border: 3px solid black;
            border-radius: 20px;
            padding: 30px;
            max-width: 600px;
            width: 90%;
            max-height: 80vh;
            overflow-y: auto;
            box-shadow: 8px 8px 0px 0px rgba(0,0,0,1);
        }
        .modal-header {
            font-weight: 700;
            font-size: 1.3em;
            margin-bottom: 20px;
            text-transform: lowercase;
        }
        .modal-close {
            float: right;
            font-size: 1.5em;
            cursor: pointer;
            font-weight: 700;
            line-height: 1;
        }
        .dir-item {
            padding: 12px 16px;
            margin: 6px 0;
            background: #FFFEF9;
            border: 2px solid black;
            border-radius: 12px;
            cursor: pointer;
            transition: all 0.15s ease;
            font-weight: 500;
        }
        .dir-item:hover {
            background: #FCD34D;
            transform: translate(-1px, -1px);
            box-shadow: 2px 2px 0px 0px rgba(0,0,0,1);
        }
        .dir-item.parent {
            background: #93c5fd;
        }
        .breadcrumb {
            background: white;
            border: 2px solid black;
            border-radius: 12px;
            padding: 12px 16px;
            margin-bottom: 16px;
            font-weight: 600;
            word-break: break-all;
        }
        .output-actions {
            display: flex;
            gap: 12px;
            margin-top: 12px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎨 img to ascii</h1>
            <p>web interface</p>
        </div>
        
        <div class="card">
            <div class="form-group">
                <label>image directory</label>
                <div class="input-with-button">
                    <input type="text" id="directory" value="{{ current_dir }}" placeholder="enter directory path">
                    <button type="button" class="btn" onclick="openBrowser()">📁 browse</button>
                </div>
            </div>
            
            <div class="form-group">
                <label>output width <span class="label-hint">(characters)</span></label>
                <input type="number" id="width" value="100" min="20" max="300" placeholder="100">
            </div>
            
            <div class="form-group">
                <label>color scheme <span class="label-hint">(preview with demo image)</span></label>
                <div class="color-scheme-grid" id="colorSchemeGrid">
                    <!-- Color schemes will be loaded here -->
                </div>
            </div>
            
            <div class="form-group">
                <label>text to ascii <span class="label-hint">(optional - type text to convert)</span></label>
                <div class="input-with-button">
                    <input type="text" id="textInput" placeholder="enter text to convert to ascii art..." maxlength="50">
                    <button type="button" class="btn" onclick="convertText()">✨ convert text</button>
                </div>
            </div>
        </div>
        
        <div class="card">
            <div class="section-title">select an image</div>
            <div class="file-list-container">
                <div class="file-list empty" id="fileList">
                    <div class="empty-state">click "scan directory" to load images</div>
                </div>
            </div>
        </div>
        
        <div class="button-group">
            <button type="button" class="btn" onclick="scanDirectory()">🔍 scan directory</button>
            <button type="button" class="btn btn-primary" onclick="convertImage()">▶ convert to ascii</button>
            <button type="button" class="btn" onclick="downloadAscii()" id="downloadBtn" style="display:none">💾 download txt</button>
        </div>
        
        <div class="status" id="status"></div>
        <div class="output-container" id="outputContainer"></div>
    </div>

    <!-- Directory Browser Modal -->
    <div class="modal" id="dirModal">
        <div class="modal-content">
            <div class="modal-header">
                <span class="modal-close" onclick="closeBrowser()">&times;</span>
                browse directories
            </div>
            <div class="breadcrumb" id="currentPath"></div>
            <div id="dirList"></div>
        </div>
    </div>

    <script>
        let imageFiles = [];
        let currentBrowsePath = '{{ current_dir }}';
        let selectedImage = null;
        let asciiOutput = '';
        let selectedColorScheme = 'green';
        
        const colorSchemes = {
            green: { color: '#00ff00', name: 'matrix green' },
            blue: { color: '#00bfff', name: 'cyber blue' },
            red: { color: '#ff4444', name: 'terminal red' },
            cyan: { color: '#00ffff', name: 'neon cyan' },
            magenta: { color: '#ff00ff', name: 'hot magenta' },
            yellow: { color: '#ffff00', name: 'electric yellow' },
            white: { color: '#ffffff', name: 'classic white' },
            amber: { color: '#ffbf00', name: 'amber glow' },
            purple: { color: '#bb86fc', name: 'purple haze' }
        };
        
        function openBrowser() {
            currentBrowsePath = document.getElementById('directory').value || '{{ current_dir }}';
            document.getElementById('dirModal').classList.add('active');
            loadDirectories(currentBrowsePath);
        }
        
        function closeBrowser() {
            document.getElementById('dirModal').classList.remove('active');
        }
        
        async function loadDirectories(path) {
            try {
                const response = await fetch('/browse', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ path: path })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    currentBrowsePath = data.current_path;
                    document.getElementById('currentPath').textContent = data.current_path;
                    
                    const dirList = document.getElementById('dirList');
                    dirList.innerHTML = '';
                    
                    // Add parent directory option
                    if (data.parent) {
                        const parentDiv = document.createElement('div');
                        parentDiv.className = 'dir-item parent';
                        parentDiv.textContent = '📁 .. (parent directory)';
                        parentDiv.onclick = function() { loadDirectories(data.parent); };
                        dirList.appendChild(parentDiv);
                    }
                    
                    // Add "Select this directory" button
                    const selectBtn = document.createElement('button');
                    selectBtn.className = 'btn btn-primary';
                    selectBtn.style.width = '100%';
                    selectBtn.style.marginBottom = '16px';
                    selectBtn.textContent = '✓ select this directory';
                    selectBtn.onclick = function() {
                        document.getElementById('directory').value = currentBrowsePath;
                        closeBrowser();
                        scanDirectory();
                    };
                    dirList.appendChild(selectBtn);
                    
                    // Add subdirectories
                    data.directories.forEach(function(dir) {
                        const dirDiv = document.createElement('div');
                        dirDiv.className = 'dir-item';
                        dirDiv.textContent = '📁 ' + dir;
                        dirDiv.onclick = function() { loadDirectories(data.current_path + '/' + dir); };
                        dirList.appendChild(dirDiv);
                    });
                    
                    if (data.directories.length === 0 && !data.parent) {
                        dirList.innerHTML += '<div class="empty-state">no subdirectories</div>';
                    }
                } else {
                    alert('Error: ' + data.error);
                }
            } catch (error) {
                alert('Error loading directories: ' + error.message);
            }
        }
        
        function showStatus(message, type) {
            const status = document.getElementById('status');
            status.textContent = message;
            status.className = 'status ' + type;
            status.style.display = 'block';
        }
        
        async function scanDirectory() {
            const directory = document.getElementById('directory').value;
            showStatus('Scanning directory...', 'info');
            
            try {
                const response = await fetch('/scan', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ directory: directory })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    imageFiles = data.files;
                    renderFileList(data.files);
                    showStatus('Found ' + data.files.length + ' images', 'success');
                } else {
                    showStatus(data.error, 'error');
                }
            } catch (error) {
                showStatus('Error scanning directory: ' + error.message, 'error');
            }
        }
        
        function renderFileList(files) {
            const fileList = document.getElementById('fileList');
            
            if (files.length === 0) {
                fileList.innerHTML = '<div class="empty-state">No images found</div>';
                fileList.classList.add('empty');
                return;
            }
            
            const directory = document.getElementById('directory').value;
            fileList.classList.remove('empty');
            
            let html = '';
            files.forEach(function(file, idx) {
                html += '<div class="file-item" onclick="selectImage(' + idx + ')" id="file-' + idx + '">' +
                    '<input type="radio" name="imageSelect" class="file-item-radio" onclick="event.stopPropagation(); selectImage(' + idx + ')">' +
                    '<img src="/image?dir=' + encodeURIComponent(directory) + '&file=' + encodeURIComponent(file) + '" class="file-item-image" alt="' + file + '">' +
                    '<div class="file-item-name">' + file + '</div>' +
                '</div>';
            });
            fileList.innerHTML = html;
        }
        
        function selectImage(idx) {
            selectedImage = imageFiles[idx];
            document.querySelectorAll('.file-item').forEach(function(item, i) {
                if (i === idx) {
                    item.classList.add('selected');
                    item.querySelector('input[type="radio"]').checked = true;
                } else {
                    item.classList.remove('selected');
                }
            });
        }
        
        async function convertImage() {
            if (!selectedImage) {
                showStatus('Please select an image first', 'error');
                return;
            }
            
            const directory = document.getElementById('directory').value;
            const width = parseInt(document.getElementById('width').value) || 100;
            
            showStatus('Converting to ASCII...', 'info');
            document.getElementById('outputContainer').style.display = 'none';
            document.getElementById('downloadBtn').style.display = 'none';
            
            try {
                const response = await fetch('/convert', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ 
                        directory: directory,
                        filename: selectedImage,
                        width: width
                    })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    asciiOutput = data.ascii;
                    const outputContainer = document.getElementById('outputContainer');
                    outputContainer.textContent = data.ascii;
                    outputContainer.style.color = colorSchemes[selectedColorScheme].color;
                    outputContainer.style.display = 'block';
                    document.getElementById('downloadBtn').style.display = 'inline-block';
                    showStatus('✓ Conversion complete!', 'success');
                    outputContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
                } else {
                    showStatus('Error: ' + data.error, 'error');
                }
            } catch (error) {
                showStatus('Error converting image: ' + error.message, 'error');
            }
        }
        
        function downloadAscii() {
            if (!asciiOutput) return;
            
            const blob = new Blob([asciiOutput], { type: 'text/plain' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = (selectedImage || 'ascii-art') + '.txt';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            
            showStatus('✓ Downloaded!', 'success');
        }
        
        async function loadColorSchemePreviews() {
            const grid = document.getElementById('colorSchemeGrid');
            grid.innerHTML = '<div class="empty-state">Loading previews...</div>';
            
            try {
                const response = await fetch('/color-preview', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({})
                });
                
                const data = await response.json();
                
                if (data.success) {
                    let html = '';
                    Object.keys(colorSchemes).forEach(function(scheme) {
                        const schemeData = colorSchemes[scheme];
                        const isSelected = scheme === selectedColorScheme ? 'selected' : '';
                        const checked = isSelected ? 'checked' : '';
                        html += '<div class="color-scheme-option ' + isSelected + '" onclick="selectColorScheme(' + "'" + scheme + "'" + ')" id="scheme-' + scheme + '">' +
                            '<input type="radio" name="colorScheme" class="color-scheme-radio" ' + checked + ' onclick="event.stopPropagation(); selectColorScheme(' + "'" + scheme + "'" + ')">' +
                            '<div class="color-scheme-preview" style="color: ' + schemeData.color + '">' + data.preview + '</div>' +
                            '<div class="color-scheme-name">' + schemeData.name + '</div>' +
                        '</div>';
                    });
                    grid.innerHTML = html;
                } else {
                    grid.innerHTML = '<div class="empty-state">Failed to load previews</div>';
                }
            } catch (error) {
                grid.innerHTML = '<div class="empty-state">Error loading previews</div>';
            }
        }
        
        function selectColorScheme(scheme) {
            selectedColorScheme = scheme;
            document.querySelectorAll('.color-scheme-option').forEach(function(item) {
                item.classList.remove('selected');
                item.querySelector('input[type="radio"]').checked = false;
            });
            const selected = document.getElementById('scheme-' + scheme);
            if (selected) {
                selected.classList.add('selected');
                selected.querySelector('input[type="radio"]').checked = true;
            }
            
            // Update output container color if it's visible
            const outputContainer = document.getElementById('outputContainer');
            if (outputContainer.style.display !== 'none') {
                outputContainer.style.color = colorSchemes[scheme].color;
            }
        }
        
        async function convertText() {
            const text = document.getElementById('textInput').value.trim();
            if (!text) {
                showStatus('Please enter some text first', 'error');
                return;
            }
            
            showStatus('Converting text to ASCII...', 'info');
            document.getElementById('outputContainer').style.display = 'none';
            document.getElementById('downloadBtn').style.display = 'none';
            
            try {
                const response = await fetch('/convert-text', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: text })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    asciiOutput = data.ascii;
                    const outputContainer = document.getElementById('outputContainer');
                    outputContainer.textContent = data.ascii;
                    outputContainer.style.color = colorSchemes[selectedColorScheme].color;
                    outputContainer.style.display = 'block';
                    document.getElementById('downloadBtn').style.display = 'inline-block';
                    showStatus('✓ Text converted!', 'success');
                    outputContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
                } else {
                    showStatus('Error: ' + data.error, 'error');
                }
            } catch (error) {
                showStatus('Error converting text: ' + error.message, 'error');
            }
        }
        
        // Auto-scan on load
        window.onload = function() { 
            scanDirectory();
            loadColorSchemePreviews();
        };
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, 
                                 version=VERSION, 
                                 current_dir=os.getcwd())

@app.route('/favicon.ico')
def favicon():
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">
        <rect width="32" height="32" fill="#FCD34D"/>
        <rect x="4" y="4" width="24" height="24" fill="white" stroke="black" stroke-width="2"/>
        <text x="16" y="20" text-anchor="middle" font-family="monospace" font-size="10" font-weight="bold">ASCII</text>
    </svg>'''
    return svg, 200, {'Content-Type': 'image/svg+xml'}

@app.route('/scan', methods=['POST'])
def scan_directory():
    data = request.json
    directory = data.get('directory', os.getcwd())
    
    if not os.path.isdir(directory):
        return jsonify({'success': False, 'error': 'Invalid directory path'})
    
    extensions = ['.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.tiff', '.tif']
    
    try:
        files = []
        for file in os.listdir(directory):
            if any(file.lower().endswith(ext) for ext in extensions):
                files.append(file)
        
        # Natural sort
        import re
        def natural_sort_key(s):
            return [int(text) if text.isdigit() else text.lower()
                    for text in re.split('([0-9]+)', s)]
        
        files.sort(key=natural_sort_key)
        return jsonify({'success': True, 'files': files})
    except PermissionError:
        return jsonify({'success': False, 'error': 'Permission denied'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/browse', methods=['POST'])
def browse_directory():
    data = request.json
    path = data.get('path', os.getcwd())
    
    try:
        path = os.path.abspath(os.path.expanduser(path))
        
        if not os.path.isdir(path):
            return jsonify({'success': False, 'error': 'Invalid directory path'})
        
        directories = []
        try:
            for item in sorted(os.listdir(path)):
                item_path = os.path.join(path, item)
                if os.path.isdir(item_path) and not item.startswith('.'):
                    directories.append(item)
        except PermissionError:
            pass
        
        parent = os.path.dirname(path) if path != '/' else None
        
        return jsonify({
            'success': True,
            'current_path': path,
            'parent': parent,
            'directories': directories
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/image')
def serve_image():
    """Serve image files for preview"""
    try:
        directory = request.args.get('dir', '')
        filename = request.args.get('file', '')
        
        if not directory or not filename:
            return '', 404
        
        directory = os.path.abspath(os.path.expanduser(directory))
        file_path = os.path.join(directory, filename)
        
        if not os.path.exists(file_path) or not os.path.isfile(file_path):
            return '', 404
        
        return send_from_directory(directory, filename)
    except Exception:
        return '', 404

def resize_image(image, new_width=100):
    """Resize image maintaining aspect ratio"""
    width, height = image.size
    aspect_ratio = height / width
    new_height = int(new_width * aspect_ratio * 0.55)
    return image.resize((new_width, new_height))

def grayscale(image):
    """Convert image to grayscale"""
    return image.convert("L")

def pixels_to_ascii(image):
    """Convert pixels to ASCII characters"""
    pixels = image.getdata()
    ascii_str = ""
    for pixel in pixels:
        ascii_str += ASCII_CHARS[pixel * len(ASCII_CHARS) // 256]
    return ascii_str

def image_to_ascii(image_path, width=100):
    """Main conversion function"""
    try:
        image = Image.open(image_path)
    except Exception as e:
        raise Exception(f"Unable to open image: {e}")
    
    image = resize_image(image, width)
    image = grayscale(image)
    
    ascii_str = pixels_to_ascii(image)
    
    img_width = image.width
    ascii_lines = [ascii_str[i:i+img_width] for i in range(0, len(ascii_str), img_width)]
    
    return "\n".join(ascii_lines)

@app.route('/convert', methods=['POST'])
def convert_image():
    data = request.json
    directory = data.get('directory', os.getcwd())
    filename = data.get('filename', '')
    width = data.get('width', 100)
    
    if not filename:
        return jsonify({'success': False, 'error': 'No filename provided'})
    
    try:
        directory = os.path.abspath(os.path.expanduser(directory))
        image_path = os.path.join(directory, filename)
        
        if not os.path.exists(image_path):
            return jsonify({'success': False, 'error': 'Image file not found'})
        
        ascii_art = image_to_ascii(image_path, width)
        
        return jsonify({'success': True, 'ascii': ascii_art})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/color-preview', methods=['POST'])
def color_preview():
    """Generate ASCII preview for color scheme selection"""
    try:
        # Try to use demo image if it exists
        demo_path = os.path.join(os.path.dirname(__file__), 'demo', 'image.jpg')
        
        if not os.path.exists(demo_path):
            # Create a simple text-based preview if no demo image
            preview = "  @@@@@  \n @@   @@ \n@@     @@\n@@     @@\n @@   @@ \n  @@@@@  "
            return jsonify({'success': True, 'preview': preview})
        
        # Generate small ASCII art from demo image
        ascii_art = image_to_ascii(demo_path, width=20)
        
        # Take only first 8 lines for preview
        lines = ascii_art.split('\n')[:8]
        preview = '\n'.join(lines)
        
        return jsonify({'success': True, 'preview': preview})
    except Exception as e:
        # Fallback preview
        preview = "  @@@@@  \n @@   @@ \n@@     @@\n@@     @@\n @@   @@ \n  @@@@@  "
        return jsonify({'success': True, 'preview': preview})

# ASCII art font for text-to-ASCII conversion
ASCII_FONT = {
    'A': ["  ██  ", " ████ ", "██  ██", "██████", "██  ██"],
    'B': ["█████ ", "██  ██", "█████ ", "██  ██", "█████ "],
    'C': [" ████ ", "██    ", "██    ", "██    ", " ████ "],
    'D': ["████  ", "██ ██ ", "██  ██", "██ ██ ", "████  "],
    'E': ["██████", "██    ", "████  ", "██    ", "██████"],
    'F': ["██████", "██    ", "████  ", "██    ", "██    "],
    'G': [" ████ ", "██    ", "██ ███", "██  ██", " ████ "],
    'H': ["██  ██", "██  ██", "██████", "██  ██", "██  ██"],
    'I': ["██████", "  ██  ", "  ██  ", "  ██  ", "██████"],
    'J': ["██████", "   ██ ", "   ██ ", "█  ██ ", " ███  "],
    'K': ["██  ██", "██ ██ ", "████  ", "██ ██ ", "██  ██"],
    'L': ["██    ", "██    ", "██    ", "██    ", "██████"],
    'M': ["██   ██", "███ ███", "██ █ ██", "██   ██", "██   ██"],
    'N': ["██  ██", "███ ██", "██████", "██ ███", "██  ██"],
    'O': [" ████ ", "██  ██", "██  ██", "██  ██", " ████ "],
    'P': ["█████ ", "██  ██", "█████ ", "██    ", "██    "],
    'Q': [" ████ ", "██  ██", "██  ██", "██ ██ ", " ██ ██"],
    'R': ["█████ ", "██  ██", "█████ ", "██ ██ ", "██  ██"],
    'S': [" ████ ", "██    ", " ████ ", "    ██", " ████ "],
    'T': ["██████", "  ██  ", "  ██  ", "  ██  ", "  ██  "],
    'U': ["██  ██", "██  ██", "██  ██", "██  ██", " ████ "],
    'V': ["██  ██", "██  ██", "██  ██", " ████ ", "  ██  "],
    'W': ["██   ██", "██   ██", "██ █ ██", "███ ███", "██   ██"],
    'X': ["██  ██", " ████ ", "  ██  ", " ████ ", "██  ██"],
    'Y': ["██  ██", " ████ ", "  ██  ", "  ██  ", "  ██  "],
    'Z': ["██████", "   ██ ", "  ██  ", " ██   ", "██████"],
    '0': [" ████ ", "██  ██", "██  ██", "██  ██", " ████ "],
    '1': ["  ██  ", " ███  ", "  ██  ", "  ██  ", "██████"],
    '2': [" ████ ", "██  ██", "  ██  ", " ██   ", "██████"],
    '3': [" ████ ", "    ██", "  ███ ", "    ██", " ████ "],
    '4': ["██  ██", "██  ██", "██████", "    ██", "    ██"],
    '5': ["██████", "██    ", "█████ ", "    ██", "█████ "],
    '6': [" ████ ", "██    ", "█████ ", "██  ██", " ████ "],
    '7': ["██████", "    ██", "   ██ ", "  ██  ", "  ██  "],
    '8': [" ████ ", "██  ██", " ████ ", "██  ██", " ████ "],
    '9': [" ████ ", "██  ██", " █████", "    ██", " ████ "],
    ' ': ["      ", "      ", "      ", "      ", "      "],
    '!': ["  ██  ", "  ██  ", "  ██  ", "      ", "  ██  "],
    '?': [" ████ ", "██  ██", "   ██ ", "      ", "  ██  "],
    '.': ["      ", "      ", "      ", "      ", "  ██  "],
    ',': ["      ", "      ", "      ", "  ██  ", " ██   "],
    '-': ["      ", "      ", "██████", "      ", "      "],
    '_': ["      ", "      ", "      ", "      ", "██████"],
    '@': [" ████ ", "██ ███", "██████", "██    ", " ████ "],
    '#': [" █ █  ", "██████", " █ █  ", "██████", " █ █  "],
}

@app.route('/convert-text', methods=['POST'])
def convert_text():
    """Convert text to ASCII art"""
    data = request.json
    text = data.get('text', '').upper()[:50]  # Limit to 50 chars
    
    if not text:
        return jsonify({'success': False, 'error': 'No text provided'})
    
    try:
        # Build ASCII art line by line
        lines = ['', '', '', '', '']
        
        for char in text:
            if char in ASCII_FONT:
                char_lines = ASCII_FONT[char]
            else:
                char_lines = ASCII_FONT.get(' ', ["      "] * 5)
            
            for i in range(5):
                lines[i] += char_lines[i] + ' '
        
        ascii_art = '\n'.join(lines)
        return jsonify({'success': True, 'ascii': ascii_art})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    print("🎨 Image to ASCII Web Interface")
    print(f"Version: {VERSION}")
    print("\n🌐 Starting server at http://localhost:5000")
    print("Press Ctrl+C to stop\n")
    app.run(host='0.0.0.0', port=5000, debug=False)
