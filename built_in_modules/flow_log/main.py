import argparse
import json

def log(message: str):
    print(message)
    return {}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-func", required=True)
    parser.add_argument("--message", required=True)
    args = parser.parse_args()

    if args.func == "log":
        result = log(message=args.message)
        print(json.dumps(result))
