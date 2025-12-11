import time
import argparse
import json

def delay(seconds: int):
    print(f"Waiting for {seconds} second(s)...")
    time.sleep(seconds)
    return {}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-func", required=True)
    parser.add_argument("--seconds", type=int, required=True)
    args = parser.parse_args()

    if args.func == "delay":
        result = delay(seconds=args.seconds)
        print(json.dumps(result))
