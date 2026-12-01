from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.postyard import Client, picked

FIELDS = ("id", "address", "display_name", "aliases", "status", "unread_count")


class ListMailboxesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        with Client(self.runtime.credentials) as client:
            mailboxes = client.get("/v1/mailboxes")["data"]
        yield self.create_json_message({"mailboxes": [picked(mailbox, FIELDS) for mailbox in mailboxes]})
