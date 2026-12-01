from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.postyard import Client, checked_id, drafted, flag


class CreateReplyDraftTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        message_id = checked_id("message_id", tool_parameters.get("message_id"))
        body = {"text": str(tool_parameters.get("text") or ""), "reply_all": flag(tool_parameters, "reply_all")}
        with Client(self.runtime.credentials) as client:
            draft = client.post(f"/v1/messages/{message_id}/reply-drafts", body)
        yield self.create_json_message(drafted(draft))
