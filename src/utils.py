# Utility functions shared between agents
import json
import os
from datetime import datetime

def log_event(message):
    # Placeholder for logging events
    print(message)

def atomic_read_json(file_path):
    with open(file_path, 'r') as f:
        return json.load(f)


def atomic_write_json(file_path, data):
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=4)


def write_receipt(run_id, payload):
    timestamped_payload = {'run_id': run_id, 'timestamp': str(datetime.now()), 'payload': payload}
    atomic_write_json(os.path.join('runs', f'receipt_{run_id}.json'), timestamped_payload)


def log_event(message):
    # Placeholder for logging events
    print(message)
