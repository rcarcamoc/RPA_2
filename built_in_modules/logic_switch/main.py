import json
import argparse

def switch_case(variable, cases: dict, default_node: str):
    next_node = cases.get(str(variable), default_node)
    output = {"_next_node_id": next_node}
    return output

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-func", required=True)
    parser.add_argument("--variable")
    parser.add_argument("--cases", type=json.loads)
    parser.add_argument("--default_node")
    args = parser.parse_args()

    if args.func == "switch_case":
        result = switch_case(
            args.variable,
            args.cases,
            args.default_node
        )
        print(json.dumps(result))
