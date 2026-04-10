import json

def load_contract(path="data/contract.json"):
    with open(path) as f:
        return json.load(f)