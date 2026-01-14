#!/bin/bash
# Image/Text to ASCII Art Converter (Bash version)
# Requires: ImageMagick (convert command) for image mode

# ASCII characters from darkest to lightest
ASCII_CHARS=" .:-=+*#%@"

# Default width
WIDTH=100

# ASCII font for text mode
declare -A ASCII_FONT
ASCII_FONT[A]="  ██  | ████ |██  ██|██████|██  ██"
ASCII_FONT[B]="█████ |██  ██|█████ |██  ██|█████ "
ASCII_FONT[C]=" ████ |██    |██    |██    | ████ "
ASCII_FONT[D]="████  |██ ██ |██  ██|██ ██ |████  "
ASCII_FONT[E]="██████|██    |████  |██    |██████"
ASCII_FONT[F]="██████|██    |████  |██    |██    "
ASCII_FONT[G]=" ████ |██    |██ ███|██  ██| ████ "
ASCII_FONT[H]="██  ██|██  ██|██████|██  ██|██  ██"
ASCII_FONT[I]="██████|  ██  |  ██  |  ██  |██████"
ASCII_FONT[J]="██████|   ██ |   ██ |█  ██ | ███  "
ASCII_FONT[K]="██  ██|██ ██ |████  |██ ██ |██  ██"
ASCII_FONT[L]="██    |██    |██    |██    |██████"
ASCII_FONT[M]="██   ██|███ ███|██ █ ██|██   ██|██   ██"
ASCII_FONT[N]="██  ██|███ ██|██████|██ ███|██  ██"
ASCII_FONT[O]=" ████ |██  ██|██  ██|██  ██| ████ "
ASCII_FONT[P]="█████ |██  ██|█████ |██    |██    "
ASCII_FONT[Q]=" ████ |██  ██|██  ██|██ ██ | ██ ██"
ASCII_FONT[R]="█████ |██  ██|█████ |██ ██ |██  ██"
ASCII_FONT[S]=" ████ |██    | ████ |    ██| ████ "
ASCII_FONT[T]="██████|  ██  |  ██  |  ██  |  ██  "
ASCII_FONT[U]="██  ██|██  ██|██  ██|██  ██| ████ "
ASCII_FONT[V]="██  ██|██  ██|██  ██| ████ |  ██  "
ASCII_FONT[W]="██   ██|██   ██|██ █ ██|███ ███|██   ██"
ASCII_FONT[X]="██  ██| ████ |  ██  | ████ |██  ██"
ASCII_FONT[Y]="██  ██| ████ |  ██  |  ██  |  ██  "
ASCII_FONT[Z]="██████|   ██ |  ██  | ██   |██████"
ASCII_FONT[0]=" ████ |██  ██|██  ██|██  ██| ████ "
ASCII_FONT[1]="  ██  | ███  |  ██  |  ██  |██████"
ASCII_FONT[2]=" ████ |██  ██|  ██  | ██   |██████"
ASCII_FONT[3]=" ████ |    ██|  ███ |    ██| ████ "
ASCII_FONT[4]="██  ██|██  ██|██████|    ██|    ██"
ASCII_FONT[5]="██████|██    |█████ |    ██|█████ "
ASCII_FONT[6]=" ████ |██    |█████ |██  ██| ████ "
ASCII_FONT[7]="██████|    ██|   ██ |  ██  |  ██  "
ASCII_FONT[8]=" ████ |██  ██| ████ |██  ██| ████ "
ASCII_FONT[9]=" ████ |██  ██| █████|    ██| ████ "
ASCII_FONT[" "]="      |      |      |      |      "
ASCII_FONT["!"]="  ██  |  ██  |  ██  |      |  ██  "
ASCII_FONT["?"]=" ████ |██  ██|   ██ |      |  ██  "
ASCII_FONT["."]="      |      |      |      |  ██  "

# Help function
show_help() {
    cat << EOF
Usage: $0 [OPTIONS] [IMAGE_FILE]

Convert images or text to ASCII art in the console

OPTIONS:
    -t          Text mode (convert text to ASCII art)
    -i          Image mode (convert image to ASCII art)
    -w WIDTH    Set output width for image mode (default: 100)
    -o FILE     Save output to file instead of printing
    -h          Show this help message

REQUIREMENTS:
    Python 3 with Pillow must be installed for image mode (pip install pillow)

EXAMPLES:
    $0                      # Interactive mode - asks what you want
    $0 -i image.jpg         # Convert image to ASCII
    $0 -t                   # Convert text to ASCII (will prompt for text)
    $0 -i -w 150 image.png  # Image with custom width
    $0 -i -w 80 -o out.txt image.jpg
EOF
}

