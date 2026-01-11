#!/usr/bin/env python3
"""
AI Game Studio - Command Line Interface

Generate complete playable games from simple descriptions.
100% free, runs locally, unlimited usage.
"""

import sys
import argparse
from pathlib import Path
from typing import Optional

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from config.game_definition import GameDefinition
from config.model_selector import get_recommended_models, get_system_ram_gb, print_hardware_info
from agents.story_designer import StoryDesignerAgent
from agents.artist_2d import Artist2DAgent
from agents.code_generator import CodeGeneratorAgent


class AIGameStudio:
    """Main CLI interface for AI Game Studio."""

    def __init__(self):
        self.version = "0.2.0"
        self.output_dir = Path("generated_games")
        self.output_dir.mkdir(exist_ok=True)

    def print_banner(self):
        """Print AI Game Studio banner."""
        banner = f"""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║              🎮  AI GAME STUDIO v{self.version}  🎮                    ║
║                                                                  ║
║          Generate Complete Games with AI - 100% Free            ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
        """
        print(banner)

    def cmd_generate(self, game_yaml: str, output_name: Optional[str] = None):
        """Generate a complete game from YAML definition."""
        self.print_banner()

        print("🚀 Starting game generation...\n")

        # Load game definition
        try:
            game_def = GameDefinition.from_yaml(game_yaml)
        except Exception as e:
            print(f"❌ Error loading game definition: {e}")
            return 1

        print(f"📋 Game: {game_def.game_title}")
        print(f"   Genre: {game_def.genre}")
        print(f"   Target Duration: {game_def.target_duration}\n")

        # Determine output directory
        if output_name:
            output_path = self.output_dir / output_name
        else:
            # Use game title as directory name (sanitized)
            safe_name = "".join(c for c in game_def.game_title if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_name = safe_name.replace(' ', '_').lower()
            output_path = self.output_dir / safe_name

        output_path.mkdir(exist_ok=True, parents=True)

        print(f"📁 Output directory: {output_path}\n")

        # Generate game components
        try:
            # 1. Story Generation
            print("=" * 70)
            print("📖 PHASE 1: STORY GENERATION")
            print("=" * 70)
            print("Generating narrative, characters, and dialogue...\n")

            story_agent = StoryDesignerAgent()
            story_data = story_agent.generate_story(game_def)

            # Save story
            import json
            story_file = output_path / "story.json"
            with open(story_file, "w") as f:
                json.dump(story_data.model_dump(), f, indent=2)

            print(f"✅ Story complete!")
            print(f"   Characters: {len(story_data.characters)}")
            print(f"   Story Beats: {len(story_data.story_beats)}")
            print(f"   Saved to: {story_file}\n")

            # 2. Art Generation
            print("=" * 70)
            print("🎨 PHASE 2: ART GENERATION")
            print("=" * 70)
            print("Generating game sprites and assets...\n")

            art_agent = Artist2DAgent(use_ai=False)  # MVP mode
            sprites_dir = output_path / "sprites"
            assets = art_agent.generate_assets(game_def, story_data, sprites_dir)

            total_sprites = sum(len(v) for v in assets.values())
            print(f"✅ Art complete!")
            print(f"   Total sprites: {total_sprites}")
            print(f"   Saved to: {sprites_dir}\n")

            # 3. Code Generation
            print("=" * 70)
            print("💻 PHASE 3: CODE GENERATION")
            print("=" * 70)
            print("Generating game code and mechanics...\n")

            code_agent = CodeGeneratorAgent()
            code_dir = output_path / "game"
            main_file = code_agent.generate_code(game_def, story_data, code_dir)

            print(f"✅ Code complete!")
            print(f"   Main file: {main_file}")
            print(f"   Size: {main_file.stat().st_size} bytes\n")

            # Success summary
            print("=" * 70)
            print("✨ GAME GENERATION COMPLETE!")
            print("=" * 70)
            print(f"\n📦 Game package: {output_path}")
            print(f"\nGenerated files:")
            print(f"  📖 Story: story.json")
            print(f"  🎨 Sprites: sprites/ ({total_sprites} files)")
            print(f"  💻 Code: game/main.py")

            print(f"\n🎮 To play your game:")
            print(f"   cd {code_dir}")
            print(f"   pip install pygame")
            print(f"   python main.py")
            print()

            return 0

        except Exception as e:
            print(f"\n❌ Error during generation: {e}")
            import traceback
            traceback.print_exc()
            return 1

    def cmd_status(self):
        """Show system status and available models."""
        self.print_banner()

        print("📊 SYSTEM STATUS\n")

        # Hardware info
        print_hardware_info()

        # Check Ollama models
        print("\n" + "=" * 70)
        print("📦 AVAILABLE MODELS")
        print("=" * 70)

        try:
            import subprocess
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=5
            )

            if result.returncode == 0 and result.stdout.strip():
                print(result.stdout)
            else:
                print("⚠️  No models installed yet.")
                print("\nTo download models:")
                print("  ollama pull llama3.1:70b")
                print("  ollama pull codellama:70b")
        except FileNotFoundError:
            print("❌ Ollama not installed!")
            print("\nInstall from: https://ollama.com/download")
        except Exception as e:
            print(f"⚠️  Could not check models: {e}")

        print()
        return 0

    def cmd_list(self):
        """List all generated games."""
        self.print_banner()

        print("🎮 GENERATED GAMES\n")

        if not self.output_dir.exists():
            print("No games generated yet.")
            return 0

        games = [d for d in self.output_dir.iterdir() if d.is_dir()]

        if not games:
            print("No games generated yet.")
            print("\nGenerate your first game:")
            print("  python studio.py generate examples/simple_platformer.yaml")
            return 0

        print(f"Found {len(games)} game(s):\n")

        for i, game_dir in enumerate(games, 1):
            print(f"{i}. {game_dir.name}")

            # Check if complete
            has_story = (game_dir / "story.json").exists()
            has_sprites = (game_dir / "sprites").exists()
            has_code = (game_dir / "game" / "main.py").exists()

            status = "✅ Complete" if (has_story and has_sprites and has_code) else "⚠️  Incomplete"
            print(f"   Status: {status}")
            print(f"   Path: {game_dir}")
            print()

        return 0

    def cmd_clean(self):
        """Clean up generated games directory."""
        self.print_banner()

        print("🧹 Cleaning generated games...\n")

        if not self.output_dir.exists():
            print("Nothing to clean.")
            return 0

        import shutil

        try:
            shutil.rmtree(self.output_dir)
            self.output_dir.mkdir()
            print("✅ Cleaned successfully!")
            return 0
        except Exception as e:
            print(f"❌ Error: {e}")
            return 1


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="AI Game Studio - Generate complete games with AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate a game from YAML
  python studio.py generate examples/simple_platformer.yaml

  # Check system status
  python studio.py status

  # List generated games
  python studio.py list

  # Clean up generated games
  python studio.py clean

For more info: https://github.com/yourusername/ai-game-studio
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to run')

    # Generate command
    generate_parser = subparsers.add_parser('generate', help='Generate a game from YAML')
    generate_parser.add_argument('yaml_file', help='Path to game definition YAML')
    generate_parser.add_argument('--output', '-o', help='Output directory name (optional)')

    # Status command
    subparsers.add_parser('status', help='Show system status and available models')

    # List command
    subparsers.add_parser('list', help='List all generated games')

    # Clean command
    subparsers.add_parser('clean', help='Clean up generated games directory')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    studio = AIGameStudio()

    if args.command == 'generate':
        return studio.cmd_generate(args.yaml_file, args.output)
    elif args.command == 'status':
        return studio.cmd_status()
    elif args.command == 'list':
        return studio.cmd_list()
    elif args.command == 'clean':
        return studio.cmd_clean()
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
