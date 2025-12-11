import requests
import argparse
import json

def http_request(url: str, method: str = "GET", payload: dict = None):
    if method.upper() == "GET":
        response = requests.get(url, json=payload)
    elif method.upper() == "POST":
        response = requests.post(url, json=payload)
    else:
        raise ValueError(f"Unsupported HTTP method: {method}")
    return {"response": response.json()}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-func", required=True)
    parser.add_argument("--url", required=True)
    parser.add_argument("--method", default="GET")
    parser.add_argument("--payload", type=json.loads)
    args = parser.parse_args()

    if args.func == "http_request":
        result = http_request(url=args.url, method=args.method, payload=args.payload)
        print(json.dumps(result))
