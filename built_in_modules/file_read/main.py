import argparse
import json

def read_file(filepath: str):
    with open(filepath, "r") as f:
        content = f.read()
    return {"content": content}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-func", required=True)
    parser.add_argument("--filepath", required=True)
    args = parser.parse_args()

    if args.func == "read_file":
        result = read_file(filepath=args.filepath)
        print(json.dumps(result))
