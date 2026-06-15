import logging
from typing import Optional

import anthropic

from config import config
from database.models import Message

logger = logging.getLogger(__name__)


class ClaudeService:
    """Wrapper around Anthropic API for chat completions."""

    def __init__(self):
        self.client = anthropic.AsyncAnthropic(api_key=config.ANTHROPIC_API_KEY)
        self.model = "claude-sonnet-4-6"

    async def get_response(
        self, user_message: str, history: list[Message]
    ) -> Optional[str]:
        messages = [
            {"role": msg.role, "content": msg.content}
            for msg in history
        ]
        messages.append({"role": "user", "content": user_message})

        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=config.SYSTEM_PROMPT,
                messages=messages,
            )
            return response.content[0].text
        except anthropic.APIConnectionError as e:
            logger.error("Connection error: %s", e)
        except anthropic.RateLimitError as e:
            logger.error("Rate limit error: %s", e)
        except anthropic.APIStatusError as e:
            logger.error("API status error %s: %s", e.status_code, e.message)
        except Exception as e:
            logger.error("Unexpected error calling Claude API: %s", e)

        return None
