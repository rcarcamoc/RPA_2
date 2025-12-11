import json
import argparse

def evaluate_condition(variable, operator, value_to_compare, next_node_if_true, next_node_if_false):
    operators = {
        "==": lambda a, b: a == b,
        "!=": lambda a, b: a != b,
        ">": lambda a, b: a > b,
        "<": lambda a, b: a < b,
    }
    if operator not in operators:
        raise ValueError(f"Unsupported operator: {operator}")

    result = operators[operator](variable, value_to_compare)

    if result:
        output = {"_next_node_id": next_node_if_true}
    else:
        output = {"_next_node_id": next_node_if_false}

    return output

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-func", required=True)
    parser.add_argument("--variable")
    parser.add_argument("--operator")
    parser.add_argument("--value_to_compare")
    parser.add_argument("--next_node_if_true")
    parser.add_argument("--next_node_if_false")
    args = parser.parse_args()

    if args.func == "evaluate_condition":
        result = evaluate_condition(
            args.variable,
            args.operator,
            args.value_to_compare,
            args.next_node_if_true,
            args.next_node_if_false
        )
        print(json.dumps(result))
