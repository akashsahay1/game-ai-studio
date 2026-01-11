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
            system="You are an expert game narrative designer and writer. You create engaging, emotionally resonant stories for video games. You always output valid JSON.",
            max_tokens=4000,
            temperature=0.8,  # Slightly higher for creativity
        )

        # Parse JSON response
        try:
            story_json = self._extract_json(response)
            story_data = StoryData(**story_json)
            logger.info(
                "story_generation_complete",
                characters=len(story_data.characters),
                beats=len(story_data.story_beats),
            )
            return story_data

        except Exception as e:
            logger.error("story_parsing_failed", error=str(e), response_preview=response[:200])
            raise ValueError(f"Failed to parse story response: {e}")

    def _build_story_prompt(self, game_def: GameDefinition) -> str:
        """Build detailed prompt for story generation."""

        # Determine story complexity based on duration
        if "10" in game_def.target_duration or "15" in game_def.target_duration:
            complexity = "simple and focused"
            beat_count = "3-5"
        elif "30" in game_def.target_duration:
            complexity = "moderately detailed"
            beat_count = "5-8"
        else:
            complexity = "detailed and layered"
            beat_count = "8-12"

        prompt = f"""Create a complete game story for: "{game_def.game_title}"

**Game Requirements:**
- Genre: {game_def.genre}
- Art Style: {game_def.art_style}
- Target Duration: {game_def.target_duration}
- Difficulty: {game_def.difficulty}
- Audio Mood: {game_def.audio_mood}

**User's Story Concept:**
{game_def.story_summary}

**Gameplay Elements:**
{self._format_gameplay_elements(game_def.gameplay_elements)}

**Your Task:**
Design a {complexity} game narrative that matches the user's vision. The story should:

1. **Match the Genre:** Fit the conventions of {game_def.genre}
2. **Match the Mood:** Align with the "{game_def.audio_mood}" tone
3. **Support Gameplay:** Story beats should occur at natural gameplay moments
4. **Be Engaging:** Create emotional investment in {game_def.target_duration} of gameplay
5. **Have Clear Arc:** Setup → Rising Action → Climax → Resolution

**Special Considerations:**
- This is a {game_def.difficulty} difficulty game, so the story should match (not too dark for easy, appropriately intense for hard)
- Target {beat_count} story beats across the gameplay duration
- If the user mentioned specific story elements (twist, mystery, etc.), incorporate them
- Keep character count appropriate for scope (1-3 for short games, more for longer)

**Output Format:**
Respond with ONLY a valid JSON object matching this structure (no markdown, no extra text):

{{
  "title": "{game_def.game_title}",
  "genre": "{game_def.genre}",
  "theme": "the central theme/message",
  "setup": "opening situation",
  "inciting_incident": "event that starts the main story",
  "rising_action": "building tension and challenges",
  "climax": "peak moment of the story",
  "resolution": "how it concludes",
  "twist": "plot twist if applicable, or null",
  "characters": [
    {{
      "name": "Character Name",
      "role": "protagonist/antagonist/mentor/etc",
      "description": "appearance and personality",
      "motivation": "what drives them",
      "arc": "character development (optional)"
    }}
  ],
  "story_beats": [
    {{
      "location": "Level/Area name",
      "event": "what happens",
      "emotional_tone": "mood",
      "gameplay_context": "related gameplay"
    }}
  ],
  "dialogue_moments": [
    {{
      "location": "where",
      "speaker": "who",
      "text": "the dialogue",
      "context": "stage direction"
    }}
  ],
  "cinematics": [
    {{
      "name": "Cinematic name",
      "timing": "start/mid/end",
      "duration": "30 seconds/1 minute/etc",
      "description": "what happens",
      "shots": ["shot 1", "shot 2", "shot 3"]
    }}
  ],
  "target_duration": "{game_def.target_duration}",
  "estimated_word_count": 100
}}

Generate the story now:"""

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
        """Extract JSON from LLM response, handling markdown code blocks."""
        # Remove markdown code blocks if present
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]  # Remove ```json
        if response.startswith("```"):
            response = response[3:]  # Remove ```
        if response.endswith("```"):
            response = response[:-3]  # Remove closing ```

        response = response.strip()

        # Parse JSON
        return json.loads(response)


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
