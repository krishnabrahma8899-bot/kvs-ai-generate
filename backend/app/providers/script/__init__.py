"""Script provider chuno: .env mein SCRIPT_PROVIDER=claude ya mock.
Claude ki key na ho to mock chalega, taaki app bina key ke bhi test ho sake."""
from app.core.config import get_settings
from app.providers.script.base import ScriptProvider
from app.providers.script.claude import ClaudeScriptProvider
from app.providers.script.mock import MockScriptProvider


def get_script_provider() -> ScriptProvider:
    settings = get_settings()
    if settings.script_provider == "claude" and settings.anthropic_api_key:
        return ClaudeScriptProvider(settings.anthropic_api_key, settings.claude_model)
    return MockScriptProvider()
