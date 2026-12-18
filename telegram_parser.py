from datetime import UTC, datetime

from pipeline import import_file, process, unix_time


def normalize_text(text) -> str:
    if text is None:
        return ""
    if isinstance(text, str):
        return text
    if not isinstance(text, list):
        raise ValueError("Expected string or Telegram text array")
    parts = []
    for part in text:
        if isinstance(part, dict):
            part = part["text"]
        if not isinstance(part, str):
            raise ValueError("Invalid text fragment")
        parts.append(part)
    return "".join(parts)


def parse_message(msg):
    if msg["type"] == "service":
        return None
    if msg["type"] != "message":
        raise ValueError("Invalid Telegram message type")
    text = normalize_text(msg["text"])
    if not text.strip():
        return None
    if "date_unixtime" in msg:
        date = unix_time(msg["date_unixtime"])
    else:
        if not isinstance(msg["date"], str):
            raise ValueError("Expected ISO date")
        date = datetime.fromisoformat(msg["date"])
        if date.tzinfo is None:
            raise ValueError("Missing timezone")
        date = date.astimezone(UTC)
    return text, date, msg.get("reply_to_message_id")


def parse_export(data, owner_id):
    if not isinstance(data, dict):
        raise ValueError("Expected Telegram export object")
    if "messages" in data:
        chats = [data]
    else:
        chats = []
        for key in ("chats", "left_chats"):
            if key == "left_chats" and key not in data:
                continue
            group = data.get(key)
            if not isinstance(group, dict) or not isinstance(group.get("list"), list):
                raise ValueError(f"Expected {key}.list array")
            chats.extend(group["list"])
    return process(chats, owner_id, "telegram", parse_message)


def process_messages(messages, user_id, conversation_id, source="telegram"):
    if source != "telegram":
        raise ValueError("Expected telegram source")
    rows, stats = parse_export({"id": conversation_id, "messages": messages}, user_id)
    return (rows, stats.imported_messages, stats.owner_messages,
            stats.skipped_messages, stats.invalid_messages)


def import_messages(input, output, user_id):
    return import_file(input, output, user_id, parse_export)
