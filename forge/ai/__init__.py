"""
The AI brain — the one salvaged, genuinely-useful piece of the old project.

Two interchangeable text generators:
    LocalAIClient   free, offline, via Ollama (forge.ai.local_client)
    AIClient        Claude via the Anthropic API (forge.ai.anthropic_client)

Later phases use these for mature lore, branching dialogue, and puzzle design tied
to a level. Imports are lazy so importing this package never forces `ollama` or
`anthropic` to be installed.
"""

__all__ = ["LocalAIClient", "AIClient"]


def __getattr__(name: str):
    if name == "LocalAIClient":
        from forge.ai.local_client import LocalAIClient

        return LocalAIClient
    if name == "AIClient":
        from forge.ai.anthropic_client import AIClient

        return AIClient
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
