from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.postyard import Client, checked_id, optional


class SendDraftTool(Tool):
    """Only drafts are sent: a draft is sent once at most, also when Dify runs the node again."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        draft_id = checked_id("draft_id", tool_parameters.get("draft_id"))
        key = optional(tool_parameters, "idempotency_key")
        with Client(self.runtime.credentials) as client:
            send = client.send(f"/v1/drafts/{draft_id}/send", None if key is None else str(key))
        yield self.create_json_message({"sent": True, "send": send})
