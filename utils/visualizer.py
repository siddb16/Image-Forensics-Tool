"""
Visualization Module
Creates various visualizations for image forensics
"""
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt

class Visualizer:
    """Creates forensic visualizations"""

    def __init__(self):
        self.figures = []

    def create_channel_split(self, image_path, output_dir):
        """Split and save R, G, B, A channels"""
        try:
            img = Image.open(image_path)
            img_array = np.array(img)

            saved_files = []

            if len(img_array.shape) == 3:
                channels = ['R', 'G', 'B']
                if img_array.shape[2] == 4:
                    channels.append('A')

                for i, name in enumerate(channels[:img_array.shape[2]]):
                    channel_img = Image.fromarray(img_array[:, :, i])
                    output_path = f'{output_dir}/channel_{name}.png'
                    channel_img.save(output_path)
                    saved_files.append(output_path)

            return saved_files
        except Exception as e:
            return {'error': str(e)}

    def create_bit_planes(self, image_path, output_dir):
        """Create bit plane visualizations"""
        try:
            img = Image.open(image_path)
            img_array = np.array(img)

            if len(img_array.shape) == 3:
                channel = img_array[:, :, 0]
            else:
                channel = img_array

            saved_files = []

            # Extract each bit plane (0-7)
            for bit in range(8):
                bit_plane = (channel >> bit) & 1
                bit_plane = bit_plane * 255  # Scale to 0-255

                bit_img = Image.fromarray(bit_plane.astype(np.uint8))
                output_path = f'{output_dir}/bit_plane_{bit}.png'
                bit_img.save(output_path)
                saved_files.append(output_path)

            return saved_files
        except Exception as e:
            return {'error': str(e)}

    def create_histogram(self, image_path, output_path):
        """Create histogram visualization"""
        try:
            img = Image.open(image_path)
            img_array = np.array(img)

            plt.figure(figsize=(12, 8))

            if len(img_array.shape) == 3:
                colors = ['red', 'green', 'blue']
                for i, color in enumerate(colors[:img_array.shape[2]]):
                    hist, bins = np.histogram(img_array[:, :, i].flatten(), 
                                            bins=256, range=(0, 256))
                    plt.plot(bins[:-1], hist, color=color, alpha=0.7, 
                            label=color.upper())
            else:
                hist, bins = np.histogram(img_array.flatten(), 
                                        bins=256, range=(0, 256))
                plt.plot(bins[:-1], hist, color='gray', label='Intensity')

            plt.xlabel('Pixel Value')
            plt.ylabel('Frequency')
            plt.title('Image Histogram')
            plt.legend()
            plt.grid(True, alpha=0.3)
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()

            return output_path
        except Exception as e:
            return {'error': str(e)}

    def create_comparison(self, original_path, modified_path, output_path):
        """Create side-by-side comparison"""
        try:
            original = Image.open(original_path)
            modified = Image.open(modified_path)

            fig, axes = plt.subplots(1, 2, figsize=(16, 8))

            axes[0].imshow(original)
            axes[0].set_title('Original Image')
            axes[0].axis('off')

            axes[1].imshow(modified)
            axes[1].set_title('Analysis Result')
            axes[1].axis('off')

            plt.tight_layout()
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()

            return output_path
        except Exception as e:
            return {'error': str(e)}

    def create_forensics_report_image(self, image_path, results, output_path):
        """Create comprehensive forensics visualization"""
        try:
            img = Image.open(image_path)

            fig = plt.figure(figsize=(16, 10))
            gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)

            # Original image
            ax1 = fig.add_subplot(gs[0, 0])
            ax1.imshow(img)
            ax1.set_title('Original Image')
            ax1.axis('off')

            # Histogram
            ax2 = fig.add_subplot(gs[0, 1])
            img_array = np.array(img)
            if len(img_array.shape) == 3:
                for i, color in enumerate(['red', 'green', 'blue'][:img_array.shape[2]]):
                    hist, bins = np.histogram(img_array[:, :, i].flatten(), 
                                            bins=256, range=(0, 256))
                    ax2.plot(bins[:-1], hist, color=color, alpha=0.7)
            ax2.set_title('Histogram')
            ax2.set_xlabel('Pixel Value')
            ax2.set_ylabel('Frequency')
            ax2.grid(True, alpha=0.3)

            # LSB plane
            ax3 = fig.add_subplot(gs[0, 2])
            if len(img_array.shape) == 3:
                lsb = (img_array[:, :, 0] & 1) * 255
            else:
                lsb = (img_array & 1) * 255
            ax3.imshow(lsb, cmap='gray')
            ax3.set_title('LSB Plane')
            ax3.axis('off')

            # Results text
            ax4 = fig.add_subplot(gs[1, :])
            ax4.axis('off')

            results_text = "FORENSIC ANALYSIS RESULTS\n" + "="*50 + "\n"

            if 'suspicious_score' in results:
                results_text += f"Suspicious Score: {results['suspicious_score']}/100\n"
            if 'verdict' in results:
                results_text += f"Verdict: {results['verdict']}\n"

            ax4.text(0.1, 0.5, results_text, fontsize=12, 
                    family='monospace', va='center')

            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()

            return output_path
        except Exception as e:
            return {'error': str(e)}
