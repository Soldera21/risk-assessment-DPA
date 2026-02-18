import json

def load_scenario(file_path):
    with open(file_path, 'r') as f:
        scenario = json.load(f)
    return scenario

