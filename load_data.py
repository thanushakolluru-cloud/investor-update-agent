"""Seed Hindsight with the fake investor history. Run once: python load_data.py"""
import json
from pathlib import Path

from memory import retain_interaction

DATA_FILE = Path(__file__).parent / "data" / "investors.json"


def main():
    records = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    for number, record in enumerate(records, start=1):
        retain_interaction(record)
        print(f"[{number}/{len(records)}] retained: {record['investor']} - {record['topic']}")
    print("Done. Memory is ready.")


if __name__ == "__main__":
    main()
