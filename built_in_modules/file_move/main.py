import shutil
import argparse
import json

def move_file(source: str, destination: str):
    shutil.move(source, destination)
    return {}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-func", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--destination", required=True)
    args = parser.parse_args()

    if args.func == "move_file":
        result = move_file(source=args.source, destination=args.destination)
        print(json.dumps(result))
