import argparse
import json

def write_file(filepath: str, content: str, append: bool = False):
    mode = "a" if append else "w"
    with open(filepath, mode) as f:
        f.write(content)
    return {}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-func", required=True)
    parser.add_argument("--filepath", required=True)
    parser.add_argument("--content", required=True)
    parser.add_argument("--append", action="store_true")
    args = parser.parse_args()

    if args.func == "write_file":
        result = write_file(filepath=args.filepath, content=args.content, append=args.append)
        print(json.dumps(result))
