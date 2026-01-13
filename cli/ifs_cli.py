"""
IFS Command Line Interface
Main entry point for the Image Forensics Suite
"""
import sys
import os
import argparse
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.metadata_analyzer import MetadataAnalyzer
from core.ela_analyzer import ELAAnalyzer
from stego.lsb_detector import LSBDetector
from stego.lsb_extractor import LSBExtractor
from utils.flag_finder import FlagFinder
from utils.visualizer import Visualizer
from utils.report_generator import ReportGenerator

class IFSCli:
    """Main CLI application"""

    def __init__(self):
        self.results = {}
        self.output_dir = None

    def run_auto_analysis(self, image_path):
        """Run automatic comprehensive analysis"""
        print("\n" + "="*70)
        print("🔍 IMAGE FORENSICS SUITE - AUTOMATED ANALYSIS")
        print("="*70)
        print(f"\nAnalyzing: {image_path}")

        # Create output directory
        base_name = os.path.splitext(os.path.basename(image_path))[0]
        self.output_dir = f"results/{base_name}_analysis"
        os.makedirs(self.output_dir, exist_ok=True)

        print(f"Output directory: {self.output_dir}")

        # 1. Metadata Analysis
        print("\n[1/5] Extracting metadata and analyzing file structure...")
        metadata_analyzer = MetadataAnalyzer()
        self.results['metadata'] = metadata_analyzer.analyze(image_path)
        print(f"  ✓ Found {len(self.results['metadata'].get('anomalies', []))} anomalies")

        # 2. Steganography Detection
        print("\n[2/5] Detecting LSB steganography...")
        lsb_detector = LSBDetector()
        self.results['stego_detection'] = lsb_detector.analyze(image_path)
        print(f"  ✓ Suspicious score: {self.results['stego_detection'].get('overall_score', 0)}/100")

        # 3. Steganography Extraction
        print("\n[3/5] Attempting data extraction...")
        lsb_extractor = LSBExtractor()
        extraction_results = lsb_extractor.extract(image_path)
        self.results['extraction'] = extraction_results

        decoded_count = len(extraction_results.get('decoded_attempts', []))
        print(f"  ✓ Found {decoded_count} potential decoded strings")

        # 4. ELA Analysis
        print("\n[4/5] Performing Error Level Analysis...")
        ela_analyzer = ELAAnalyzer(quality=95)
        ela_path = f"{self.output_dir}/ela_result.png"
        self.results['ela_analysis'] = ela_analyzer.analyze(image_path, ela_path)
        print(f"  ✓ ELA image saved: {ela_path}")

        # 5. Flag Finding
        print("\n[5/5] Searching for CTF flags...")
        flag_finder = FlagFinder()

        # Search in extracted data
        all_sources = []
        for channel_data in extraction_results.get('rgb_channels', {}).values():
            all_sources.append(channel_data)

        if extraction_results.get('alpha_channel'):
            all_sources.append(extraction_results['alpha_channel'])

        self.results['flags'] = flag_finder.search_multiple_sources(all_sources)

        flag_count = len(self.results['flags'].get('flags', []))
        if flag_count > 0:
            print(f"  🚩 FOUND {flag_count} POTENTIAL FLAGS!")
            for flag in self.results['flags']['flags']:
                print(f"     {flag['value']}")
        else:
            print("  ✓ No flags detected")

        # Generate visualizations
        print("\n[*] Generating visualizations...")
        visualizer = Visualizer()

        # Create channel splits
        channel_files = visualizer.create_channel_split(image_path, self.output_dir)
        if isinstance(channel_files, list):
            print(f"  ✓ Saved {len(channel_files)} channel images")

        # Create bit planes
        bitplane_files = visualizer.create_bit_planes(image_path, self.output_dir)
        if isinstance(bitplane_files, list):
            print(f"  ✓ Saved {len(bitplane_files)} bit plane images")

        # Create histogram
        hist_path = f"{self.output_dir}/histogram.png"
        visualizer.create_histogram(image_path, hist_path)
        print(f"  ✓ Histogram saved: {hist_path}")

        # Generate report
        print("\n[*] Generating reports...")
        report_gen = ReportGenerator()

        html_report = f"{self.output_dir}/forensics_report.html"
        report_gen.generate_html_report(self.results, html_report)
        print(f"  ✓ HTML report: {html_report}")

        text_report = f"{self.output_dir}/forensics_report.txt"
        report_gen.generate_text_report(self.results, text_report)
        print(f"  ✓ Text report: {text_report}")

        # Print summary
        self._print_summary()

        print("\n" + "="*70)
        print(f"✅ Analysis complete! Results saved to: {self.output_dir}")
        print("="*70 + "\n")

    def _print_summary(self):
        """Print analysis summary"""
        print("\n" + "="*70)
        print("📊 ANALYSIS SUMMARY")
        print("="*70)

        # Verdict
        score = self.results.get('stego_detection', {}).get('overall_score', 0)
        if score >= 70:
            print("\n🚨 VERDICT: HIGHLY SUSPICIOUS")
            print("   Strong evidence of steganography detected!")
        elif score >= 40:
            print("\n⚠️  VERDICT: SUSPICIOUS")
            print("   Possible steganography detected")
        else:
            print("\n✅ VERDICT: CLEAN")
            print("   No strong evidence of steganography")

        print(f"\n   Suspicious Score: {score}/100")

        # Anomalies
        anomalies = self.results.get('metadata', {}).get('anomalies', [])
        if anomalies:
            print(f"\n   ⚠️  {len(anomalies)} Anomalies detected:")
            for anomaly in anomalies[:3]:  # Show first 3
                print(f"      - [{anomaly.get('severity')}] {anomaly.get('type')}")

        # Flags
        flags = self.results.get('flags', {}).get('flags', [])
        if flags:
            print(f"\n   🚩 {len(flags)} Potential flags found:")
            for flag in flags:
                print(f"      {flag['value']}")

def main():
    parser = argparse.ArgumentParser(
        description='Image Forensics Suite - CTF & Digital Forensics Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run automatic analysis
  python ifs_cli.py -i image.png --auto

  # Analyze specific image
  python ifs_cli.py -i suspicious.jpg --auto
        """
    )

    parser.add_argument('-i', '--image', required=True, 
                       help='Input image file path')
    parser.add_argument('--auto', action='store_true',
                       help='Run automatic comprehensive analysis')

    args = parser.parse_args()

    # Validate input file
    if not os.path.exists(args.image):
        print(f"❌ Error: Image file not found: {args.image}")
        sys.exit(1)

    # Run analysis
    cli = IFSCli()

    if args.auto:
        cli.run_auto_analysis(args.image)
    else:
        print("Please specify --auto for automated analysis")
        print("Run 'python ifs_cli.py --help' for more options")

if __name__ == '__main__':
    main()
