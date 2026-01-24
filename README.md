![Demo](demo/example.gif)

## Setup

```bash
git clone https://github.com/paulvp/img-to-ascii
cd img-to-ascii

uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

uv pip install -r requirements.txt

chmod +x img2ascii.sh img2ascii_web.py
```

## Usage

### Web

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

## Color Schemes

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

MIT License

---

<p align="center">
  Made with ☕️
</p>

