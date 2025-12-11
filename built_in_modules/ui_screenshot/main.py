import pyautogui
import argparse
import json

def screenshot(filepath: str):
    pyautogui.screenshot(filepath)
    return {}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-func", required=True)
    parser.add_argument("--filepath", required=True)
    args = parser.parse_args()

    if args.func == "screenshot":
        result = screenshot(filepath=args.filepath)
        print(json.dumps(result))
