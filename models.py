from dataclasses import dataclass


@dataclass
class ImportResult:
    source: str
    total_objects: int
    imported_messages: int
    owner_messages: int
    skipped_messages: int
    invalid_messages: int


@dataclass
class NormalizedMessage:
    id: str
    source: str
    conversation_id: str
    sender_id: str
    is_owner: bool
    timestamp: str
    text: str
    reply_to_id: str | None
