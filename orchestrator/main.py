"""
Main Orchestrator for AI Game Studio.

Coordinates all AI agents to generate a complete game from user description.
"""

import os
import sys
import json
from pathlib import Path
from typing import Optional
import structlog
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.game_definition import GameDefinition
from config.local_ai_client import LocalAIClient

logger = structlog.get_logger()


class GameOrchestrator:
    """Orchestrates AI agents to generate a complete game."""

    def __init__(self, output_dir: str = "generated_games", **kwargs):
        load_dotenv()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        logger.info("orchestrator_initialized", output_dir=str(self.output_dir))

    def generate_game(self, game_yaml_path: str) -> Path:
        """Generate a complete game from YAML definition."""
        logger.info("game_generation_start", yaml_path=game_yaml_path)

        game_def = GameDefinition.from_yaml(game_yaml_path)
        logger.info("game_definition_loaded", game=game_def.game_title)

        game_output_dir = self.output_dir / game_def.game_title.replace(" ", "_")
        game_output_dir.mkdir(exist_ok=True)

        print(f"\n[START] Generating game: {game_def.game_title}")
        print(f"[INFO] Genre: {game_def.genre}")
        print(f"[INFO] Output: {game_output_dir}\n")

        # Step 1: Story
        print("[STEP 1/3] Running Story Designer Agent...")
        story_data = self.run_story_agent(game_def)
        print("[OK] Story generated")

        # Step 2: Code
        print("[STEP 2/3] Running Code Generator Agent...")
        self.run_code_agent(game_def, story_data, game_output_dir)
        print("[OK] Game code generated")

        # Step 3: Art (best-effort, won't fail generation if it errors)
        print("[STEP 3/3] Running Art Agent...")
        art_assets = self.run_art_agent(game_def, story_data, game_output_dir)
        print("[OK] Art assets done")

        # Assemble
        self.assemble_game(game_output_dir, game_def, story_data, art_assets)
        print(f"\n[SUCCESS] Game assembled at: {game_output_dir}")

        return game_output_dir

    def run_story_agent(self, game_def: GameDefinition):
        """Run Story Designer Agent."""
        logger.info("story_agent_start")
        from agents.story_designer import StoryDesignerAgent
        agent = StoryDesignerAgent(model="llama3.1:8b")
        return agent.generate_story(game_def)

    def run_art_agent(self, game_def: GameDefinition, story_data, output_dir: Path):
        """Run 2D Artist Agent (best-effort)."""
        logger.info("art_agent_start")
        try:
            from agents.artist_2d import Artist2DAgent
            agent = Artist2DAgent()
            return agent.generate_assets(game_def, story_data, output_dir)
        except Exception as e:
            logger.warning("art_agent_skipped", error=str(e))
            print(f"[WARN] Art agent skipped: {e}")
            return {}

    def run_code_agent(self, game_def: GameDefinition, story_data, output_dir: Path):
        """Run Code Generator Agent."""
        logger.info("code_agent_start")
        from agents.code_generator import CodeGeneratorAgent
        agent = CodeGeneratorAgent(model="llama3.1:8b")
        return agent.generate_code(game_def, story_data, output_dir)

    def assemble_game(self, output_dir: Path, game_def, story_data, art_assets):
        """Write story.json, play.bat, and README."""
        logger.info("game_assembly_start", output=str(output_dir))

        # Save story
        story_file = output_dir / "story.json"
        if hasattr(story_data, "model_dump"):
            story_file.write_text(json.dumps(story_data.model_dump(), indent=2), encoding="utf-8")

        # Launch script
        bat_lines = [
            "@echo off",
            f"echo Launching {game_def.game_title}...",
            "python main.py",
            "pause",
        ]
        (output_dir / "play.bat").write_text("\n".join(bat_lines), encoding="utf-8")

        # README
        readme_lines = [
            f"# {game_def.game_title}",
            "",
            f"**Genre:** {game_def.genre}",
            f"**Story:** {game_def.story_summary}",
            "",
            "## How to Play",
            "Run `play.bat` or `python main.py`",
            "",
            "## Requirements",
            "- Python 3.8+",
            "- pygame (`pip install pygame`)",
        ]
        (output_dir / "README.md").write_text("\n".join(readme_lines), encoding="utf-8")

        logger.info("game_assembled", output=str(output_dir))
