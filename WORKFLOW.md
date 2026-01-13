# 🔄 Image Forensics Suite - Workflow & Technical Explanation

## Complete Analysis Workflow

When you run `python cli/ifs_cli.py -i image.png --auto`, here's exactly what happens:

---

## Phase 1: Metadata & File Structure Analysis

### Step 1.1: File Information Extraction
```python
# What happens:
img = Image.open(image_path)
file_size = os.path.getsize(image_path)

# Extracted info:
- File format (PNG, JPEG, etc.)
- Image dimensions (width x height)
- Color mode (RGB, RGBA, Grayscale)
- File size in bytes and MB
```

### Step 1.2: EXIF Data Extraction
```python
# What happens:
exif_dict = piexif.load(img.info['exif'])

# Extracted data:
- Camera make and model
- Date/time taken
- GPS coordinates (if available)
- Software used
- Compression settings
- Custom comments
```

### Step 1.3: Header Analysis
```python
# What happens:
with open(image_path, 'rb') as f:
    header = f.read(16)

# Checks:
- Magic bytes match declared format?
- Valid file signature?
- Consistent header structure?
```

### Step 1.4: Anomaly Detection
```python
# Detects:
1. Appended Data
   - Reads entire file
   - Finds end-of-image marker (e.g., 0xFFD9 for JPEG)
   - Checks if data exists after marker

2. Embedded Archives
   - Searches for ZIP signature (PK)
   - Searches for RAR signature (Rar!)
   - Notes offset positions

3. Size Discrepancies
   - Calculates expected size: width * height * channels
   - Compares with actual file size
   - Flags if significantly larger
```

**Output:** Anomaly list with severity ratings

---

## Phase 2: LSB Steganography Detection

### Step 2.1: Chi-Square Test
```python
# Theory:
# LSB steganography creates pairs of values (2i, 2i+1)
# with abnormally similar frequencies

# Implementation:
for i in range(0, 256, 2):
    count_even = sum(pixels == i)
    count_odd = sum(pixels == i+1)
    expected = (count_even + count_odd) / 2
    chi_square += ((count_even - expected)^2 / expected)

# Result:
# p-value < 0.05 → SUSPICIOUS (likely hidden data)
# p-value > 0.20 → CLEAN
```

**Why it works:** Random LSB embedding makes adjacent pixel values occur with equal frequency, which is statistically unusual in natural images.

### Step 2.2: RS Analysis
```python
# Theory:
# Regular groups: flipping LSBs increases smoothness
# Singular groups: flipping LSBs decreases smoothness
# Clean images have more regular groups

# Implementation:
for each 2x2 block:
    d_original = discriminant(block)
    d_flipped = discriminant(block XOR 1)  # Flip LSB

    if d_flipped > d_original:
        regular_count++
    elif d_flipped < d_original:
        singular_count++

rs_ratio = regular_count / total_blocks

# Interpretation:
# ratio > 0.55 → HIGH embedding (>50% pixels modified)
# ratio > 0.52 → MEDIUM embedding (20-50%)
# ratio ≤ 0.52 → LOW or none
```

**Why it works:** LSB embedding disrupts natural smoothness patterns in images.

### Step 2.3: Histogram Analysis
```python
# Theory:
# LSB embedding equalizes frequencies of PoVs (pairs)

# Implementation:
for i in range(0, 256, 2):
    diff = abs(histogram[i] - histogram[i+1])
    avg = (histogram[i] + histogram[i+1]) / 2

    if avg > 0 and diff/avg < 0.1:
        anomaly_count++

# Result:
# High anomaly count → Suspicious
```

**Why it works:** Natural images rarely have perfectly balanced adjacent pixel values.

### Step 2.4: Bit-Plane Entropy
```python
# Theory:
# LSB plane of clean image has low entropy
# LSB plane with hidden data has high entropy (random)

# Implementation:
lsb_plane = image & 1  # Extract LSB
entropy = -sum(p * log2(p)) for each probability p

# Result:
# entropy > 0.95 → HIGH randomness (likely hidden data)
# entropy < 0.90 → Normal LSB pattern
```

**Why it works:** Hidden data is typically compressed/encrypted, appearing random.

### Step 2.5: Overall Scoring
```python
score = 0
if chi_square_suspicious: score += 30
if rs_suspicious: score += 30
if histogram_suspicious: score += 20
if bitplane_suspicious: score += 20

# Final verdict:
# 70-100: HIGHLY SUSPICIOUS
# 40-69: SUSPICIOUS  
# 0-39: CLEAN
```

