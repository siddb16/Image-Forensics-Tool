"""Fixed LSB Extractor"""
import numpy as np
from PIL import Image
import base64

class LSBExtractor:
    def __init__(self):
        pass

    def extract(self, image_path):
        try:
            img = Image.open(image_path)
            arr = np.array(img, dtype=np.uint8)

            results = {
                'rgb_channels': {},
                'alpha_channel': None,
                'decoded_attempts': [],
                'statistics': {}
            }

            # Extract from channels
            if len(arr.shape) == 3:
                for i, name in enumerate(['R', 'G', 'B', 'A'][:arr.shape[2]]):
                    data = self._extract_lsb(arr[:, :, i])
                    if i < 3:
                        results['rgb_channels'][name] = data
                    else:
                        results['alpha_channel'] = data
            else:
                data = self._extract_lsb(arr)
                results['rgb_channels']['Gray'] = data

            # Decode
            for ch_data in results['rgb_channels'].values():
                if isinstance(ch_data, bytes):
                    decoded = self._decode(ch_data)
                    results['decoded_attempts'].extend(decoded)

            if results['alpha_channel']:
                decoded = self._decode(results['alpha_channel'])
                results['decoded_attempts'].extend(decoded)

            # Stats
            total = sum(len(d) for d in results['rgb_channels'].values() 
                       if isinstance(d, bytes))
            if results['alpha_channel']:
                total += len(results['alpha_channel'])

            results['statistics'] = {
                'total_bytes': total,
                'sources': len([d for d in results['rgb_channels'].values() 
                               if isinstance(d, bytes)])
            }

            return results
        except Exception as e:
            return {'error': str(e)}

    def _extract_lsb(self, ch):
        """Extract LSBs"""
        try:
            flat = ch.flatten()
            lsb = flat & 1

            data = b''
            for i in range(0, len(lsb)-7, 8):
                byte = 0
                for j in range(8):
                    byte = (byte << 1) | int(lsb[i+j])
                data += bytes([byte])

            return data
        except:
            return b''

    def _decode(self, data):
        """Try decoding"""
        decoded = []

        # UTF-8
        try:
            text = data.decode('utf-8', errors='ignore')
            printable = sum(1 for c in text if 32 <= ord(c) < 127)
            if printable / len(text) > 0.7:
                decoded.append({
                    'method': 'UTF-8',
                    'data': text[:500],
                    'confidence': 'MEDIUM'
                })
        except:
            pass

        # Base64
        try:
            b64_data = base64.b64decode(data)
            text = b64_data.decode('utf-8', errors='ignore')
            if len(text) > 10:
                decoded.append({
                    'method': 'Base64',
                    'data': text[:500],
                    'confidence': 'HIGH'
                })
        except:
            pass

        # Hex
        try:
            hex_str = data.hex()
            if len(hex_str) > 20:
                decoded.append({
                    'method': 'Hex',
                    'data': hex_str[:500],
                    'confidence': 'LOW'
                })
        except:
            pass

        return decoded
