from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.postyard import Client, checked_id, flag


class MarkHandledTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        message_id = checked_id("message_id", tool_parameters.get("message_id"))
        handled = flag(tool_parameters, "handled", default=True)
        with Client(self.runtime.credentials) as client:
            client.post(f"/v1/messages/{message_id}/handled", {"handled": handled})
        yield self.create_json_message({"message_id": message_id, "handled": handled})
