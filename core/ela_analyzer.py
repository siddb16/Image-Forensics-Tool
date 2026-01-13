"""
Error Level Analysis (ELA) Module
Detects image manipulation by analyzing compression artifacts
"""
import numpy as np
from PIL import Image
import cv2

class ELAAnalyzer:
    """Performs Error Level Analysis for manipulation detection"""

    def __init__(self, quality=95):
        self.quality = quality
        self.ela_image = None

    def analyze(self, image_path, output_path=None):
        """Perform ELA analysis"""
        try:
            # Load original image
            original = Image.open(image_path)

            # Convert to RGB if needed
            if original.mode != 'RGB':
                original = original.convert('RGB')

            # Save with JPEG compression
            import io
            temp_buffer = io.BytesIO()
            original.save(temp_buffer, 'JPEG', quality=self.quality)
            temp_buffer.seek(0)

            # Load compressed image
            compressed = Image.open(temp_buffer)

            # Calculate difference
            original_array = np.array(original).astype(np.float32)
            compressed_array = np.array(compressed).astype(np.float32)

            # Calculate absolute difference
            diff = np.abs(original_array - compressed_array)

            # Amplify for visualization
            ela_array = (diff * 10).astype(np.uint8)
            self.ela_image = Image.fromarray(ela_array)

            # Calculate statistics
            mean_error = np.mean(diff)
            max_error = np.max(diff)
            std_error = np.std(diff)

            # Detect suspicious regions (high error areas)
            threshold = mean_error + 2 * std_error
            suspicious_mask = diff > threshold
            suspicious_percentage = (np.sum(suspicious_mask) / suspicious_mask.size) * 100

            # Save ELA image if output path provided
            if output_path:
                self.ela_image.save(output_path)

            results = {
                'mean_error_level': round(float(mean_error), 4),
                'max_error_level': round(float(max_error), 4),
                'std_error': round(float(std_error), 4),
                'suspicious_percentage': round(suspicious_percentage, 2),
                'quality_used': self.quality,
                'ela_image_available': True
            }

            # Interpretation
            if suspicious_percentage > 15:
                results['verdict'] = 'SUSPICIOUS - High manipulation probability'
                results['confidence'] = 'HIGH'
            elif suspicious_percentage > 8:
                results['verdict'] = 'MODERATE - Possible manipulation detected'
                results['confidence'] = 'MEDIUM'
            else:
                results['verdict'] = 'CLEAN - No significant manipulation detected'
                results['confidence'] = 'LOW'

            return results

        except Exception as e:
            return {'error': str(e)}

    def get_ela_image(self):
        """Return the ELA image"""
        return self.ela_image

    def create_difference_map(self, image_path):
        """Create a heatmap of differences"""
        try:
            original = Image.open(image_path)
            if original.mode != 'RGB':
                original = original.convert('RGB')

            # Compress and reload
            import io
            temp_buffer = io.BytesIO()
            original.save(temp_buffer, 'JPEG', quality=self.quality)
            temp_buffer.seek(0)
            compressed = Image.open(temp_buffer)

            # Calculate difference
            diff = np.abs(np.array(original).astype(np.float32) - 
                         np.array(compressed).astype(np.float32))

            # Create heatmap
            diff_gray = np.mean(diff, axis=2)
            heatmap = cv2.applyColorMap((diff_gray * 10).astype(np.uint8), cv2.COLORMAP_JET)

            return Image.fromarray(cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB))

        except Exception as e:
            return None
