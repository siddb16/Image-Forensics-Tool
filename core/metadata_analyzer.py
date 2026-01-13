"""
Metadata and File Structure Analysis Module
Extracts EXIF data and detects anomalies in image files
"""
import piexif
from PIL import Image
import struct
import os

class MetadataAnalyzer:
    """Analyzes image metadata and file structure"""

    def __init__(self):
        self.supported_formats = ['PNG', 'JPEG', 'JPG', 'BMP', 'TIFF', 'GIF', 'WEBP']
        self.results = {}

    def analyze(self, image_path):
        """Main analysis function"""
        self.results = {
            'file_info': self._get_file_info(image_path),
            'exif_data': self._extract_exif(image_path),
            'header_analysis': self._analyze_header(image_path),
            'anomalies': []
        }

        # Detect anomalies
        self._detect_anomalies(image_path)

        return self.results

    def _get_file_info(self, image_path):
        """Extract basic file information"""
        try:
            img = Image.open(image_path)
            file_size = os.path.getsize(image_path)

            return {
                'filename': os.path.basename(image_path),
                'format': img.format,
                'mode': img.mode,
                'size': img.size,
                'file_size': file_size,
                'file_size_mb': round(file_size / (1024*1024), 2)
            }
        except Exception as e:
            return {'error': str(e)}

    def _extract_exif(self, image_path):
        """Extract EXIF metadata"""
        try:
            img = Image.open(image_path)
            exif_data = {}

            # Try to get EXIF using piexif
            if 'exif' in img.info:
                exif_dict = piexif.load(img.info['exif'])

                # Parse EXIF tags
                for ifd in ('0th', '1st', 'Exif', 'GPS', 'Interop'):
                    if ifd in exif_dict:
                        for tag, value in exif_dict[ifd].items():
                            tag_name = piexif.TAGS[ifd][tag]['name']
                            try:
                                if isinstance(value, bytes):
                                    value = value.decode('utf-8', errors='ignore')
                                exif_data[tag_name] = value
                            except:
                                exif_data[tag_name] = str(value)

            # Also get PIL info
            for key, value in img.info.items():
                if key not in exif_data:
                    exif_data[key] = str(value)

            return exif_data if exif_data else {'message': 'No EXIF data found'}

        except Exception as e:
            return {'error': str(e)}

    def _analyze_header(self, image_path):
        """Analyze file header and magic bytes"""
        magic_bytes = {
            b'\xff\xd8\xff': 'JPEG',
            b'\x89PNG\r\n\x1a\n': 'PNG',
            b'GIF87a': 'GIF87a',
            b'GIF89a': 'GIF89a',
            b'BM': 'BMP',
            b'II*\x00': 'TIFF (little-endian)',
            b'MM\x00*': 'TIFF (big-endian)',
            b'RIFF': 'WEBP'
        }

        try:
            with open(image_path, 'rb') as f:
                header = f.read(16)

                # Check magic bytes
                detected_format = 'Unknown'
                for magic, format_name in magic_bytes.items():
                    if header.startswith(magic):
                        detected_format = format_name
                        break

                return {
                    'magic_bytes': header[:8].hex(),
                    'detected_format': detected_format,
                    'header_hex': header.hex()
                }
        except Exception as e:
            return {'error': str(e)}

    def _detect_anomalies(self, image_path):
        """Detect various anomalies in the file"""
        try:
            file_size = os.path.getsize(image_path)

            with open(image_path, 'rb') as f:
                data = f.read()

            # Check for appended data
            img = Image.open(image_path)
            img_format = img.format

            # Look for JPEG end marker
            if img_format == 'JPEG':
                jpeg_end = data.find(b'\xff\xd9')
                if jpeg_end != -1 and jpeg_end < len(data) - 2:
                    appended_size = len(data) - jpeg_end - 2
                    self.results['anomalies'].append({
                        'type': 'Appended Data',
                        'description': f'Found {appended_size} bytes after JPEG end marker',
                        'severity': 'HIGH',
                        'offset': jpeg_end + 2
                    })

            # Check for embedded ZIP/RAR
            if b'PK\x03\x04' in data:
                offset = data.find(b'PK\x03\x04')
                self.results['anomalies'].append({
                    'type': 'Embedded ZIP',
                    'description': 'ZIP archive signature detected',
                    'severity': 'HIGH',
                    'offset': offset
                })

            if b'Rar!' in data:
                offset = data.find(b'Rar!')
                self.results['anomalies'].append({
                    'type': 'Embedded RAR',
                    'description': 'RAR archive signature detected',
                    'severity': 'HIGH',
                    'offset': offset
                })

            # Check file size discrepancy
            expected_size = img.size[0] * img.size[1] * len(img.mode)
            if file_size > expected_size * 1.5:
                self.results['anomalies'].append({
                    'type': 'Size Discrepancy',
                    'description': f'File size ({file_size}) much larger than expected ({expected_size})',
                    'severity': 'MEDIUM'
                })

        except Exception as e:
            self.results['anomalies'].append({
                'type': 'Analysis Error',
                'description': str(e),
                'severity': 'LOW'
            })

    def get_summary(self):
        """Return formatted summary"""
        return {
            'total_anomalies': len(self.results.get('anomalies', [])),
            'high_severity': len([a for a in self.results.get('anomalies', []) if a.get('severity') == 'HIGH']),
            'has_exif': bool(self.results.get('exif_data', {}).get('message') != 'No EXIF data found')
        }
