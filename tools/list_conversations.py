from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.postyard import Client, checked_id, flag, optional


class ListConversationsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        mailbox_id = optional(tool_parameters, "mailbox_id")
        query = {
            "mailbox_id": None if mailbox_id is None else checked_id("mailbox_id", mailbox_id),
            "folder": optional(tool_parameters, "folder"),
            "q": optional(tool_parameters, "query"),
            "unread_only": flag(tool_parameters, "unread_only"),
            "include_handled": flag(tool_parameters, "include_handled"),
            "since": optional(tool_parameters, "since"),
            "limit": max(1, min(int(optional(tool_parameters, "limit") or 25), 100)),
            "cursor": optional(tool_parameters, "cursor"),
        }
        with Client(self.runtime.credentials) as client:
            page = client.get("/v1/conversations", query)
        yield self.create_json_message({"conversations": page["items"], "next_cursor": page.get("next_cursor")})
