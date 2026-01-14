# img-to-ascii

[🇷🇺 Русский](readme_ru.md) | [🇮🇳 हिंदी](readme_hi.md)

![Demo](demo/example.gif)

## ✨ Features

- 🖼️ **Image to ASCII**: Convert any image to ASCII art
- ✏️ **Text to ASCII**: Convert text to block-style ASCII art
- 🎨 **9 Color Schemes**: Matrix green, cyber blue, terminal red, neon cyan, hot magenta, electric yellow, classic white, amber glow, purple haze
- 🌐 **Web Interface**: Beautiful browser-based UI with live previews
- 💻 **CLI Mode**: Bash script with interactive menu
- 📐 **Adjustable Width**: Control output size (20-300 characters)
- 💾 **Download**: Save ASCII art as .txt files
- ⚡ **Fast**: Local processing, no uploads needed

## 📋 Use Cases

### Perfect for:
- 🎮 **Terminal Art**: Decorate your terminal or scripts
- 💬 **Social Media**: Create unique text-based posts
- 🖥️ **Retro Vibes**: Add ASCII flair to projects
- 📝 **Signatures**: Generate cool text banners
- 🎨 **Fun**: Because ASCII art is awesome

## 🚀 Setup

```bash
git clone https://github.com/paulvp/img-to-ascii
cd img-to-ascii

# Create virtual environment
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
uv pip install -r requirements.txt

# Make scripts executable
chmod +x img2ascii.sh img2ascii_web.py
```

## 📖 Usage

### Web (Easiest way!)

```bash
./img2ascii_web.py
```

Then open http://localhost:5000 in your browser.

Features: Browse directories, select images, choose color schemes with live preview, convert text to ASCII, download results.

### CLI Mode

```bash
./img2ascii.sh
```

Interactive menu will ask:
```
╔════════════════════════════════════╗
║     ASCII Art Converter            ║
╠════════════════════════════════════╣
║  1) Image to ASCII                 ║
║  2) Text to ASCII                  ║
╚════════════════════════════════════╝

Choose mode (1 or 2):
```

**Options:**
- `-t` - Text mode
- `-i` - Image mode
- `-w <width>` - Set output width (default: 100)
- `-o <file>` - Custom output file
- `-h` - Show help

### Python Script (Direct)

```bash
python img2ascii.py image.jpg           # Basic conversion
python img2ascii.py -w 150 image.png    # Custom width
python img2ascii.py -o art.txt image.jpg # Save to file
```

## 🎯 Example

**Input image:** `demo/image.jpg`

**Output (Matrix Green):**
```
        .:=+*##%@@@@%#*+=-:.        
      :=*%@@@@@@@@@@@@@@@@%*=:      
    .+%@@@@@@@@@@@@@@@@@@@@@@%+.    
   :#@@@@@@@@@@@@@@@@@@@@@@@@@@#:   
  .#@@@@@@@@@@@@@@@@@@@@@@@@@@@@#.  
  +@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@+  
```

## 🎨 Color Schemes

| Scheme | Color | Preview |
|--------|-------|---------|
| Matrix Green | `#00ff00` | Classic terminal look |
| Cyber Blue | `#00bfff` | Cool futuristic vibe |
| Terminal Red | `#ff4444` | Alert/warning style |
| Neon Cyan | `#00ffff` | Bright and electric |
| Hot Magenta | `#ff00ff` | Bold and vibrant |
| Electric Yellow | `#ffff00` | High visibility |
| Classic White | `#ffffff` | Clean and simple |
| Amber Glow | `#ffbf00` | Retro monitor feel |
| Purple Haze | `#bb86fc` | Soft and modern |

## 🛠️ Technical Details

### How It Works

1. **Image Loading**: Opens image with Pillow
2. **Resize**: Scales to target width, adjusts height for character aspect ratio (0.55)
3. **Grayscale**: Converts to grayscale for brightness mapping
4. **ASCII Mapping**: Maps pixel brightness to characters: `@%#*+=-:. `
5. **Output**: Displays or saves the ASCII art

### Supported Formats
- JPG/JPEG
- PNG
- WebP
- GIF
- BMP
- TIFF/TIF

### Requirements
- Python 3.8+
- Pillow
- Flask (for web interface)

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/CoolFeature`)
3. Commit your changes (`git commit -m 'Add CoolFeature'`)
4. Push to the branch (`git push origin feature/CoolFeature`)
5. Open a Pull Request

### Ideas for Contributions
- [ ] Add more ASCII character sets
- [ ] Colored ASCII (ANSI colors in terminal)
- [ ] GIF to ASCII animation
- [ ] Custom character mapping
- [ ] Invert brightness option

## 📝 License

MIT License

---

<p align="center">
  Made with ☕️ and 🌃
</p>

<p align="center">
  <sub>add ⭐</sub>
</p>
