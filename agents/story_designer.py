"""Story Designer Agent - Generates game narratives using AI."""

import json
import sys
from pathlib import Path
from typing import Optional
import structlog

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.local_ai_client import LocalAIClient
from config.game_definition import GameDefinition
from agents.story_models import StoryData

logger = structlog.get_logger()


class StoryDesignerAgent:
    """AI agent that designs game narratives."""

    def __init__(self, ai_client: Optional[LocalAIClient] = None, model: str = None):
        """
        Initialize Story Designer Agent.

        Args:
            ai_client: AI client instance. If None, creates new one with auto-selected model.
            model: Optional model name override (e.g., "llama3.1:70b"). If None, auto-selects based on hardware.
        """
        if ai_client:
            self.ai_client = ai_client
        else:
            # Auto-select best model based on hardware if not specified
            if model is None:
                from config.model_selector import get_recommended_models
                recommended = get_recommended_models()
                model = recommended["story"]
                logger.info("auto_selected_model", model=model, quality=recommended["quality"])

            self.ai_client = LocalAIClient(model=model)

        logger.info("story_designer_agent_initialized", model=self.ai_client.model)

    def generate_story(self, game_def: GameDefinition) -> StoryData:
        """
        Generate complete game story from game definition.

        Args:
            game_def: Game definition with user requirements

        Returns:
            Complete story structure
        """
        logger.info("story_generation_start", game_title=game_def.game_title)

        # Build sophisticated prompt
        prompt = self._build_story_prompt(game_def)

        # Call LLM
        response = self.ai_client.generate(
            prompt=prompt,
            system="You are a game narrative designer. Output only valid JSON, no markdown, no extra text.",
            num_predict=1500,
            temperature=0.7,
        )

        # Parse JSON response with fallback
        try:
            story_json = self._extract_json(response)
            story_data = StoryData(**story_json)
            logger.info("story_generation_complete", characters=len(story_data.characters))
            return story_data
        except Exception as e:
            logger.warning("story_parsing_failed_using_fallback", error=str(e))
            print(f"[WARN] Story JSON parse failed ({e}), using fallback story")
            return self._create_fallback_story(game_def)

    def _build_story_prompt(self, game_def: GameDefinition) -> str:
        """Build prompt for story generation with a compact JSON schema."""
        prompt = f"""Create a game story for "{game_def.game_title}" ({game_def.genre}).

Story concept: {game_def.story_summary[:500]}

Output ONLY this JSON (no markdown, no explanation):
{{
  "title": "{game_def.game_title}",
  "genre": "{game_def.genre}",
  "theme": "central theme in one sentence",
  "setup": "opening situation in 1-2 sentences",
  "inciting_incident": "event that starts the story",
  "rising_action": "building tension",
  "climax": "peak moment",
  "resolution": "how it ends",
  "twist": null,
  "characters": [
    {{"name": "Hero Name", "role": "protagonist", "description": "brief description", "motivation": "what drives them"}}
  ],
  "story_beats": [
    {{"location": "Area 1", "event": "what happens", "emotional_tone": "mood"}},
    {{"location": "Area 2", "event": "what happens", "emotional_tone": "mood"}},
    {{"location": "Final Area", "event": "what happens", "emotional_tone": "mood"}}
  ],
  "target_duration": "{game_def.target_duration}"
}}"""
        return prompt

    def _format_gameplay_elements(self, elements: list) -> str:
        """Format gameplay elements for prompt."""
        lines = []
        for elem in elements:
            for key, value in elem.items():
                if isinstance(value, dict):
                    lines.append(f"- {key.title()}:")
                    for k, v in value.items():
                        lines.append(f"  - {k}: {v}")
                else:
                    lines.append(f"- {key}: {value}")
        return "\n".join(lines) if lines else "No specific gameplay elements"

    def _extract_json(self, response: str) -> dict:
        """Extract JSON from LLM response, handling markdown and extra text."""
        response = response.strip()

        # Strip markdown code fences
        for fence in ("```json", "```"):
            if response.startswith(fence):
                response = response[len(fence):]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()

        # Try direct parse first
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass

        # Find the first { and last } and try to parse that block
        start = response.find("{")
        end = response.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(response[start:end + 1])
            except json.JSONDecodeError:
                pass

        raise ValueError("No valid JSON found in response")

    def _create_fallback_story(self, game_def: GameDefinition) -> "StoryData":
        """Create a minimal valid story from the game definition when AI parsing fails."""
        from agents.story_models import Character, StoryBeat
        return StoryData(
            title=game_def.game_title,
            genre=game_def.genre,
            theme="A journey of discovery and survival",
            setup=game_def.story_summary[:200] if game_def.story_summary else "The adventure begins.",
            inciting_incident="A mysterious event sets the hero on their path.",
            rising_action="Challenges grow as the hero pushes deeper into the unknown.",
            climax="A final confrontation that tests everything the hero has learned.",
            resolution="The hero emerges victorious, forever changed by the journey.",
            twist=None,
            characters=[
                Character(
                    name="The Hero",
                    role="protagonist",
                    description="A determined individual with the skills to survive",
                    motivation="Uncover the truth and complete the mission",
                )
            ],
            story_beats=[
                StoryBeat(location="Starting Area", event="The adventure begins", emotional_tone="curious"),
                StoryBeat(location="Mid Zone", event="Obstacles intensify", emotional_tone="tense"),
                StoryBeat(location="Final Area", event="The climax unfolds", emotional_tone="triumphant"),
            ],
            target_duration=game_def.target_duration,
        )


# CLI for testing
if __name__ == "__main__":
    import argparse
    from dotenv import load_dotenv

    load_dotenv()

    parser = argparse.ArgumentParser(description="Test Story Designer Agent")
    parser.add_argument("game_yaml", help="Path to game definition YAML")
    parser.add_argument("--output", help="Output JSON file (optional)")

    args = parser.parse_args()

    # Load game definition
    game_def = GameDefinition.from_yaml(args.game_yaml)
    print(f"📖 Generating story for: {game_def.game_title}")
    print(f"Genre: {game_def.genre}\n")

    # Generate story
    agent = StoryDesignerAgent()
    story = agent.generate_story(game_def)

    # Display results
    print("=" * 60)
    print(story.to_text_summary())
    print("=" * 60)

    # Save if requested
    if args.output:
        with open(args.output, "w") as f:
            json.dump(story.model_dump(), f, indent=2)
        print(f"\n✅ Story saved to: {args.output}")

    print(f"\n✨ Story generation complete!")
    print(f"Characters: {len(story.characters)}")
    print(f"Story Beats: {len(story.story_beats)}")
    print(f"Dialogue Moments: {len(story.dialogue_moments)}")
    print(f"Cinematics: {len(story.cinematics)}")
