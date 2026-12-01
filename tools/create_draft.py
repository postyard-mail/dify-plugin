from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.postyard import Client, addresses, checked_id, drafted


class CreateDraftTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        mailbox_id = checked_id("mailbox_id", tool_parameters.get("mailbox_id"))
        body = {
            "to": addresses(tool_parameters, "to"),
            "cc": addresses(tool_parameters, "cc"),
            "bcc": addresses(tool_parameters, "bcc"),
            "subject": str(tool_parameters.get("subject") or ""),
            "text": str(tool_parameters.get("text") or ""),
        }
        with Client(self.runtime.credentials) as client:
            draft = client.post(f"/v1/mailboxes/{mailbox_id}/drafts", body)
        yield self.create_json_message(drafted(draft))
