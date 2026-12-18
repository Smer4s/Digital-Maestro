import argparse
import json
from dataclasses import asdict
from pathlib import Path

import telegram_parser
import vk_parser
from pipeline import identifier


def main():
    sources = {"telegram": telegram_parser, "vk": vk_parser}
    parser = argparse.ArgumentParser(prog="Digital Maestro")
    parser.add_argument("command", choices=["import"])
    parser.add_argument("--source", required=True, choices=sources)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--owner-id", required=True, type=identifier)
    args = parser.parse_args()
    try:
        stats = sources[args.source].import_messages(args.input, args.output, args.owner_id)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(asdict(stats)))


if __name__ == "__main__":
    main()