# Text to ASCII function
text_to_ascii() {
    local text="${1^^}"  # Convert to uppercase
    local lines=("" "" "" "" "")
    
    for ((i=0; i<${#text}; i++)); do
        char="${text:$i:1}"
        if [[ -n "${ASCII_FONT[$char]}" ]]; then
            IFS='|' read -ra char_lines <<< "${ASCII_FONT[$char]}"
        else
            IFS='|' read -ra char_lines <<< "${ASCII_FONT[" "]}"
        fi
        
        for j in {0..4}; do
            lines[$j]+="${char_lines[$j]} "
        done
    done
    
    for line in "${lines[@]}"; do
        echo "$line"
    done
}

# Image to ASCII function
image_to_ascii() {
    local image_file="$1"
    local width="$2"
    
    # Check if file exists
    if [ ! -f "$image_file" ]; then
        echo "Error: File '$image_file' not found"
        exit 1
    fi
    
    # Use Python script for reliable conversion
    local script_dir="$(dirname "$(realpath "$0")")"
    if [ -f "$script_dir/img2ascii.py" ]; then
        python3 "$script_dir/img2ascii.py" -w "$width" "$image_file"
    else
        # Fallback: inline Python
        python3 -c "
from PIL import Image
import sys

ASCII_CHARS = '@%#*+=-:. '

def convert(path, width):
    img = Image.open(path)
    aspect = img.height / img.width
    height = int(width * aspect * 0.55)
    img = img.resize((width, height)).convert('L')
    pixels = img.getdata()
    ascii_str = ''.join(ASCII_CHARS[p * len(ASCII_CHARS) // 256] for p in pixels)
    for i in range(0, len(ascii_str), width):
        print(ascii_str[i:i+width])

convert('$image_file', $width)
"
    fi
}

# Parse arguments
OUTPUT_FILE=""
MODE=""
while getopts "tiw:o:h" opt; do
    case $opt in
        t) MODE="text" ;;
        i) MODE="image" ;;
        w) WIDTH="$OPTARG" ;;
        o) OUTPUT_FILE="$OPTARG" ;;
        h) show_help; exit 0 ;;
        *) show_help; exit 1 ;;
    esac
done
shift $((OPTIND-1))

# Interactive mode if no mode specified
if [ -z "$MODE" ]; then
    echo "╔════════════════════════════════════╗"
    echo "║     ASCII Art Converter            ║"
    echo "╠════════════════════════════════════╣"
    echo "║  1) Image to ASCII                 ║"
    echo "║  2) Text to ASCII                  ║"
    echo "╚════════════════════════════════════╝"
    echo ""
    read -p "Choose mode (1 or 2): " choice
    
    case $choice in
        1) MODE="image" ;;
        2) MODE="text" ;;
        *) echo "Invalid choice"; exit 1 ;;
    esac
fi

# Execute based on mode
if [ "$MODE" = "text" ]; then
    read -p "Enter text to convert: " input_text
    
    if [ -z "$input_text" ]; then
        echo "Error: No text provided"
        exit 1
    fi
    
    if [ -n "$OUTPUT_FILE" ]; then
        text_to_ascii "$input_text" > "$OUTPUT_FILE"
        echo "ASCII art saved to $OUTPUT_FILE"
    else
        text_to_ascii "$input_text"
    fi
    
elif [ "$MODE" = "image" ]; then
    # Check if image file is provided
    if [ $# -eq 0 ]; then
        read -p "Enter image file path: " IMAGE_FILE
    else
        IMAGE_FILE="$1"
    fi
    
    if [ -z "$IMAGE_FILE" ]; then
        echo "Error: No image file specified"
        exit 1
    fi
    
    # Auto-generate output filename if not specified (same name as image but .txt)
    if [ -z "$OUTPUT_FILE" ]; then
        # Get directory and filename without extension
        dir=$(dirname "$IMAGE_FILE")
        basename=$(basename "$IMAGE_FILE")
        name="${basename%.*}"
        OUTPUT_FILE="${dir}/${name}.txt"
    fi
    
    image_to_ascii "$IMAGE_FILE" "$WIDTH" > "$OUTPUT_FILE"
    echo "✓ ASCII art saved to $OUTPUT_FILE"
fi
