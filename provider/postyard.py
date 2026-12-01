from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from utils.postyard import Client, PostyardError


class PostyardProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            with Client(credentials) as client:
                scopes = client.get("/v1/me").get("scopes") or []
        except PostyardError as error:
            raise ToolProviderCredentialValidationError(str(error)) from None
        missing = [scope for scope in ("mail.read", "mail.draft") if scope not in scopes]
        if missing:
            raise ToolProviderCredentialValidationError(
                f"This API key lacks {' and '.join(missing)}. Use one with the Read and draft preset."
            )
