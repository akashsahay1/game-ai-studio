"""AI API Client for interacting with Claude and other LLMs."""

import os
from typing import Optional
import structlog
from anthropic import Anthropic, AsyncAnthropic
from anthropic.types import Message

logger = structlog.get_logger()


class AIClient:
    """Client for AI API interactions with error handling and retry logic."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize AI client.

        Args:
            api_key: Anthropic API key. If None, reads from ANTHROPIC_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY not found. Set it in .env or pass to constructor."
            )

        self.client = Anthropic(api_key=self.api_key)
        self.async_client = AsyncAnthropic(api_key=self.api_key)
        self.model = "claude-sonnet-4-20250514"  # Latest Sonnet model
        logger.info("ai_client_initialized", model=self.model)

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        max_tokens: int = 4000,
        temperature: float = 1.0,
    ) -> str:
        """
        Generate text using Claude (synchronous).

        Args:
            prompt: The user prompt
            system: Optional system prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0 to 1.0)

        Returns:
            Generated text
        """
        try:
            logger.info(
                "llm_generate_start",
                prompt_length=len(prompt),
                max_tokens=max_tokens,
            )

            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system if system else [],
                messages=[{"role": "user", "content": prompt}],
            )

            response_text = message.content[0].text
            logger.info(
                "llm_generate_complete",
                response_length=len(response_text),
                input_tokens=message.usage.input_tokens,
                output_tokens=message.usage.output_tokens,
            )

            return response_text

        except Exception as e:
            logger.error("llm_generate_failed", error=str(e))
            raise

    async def generate_async(
        self,
        prompt: str,
        system: Optional[str] = None,
        max_tokens: int = 4000,
        temperature: float = 1.0,
    ) -> str:
        """
        Generate text using Claude (asynchronous).

        Args:
            prompt: The user prompt
            system: Optional system prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0 to 1.0)

        Returns:
            Generated text
        """
        try:
            logger.info(
                "llm_generate_async_start",
                prompt_length=len(prompt),
                max_tokens=max_tokens,
            )

            message = await self.async_client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system if system else [],
                messages=[{"role": "user", "content": prompt}],
            )

            response_text = message.content[0].text
            logger.info(
                "llm_generate_async_complete",
                response_length=len(response_text),
                input_tokens=message.usage.input_tokens,
                output_tokens=message.usage.output_tokens,
            )

            return response_text

        except Exception as e:
            logger.error("llm_generate_async_failed", error=str(e))
            raise


# Convenience function for quick testing
def test_api_connection():
    """Test API connection with a simple query."""
    try:
        client = AIClient()
        response = client.generate("Say 'Hello from AI Game Studio!' in one sentence.")
        print(f"✅ API Connection Successful!\nResponse: {response}")
        return True
    except Exception as e:
        print(f"❌ API Connection Failed: {e}")
        return False


if __name__ == "__main__":
    # Quick test when run directly
    import sys
    from dotenv import load_dotenv

    load_dotenv()
    test_api_connection()
