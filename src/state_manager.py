import os

STATE_FILE = "processed_ids.txt"

def load_processed_ids():
    if not os.path.exists(STATE_FILE):
        return set()

    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}


def save_processed_id(message_id):
    with open(STATE_FILE, "a", encoding="utf-8") as f:
        f.write(message_id + "\n")