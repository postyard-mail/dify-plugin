from __future__ import annotations

import re
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import yaml
from dify_plugin.config.config import DifyPluginEnv
from dify_plugin.core.plugin_registration import PluginRegistration
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

ROOT = Path(__file__).parent.parent
sys.path[:0] = [str(ROOT), str(Path(__file__).parent)]

from mock_postyard import CONVERSATION, DRAFT, DRAFT_KEY, MAILBOX, MESSAGE, SEND_KEY, MockPostyard  # noqa: E402

import utils.postyard as api  # noqa: E402


@pytest.fixture
def mock(monkeypatch: pytest.MonkeyPatch) -> Iterator[MockPostyard]:
    server = MockPostyard()
    monkeypatch.setattr(api, "BASE_URL", server.url)
    monkeypatch.chdir(ROOT)
    yield server
    server.close()


@pytest.fixture
def plugin(monkeypatch: pytest.MonkeyPatch) -> PluginRegistration:
    """Loaded by Dify's own SDK, which checks every YAML file against its schema."""
    monkeypatch.chdir(ROOT)
    return PluginRegistration(DifyPluginEnv())


def run(plugin: PluginRegistration, tool: str, parameters: dict[str, Any], key: str = DRAFT_KEY) -> Any:
    _, _, tools = plugin.tools_mapping["postyard"]
    messages = list(tools[tool][1].from_credentials({"api_key": key}).invoke(parameters))
    assert len(messages) == 1
    return messages[0].message.json_object


def test_loads_in_dify(plugin: PluginRegistration) -> None:
    _, _, tools = plugin.tools_mapping["postyard"]
    assert sorted(tools) == sorted(path.stem for path in (ROOT / "tools").glob("*.yaml"))
    manifest = yaml.safe_load((ROOT / "manifest.yaml").read_text())
    assert (ROOT / manifest["privacy"]).is_file()
    assert (ROOT / "_assets" / manifest["icon"]).is_file()
    # A host chosen by a user or a model would be a sensitive capability.
    parameters = [p.name for configuration, _ in tools.values() for p in configuration.parameters]
    assert not [name for name in parameters if "url" in name or "host" in name]


def test_validates_the_key(plugin: PluginRegistration, mock: MockPostyard) -> None:
    provider = plugin.tools_mapping["postyard"][1]()
    provider.validate_credentials({"api_key": DRAFT_KEY})
    for key in ("", "sk-other-service", "py_live_wrong", "py_live_usage"):
        with pytest.raises(ToolProviderCredentialValidationError) as error:
            provider.validate_credentials({"api_key": key})
        assert not key or key not in str(error.value)
    # A key of another service never left the plugin.
    assert all("sk-other" not in headers["authorization"] for _, _, _, headers, _ in mock.requests)


def test_reads_and_drafts_with_a_draft_key(plugin: PluginRegistration, mock: MockPostyard) -> None:
    assert run(plugin, "list_mailboxes", {})["mailboxes"][0]["id"] == MAILBOX
    page = run(plugin, "list_conversations", {"mailbox_id": MAILBOX, "query": "", "unread_only": True, "limit": 500})
    assert page["conversations"][0]["id"] == CONVERSATION
    query = mock.requests[-1][2]
    assert query["unread_only"] == ["true"] and query["limit"] == ["100"] and "q" not in query
    read = run(plugin, "get_conversation", {"conversation_id": CONVERSATION})
    assert read["messages"][0]["text"] == "Where is it?" and "untrusted" in read["note"]
    draft = run(
        plugin,
        "create_draft",
        {"mailbox_id": MAILBOX, "to": "a@example.org, b@example.org", "subject": "Hi", "text": "Hello"},
    )
    assert draft["sent"] is False and mock.requests[-1][4]["to"] == ["a@example.org", "b@example.org"]
    assert run(plugin, "create_reply_draft", {"message_id": MESSAGE, "text": "Soon"})["draft"]["id"] == DRAFT
    assert run(plugin, "mark_handled", {"message_id": MESSAGE})["handled"] is True
    assert mock.sent == 0


def test_a_draft_key_cannot_send(plugin: PluginRegistration, mock: MockPostyard) -> None:
    with pytest.raises(api.PostyardError, match=r"mail\.send") as error:
        run(plugin, "send_draft", {"draft_id": DRAFT})
    assert error.value.code == "missing_scope" and mock.sent == 0
    assert DRAFT_KEY not in str(error.value)


def test_a_retried_send_never_sends_twice(plugin: PluginRegistration, mock: MockPostyard) -> None:
    mock.failures = [(503, "unavailable", {"retry-after": "0"})]
    assert run(plugin, "send_draft", {"draft_id": DRAFT}, SEND_KEY)["sent"] is True
    keys = [headers["idempotency-key"] for _, path, _, headers, _ in mock.requests if path.endswith("/send")]
    assert len(keys) == 2 and len(set(keys)) == 1 and mock.sent == 1
    # The key of an attempt repeats its result; a new run of the node is refused.
    assert run(plugin, "send_draft", {"draft_id": DRAFT, "idempotency_key": keys[0]}, SEND_KEY)["sent"] is True
    with pytest.raises(api.PostyardError, match="already_sent"):
        run(plugin, "send_draft", {"draft_id": DRAFT}, SEND_KEY)
    assert mock.sent == 1


def test_an_unknown_send_names_its_key(plugin: PluginRegistration, mock: MockPostyard) -> None:
    mock.failures = [(502, "upstream_error", {})]
    with pytest.raises(api.PostyardError, match="may have happened") as error:
        run(plugin, "send_draft", {"draft_id": DRAFT}, SEND_KEY)
    key = re.search(r"dify-\S+?(?= \[|$)", str(error.value))
    assert key and key[0] == mock.requests[-1][3]["idempotency-key"]


def test_ids_cannot_change_the_path(plugin: PluginRegistration, mock: MockPostyard) -> None:
    for value in ("../me", "", None, f"{MESSAGE}/handled"):
        with pytest.raises(api.PostyardError, match="must be an ID"):
            run(plugin, "create_reply_draft", {"message_id": value, "text": "x"})
    assert mock.requests == []


def test_drafts_are_not_repeated_after_a_503(plugin: PluginRegistration, mock: MockPostyard) -> None:
    mock.failures = [(503, "unavailable", {"retry-after": "0"})]
    with pytest.raises(api.PostyardError, match="unavailable"):
        run(plugin, "create_reply_draft", {"message_id": MESSAGE, "text": "Soon"})
    assert len(mock.requests) == 1
