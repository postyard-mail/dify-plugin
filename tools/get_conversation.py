from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.postyard import MESSAGE_FIELDS, UNTRUSTED, Client, body_of, checked_id, picked

# Each body is one more request.
MAX_BODIES = 10


class GetConversationTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        conversation_id = checked_id("conversation_id", tool_parameters.get("conversation_id"))
        with Client(self.runtime.credentials) as client:
            page = client.get(f"/v1/conversations/{conversation_id}")
            messages = [picked(message, MESSAGE_FIELDS) for message in page["messages"]]
            for message in messages[-MAX_BODIES:]:
                detail = client.get(f"/v1/messages/{checked_id('message_id', message['id'])}")
                message |= body_of(detail)
                message["attachments"] = [
                    picked(attachment, ("name", "content_type", "size")) for attachment in detail["attachments"]
                ]
        yield self.create_json_message({"note": UNTRUSTED, "conversation": page["conversation"], "messages": messages})
