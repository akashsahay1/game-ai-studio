"""Code Generator Agent - Generates game code using templates and AI."""

import json
import sys
from pathlib import Path
from typing import Optional, Dict, List, Tuple
import structlog

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.local_ai_client import LocalAIClient
from config.game_definition import GameDefinition
from agents.story_models import StoryData
from agents.code_templates import get_platformer_template

logger = structlog.get_logger()


class CodeGeneratorAgent:
    """AI agent that generates game code."""

    def __init__(self, ai_client: Optional[LocalAIClient] = None, model: str = None):
        """
        Initialize Code Generator Agent.

        Args:
            ai_client: AI client instance. If None, creates new one with auto-selected model.
            model: Optional model name override (e.g., "codellama:70b"). If None, auto-selects based on hardware.
        """
        if ai_client:
            self.ai_client = ai_client
        else:
            # Auto-select best model based on hardware if not specified
            if model is None:
                from config.model_selector import get_recommended_models
                recommended = get_recommended_models()
                model = recommended["code"]
                logger.info("auto_selected_model", model=model, quality=recommended["quality"])

            self.ai_client = LocalAIClient(model=model)

        logger.info("code_generator_agent_initialized", model=self.ai_client.model)

    def generate_code(
        self,
        game_def: GameDefinition,
        story_data: StoryData,
        output_dir: Path,
    ) -> Path:
        """
        Generate complete game code.

        Args:
            game_def: Game definition
            story_data: Generated story
            output_dir: Where to save code

        Returns:
            Path to main game file
        """
        logger.info("code_generation_start", game=game_def.game_title)
        output_dir.mkdir(parents=True, exist_ok=True)

        if game_def.is_2d_game():
            code = self._generate_2d_platformer_code(game_def, story_data)
        elif game_def.is_3d_game():
            # TODO: Phase 3 - 3D game code generation
            logger.error("3d_code_generation_not_implemented")
            raise NotImplementedError("3D game code generation coming in Phase 3")
        else:
            logger.error("unknown_game_type", genre=game_def.genre)
            raise ValueError(f"Unsupported genre: {game_def.genre}")

        # Save code
        main_file = output_dir / "main.py"
        main_file.write_text(code)
        logger.info("code_generated", path=str(main_file), size=len(code))

        # Create requirements.txt for the game
        requirements = output_dir / "requirements.txt"
        requirements.write_text("pygame>=2.5.0\n")

        return main_file

    def _generate_2d_platformer_code(
        self, game_def: GameDefinition, story_data: StoryData
    ) -> str:
        """Generate code for 2D platformer."""
        logger.info("generating_2d_platformer")

        # Use AI to design level layout
        level_design = self._design_level_layout(game_def, story_data)

        # Fill template with designed layout
        code = get_platformer_template(
            game_title=game_def.game_title,
            genre=game_def.genre,
            story_summary=story_data.setup,  # Use story setup as summary
            platforms=level_design["platforms"],
            coins=level_design["coins"],
            goal_pos=level_design["goal"],
        )

        return code

    def _design_level_layout(
        self, game_def: GameDefinition, story_data: StoryData
    ) -> Dict:
        """Use AI to design interesting level layout."""
        prompt = f"""You are a game level designer. Design a fun 2D platformer level layout.

**Game:** {game_def.game_title}
**Difficulty:** {game_def.difficulty}
**Target Duration:** {game_def.target_duration}
**Story Context:** {story_data.setup}

**Screen Dimensions:** 800x600 pixels
**Player Start:** (100, 100)

**Design Requirements:**
- Create {self._get_platform_count(game_def.difficulty)} platforms (in addition to ground)
- Place {self._get_coin_count(game_def.difficulty)} coins to collect
- Make level progressively harder (higher, more challenging jumps)
- Platforms should be positioned so player can jump between them (max jump: ~150 pixels vertical, ~200 horizontal)
- Keep all objects on screen (x: 0-800, y: 0-600)
- Place goal at the end (highest/furthest platform)

**Output Format (JSON only, no explanation):**
{{
  "platforms": [
    [x, y, width, height],
    [x, y, width, height],
    ...
  ],
  "coins": [
    [x, y],
    [x, y],
    ...
  ],
  "goal": [x, y]
}}

Platform notes:
- Typical platform: width=100-200, height=20
- Y=0 is top of screen, Y=600 is bottom
- Ground is at Y=550, full width

Design the level now:"""

        response = self.ai_client.generate(
            prompt=prompt,
            system="You are a professional game level designer. Output only valid JSON.",
            max_tokens=2000,
            temperature=0.7,
        )

        # Parse response
        layout = self._extract_json(response)

        # Validate and clamp values
        layout = self._validate_layout(layout)

        logger.info(
            "level_designed",
            platforms=len(layout["platforms"]),
            coins=len(layout["coins"]),
        )

        return layout

    def _get_platform_count(self, difficulty: str) -> int:
        """Get number of platforms based on difficulty."""
        counts = {"easy": 5, "medium": 8, "hard": 12}
        return counts.get(difficulty.lower(), 8)

    def _get_coin_count(self, difficulty: str) -> int:
        """Get number of coins based on difficulty."""
        counts = {"easy": 5, "medium": 8, "hard": 10}
        return counts.get(difficulty.lower(), 8)

    def _extract_json(self, response: str) -> dict:
        """Extract JSON from LLM response."""
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        response = response.strip()
        return json.loads(response)

    def _validate_layout(self, layout: Dict) -> Dict:
        """Validate and clamp layout values to screen bounds."""
        # Validate platforms
        validated_platforms = []
        for plat in layout.get("platforms", []):
            x, y, w, h = plat
            # Clamp to screen
            x = max(0, min(x, 800 - w))
            y = max(0, min(y, 600 - h))
            w = max(50, min(w, 300))  # Reasonable width
            h = max(15, min(h, 30))  # Reasonable height
            validated_platforms.append([int(x), int(y), int(w), int(h)])

        # Validate coins
        validated_coins = []
        for coin in layout.get("coins", []):
            x, y = coin
            x = max(0, min(x, 800 - 24))  # Coin is 24x24
            y = max(0, min(y, 600 - 24))
            validated_coins.append([int(x), int(y)])

        # Validate goal
        goal = layout.get("goal", [700, 200])
        goal_x = max(0, min(goal[0], 800 - 32))  # Goal is 32x32
        goal_y = max(0, min(goal[1], 600 - 32))

        return {
            "platforms": validated_platforms,
            "coins": validated_coins,
            "goal": [int(goal_x), int(goal_y)],
        }


# CLI for testing
if __name__ == "__main__":
    import argparse
    from dotenv import load_dotenv

    load_dotenv()

    parser = argparse.ArgumentParser(description="Test Code Generator Agent")
    parser.add_argument("game_yaml", help="Path to game definition YAML")
    parser.add_argument("story_json", help="Path to story JSON")
    parser.add_argument("--output-dir", default="test_code", help="Output directory")

    args = parser.parse_args()

    # Load inputs
    game_def = GameDefinition.from_yaml(args.game_yaml)
    with open(args.story_json) as f:
        story_data = StoryData(**json.load(f))

    print(f"💻 Generating code for: {game_def.game_title}")
    print(f"Genre: {game_def.genre}\n")

    # Generate code
    agent = CodeGeneratorAgent()
    output_path = Path(args.output_dir)
    main_file = agent.generate_code(game_def, story_data, output_path)

    print("=" * 60)
    print(f"✅ Code generated!")
    print(f"📄 Main file: {main_file}")
    print(f"📦 Output directory: {output_path}")
    print("\nTo run the game:")
    print(f"  cd {output_path}")
    print("  pip install pygame")
    print("  python main.py")
