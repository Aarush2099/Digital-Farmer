"""
Base64 Image Test for Leaf Disease Detection
===========================================

This script demonstrates how to send base64 image data directly to the detector.
"""

import json
import sys,os
import base64
from pathlib import Path

# Add the Leaf Disease directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "Leaf Disease"))

try:
    from main import LeafDiseaseDetector
except ImportError as e:
    # Raise instead of sys.exit() so importing this module never kills the
    # FastAPI or Streamlit process.
    raise ImportError(f"Could not import LeafDiseaseDetector: {e}") from e


def test_with_base64_data(base64_image_string: str, mime_type: str = "image/jpeg"):
    """
    Test disease detection with base64 image data

    Args:
        base64_image_string (str): Base64 encoded image data
    """
    try:
        detector = LeafDiseaseDetector()
        result = detector.analyze_leaf_image_base64(base64_image_string, mime_type=mime_type)
        print(json.dumps(result, indent=2))
        return result
    except Exception as e:
        print(f'{{"error": "{str(e)}"}}')
        return None


def convert_image_to_base64_and_test(image_bytes: bytes, mime_type: str = "image/jpeg"):
    """
    Convert image bytes to base64 and test it

    Args:
        image_bytes (bytes): Image data in bytes
    """
    try:
        if not image_bytes:
            print('{"error": "No image bytes provided"}')
            return None

        base64_string = base64.b64encode(image_bytes).decode('utf-8')
        print(f"Converted image to base64 ({len(base64_string)} characters)")
        return test_with_base64_data(base64_string, mime_type=mime_type)
    except Exception as e:
        print(f'{{"error": "{str(e)}"}}')
        return None


def main():
    """Test with base64 conversion"""
    image_path = Path(sys.argv[1] if len(sys.argv) > 1 else "Media/brown-spot-4 (1).jpg")
    mime_type = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
    convert_image_to_base64_and_test(image_path.read_bytes(), mime_type=mime_type)


if __name__ == "__main__":
    main()
