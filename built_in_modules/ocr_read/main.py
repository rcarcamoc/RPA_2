try:
    from PIL import Image
except ImportError:
    import Image
import pytesseract
import json
import argparse

def ocr_read(filepath: str):
    text = pytesseract.image_to_string(Image.open(filepath))
    output = {"text": text}
    return output

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-func", required=True)
    parser.add_argument("--filepath", required=True)
    args = parser.parse_args()

    if args.func == "ocr_read":
        result = ocr_read(filepath=args.filepath)
        print(json.dumps(result))
