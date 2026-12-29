import json
import sqlite3
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from podlite import database, feeds, service

APP = Path(__file__).resolve().parents[1] / "app.py"
URL = "https://example.com/rss"
AUDIO = "https://example.com/audio.mp3"


def set_feed(monkeypatch, guids):
    items = "".join(
        f'<item>{guid}<enclosure url="{AUDIO}"/></item>' for guid in guids
    )
    xml = f"<rss><channel>{items}</channel></rss>".encode()
    monkeypatch.setattr(feeds, "urlopen", lambda *a, **kw: BytesIO(xml))


def test_identity_and_repeated_items(monkeypatch):
    service.subscribe(URL)
    set_feed(monkeypatch, ["<guid>  a  </guid>", "<guid> </guid>", ""])
    assert [e["episode_key"] for e in service.list_episodes(1)] == [
        "guid:a", f"url:{AUDIO}", f"url:{AUDIO}",
    ]
    service.save_progress(1, "guid:a", 9.5)
    app = AppTest.from_file(str(APP)).run()
    app.button(key="episodes_1").click().run()
    players = app.get("bidi_component")
    assert not app.exception
    assert len({p.proto.id for p in players}) == 3
    assert [json.loads(p.proto.json)["start"] for p in players] == [9.5, 0, 0]


def test_upgrade_preserves_subscriptions():
    database.DB_PATH.parent.mkdir()
    with sqlite3.connect(database.DB_PATH) as db:
        db.execute("""CREATE TABLE subscriptions (
            id INTEGER PRIMARY KEY, feed_url TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL, cover_url TEXT, description TEXT)""")
        db.execute("INSERT INTO subscriptions VALUES (7, ?, 'Demo', NULL, NULL)", (URL,))
    assert service.list_subscriptions()[0]["feed_url"] == URL
    assert service.load_progress(7, "guid:a") == 0
    service.save_progress(7, "guid:a", 1.25)
    assert service.load_progress(7, "guid:a") == 1.25


def test_last_save_survives_new_connections_and_completion_is_scoped():
    service.subscribe(URL)
    service.subscribe(URL + "/other")
    service.save_progress(1, "guid:a", 15.6)
    service.save_progress(1, "guid:b", 20)
    service.save_progress(2, "guid:a", 30)
    service.save_progress(1, "guid:a", 2.75)
    assert service.load_progress(1, "guid:a") == 2.75
    service.clear_progress(1, "guid:a")
    assert service.load_progress(1, "guid:a") == 0
    assert service.load_progress(1, "guid:b") == 20
    assert service.load_progress(2, "guid:a") == 30


def test_cancel_confirm_and_resubscribe():
    service.subscribe(URL)
    service.subscribe(URL + "/other")
    service.save_progress(1, "guid:a", 10)
    service.save_progress(2, "guid:a", 20)
    app = AppTest.from_file(str(APP)).run()
    app.button(key="unsubscribe_1").click().run()
    app.button(key="cancel_1").click().run()
    assert service.load_progress(1, "guid:a") == 10
    app.button(key="unsubscribe_1").click().run()
    app.button(key="confirm_1").click().run()
    assert not app.exception
    assert service.load_progress(1, "guid:a") == 0
    assert service.load_progress(2, "guid:a") == 20
    service.subscribe(URL)
    new_id = next(p["id"] for p in service.list_subscriptions() if p["feed_url"] == URL)
    assert service.load_progress(new_id, "guid:a") == 0


@pytest.mark.parametrize("seconds", [-1, float("nan"), float("inf"), None, True, "1"])
def test_invalid_position_does_not_overwrite_progress(seconds):
    service.subscribe(URL)
    service.save_progress(1, "guid:a", 4)
    with pytest.raises(service.ProgressError):
        service.save_progress(1, "guid:a", seconds)
    assert service.load_progress(1, "guid:a") == 4


@pytest.mark.parametrize("operation,event", [
    ("load", None), ("save", {"seconds": 10}), ("clear", {"ended": True}),
])
def test_storage_failure_is_local_to_player(monkeypatch, operation, event):
    service.subscribe(URL)
    set_feed(monkeypatch, ["<guid>a</guid>", "<guid>b</guid>"])
    service.save_progress(1, "guid:a", 5)
    service.save_progress(1, "guid:b", 7)
    original = getattr(database, operation + "_progress")

    def fail_first(podcast_id, key, *args):
        if key == "guid:a":
            raise sqlite3.OperationalError("locked")
        return original(podcast_id, key, *args)

    starts = []

    def player(*, data, **kwargs):
        starts.append(data["start"])
        return SimpleNamespace(progress=event if len(starts) == 1 else None)

    monkeypatch.setattr(database, operation + "_progress", fail_first)
    monkeypatch.setattr(st.components.v2, "component", lambda *a, **kw: player)
    app = AppTest.from_file(str(APP)).run()
    app.button(key="episodes_1").click().run()
    assert not app.exception
    assert starts == [0 if operation == "load" else 5, 7]
    assert [e.value for e in app.error] == [f"Could not {operation} playback progress"]
