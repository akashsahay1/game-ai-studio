"""
Main Orchestrator for AI Game Studio.

Coordinates all AI agents to generate a complete game from user description.
"""

import os
import sys
import asyncio
from pathlib import Path
from typing import Optional
import structlog
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.game_definition import GameDefinition
from config.local_ai_client import LocalAIClient as AIClient

logger = structlog.get_logger()


class GameOrchestrator:
    """Orchestrates AI agents to generate a complete game."""

    def __init__(self, api_key: Optional[str] = None, output_dir: str = "generated_games"):
        """
        Initialize the orchestrator.

        Args:
            api_key: Anthropic API key (optional, reads from env if not provided)
            output_dir: Directory to save generated games
        """
        load_dotenv()
        self.ai_client = AIClient(api_key=api_key)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        logger.info(
            "orchestrator_initialized",
            output_dir=str(self.output_dir),
        )

    def generate_game(self, game_yaml_path: str) -> Path:
        """
        Generate a complete game from YAML definition.

        Args:
            game_yaml_path: Path to game definition YAML file

        Returns:
            Path to generated game directory
        """
        logger.info("game_generation_start", yaml_path=game_yaml_path)

        # Step 1: Load and validate game definition
        game_def = GameDefinition.from_yaml(game_yaml_path)
        logger.info("game_definition_loaded", game=str(game_def))

        # Step 2: Create output directory for this game
        game_output_dir = self.output_dir / game_def.game_title.replace(" ", "_")
        game_output_dir.mkdir(exist_ok=True)

        # Step 3: Run generation pipeline
        logger.info("starting_agent_pipeline")

        # Phase 1: Story Design (Week 3-4 implementation)
        # story_data = self.run_story_agent(game_def)

        # Phase 2: Art Generation (Week 3-4 implementation)
        # art_assets = self.run_art_agent(game_def, story_data)

        # Phase 3: Code Generation (Week 3-4 implementation)
        # game_code = self.run_code_agent(game_def, story_data)

        # Phase 4: Assembly (Week 5-6 implementation)
        # self.assemble_game(game_output_dir, story_data, art_assets, game_code)

        logger.info("game_generation_complete", output=str(game_output_dir))

        # For now, just create a placeholder file
        placeholder_file = game_output_dir / "README.txt"
        placeholder_file.write_text(
            f"Game: {game_def.game_title}\n"
            f"Genre: {game_def.genre}\n"
            f"\nGeneration pipeline will be implemented in Week 3-4.\n"
            f"Story Agent, Art Agent, and Code Agent coming soon!\n"
        )

        return game_output_dir

    def run_story_agent(self, game_def: GameDefinition):
        """Run Story Designer Agent."""
        logger.info("story_agent_start")
        from agents.story_designer import StoryDesignerAgent
        agent = StoryDesignerAgent(model="llama3.1:8b")
        story_data = agent.generate_story(game_def)
        return story_data

    def run_art_agent(self, game_def: GameDefinition, story_data):
        """Run 2D Artist Agent."""
        logger.info("art_agent_start")
        try:
            from agents.artist_2d import Artist2DAgent
            agent = Artist2DAgent()
            art_assets = agent.generate_assets(game_def, story_data)
            return art_assets
        except Exception as e:
            logger.warning("art_agent_skipped", error=str(e))
            return {}

    def run_code_agent(self, game_def: GameDefinition, story_data):
        """Run Code Generator Agent."""
        logger.info("code_agent_start")
        from agents.code_generator import CodeGeneratorAgent
        agent = CodeGeneratorAgent(model="llama3.1:8b")
        game_code = agent.generate_code(story_data, game_def)
        return game_code

    def assemble_game(self, output_dir, game_def, story_data, game_code, art_assets):
        """Assemble all generated parts into playable game."""
        logger.info("game_assembly_start", output=str(output_dir))
        import json

        # Save story data
        story_file = output_dir / "story.json"
        if hasattr(story_data, "model_dump"):
            story_file.write_text(json.dumps(story_data.model_dump(), indent=2))
        elif hasattr(story_data, "to_dict"):
            story_file.write_text(json.dumps(story_data.to_dict(), indent=2))

        # Save game code
        if game_code:
            if hasattr(game_code, "main_script"):
                code_file = output_dir / "main.py"
                code_file.write_text(game_code.main_script)
            elif isinstance(game_code, dict) and "main_script" in game_code:
                code_file = output_dir / "main.py"
                code_file.write_text(game_code["main_script"])

        # Create launch script
        launch_script = output_dir / "play.bat"
        launch_script.write_text(f"@echo off
echo Launching {game_def.game_title}...
python main.py
pause")

        # Create README
        readme = output_dir / "README.md"
        readme.write_text(
            f"# {game_def.game_title}

"
            f"**Genre:** {game_def.genre}

"
            f"**Story:** {game_def.story_summary}

"
            f"## How to Play
"
            f"Run 'play.bat' or 'python main.py'
"
        )
        logger.info("game_assembled", output=str(output_dir))


def main():
    """CLI entry point for AI Game Studio."""
    import argparse

    parser = argparse.ArgumentParser(description="AI Game Studio - Generate games from descriptions")
    parser.add_argument("game_yaml", help="Path to game definition YAML file")
    parser.add_argument("--output-dir", default="generated_games", help="Output directory")
    parser.add_argument("--api-key", help="Anthropic API key (or set ANTHROPIC_API_KEY env var)")

    args = parser.parse_args()

    # Configure logging
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging_level=os.getenv("LOG_LEVEL", "INFO").upper()
        ),
    )

    # Create orchestrator and generate game
    orchestrator = GameOrchestrator(api_key=args.api_key, output_dir=args.output_dir)

    try:
        output_path = orchestrator.generate_game(args.game_yaml)
        print(f"\n✅ Game generation initiated!")
        print(f"📁 Output directory: {output_path}")
        print(f"\n(Full pipeline will be implemented in Week 3-6)")
    except Exception as e:
        logger.error("game_generation_failed", error=str(e))
        print(f"\n❌ Generation failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
