"""
Enhanced Professional GUI for Image Forensics Suite
Modern, attractive interface with advanced styling
"""
import tkinter as tk
from tkinter import filedialog, scrolledtext, ttk, messagebox
from tkinter import font as tkfont
import sys
import os
from pathlib import Path
import threading

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.metadata_analyzer import MetadataAnalyzer
from core.ela_analyzer import ELAAnalyzer
from stego.lsb_detector import LSBDetector
from stego.lsb_extractor import LSBExtractor
from utils.flag_finder import FlagFinder

class ModernIFSGUI:
    """Enhanced Professional GUI for Image Forensics Suite"""

    # Modern color scheme
    COLORS = {
        'primary': '#2C3E50',
        'secondary': '#34495E',
        'accent': '#3498DB',
        'success': '#27AE60',
        'warning': '#F39C12',
        'danger': '#E74C3C',
        'bg_light': '#ECF0F1',
        'card': '#FFFFFF',
        'text_dark': '#2C3E50',
        'text_light': '#FFFFFF'
    }

    def __init__(self, root):
        self.root = root
        self.root.title("Image Forensics Suite - Professional Edition")
        self.root.geometry("1200x800")
        self.root.configure(bg=self.COLORS['bg_light'])
        self.root.resizable(True, True)

        self.image_path = None
        self.results = {}
        self.is_analyzing = False

        # Custom fonts
        self.title_font = tkfont.Font(family="Helvetica", size=24, weight="bold")
        self.subtitle_font = tkfont.Font(family="Helvetica", size=12, weight="bold")
        self.normal_font = tkfont.Font(family="Helvetica", size=10)
        self.mono_font = tkfont.Font(family="Courier", size=9)

        self._create_widgets()
        self._apply_modern_style()

    def _apply_modern_style(self):
        """Apply modern ttk styling"""
        style = ttk.Style()
        style.theme_use('clam')

        style.configure('Primary.TButton',
                       background=self.COLORS['accent'],
                       foreground=self.COLORS['text_light'],
                       borderwidth=0,
                       padding=10,
                       font=('Helvetica', 10, 'bold'))

        style.map('Primary.TButton',
                 background=[('active', '#2980B9')])

        style.configure('Success.TButton',
                       background=self.COLORS['success'],
                       foreground=self.COLORS['text_light'],
                       borderwidth=0,
                       padding=10,
                       font=('Helvetica', 10, 'bold'))

        style.configure('Custom.Horizontal.TProgressbar',
                       troughcolor=self.COLORS['bg_light'],
                       background=self.COLORS['accent'])

    def _create_widgets(self):
        """Create all GUI widgets"""

        # Header
        header_frame = tk.Frame(self.root, bg=self.COLORS['primary'], height=120)
        header_frame.pack(fill='x', side='top')
        header_frame.pack_propagate(False)

        title_container = tk.Frame(header_frame, bg=self.COLORS['primary'])
        title_container.pack(expand=True)

        tk.Label(title_container,
                text="🔍 IMAGE FORENSICS SUITE",
                font=self.title_font,
                bg=self.COLORS['primary'],
                fg=self.COLORS['text_light']).pack()

        tk.Label(title_container,
                text="Professional Digital Forensics & CTF Analysis Tool",
                font=('Helvetica', 11),
                bg=self.COLORS['primary'],
                fg=self.COLORS['bg_light']).pack(pady=(5, 0))

        # Main container
        main_container = tk.Frame(self.root, bg=self.COLORS['bg_light'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        # Left panel
        left_panel = tk.Frame(main_container, bg=self.COLORS['bg_light'], width=380)
        left_panel.pack(side='left', fill='y', padx=(0, 10))
        left_panel.pack_propagate(False)

        # Right panel
        right_panel = tk.Frame(main_container, bg=self.COLORS['bg_light'])
        right_panel.pack(side='right', fill='both', expand=True)

        # File selection card
        file_card = self._create_card(left_panel, "📁 Image Selection")

        self.file_info_frame = tk.Frame(file_card, bg=self.COLORS['card'])
        self.file_info_frame.pack(fill='x', pady=10)

        self.file_icon_label = tk.Label(self.file_info_frame,
                                        text="📄",
                                        font=('Helvetica', 32),
                                        bg=self.COLORS['card'],
                                        fg=self.COLORS['accent'])
        self.file_icon_label.pack(pady=10)

        self.file_name_label = tk.Label(self.file_info_frame,
                                        text="No file selected",
                                        font=self.normal_font,
                                        bg=self.COLORS['card'],
                                        fg=self.COLORS['text_dark'],
                                        wraplength=320)
        self.file_name_label.pack()

        self.file_size_label = tk.Label(self.file_info_frame,
                                        text="",
                                        font=('Helvetica', 9),
                                        bg=self.COLORS['card'],
                                        fg='gray')
        self.file_size_label.pack(pady=(5, 0))

        ttk.Button(file_card,
                  text="📂 Browse Files",
                  command=self.browse_file,
                  style='Primary.TButton').pack(fill='x', pady=(10, 0))

        # Analysis options card
        analysis_card = self._create_card(left_panel, "⚙️ Analysis Options")

        ttk.Button(analysis_card,
                  text="🚀 RUN FULL ANALYSIS",
                  command=self.run_full_analysis,
                  style='Success.TButton').pack(fill='x', pady=(0, 8))

        quick_frame = tk.Frame(analysis_card, bg=self.COLORS['card'])
        quick_frame.pack(fill='x', pady=(5, 0))

        tk.Label(quick_frame,
                text="Quick Analysis:",
                font=('Helvetica', 9, 'bold'),
                bg=self.COLORS['card'],
                fg=self.COLORS['text_dark']).pack(anchor='w', pady=(0, 5))

        for text, cmd in [
            ("📊 Metadata", self.run_metadata),
            ("🔐 Steganography", self.run_stego),
            ("🔬 ELA Analysis", self.run_ela),
            ("💾 Extract Data", self.run_extraction)
        ]:
            ttk.Button(quick_frame, text=text, command=cmd, 
                      style='Primary.TButton').pack(fill='x', pady=2)

        # Status card
        status_card = self._create_card(left_panel, "📊 Status")

        self.status_label = tk.Label(status_card,
                                     text="● Ready",
                                     font=('Helvetica', 10, 'bold'),
                                     bg=self.COLORS['card'],
                                     fg=self.COLORS['success'])
        self.status_label.pack(anchor='w', pady=(0, 10))

        self.progress = ttk.Progressbar(status_card,
                                       mode='indeterminate',
                                       style='Custom.Horizontal.TProgressbar')
        self.progress.pack(fill='x', pady=(0, 10))

        self.progress_text = tk.Label(status_card,
                                      text="",
                                      font=('Helvetica', 9),
                                      bg=self.COLORS['card'],
                                      fg='gray')
        self.progress_text.pack(anchor='w')

        # Actions card
        actions_card = self._create_card(left_panel, "🛠️ Actions")

        for text, cmd in [
            ("🗑️ Clear Results", self.clear_results),
            ("📂 Open Results Folder", self.open_results_folder)
        ]:
            ttk.Button(actions_card, text=text, command=cmd,
                      style='Primary.TButton').pack(fill='x', pady=2)

        # Results panel
        results_card = self._create_card(right_panel, "📋 Analysis Results", expand=True)

        text_frame = tk.Frame(results_card, bg=self.COLORS['card'])
        text_frame.pack(fill='both', expand=True)

        self.results_text = scrolledtext.ScrolledText(text_frame,
                                                      font=self.mono_font,
                                                      bg='#1E1E1E',
                                                      fg='#D4D4D4',
                                                      insertbackground='white',
                                                      selectbackground=self.COLORS['accent'],
                                                      relief='flat',
                                                      padx=15,
                                                      pady=15,
                                                      wrap='word')
        self.results_text.pack(fill='both', expand=True)

        # Configure tags
        self.results_text.tag_configure('header', foreground='#4EC9B0', font=('Courier', 10, 'bold'))
        self.results_text.tag_configure('success', foreground='#4EC9B0')
        self.results_text.tag_configure('warning', foreground='#F39C12')
        self.results_text.tag_configure('error', foreground='#E74C3C')
        self.results_text.tag_configure('info', foreground='#3498DB')
        self.results_text.tag_configure('flag', foreground='#E74C3C', font=('Courier', 10, 'bold'))

        self._show_welcome_message()

        # Footer
        footer = tk.Frame(self.root, bg=self.COLORS['secondary'], height=35)
        footer.pack(fill='x', side='bottom')
        footer.pack_propagate(False)

        tk.Label(footer,
                text="Image Forensics Suite v1.0 | © 2025 | For Educational & CTF Use",
                font=('Helvetica', 8),
                bg=self.COLORS['secondary'],
                fg=self.COLORS['bg_light']).pack(expand=True)

    def _create_card(self, parent, title, expand=False):
        """Create card container"""
        card_frame = tk.Frame(parent, bg=self.COLORS['bg_light'])
        card_frame.pack(fill='both' if expand else 'x', expand=expand, pady=(0, 15))

        header = tk.Frame(card_frame, bg=self.COLORS['card'])
        header.pack(fill='x')

        tk.Label(header, text=title, font=self.subtitle_font,
                bg=self.COLORS['card'], fg=self.COLORS['text_dark'],
                anchor='w', padx=15, pady=12).pack(fill='x')

        tk.Frame(card_frame, bg=self.COLORS['accent'], height=3).pack(fill='x')

        body = tk.Frame(card_frame, bg=self.COLORS['card'])
        body.pack(fill='both', expand=expand, padx=15, pady=15)

        return body

    def _show_welcome_message(self):
        """Display welcome message"""
        welcome = """
╔══════════════════════════════════════════════════════════════╗
║          WELCOME TO IMAGE FORENSICS SUITE (IFS)              ║
╚══════════════════════════════════════════════════════════════╝

🎯 Quick Start Guide:

1. Click "📂 Browse Files" to select an image
2. Choose an analysis option:
   • 🚀 Full Analysis - Complete forensic examination
   • 📊 Metadata - Quick EXIF and file info
   • 🔐 Steganography - LSB detection
   • 🔬 ELA Analysis - Manipulation detection
   • 💾 Extract Data - Recover hidden content

3. View results here in real-time
4. Export professional HTML reports

💡 Supported: PNG, JPEG, BMP, TIFF, GIF, WEBP

⚡ Perfect for CTF challenges!

Ready to analyze... 🔍
"""
        self.log(welcome, 'info')

    def browse_file(self):
        """Browse for image file"""
        filename = filedialog.askopenfilename(
            title="Select Image for Forensic Analysis",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.webp"),
                ("All files", "*.*")
            ]
        )

        if filename:
            self.image_path = filename
            file_name = os.path.basename(filename)
            file_size = os.path.getsize(filename)

            self.file_icon_label.config(text="🖼️")
            self.file_name_label.config(text=file_name, fg=self.COLORS['text_dark'])

            if file_size < 1024*1024:
                size_str = f"{file_size/1024:.1f} KB"
            else:
                size_str = f"{file_size/(1024*1024):.2f} MB"

            self.file_size_label.config(text=f"Size: {size_str}")
            self.log(f"\n✅ Selected: {file_name}\n   Size: {size_str}\n", 'success')
            self.update_status("Ready to analyze", 'success')

    def run_full_analysis(self):
        """Run full analysis"""
        if not self._validate_image():
            return

        self.clear_results()
        self.log("╔" + "═"*58 + "╗", 'header')
        self.log("║  🚀 FULL FORENSIC ANALYSIS" + " "*30 + "║", 'header')
        self.log("╚" + "═"*58 + "╝\n", 'header')

        thread = threading.Thread(target=self._do_full_analysis, daemon=True)
        thread.start()

    def _do_full_analysis(self):
        """Perform analysis"""
        self.is_analyzing = True
        self.progress.start(10)

        try:
            self.update_status("Analyzing metadata...", 'info')
            self.log("[1/4] 📊 METADATA ANALYSIS", 'header')

            analyzer = MetadataAnalyzer()
            results = analyzer.analyze(self.image_path)
            anomalies = len(results.get('anomalies', []))
            self.log(f"✓ Anomalies: {anomalies}\n", 'success')

            self.update_status("Detecting steganography...", 'info')
            self.log("[2/4] 🔐 STEGANOGRAPHY DETECTION", 'header')

            detector = LSBDetector()
            stego = detector.analyze(self.image_path)
            score = stego.get('overall_score', 0)
            self.log(f"✓ Suspicious Score: {score}/100\n", 'warning' if score > 40 else 'success')

            self.update_status("Extracting data...", 'info')
            self.log("[3/4] 💾 DATA EXTRACTION", 'header')

            extractor = LSBExtractor()
            extraction = extractor.extract(self.image_path)
            decoded = len(extraction.get('decoded_attempts', []))
            self.log(f"✓ Decoded strings: {decoded}\n", 'success')

            self.update_status("Finding flags...", 'info')
            self.log("[4/4] 🚩 FLAG DETECTION", 'header')

            finder = FlagFinder()
            sources = list(extraction.get('rgb_channels', {}).values())
            flags = finder.search_multiple_sources(sources)
            flag_count = len(flags.get('flags', []))

            if flag_count > 0:
                self.log(f"\n🎉 FOUND {flag_count} FLAG(S)!\n", 'flag')
                for flag in flags['flags']:
                    self.log(f"   {flag['value']}", 'flag')
            else:
                self.log("✓ No flags detected\n", 'success')

            self.log("\n" + "═"*60, 'header')
            self.log("SUMMARY", 'header')
            self.log("═"*60 + "\n", 'header')

            if score >= 70:
                self.log("🚨 HIGHLY SUSPICIOUS", 'error')
            elif score >= 40:
                self.log("⚠️  SUSPICIOUS", 'warning')
            else:
                self.log("✅ CLEAN", 'success')

            self.log(f"\nScore: {score}/100 | Flags: {flag_count}\n", 'info')
            self.update_status("Complete!", 'success')

            messagebox.showinfo("Complete", f"Analysis finished!\nScore: {score}/100\nFlags: {flag_count}")

        except Exception as e:
            self.log(f"\n❌ Error: {str(e)}", 'error')
            self.update_status("Failed", 'error')
        finally:
            self.progress.stop()
            self.is_analyzing = False

    def run_metadata(self):
        """Metadata only"""
        if not self._validate_image():
            return

        self.clear_results()
        self.log("\n📊 METADATA ANALYSIS\n", 'header')

        try:
            analyzer = MetadataAnalyzer()
            results = analyzer.analyze(self.image_path)

            for key, value in results.get('file_info', {}).items():
                self.log(f"{key}: {value}", 'success')

            if results.get('anomalies'):
                self.log("\nANOMALIES:", 'warning')
                for a in results['anomalies']:
                    self.log(f"[{a['severity']}] {a['type']}", 'warning')
        except Exception as e:
            self.log(f"Error: {e}", 'error')

    def run_stego(self):
        """Stego detection only"""
        if not self._validate_image():
            return

        self.clear_results()
        self.log("\n🔐 STEGANOGRAPHY DETECTION\n", 'header')

        try:
            detector = LSBDetector()
            results = detector.analyze(self.image_path)

            self.log(f"Score: {results.get('overall_score', 0)}/100", 'info')
            self.log(f"Verdict: {results.get('verdict', 'N/A')}", 'success')
        except Exception as e:
            self.log(f"Error: {e}", 'error')

    def run_ela(self):
        """ELA only"""
        if not self._validate_image():
            return

        self.clear_results()
        self.log("\n🔬 ERROR LEVEL ANALYSIS\n", 'header')

        try:
            ela = ELAAnalyzer(quality=95)
            results = ela.analyze(self.image_path)

            self.log(f"Suspicious: {results.get('suspicious_percentage', 0)}%", 'info')
            self.log(f"Verdict: {results.get('verdict', 'N/A')}", 'success')
        except Exception as e:
            self.log(f"Error: {e}", 'error')

    def run_extraction(self):
        """Extract data only"""
        if not self._validate_image():
            return

        self.clear_results()
        self.log("\n💾 DATA EXTRACTION\n", 'header')

        try:
            extractor = LSBExtractor()
            results = extractor.extract(self.image_path)

            decoded = results.get('decoded_attempts', [])
            self.log(f"Found {len(decoded)} decoded strings\n", 'success')

            for i, item in enumerate(decoded[:5], 1):
                self.log(f"[{i}] {item['method']}: {item['data'][:200]}", 'info')
        except Exception as e:
            self.log(f"Error: {e}", 'error')

    def _validate_image(self):
        """Validate image selection"""
        if not self.image_path:
            messagebox.showwarning("No Image", "Please select an image first!")
            return False
        return True

    def clear_results(self):
        """Clear display"""
        self.results_text.delete(1.0, tk.END)

    def open_results_folder(self):
        """Open results folder"""
        if os.path.exists('results'):
            import subprocess
            import platform

            sys = platform.system()
            if sys == 'Windows':
                os.startfile('results')
            elif sys == 'Darwin':
                subprocess.Popen(['open', 'results'])
            else:
                subprocess.Popen(['xdg-open', 'results'])
        else:
            messagebox.showinfo("No Results", "No results found!")

    def update_status(self, message, status_type='info'):
        """Update status"""
        colors = {
            'success': self.COLORS['success'],
            'info': self.COLORS['accent'],
            'warning': self.COLORS['warning'],
            'error': self.COLORS['danger']
        }

        icons = {'success': '● ', 'info': '⟳ ', 'warning': '⚠ ', 'error': '✖ '}

        self.status_label.config(
            text=icons.get(status_type, '● ') + message,
            fg=colors.get(status_type, self.COLORS['text_dark'])
        )
        self.progress_text.config(text=message)
        self.root.update()

    def log(self, message, tag='normal'):
        """Add message with tag"""
        self.results_text.insert(tk.END, message + "\n", tag)
        self.results_text.see(tk.END)
        self.root.update()

def main():
    root = tk.Tk()
    app = ModernIFSGUI(root)
    root.mainloop()

if __name__ == '__main__':
    main()