---

## Phase 3: Data Extraction

### Step 3.1: Single-Bit LSB Extraction
```python
# For each channel (R, G, B, A):
channel_flat = channel.flatten()
lsb_bits = channel_flat & 1

# Convert bits to bytes:
for i in range(0, len(lsb_bits), 8):
    byte = 0
    for j in range(8):
        byte = (byte << 1) | lsb_bits[i+j]
    extracted_data.append(byte)
```

### Step 3.2: Multi-Bit Extraction
```python
# Extract 2-4 LSBs for higher capacity:
mask = (1 << num_bits) - 1
extracted = channel & mask

# Example for 2 bits:
# Pixel value: 10110101
# Mask:        00000011
# Result:      00000001 (last 2 bits)
```

### Step 3.3: Automatic Decoding
```python
# Try multiple encodings:

1. UTF-8/ASCII
   text = data.decode('utf-8', errors='ignore')
   if len(printable_chars) > threshold:
       return text

2. Base64
   if data matches base64 pattern:
       decoded = base64.b64decode(data)
       return decoded

3. Hexadecimal
   hex_string = data.hex()
   return hex_string
```

---

## Phase 4: Error Level Analysis (ELA)

### Step 4.1: Re-compression
```python
# Load original image
original = Image.open(image_path)

# Re-save at known quality (e.g., 95%)
compressed_buffer = BytesIO()
original.save(compressed_buffer, 'JPEG', quality=95)
compressed = Image.open(compressed_buffer)
```

### Step 4.2: Difference Calculation
```python
# Calculate pixel-by-pixel difference
diff = abs(original_array - compressed_array)

# Amplify for visibility
ela_image = (diff * 10).astype(uint8)
```

### Step 4.3: Anomaly Detection
```python
# Calculate statistics
mean_error = mean(diff)
std_error = std(diff)

# Find suspicious regions
threshold = mean_error + 2 * std_error
suspicious_mask = diff > threshold
suspicious_percentage = (sum(suspicious_mask) / total_pixels) * 100

# Interpretation:
# > 15%: SUSPICIOUS (likely manipulated)
# 8-15%: MODERATE
# < 8%: CLEAN
```

**Why it works:** Edited regions have different compression history, showing higher error levels when re-compressed.

---

## Phase 5: Flag Finding

### Step 5.1: Pattern Matching
```python
patterns = {
    'flag': r'FLAG\{[^}]+\}',
    'ctf': r'CTF\{[^}]+\}',
    'generic': r'[A-Z]{3,}\{[^}]+\}'
}

# Search in extracted data
for pattern in patterns:
    matches = re.findall(pattern, text)
    for match in matches:
        flags.append({
            'value': match,
            'confidence': 'HIGH'
        })
```

### Step 5.2: String Extraction
```python
# Find printable strings
printable_pattern = r'[\x20-\x7E]{4,}'
strings = re.findall(printable_pattern, data)

# Filter interesting ones
keywords = ['flag', 'password', 'key', 'secret', 'hint']
for string in strings:
    if any(kw in string.lower() for kw in keywords):
        interesting_strings.append(string)
```

### Step 5.3: Base64 Detection
```python
# Pattern: alphanumeric + / + optional =
base64_pattern = r'[A-Za-z0-9+/]{20,}={0,2}'
candidates = re.findall(base64_pattern, text)

for candidate in candidates:
    try:
        decoded = base64.b64decode(candidate)
        # Check if decoded data is meaningful
    except:
        pass
```

---

## Phase 6: Visualization

### Step 6.1: Channel Splitting
```python
for i, channel_name in enumerate(['R', 'G', 'B', 'A']):
    channel_image = image_array[:, :, i]
    Image.fromarray(channel_image).save(f'channel_{channel_name}.png')
```

### Step 6.2: Bit-Plane Extraction
```python
for bit in range(8):
    bit_plane = (channel >> bit) & 1
    bit_plane = bit_plane * 255  # Scale to 0-255
    Image.fromarray(bit_plane).save(f'bit_plane_{bit}.png')
```

### Step 6.3: Histogram Creation
```python
for each channel (R, G, B):
    histogram, bins = np.histogram(channel, bins=256)
    plt.plot(bins[:-1], histogram, color=channel_color)
plt.savefig('histogram.png')
```

---

## Phase 7: Report Generation

### Step 7.1: Data Collection
```python
report_data = {
    'metadata': metadata_results,
    'stego_detection': stego_results,
    'extraction': extraction_results,
    'ela_analysis': ela_results,
    'flags': flag_results
}
```

