"""Test script to run all three agents independently."""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv
import json

# Fix Windows console encoding for emojis
if sys.platform == 'win32' and hasattr(sys.stdout, 'buffer'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from config.game_definition import GameDefinition
from agents.story_designer import StoryDesignerAgent
from agents.artist_2d import Artist2DAgent
from agents.code_generator import CodeGeneratorAgent
from config.model_selector import print_hardware_info

load_dotenv()


def test_agents(game_yaml_path: str, output_dir: str = "test_output"):
    """
    Test all three agents with a game definition.

    Args:
        game_yaml_path: Path to game YAML
        output_dir: Where to save outputs
    """
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    print("=" * 70)
    print("🧪 AI GAME STUDIO - AGENT TESTING (100% FREE)")
    print("=" * 70)

    # Show hardware info and model recommendations
    print_hardware_info()

    # Load game definition
    print(f"\n📋 Loading game definition: {game_yaml_path}")
    game_def = GameDefinition.from_yaml(game_yaml_path)
    print(f"   Title: {game_def.game_title}")
    print(f"   Genre: {game_def.genre}")
    print(f"   Duration: {game_def.target_duration}")

    # Test 1: Story Designer Agent
    print("\n" + "=" * 70)
    print("📖 AGENT 1: STORY DESIGNER")
    print("=" * 70)
    print("Generating narrative...")

    story_agent = StoryDesignerAgent()
    story_data = story_agent.generate_story(game_def)

    print(f"\n✅ Story Generated!")
    print(f"   Characters: {len(story_data.characters)}")
    print(f"   Story Beats: {len(story_data.story_beats)}")
    print(f"   Dialogue Moments: {len(story_data.dialogue_moments)}")
    print(f"   Cinematics: {len(story_data.cinematics)}")

    # Save story
    story_file = output_path / "story.json"
    with open(story_file, "w") as f:
        json.dump(story_data.model_dump(), f, indent=2)
    print(f"   Saved to: {story_file}")

    # Save readable summary
    summary_file = output_path / "story_summary.txt"
    summary_file.write_text(story_data.to_text_summary())
    print(f"   Summary: {summary_file}")

    # Test 2: 2D Artist Agent
    print("\n" + "=" * 70)
    print("🎨 AGENT 2: 2D ARTIST")
    print("=" * 70)
    print("Generating sprites...")

    art_agent = Artist2DAgent(use_ai=False)  # MVP placeholder mode
    sprites_dir = output_path / "sprites"
    assets = art_agent.generate_assets(game_def, story_data, sprites_dir)

    total_sprites = sum(len(v) for v in assets.values())
    print(f"\n✅ Sprites Generated!")
    print(f"   Total: {total_sprites} sprites")
    for category, paths in assets.items():
        print(f"   {category}: {len(paths)} sprites")
    print(f"   Saved to: {sprites_dir}")

    # Test 3: Code Generator Agent
    print("\n" + "=" * 70)
    print("💻 AGENT 3: CODE GENERATOR")
    print("=" * 70)
    print("Generating game code...")

    code_agent = CodeGeneratorAgent()
    code_dir = output_path / "game_code"
    main_file = code_agent.generate_code(game_def, story_data, code_dir)

    print(f"\n✅ Code Generated!")
    print(f"   Main file: {main_file}")
    print(f"   Size: {main_file.stat().st_size} bytes")
    print(f"   Directory: {code_dir}")

    # Final Summary
    print("\n" + "=" * 70)
    print("✨ ALL AGENTS TESTED SUCCESSFULLY!")
    print("=" * 70)
    print(f"\nOutput directory: {output_path}")
    print("\nGenerated files:")
    print(f"  📖 Story: {story_file}")
    print(f"  🎨 Sprites: {sprites_dir}/ ({total_sprites} files)")
    print(f"  💻 Code: {code_dir}/main.py")
    print("\nNext step: Week 5-6 - Assemble these into a playable game!")
    print("\nTo run the generated game code:")
    print(f"  cd {code_dir}")
    print("  pip install pygame")
    print("  python main.py")
    print()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Test all AI agents")
    parser.add_argument(
        "game_yaml",
        nargs="?",
        default="examples/simple_platformer.yaml",
        help="Path to game YAML (default: examples/simple_platformer.yaml)",
    )
    parser.add_argument(
        "--output-dir",
        default="test_output",
        help="Output directory (default: test_output)",
    )

    args = parser.parse_args()

    try:
        test_agents(args.game_yaml, args.output_dir)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
