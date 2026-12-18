"""Synthetic VK JSON interchange format documented in README."""

from pipeline import import_file, process, unix_time


def parse_message(msg):
    if msg.get("action") is not None:
        if not isinstance(msg["action"], dict):
            raise ValueError("Expected VK action object")
        return None
    text = msg["text"]
    if text is None:
        return None
    if not isinstance(text, str):
        raise ValueError("Expected VK text string")
    if not text.strip():
        return None
    reply = msg.get("reply_message")
    if reply is not None:
        if not isinstance(reply, dict) or reply.get("id") is None:
            raise ValueError("Expected reply_message.id")
        reply = reply["id"]
    return text, unix_time(msg["date"]), reply


def parse_export(data, owner_id):
    if not isinstance(data, dict) or "dialogs" not in data:
        raise ValueError("Expected VK JSON object with dialogs array")
    return process(data["dialogs"], owner_id, "vk", parse_message)


def import_messages(input, output, user_id):
    return import_file(input, output, user_id, parse_export)
