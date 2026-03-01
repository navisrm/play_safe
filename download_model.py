"""
Download MobileNet SSD Caffe model files for person detection.

Files are saved to the models/ directory.
"""

import os
import urllib.request
import sys

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")

FILES = {
    "MobileNetSSD_deploy.prototxt": (
        "https://raw.githubusercontent.com/chuanqi305/MobileNet-SSD/"
        "master/deploy.prototxt"
    ),
    "MobileNetSSD_deploy.caffemodel": (
        "https://github.com/chuanqi305/MobileNet-SSD/raw/"
        "master/mobilenet_iter_73000.caffemodel"
    ),
}


def download_file(url, dest_path):
    """Download a file with progress indication."""
    print(f"  Downloading {os.path.basename(dest_path)} ...")

    def _report(block_num, block_size, total_size):
        downloaded = block_num * block_size
        if total_size > 0:
            pct = min(100, downloaded * 100 / total_size)
            mb = downloaded / (1024 * 1024)
            sys.stdout.write(f"\r  {pct:5.1f}%  ({mb:.1f} MB)")
            sys.stdout.flush()

    urllib.request.urlretrieve(url, dest_path, reporthook=_report)
    print()


def main():
    os.makedirs(MODEL_DIR, exist_ok=True)

    for filename, url in FILES.items():
        dest = os.path.join(MODEL_DIR, filename)
        if os.path.isfile(dest):
            size_mb = os.path.getsize(dest) / (1024 * 1024)
            print(f"  {filename} already exists ({size_mb:.1f} MB), skipping.")
            continue
        download_file(url, dest)

    # Verify files exist and have reasonable size
    proto = os.path.join(MODEL_DIR, "MobileNetSSD_deploy.prototxt")
    model = os.path.join(MODEL_DIR, "MobileNetSSD_deploy.caffemodel")

    if not os.path.isfile(proto) or os.path.getsize(proto) < 1000:
        print("\n[ERROR] Prototxt file appears invalid. Try downloading manually.")
        sys.exit(1)

    if not os.path.isfile(model) or os.path.getsize(model) < 1_000_000:
        print(
            "\n[WARNING] Caffemodel file may not have downloaded correctly from "
            "Google Drive. If the model fails to load, download manually from:\n"
            "  https://github.com/chuanqi305/MobileNet-SSD\n"
            f"  and place MobileNetSSD_deploy.caffemodel in {MODEL_DIR}/"
        )
    else:
        size_mb = os.path.getsize(model) / (1024 * 1024)
        print(f"\n[OK] Model files ready in {MODEL_DIR}/ ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
