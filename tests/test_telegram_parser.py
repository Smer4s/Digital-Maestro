from telegram_parser import process_messages
import json


def test_regular_text_message():
    msg = """
    {
        "id": 123,
        "type": "message",
        "date": "2026-10-24T20:53:12Z",
        "date_unixtime": "1792864392",
        "from": "user",
        "from_id": "user1234",
        "text": "regular text",
        "text_entities": [
            {
            "type": "plain",
            "text": "regular text"
            }
        ]
    }
    """

    messages = json.loads(msg)
    (processed_messages, imported, owner, skipped, failed) = process_messages(
        [messages], 'owner-id', 'conversation-id', 'telegram')
    assert len(processed_messages) == 1
    assert imported == 1
    assert owner == 0
    assert skipped == 0
    assert failed == 0


def test_owner_message():
    msg = """
    {
        "id": 123,
        "type": "message",
        "date": "2026-10-24T20:53:12Z",
        "date_unixtime": "1792864392",
        "from": "user",
        "from_id": "user1234",
        "text": "regular text",
        "text_entities": [
            {
            "type": "plain",
            "text": "regular text"
            }
        ]
    }
    """

    messages = json.loads(msg)
    (processed_messages, imported, owner, skipped, failed) = process_messages(
        [messages], 'user1234', 'conversation-id', 'telegram')
    assert len(processed_messages) == 1
    assert imported == 1
    assert owner == 1
    assert skipped == 0
    assert failed == 0


def test_service_message():
    msg = """
        {
        "id": 123,
        "type": "service",
        "date": "2026-10-24T20:45:49",
        "date_unixtime": "1792863949",
        "actor": "user",
        "actor_id": "user1234",
        "action": "create_group",
        "title": "group title",
        "members": [
            "user",
            "user2",
            "user3",
            "user4"
        ],
        "text": "",
        "text_entities": []
        }
    """

    messages = json.loads(msg)
    (processed_messages, imported, owner, skipped, failed) = process_messages(
        [messages], 'user1234', 'conversation-id', 'telegram')
    assert len(processed_messages) == 0
    assert imported == 0
    assert owner == 0
    assert skipped == 1
    assert failed == 0


def test_empty_text_message():
    msg = """
    {
        "id": 123,
        "type": "message",
        "date": "2026-10-24T20:53:12Z",
        "date_unixtime": "1792864392",
        "from": "user",
        "from_id": "user1234",
        "text": "",
        "text_entities": [
            {
            "type": "plain",
            "text": ""
            }
        ]
    }
    """

    messages = json.loads(msg)
    (processed_messages, imported, owner, skipped, failed) = process_messages(
        [messages], 'user1234', 'conversation-id', 'telegram')
    assert len(processed_messages) == 0
    assert imported == 0
    assert owner == 0
    assert skipped == 1
    assert failed == 0


def test_no_unnecessary_field_message():
    msg = """
    {
        "id": 123,
        "type": "message",
        "date": "2026-10-24T20:53:12Z",
        "from": "user",
        "from_id": "user1234",
        "text": "regular text",
        "text_entities": [
            {
            "type": "plain",
            "text": "regular text"
            }
        ]
    }
    """

    messages = json.loads(msg)
    (processed_messages, imported, owner, skipped, failed) = process_messages(
        [messages], 'user1234', 'conversation-id', 'telegram')
    assert len(processed_messages) == 1
    assert imported == 1
    assert owner == 1
    assert skipped == 0
    assert failed == 0


def test_incorrect_json_message():
    msg = """
    {
        "id": 123,
        "date": "2026-10-24T20:53:12Z",
        "date_unixtime": "1792864392",
        "from": "user",
        "from_id": "user1234",
        "text": "regular text",
        "text_entities": [
            {
            "type": "plain",
            "text": "regular text"
            }
        ]
    }
    """

    messages = json.loads(msg)
    (processed_messages, imported, owner, skipped, failed) = process_messages(
        [messages], 'user1234', 'conversation-id', 'telegram')
    assert len(processed_messages) == 0
    assert imported == 0
    assert owner == 0
    assert skipped == 0
    assert failed == 1


def test_reply_messages():
    msg = """
    [
    {
        "id": 1234,
        "type": "message",
        "date": "2026-10-25T12:11:14",
        "date_unixtime": "1792919474",
        "from": "user1",
        "from_id": "user1_id",
        "text": "regular text",
        "text_entities": [
            {
            "type": "plain",
            "text": "regular text"
            }
        ]
        },
        {
        "id": 12345,
        "type": "message",
        "date": "2026-10-25T12:33:38",
        "date_unixtime": "1792920818",
        "from": "user2",
        "from_id": "user2_id",
        "reply_to_message_id": 1234,
        "text": "regular reply text",
        "text_entities": [
            {
            "type": "plain",
            "text": "regular reply text"
            }
        ]
    }
    ]
    """
    
    messages = json.loads(msg)
    (processed_messages, imported, owner, skipped, failed) = process_messages(
        messages, 'owner-id', 'conversation-id', 'telegram')
    assert len(processed_messages) == 2
    assert processed_messages[0].reply_to_id == None
    assert processed_messages[1].reply_to_id == processed_messages[0].id
    assert imported == 2
    assert owner == 0
    assert skipped == 0
    assert failed == 0
