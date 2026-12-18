import json
import subprocess
import sys
from pathlib import Path

import pytest

import telegram_parser as tg
import vk_parser as vk
from models import ImportResult, NormalizedMessage

VK = dict(id=1, from_id=7, date=0, text=" ПрИвЕт 😁 ")
TG = dict(VK, type="message", date="1970-01-01T03:00:00+03:00")


def chat(*messages, cid=5):
    return {"id": cid, "messages": list(messages)}


def test_telegram_account():
    reply = dict(TG, id=2, date_unixtime="1", reply_to_message_id=1,
                 text=["  Эй", {"type": "bold", "text": " бля"}, " 😁\n"])
    rows, stats = tg.parse_export({
        "chats": {"list": [chat(reply, TG, dict(TG, text="duplicate"))]},
        "left_chats": {"list": [chat(TG, cid=4)]}
    }, "7")
    assert stats == ImportResult("telegram", 4, 3, 3, 1, 0)
    assert [m.id for m in rows] == ["telegram:4:1", "telegram:5:1", "telegram:5:2"]
    assert rows[1].timestamp == "1970-01-01T00:00:00Z"
    assert rows[1].text == TG["text"]
    assert rows[2] == NormalizedMessage("telegram:5:2", "telegram", "5", "7", True,
                                        "1970-01-01T00:00:01Z", "  Эй бля 😁\n", rows[1].id)


@pytest.mark.parametrize("changes", [
    {"type": None}, {"date": "2020-01-01T00:00:00"}, {"date_unixtime": "bad"},
    {"date_unixtime": 10**30}, {"id": False}, {"from_id": []}, {"text": [{}]},
    {"text": [None]}, {"reply_to_message_id": "a:b"}, {"date": None}
])
def test_bad_telegram(changes):
    assert tg.parse_export(chat(TG | changes), "7") == ([], ImportResult("telegram", 1, 0, 0, 0, 1))


@pytest.mark.parametrize("module,msg", [(vk, VK), (tg, TG)])
def test_counts(module, msg):
    group = chat(None, {}, msg, msg, dict(msg, text=None), dict(msg, text=" \n"))
    rows, stats = module.parse_export(group if module is tg else {"dialogs": [group]}, "7")
    assert stats.total_objects == stats.imported_messages + stats.skipped_messages + stats.invalid_messages == 6
    assert stats.owner_messages == stats.imported_messages == len(rows) == 1
    assert stats.invalid_messages == 2


def test_vk():
    reply = dict(VK, id=2, date=2, from_id=-4, reply_message={"id": 1})
    rows, stats = vk.parse_export({"dialogs": [
        chat(reply, VK, {"action": {}}, dict(VK, date=False)),
        chat(VK, dict(VK, text=[]), dict(VK, reply_message={}), cid=6)
    ]}, "7")
    assert stats == ImportResult("vk", 7, 3, 2, 1, 3)
    assert rows[2] == NormalizedMessage("vk:5:2", "vk", "5", "-4", False,
                                        "1970-01-01T00:00:02Z", VK["text"], rows[0].id)
    assert len({m.id for m in rows}) == 3


def cli(*args):
    return subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "main.py"),
                           "import", *args], capture_output=True)


@pytest.mark.parametrize("source,data", [("telegram", chat(TG)), ("vk", {"dialogs": [chat(VK)]})])
def test_files(tmp_path, source, data):
    src, dst = tmp_path / "input.json", tmp_path / "output.json"
    args = ["--input", src, "--source", source, "--owner-id", "7", "--output", dst]
    src.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    result = cli(*args)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["owner_messages"] == 1
    before = dst.read_bytes()
    assert json.loads(before)[0]["text"] == TG["text"]
    assert cli(*args[:-1], src).returncode == 2
    src.write_bytes(b"{")
    assert cli(*args).returncode == 2
    assert dst.read_bytes() == before


def test_cli_errors(tmp_path):
    for args in [[], ["--source", "bad"], ["--source", "vk", "--input", tmp_path / "missing",
                                           "--output", tmp_path / "out", "--owner-id", "7"]]:
        result = cli(*args)
        assert result.returncode == 2
        assert b"Traceback" not in result.stderr
