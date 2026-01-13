"""
Advanced Multi-Method Steganography Detector
Detects: LSB, DCT, Palette, Spatial Anomalies, Frequency Domain
"""
import numpy as np
from PIL import Image
from scipy import stats
from scipy.fftpack import dct, idct
import warnings
warnings.filterwarnings('ignore')

class AdvancedStegoDetector:
    """Multi-method steganography detector"""

    def __init__(self):
        self.methods = ['lsb_spatial', 'histogram', 'entropy', 
                       'dct_freq', 'palette', 'noise_residual']

    def analyze(self, image_path):
        """Complete multi-method analysis"""
        try:
            img = Image.open(image_path)
            img_rgb = img.convert('RGB')
            arr = np.array(img_rgb, dtype=np.uint8)

            if arr.size == 0:
                return {'error': 'Empty', 'score': 0, 'verdict': 'ERROR'}

            # Store results
            results = {
                'lsb_spatial': {},
                'histogram_analysis': {},
                'entropy_analysis': {},
                'dct_analysis': {},
                'palette_analysis': {},
                'noise_residual': {},
                'method_scores': {},
                'overall_score': 0,
                'verdict': 'CLEAN',
                'detection_methods': []
            }

            # 1. LSB Spatial Analysis
            results['lsb_spatial'] = self._lsb_spatial(arr)
            results['method_scores']['lsb'] = results['lsb_spatial'].get('score', 0)
            if results['lsb_spatial'].get('detected'):
                results['detection_methods'].append('LSB')

            # 2. Histogram Analysis
            results['histogram_analysis'] = self._histogram_analysis(arr)
            results['method_scores']['histogram'] = results['histogram_analysis'].get('score', 0)
            if results['histogram_analysis'].get('detected'):
                results['detection_methods'].append('Histogram')

            # 3. Entropy Analysis
            results['entropy_analysis'] = self._entropy_analysis(arr)
            results['method_scores']['entropy'] = results['entropy_analysis'].get('score', 0)
            if results['entropy_analysis'].get('detected'):
                results['detection_methods'].append('Entropy')

            # 4. DCT Frequency Analysis (for JPEG or frequency domain)
            results['dct_analysis'] = self._dct_analysis(arr)
            results['method_scores']['dct'] = results['dct_analysis'].get('score', 0)
            if results['dct_analysis'].get('detected'):
                results['detection_methods'].append('DCT')

            # 5. Palette Analysis
            if img.mode in ('P', 'PA'):
                results['palette_analysis'] = self._palette_analysis(img)
                results['method_scores']['palette'] = results['palette_analysis'].get('score', 0)
                if results['palette_analysis'].get('detected'):
                    results['detection_methods'].append('Palette')

            # 6. Noise Residual Analysis
            results['noise_residual'] = self._noise_residual(arr)
            results['method_scores']['noise'] = results['noise_residual'].get('score', 0)
            if results['noise_residual'].get('detected'):
                results['detection_methods'].append('Noise')

            # Calculate final score
            scores = [s for s in results['method_scores'].values() if s > 0]
            if scores:
                results['overall_score'] = int(np.mean(scores))

            # Determine verdict
            if results['overall_score'] >= 75:
                results['verdict'] = 'HIGHLY SUSPICIOUS'
            elif results['overall_score'] >= 50:
                results['verdict'] = 'SUSPICIOUS'
            else:
                results['verdict'] = 'CLEAN'

            return results
        except Exception as e:
            return {'error': str(e), 'score': 0, 'verdict': 'ERROR'}

    def _lsb_spatial(self, arr):
        """LSB Spatial Domain Detection"""
        try:
            scores = []
            detected = False

            for i in range(3):
                ch = arr[:, :, i]

                # Method 1: Chi-Square
                hist = np.histogram(ch, 256, (0, 256))[0]
                chi2 = 0.0
                for j in range(0, 254, 2):
                    e = (hist[j] + hist[j+1]) / 2.0
                    if e > 0:
                        chi2 += ((hist[j]-e)**2 + (hist[j+1]-e)**2) / e

                p = 1.0 - stats.chi2.cdf(chi2, 127)
                score1 = max(0, min(100, int((1-p)*100)))

                # Method 2: RS Analysis
                h, w = ch.shape
                reg, sing = 0, 0
                for y in range(0, h-1, 2):
                    for x in range(0, w-1, 2):
                        b = ch[y:y+2, x:x+2]
                        if b.shape == (2, 2):
                            s1 = np.sum(np.abs(np.diff(b.flatten())))
                            s2 = np.sum(np.abs(np.diff((b^1).flatten())))
                            if s2 > s1: reg += 1
                            else: sing += 1

                tot = (h//2) * (w//2)
                if tot > 0:
                    ratio = reg / tot
                    score2 = max(0, min(100, int((ratio-0.5)*200)))
                else:
                    score2 = 0

                scores.append(score1)
                scores.append(score2)

            avg = np.mean(scores)
            if avg > 60:
                detected = True

            return {
                'score': int(avg),
                'detected': detected,
                'method': 'Chi-Square + RS Analysis'
            }
        except:
            return {'score': 0, 'detected': False}

    def _histogram_analysis(self, arr):
        """Histogram Discontinuity Detection"""
        try:
            scores = []

            for i in range(3):
                ch = arr[:, :, i]
                hist = np.histogram(ch, 256, (0, 256))[0]

                # Detect pairing anomalies
                anom = 0
                for j in range(0, 254, 2):
                    if hist[j] > 0 and hist[j+1] > 0:
                        r = min(hist[j], hist[j+1]) / max(hist[j], hist[j+1])
                        if r > 0.95:  # Too similar
                            anom += 1

                # Detect spikes/valleys
                diffs = np.abs(np.diff(hist))
                sharp = np.sum(diffs > np.median(diffs) * 3)

                score = max(0, min(100, int((anom/128 + sharp/256)*100)))
                scores.append(score)

            avg = np.mean(scores)
            detected = avg > 55

            return {
                'score': int(avg),
                'detected': detected,
                'method': 'Histogram Discontinuity'
            }
        except:
            return {'score': 0, 'detected': False}

    def _entropy_analysis(self, arr):
        """LSB Plane Entropy Detection"""
        try:
            scores = []

            for i in range(3):
                ch = arr[:, :, i]
                lsb = (ch & 1).astype(float)

                # Calculate entropy
                unique, counts = np.unique(lsb, return_counts=True)
                probs = counts / len(lsb)
                ent = -np.sum(probs * np.log2(probs + 1e-10))
                norm_ent = ent / 1.0

                # High entropy = suspicious
                score = max(0, min(100, int(norm_ent * 100)))
                scores.append(score)

            avg = np.mean(scores)
            detected = avg > 85

            return {
                'score': int(avg),
                'detected': detected,
                'method': 'LSB Entropy'
            }
        except:
            return {'score': 0, 'detected': False}

    def _dct_analysis(self, arr):
        """DCT Frequency Domain Analysis"""
        try:
            scores = []

            # Analyze each channel
            for i in range(3):
                ch = arr[:, :, i].astype(float)

                # Apply DCT to blocks
                h, w = ch.shape
                dct_coeffs = []

                for y in range(0, h-7, 8):
                    for x in range(0, w-7, 8):
                        block = ch[y:y+8, x:x+8]
                        dct_block = dct(dct(block.T).T)
                        dct_coeffs.append(dct_block)

                if dct_coeffs:
                    dct_array = np.array(dct_coeffs)

                    # Analyze AC coefficients (skip DC)
                    ac = dct_array[:, 1:, 1:]
                    ac_flat = ac.flatten()

                    # Check if LSB of AC is random
                    ac_lsb = (ac_flat.astype(int) & 1).astype(float)
                    unique, counts = np.unique(ac_lsb, return_counts=True)
                    probs = counts / len(ac_lsb)
                    ac_entropy = -np.sum(probs * np.log2(probs + 1e-10))

                    score = max(0, min(100, int((ac_entropy / 1.0) * 80)))
                    scores.append(score)

            avg = np.mean(scores) if scores else 0
            detected = avg > 65

            return {
                'score': int(avg),
                'detected': detected,
                'method': 'DCT Frequency'
            }
        except:
            return {'score': 0, 'detected': False}

    def _palette_analysis(self, img):
        """Palette-based Steganography Detection"""
        try:
            if not hasattr(img, 'palette'):
                return {'score': 0, 'detected': False}

            arr = np.array(img)

            # LSB entropy of indices
            lsb_indices = (arr & 1).astype(float)
            unique, counts = np.unique(lsb_indices, return_counts=True)
            probs = counts / len(lsb_indices.flatten())
            entropy = -np.sum(probs * np.log2(probs + 1e-10))

            score = max(0, min(100, int((entropy / 1.0) * 100)))
            detected = score > 85

            return {
                'score': score,
                'detected': detected,
                'method': 'Palette LSB'
            }
        except:
            return {'score': 0, 'detected': False}

    def _noise_residual(self, arr):
        """Noise Residual Analysis"""
        try:
            scores = []

            for i in range(3):
                ch = arr[:, :, i].astype(float)

                # Create filtered version
                kernel = np.array([[1, 4, 7, 4, 1],
                                 [4, 16, 26, 16, 4],
                                 [7, 26, 41, 26, 7],
                                 [4, 16, 26, 16, 4],
                                 [1, 4, 7, 4, 1]]) / 273.0

                # Simple blur
                blurred = np.zeros_like(ch)
                for y in range(2, ch.shape[0]-2):
                    for x in range(2, ch.shape[1]-2):
                        blurred[y, x] = np.mean(ch[y-2:y+3, x-2:x+3])

                # Residual
                residual = np.abs(ch - blurred)

                # High variance = suspicious
                var = np.var(residual)
                score = max(0, min(100, int((var / 1000) * 100)))
                scores.append(score)

            avg = np.mean(scores)
            detected = avg > 60

            return {
                'score': int(avg),
                'detected': detected,
                'method': 'Noise Residual'
            }
        except:
            return {'score': 0, 'detected': False}

# Keep old detector for compatibility
class LSBDetector:
    def __init__(self, quality=95):
        self.detector = AdvancedStegoDetector()

    def analyze(self, image_path):
        return self.detector.analyze(image_path)
