"""
CTF Flag Finder Module
Searches for common CTF flag patterns in extracted data
"""
import re

class FlagFinder:
    """Finds CTF flags and interesting patterns"""

    def __init__(self):
        # Common CTF flag patterns
        self.patterns = {
            'flag_format': [
                r'FLAG\{[^}]+\}',
                r'flag\{[^}]+\}',
                r'CTF\{[^}]+\}',
                r'ctf\{[^}]+\}',
                r'[A-Z]{3,}\{[^}]+\}',  # Generic format
            ],
            'base64': r'[A-Za-z0-9+/]{20,}={0,2}',
            'hex': r'(?:0x)?[0-9a-fA-F]{16,}',
            'urls': r'https?://[^\s]+',
            'email': r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            'coordinates': r'-?\d{1,3}\.\d+,\s*-?\d{1,3}\.\d+'
        }

        self.found_flags = []

    def search(self, data):
        """Search for flags in binary data or string"""
        results = {
            'flags': [],
            'interesting_strings': [],
            'base64_candidates': [],
            'urls': [],
            'other': []
        }

        # Convert bytes to string if needed
        if isinstance(data, bytes):
            text = data.decode('utf-8', errors='ignore')
        else:
            text = str(data)

        # Search for flag formats
        for pattern in self.patterns['flag_format']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                results['flags'].append({
                    'value': match,
                    'pattern': pattern,
                    'confidence': 'HIGH'
                })

        # Search for Base64
        base64_matches = re.findall(self.patterns['base64'], text)
        for match in base64_matches[:5]:  # Limit to first 5
            results['base64_candidates'].append(match)

        # Search for URLs
        url_matches = re.findall(self.patterns['urls'], text)
        results['urls'] = url_matches[:10]

        # Find printable strings (potential passwords, hints)
        printable_strings = self._extract_printable_strings(text)
        results['interesting_strings'] = printable_strings[:20]

        return results

    def _extract_printable_strings(self, text, min_length=4):
        """Extract printable ASCII strings"""
        # Find sequences of printable characters
        pattern = r'[\x20-\x7E]{' + str(min_length) + r',}'
        strings = re.findall(pattern, text)

        # Filter interesting ones
        interesting = []
        keywords = ['flag', 'password', 'key', 'secret', 'hint', 'ctf', 
                   'answer', 'hidden', 'data']

        for s in strings:
            lower = s.lower()
            if any(kw in lower for kw in keywords):
                interesting.append({
                    'string': s,
                    'reason': 'Contains keyword',
                    'length': len(s)
                })
            elif len(s) > 15 and len(s) < 100:  # Reasonable length
                interesting.append({
                    'string': s,
                    'reason': 'Interesting length',
                    'length': len(s)
                })

        return interesting

    def search_in_file(self, file_path):
        """Search for flags in a file"""
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
            return self.search(data)
        except Exception as e:
            return {'error': str(e)}

    def search_multiple_sources(self, sources):
        """Search in multiple data sources"""
        all_results = []

        for i, source in enumerate(sources):
            result = self.search(source)
            result['source_id'] = i
            all_results.append(result)

        # Combine and deduplicate flags
        unique_flags = set()
        combined = {
            'flags': [],
            'total_sources': len(sources),
            'sources_with_flags': 0
        }

        for result in all_results:
            if result.get('flags'):
                combined['sources_with_flags'] += 1
                for flag in result['flags']:
                    if flag['value'] not in unique_flags:
                        unique_flags.add(flag['value'])
                        combined['flags'].append(flag)

        return combined