### Step 7.2: HTML Report Generation
```python
# Create professional HTML with:
- Header with timestamp
- Executive summary
- Detailed sections for each analysis
- Color-coded severity levels
- Embedded images (as base64 or links)
- Responsive CSS styling
```

### Step 7.3: Text Report Generation
```python
# Create plain text with:
- ASCII art borders
- Structured sections
- Key findings summary
- Actionable recommendations
```

---

## Understanding the Algorithms

### Chi-Square Test Deep Dive

**Mathematical Foundation:**
```
χ² = Σ((Observed - Expected)² / Expected)

For steganography:
Observed = actual frequency of pixel value
Expected = average of adjacent pair frequencies
```

**Example:**
```
Clean image pairs:
(100: 1500 pixels, 101: 1200 pixels) → χ² contribution small

Stego image pairs:
(100: 1350 pixels, 101: 1350 pixels) → χ² contribution large
```

**Decision:**
- Calculate p-value from χ² statistic
- p < 0.05 → Reject null hypothesis (image is NOT clean)

### RS Analysis Deep Dive

**Discriminant Function:**
```
f(x₁, x₂, ..., xₙ) = Σ|xᵢ - xᵢ₊₁|

Measures "smoothness" of pixel block
```

**Process:**
1. Divide image into blocks
2. Calculate f(block)
3. Flip all LSBs in block
4. Calculate f(block_flipped)
5. Classify:
   - Regular if f_flipped > f_original
   - Singular if f_flipped < f_original

**Intuition:** Random LSB changes should make blocks LESS smooth. If they make blocks MORE smooth, there was already random data (steganography) in the LSBs.

---

## Performance Optimization Tips

### 1. Reduce Image Size
```python
if image.size > (2000, 2000):
    image.thumbnail((2000, 2000))
```

### 2. Sample-Based Analysis
```python
# Instead of analyzing all pixels:
sample = pixels[::10]  # Every 10th pixel
```

### 3. Early Exit
```python
if chi_square_score > 70:
    return "SUSPICIOUS"  # No need for further tests
```

### 4. Parallel Processing
```python
from multiprocessing import Pool

with Pool(4) as p:
    results = p.map(analyze_channel, channels)
```

---

## Common CTF Patterns

### Pattern 1: Simple LSB
```
Message hidden in LSB of red channel
Detection: Chi-square p < 0.01
Extraction: Read R channel LSBs
```

### Pattern 2: Multi-Channel
```
Message split across R, G, B channels
Detection: All channels show high entropy
Extraction: Concatenate all channel LSBs
```

### Pattern 3: Alpha Channel
```
Message in alpha transparency
Detection: Alpha channel entropy > 0.95
Extraction: Extract alpha LSBs
```

### Pattern 4: Appended Data
```
ZIP file after JPEG end marker
Detection: File size anomaly
Extraction: dd if=image.jpg of=hidden.zip bs=1 skip=OFFSET
```

### Pattern 5: EXIF Comments
```
Flag in EXIF user comment field
Detection: EXIF analysis
Extraction: Read EXIF['UserComment']
```

---

## Debugging Guide

### Issue: Low Detection Rate
**Causes:**
- Image has natural high entropy
- Stego uses advanced algorithm
- Small payload size

**Solutions:**
- Reduce detection thresholds
- Try multi-bit extraction
- Manual bit-plane inspection

### Issue: False Positives
**Causes:**
- High-frequency image (textures)
- Compressed/low-quality image
- Small image size

**Solutions:**
- Increase chi-square threshold
- Skip histogram test
- Require multiple test agreement

### Issue: Extraction Fails
**Causes:**
- Wrong channel selected
- Wrong bit count
- Encrypted payload

**Solutions:**
- Try all channels
- Try 2-4 bit extraction
- Apply XOR with common keys

---

## Advanced Usage

### Custom Stego Detection
```python
from stego.lsb_detector import LSBDetector

class CustomDetector(LSBDetector):
    def custom_test(self, img_array):
        # Your algorithm here
        pass
```

### Automated Batch Processing
```python
import glob

for image_path in glob.glob('images/*.png'):
    cli = IFSCli()
    cli.run_auto_analysis(image_path)
```

### Integration with Other Tools
```python
# After IFS analysis
if score > 70:
    os.system(f'zsteg {image_path}')  # Run zsteg
    os.system(f'binwalk -e {image_path}')  # Extract with binwalk
```

---

**This workflow document explains the "how" and "why" behind every analysis step!**
