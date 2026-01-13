# 🔍 Image Forensics Suite (IFS)

**A comprehensive Python-based tool for digital forensics and CTF competitions**

IFS detects, analyzes, and extracts hidden data from images using multiple steganography detection techniques, manipulation analysis, and automated flag finding.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-yellow)

---

## 🎯 Features

### 🔍 Core Functionalities

#### **1. Metadata & File Structure Analysis**
- Extract EXIF data (camera info, GPS, timestamps)
- Detect file header anomalies
- Identify magic bytes and file signatures
- Find appended data and embedded files
- Support for PNG, JPG, BMP, TIFF, GIF, WEBP

#### **2. Steganography Detection**
- **LSB Detection:**
  - Chi-square statistical test
  - RS (Regular-Singular) analysis
  - Histogram anomaly detection
  - Bit-plane entropy analysis
- **Palette Analysis:** Color index manipulation detection
- **Automatic Scoring:** Confidence-based suspicious score (0-100)

#### **3. Steganography Extraction**
- Multi-channel LSB extraction (R/G/B/A)
- Multi-bit extraction (1-4 LSB planes)
- Automatic decoding pipeline:
  - ASCII/UTF-8 text
  - Base64 encoding
  - Hexadecimal data
  - Binary patterns

#### **4. Manipulation & Tampering Detection**
- **ELA (Error Level Analysis):**
  - JPEG compression artifact analysis
  - Identifies edited regions
  - Generates heatmaps
- Statistical inconsistency detection

#### **5. Visualization Tools**
- RGB/Alpha channel separation
- Bit-plane viewer (planes 0-7)
- Histogram analysis
- ELA difference images
- Forensic comparison views

#### **6. CTF Flag Finder**
- Automatic pattern matching:
  - `FLAG{...}`, `CTF{...}`, custom formats
  - Base64 encoded flags
  - Hidden strings with keywords
- Multi-source searching
- Confidence scoring

#### **7. Reporting**
- Professional HTML reports with visualizations
- Plain text reports for documentation
- Detailed technical JSON output
- Export all extracted artifacts

---

## 📁 Project Structure

```
ImageForensicsSuite/
├── core/                      # Core analysis modules
│   ├── metadata_analyzer.py   # EXIF & file structure analysis
│   └── ela_analyzer.py         # Error Level Analysis
├── stego/                     # Steganography modules
│   ├── lsb_detector.py        # LSB detection algorithms
│   └── lsb_extractor.py       # Data extraction
├── utils/                     # Utility modules
│   ├── flag_finder.py         # CTF flag detection
│   ├── visualizer.py          # Image visualizations
│   └── report_generator.py    # HTML/Text reports
├── ui/                        # User interfaces
│   └── gui.py                 # Tkinter GUI
├── cli/                       # Command-line interface
│   └── ifs_cli.py             # Main CLI application
├── results/                   # Analysis output directory
├── test_images/               # Sample images for testing
└── requirements.txt           # Python dependencies
```

---

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone or download the project:**
```bash
cd ImageForensicsSuite
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Verify installation:**
```bash
python cli/ifs_cli.py --help
```

### Dependencies
- `opencv-python` - Image processing
- `Pillow` - Image manipulation
- `numpy` - Numerical operations
- `scikit-image` - Advanced image analysis
- `piexif` - EXIF metadata handling
- `matplotlib` - Visualization
- `scipy` - Statistical analysis
- `pycryptodome` - Cryptographic operations

---

## 💻 Usage

### Command Line Interface (CLI)

#### **Run Full Automatic Analysis**
```bash
python cli/ifs_cli.py -i suspicious_image.png --auto
```

This performs:
1. Metadata extraction
2. Steganography detection
3. Hidden data extraction
4. ELA manipulation analysis
5. Flag finding
6. Report generation

#### **Output Structure**
```
results/suspicious_image_analysis/
├── forensics_report.html      # Interactive HTML report
├── forensics_report.txt       # Plain text summary
├── ela_result.png             # ELA analysis image
├── channel_R.png              # Red channel
├── channel_G.png              # Green channel
├── channel_B.png              # Blue channel
├── bit_plane_0.png            # LSB plane
├── bit_plane_1.png            # Bit plane 1
├── ...
└── histogram.png              # Color histogram
```

### Graphical User Interface (GUI)

```bash
python ui/gui.py
```

**GUI Features:**
- File browser for image selection
- One-click full analysis
- Individual module testing
- Real-time progress indication
- Results viewer

---

## 📊 Analysis Techniques Explained

### **Chi-Square Test**
Statistical test that detects LSB steganography by analyzing the frequency distribution of pixel value pairs (PoVs). A low p-value (<0.05) indicates hidden data.

### **RS Analysis**
Examines how flipping LSBs affects image smoothness. Calculates ratio of "regular" vs "singular" pixel groups to estimate embedding rate.

### **Error Level Analysis (ELA)**
Re-compresses image at known quality and measures compression error differences. Tampered regions show higher error levels due to different compression histories.

### **Bit-Plane Analysis**
Extracts individual bit planes from pixel values. LSB plane should have high entropy if it contains random steganographic data.

---

## 🎓 Usage Examples

### Example 1: Basic CTF Challenge
```bash
# Analyze a CTF challenge image
python cli/ifs_cli.py -i ctf_challenge.png --auto

