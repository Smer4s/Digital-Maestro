from dataclasses import dataclass
import json
import jsonpickle


@dataclass
class ImportResult(object):
    source: str
    total_objects: int
    imported_messages: int
    owner_messages: int
    skipped_messages: int
    invalid_messages: int


@dataclass
class NormalizedMessage(object):
    id: str
    source: str
    conversation_id: str
    sender_id: str
    is_owner: bool
    timestamp: str
    text: str
    reply_to_id: str | None

    # {
    #   "id": "telegram:chat_001:12345",
    #   "source": "telegram",
    #   "conversation_id": "chat_001",
    #   "sender_id": "user_001",
    #   "is_owner": true,
    #   "timestamp": "2026-10-15T12:30:00Z",
    #   "text": "братан это пиздец ахахах",
    #   "reply_to_id": null
    # }


def import_messages(input: str, output: str, user_id: str) -> ImportResult:
    with open(input, 'r') as file:
        json_load = json.load(file)
        messages = json_load['messages']
        conversation_id = json_load['id']
        (processed_messages, imported, owner, skipped, failed) = process_messages(
            messages, user_id, conversation_id, source='telegram')

    with open(output, 'w') as file:
        jsonpickle.set_preferred_backend('json')
        jsonpickle.set_encoder_options('json', ensure_ascii=False)

        file.write(jsonpickle.encode(processed_messages, unpicklable=False))

    return ImportResult(source='telegram', total_objects=len(messages), imported_messages=imported, owner_messages=owner, skipped_messages=skipped, invalid_messages=failed)


def process_messages(messages: list[dict[str]], user_id: str, conversation_id: str, source: str) -> tuple[list[NormalizedMessage], int, int, int, int]:
    normalized_msg: list[NormalizedMessage] = []
    (imported, owner, skipped, failed) = (0, 0, 0, 0)
    for msg in messages:
        try:
            if msg['type'] != 'message':
                skipped += 1
                continue
            text = msg['text']
            if text == '':
                skipped += 1
                continue
            msg_id = msg['id']
            f_id = f'{source}:{conversation_id}:{msg_id}'
            sender_id = msg['from_id']
            is_owner = sender_id == user_id
            if is_owner:
                owner += 1
            timestamp = msg['date']
            reply_to_id = msg.get('reply_to_message_id')

            normalized = NormalizedMessage(
                f_id, source, conversation_id, sender_id, is_owner, timestamp, text, reply_to_id)

            normalized_msg.append(normalized)
            imported += 1
        except Exception:
            failed += 1
            continue

    return (normalized_msg, imported, owner, skipped, failed)
