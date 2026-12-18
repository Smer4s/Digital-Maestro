import json
import re
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile

from models import ImportResult, NormalizedMessage


def identifier(value) -> str:
    if type(value) not in (int, str) or not re.fullmatch(r"[\w.-]+", str(value)):
        raise ValueError("Invalid ID")
    return str(value)


def unix_time(value) -> datetime:
    if type(value) not in (int, str) or not re.fullmatch("-?[0-9]+", str(value)):
        raise ValueError("Expected integer Unix seconds")
    return datetime(1970, 1, 1, tzinfo=UTC) + timedelta(seconds=int(value))


def process(chats, owner_id, source, parse):
    owner = identifier(owner_id)
    if not isinstance(chats, list):
        raise ValueError("Expected a list of conversations")
    unique = {}
    total = invalid = 0
    for chat in chats:
        if not isinstance(chat, dict) or not isinstance(chat.get("messages"), list):
            raise ValueError("Expected conversation with messages array")
        cid = identifier(chat.get("id"))
        prefix = f"{source}:{cid}:"
        for raw in chat["messages"]:
            total += 1
            if not isinstance(raw, dict):
                invalid += 1
                continue
            try:
                fields = parse(raw)
                if fields is None:
                    continue
                text, date, reply = fields
                mid = prefix + identifier(raw["id"])
                sender = identifier(raw["from_id"])
                target = None if reply is None else prefix + identifier(reply)
                timestamp = date.isoformat().replace("+00:00", "Z")
                text.encode("utf-8")
            except (KeyError, ValueError, OverflowError):
                invalid += 1
                continue
            if mid not in unique:
                unique[mid] = NormalizedMessage(
                    mid, source, cid, sender, sender == owner, timestamp, text, target
                )

    messages = sorted(unique.values(), key=lambda m: (datetime.fromisoformat(m.timestamp), m.id))
    stats = ImportResult(source, total, len(messages), sum(m.is_owner for m in messages),
                         total - invalid - len(messages), invalid)
    return messages, stats


def import_file(input_path, output_path, owner_id, parser) -> ImportResult:
    src, dst = Path(input_path), Path(output_path)
    if dst.exists() and src.samefile(dst):
        raise ValueError("Input and output must be different files")
    with src.open(encoding="utf-8-sig") as file:
        messages, stats = parser(json.load(file), owner_id)
    with NamedTemporaryFile(dir=dst.parent, delete=False) as temp:
        path = Path(temp.name)
    try:
        with path.open("w", encoding="utf-8") as file:
            json.dump([asdict(m) for m in messages], file, ensure_ascii=False, indent=2)
        path.replace(dst)
    finally:
        path.unlink(missing_ok=True)
    return stats