# Check results directory
cat results/ctf_challenge_analysis/forensics_report.txt
```

### Example 2: Forensic Investigation
```python
# Use as Python module
from core.metadata_analyzer import MetadataAnalyzer
from stego.lsb_detector import LSBDetector

# Analyze metadata
analyzer = MetadataAnalyzer()
metadata = analyzer.analyze('evidence.jpg')
print(metadata['exif_data'])

# Detect steganography
detector = LSBDetector()
results = detector.analyze('evidence.jpg')
print(f"Suspicious Score: {results['overall_score']}/100")
```

### Example 3: Extract Hidden Data
```python
from stego.lsb_extractor import LSBExtractor
from utils.flag_finder import FlagFinder

# Extract LSB data
extractor = LSBExtractor()
extracted = extractor.extract('stego_image.png')

# Find flags
finder = FlagFinder()
flags = finder.search(extracted['rgb_channels']['R'])
print(flags['flags'])
```

---

## 🔧 Advanced Configuration

### Custom Steganography Patterns
Edit `utils/flag_finder.py` to add custom flag formats:
```python
self.patterns = {
    'custom_ctf': r'MYCTF\{[^}]+\}',
    # Add your patterns
}
```

### Adjust ELA Quality
```python
from core.ela_analyzer import ELAAnalyzer

# Use different compression quality (default: 95)
ela = ELAAnalyzer(quality=90)
results = ela.analyze('image.jpg')
```

---

## 🧪 Testing

### Create Test Image with Hidden Data
```python
from PIL import Image
import numpy as np

# Create simple test image
img = np.random.randint(0, 256, (500, 500, 3), dtype=np.uint8)

# Hide message in LSB
message = b"FLAG{test_flag_12345}"
# ... (implement LSB embedding)

Image.fromarray(img).save('test_images/test_stego.png')
```

---

## 🎯 CTF Tips

### Common Hidden Data Locations
1. **LSB of RGB channels** - Most common
2. **Alpha channel** - Often overlooked
3. **Appended data** - After EOF markers
4. **EXIF comments** - Check metadata fields
5. **Palette indices** - For GIF/PNG

### Quick Commands
```bash
# Fast metadata check
python -c "from core.metadata_analyzer import MetadataAnalyzer; print(MetadataAnalyzer().analyze('image.png')['exif_data'])"

# Quick flag search in raw bytes
strings image.png | grep -i "flag\|ctf"
```

---

## 🐛 Troubleshooting

### Common Issues

**1. Import Errors**
```bash
# Ensure you're in the correct directory
cd ImageForensicsSuite
python cli/ifs_cli.py -i image.png --auto
```

**2. Missing Dependencies**
```bash
# Reinstall all dependencies
pip install -r requirements.txt --upgrade
```

**3. Image Format Not Supported**
```bash
# Convert to supported format
from PIL import Image
img = Image.open('unsupported.webp')
img.save('converted.png')
```

---

## 📈 Performance Notes

- **Large Images:** Analysis time scales with image size
- **Memory Usage:** ~3-5x image file size
- **Recommended:** Images < 10MB for fast analysis
- **Optimization:** Use smaller quality settings for ELA on large images

---

## 🔮 Future Enhancements

- [ ] DCT/JPEG frequency domain analysis
- [ ] Machine learning-based stego detection
- [ ] Integration with steghide/outguess
- [ ] PRNU (Photo Response Non-Uniformity) analysis
- [ ] Automated password cracking for protected stego
- [ ] Network analysis for distributed challenges
- [ ] Video/Audio forensics support

---

## 📝 License

MIT License - Feel free to use, modify, and distribute

---

## 🤝 Contributing

Contributions welcome! Areas of interest:
- Additional steganography algorithms
- New flag pattern detection
- Performance optimizations
- GUI improvements
- Documentation

---

## 👨‍💻 Author

Created for cybersecurity students and CTF enthusiasts

**Use responsibly and ethically!**

---

## 📚 References

- Fridrich, J. "RS Analysis" - LSB Detection
- Krawetz, N. "Error Level Analysis"
- Westfeld & Pfitzmann "Chi-Square Attack"
- CTF Field Guide - Trail of Bits

---

## ⚠️ Disclaimer

This tool is designed for educational purposes, CTF competitions, and authorized digital forensics investigations. Users are responsible for ensuring they have proper authorization before analyzing any images.

---

**Happy Hunting! 🎯🔍**
