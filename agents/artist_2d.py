"""2D Artist Agent - Generates game sprites and visual assets."""

import sys
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import structlog
from PIL import Image, ImageDraw, ImageFont

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.game_definition import GameDefinition
from agents.story_models import StoryData

logger = structlog.get_logger()


class SpriteAsset:
    """Represents a generated sprite asset."""

    def __init__(self, name: str, category: str, image: Image.Image):
        """
        Initialize sprite asset.

        Args:
            name: Asset name (e.g., "player", "coin", "platform")
            category: Category (character, item, environment, ui)
            image: PIL Image object
        """
        self.name = name
        self.category = category
        self.image = image

    def save(self, output_dir: Path):
        """Save sprite to file."""
        output_path = output_dir / f"{self.category}_{self.name}.png"
        self.image.save(output_path)
        logger.info("sprite_saved", path=str(output_path), name=self.name)
        return output_path


class Artist2DAgent:
    """AI agent that generates 2D game sprites."""

    # Color palette for MVP placeholder sprites
    COLORS = {
        "player": (0, 120, 215),  # Blue
        "enemy": (215, 0, 0),  # Red
        "platform": (100, 100, 100),  # Gray
        "coin": (255, 215, 0),  # Gold
        "gem": (138, 43, 226),  # Purple
        "spike": (139, 69, 19),  # Brown
        "goal": (0, 200, 0),  # Green
        "background": (135, 206, 235),  # Sky Blue
        "ui_button": (70, 70, 70),  # Dark Gray
        "ui_panel": (240, 240, 240),  # Light Gray
    }

    def __init__(self, use_ai: bool = False):
        """
        Initialize 2D Artist Agent.

        Args:
            use_ai: If True, use AI image generation (Phase 2). If False, use placeholders (Phase 1/MVP)
        """
        self.use_ai = use_ai
        if use_ai:
            logger.warning("ai_sprite_generation_not_implemented", message="Using placeholders for now")
            self.use_ai = False
        logger.info("artist_2d_agent_initialized", mode="placeholder" if not use_ai else "ai")

    def generate_assets(
        self,
        game_def: GameDefinition,
        story_data: StoryData,
        output_dir: Path,
    ) -> Dict[str, List[Path]]:
        """
        Generate all required 2D assets for the game.

        Args:
            game_def: Game definition
            story_data: Generated story (for context)
            output_dir: Where to save sprites

        Returns:
            Dictionary mapping category to list of file paths
        """
        logger.info("asset_generation_start", game=game_def.game_title)
        output_dir.mkdir(parents=True, exist_ok=True)

        assets: Dict[str, List[Path]] = {
            "characters": [],
            "items": [],
            "environment": [],
            "ui": [],
        }

        # Determine what sprites we need based on gameplay elements
        needed_sprites = self._determine_needed_sprites(game_def)

        # Generate each sprite
        for sprite_name, category in needed_sprites:
            sprite = self._generate_sprite(sprite_name, category, game_def.art_style)
            path = sprite.save(output_dir)
            assets[category].append(path)

        total = sum(len(v) for v in assets.values())
        logger.info("asset_generation_complete", total_sprites=total)

        return assets

    def _determine_needed_sprites(self, game_def: GameDefinition) -> List[Tuple[str, str]]:
        """Determine what sprites are needed based on gameplay."""
        sprites = []

        # Always need player
        sprites.append(("player", "characters"))

        # Parse gameplay elements
        for elem in game_def.gameplay_elements:
            for key, value in elem.items():
                if key == "movement":
                    # Already have player
                    pass
                elif key == "platforms":
                    if isinstance(value, dict):
                        if value.get("static", False):
                            sprites.append(("platform", "environment"))
                        if value.get("moving", False):
                            sprites.append(("platform_moving", "environment"))
                elif key == "collectibles":
                    if isinstance(value, dict):
                        if value.get("coins", False):
                            sprites.append(("coin", "items"))
                        if value.get("gems", False):
                            sprites.append(("gem", "items"))
                elif key == "hazards":
                    if isinstance(value, dict):
                        if value.get("spikes", False):
                            sprites.append(("spike", "environment"))
                        if value.get("enemies", False):
                            sprites.append(("enemy", "characters"))
                elif key == "goal":
                    if isinstance(value, dict):
                        goal_item = value.get("item", "goal")
                        sprites.append((goal_item, "items"))

        # Always need background and UI
        sprites.append(("background", "environment"))
        sprites.append(("ui_panel", "ui"))

        # Remove duplicates
        sprites = list(dict.fromkeys(sprites))

        logger.info("sprites_needed", count=len(sprites), sprites=[s[0] for s in sprites])
        return sprites

    def _generate_sprite(self, name: str, category: str, art_style: str) -> SpriteAsset:
        """Generate a single sprite."""
        if self.use_ai:
            return self._generate_sprite_ai(name, category, art_style)
        else:
            return self._generate_sprite_placeholder(name, category)

    def _generate_sprite_placeholder(self, name: str, category: str) -> SpriteAsset:
        """Generate placeholder sprite (colored rectangle with label)."""

        # Determine size based on category
        if category == "characters":
            size = (32, 48)  # Taller for characters
        elif category == "items":
            size = (24, 24)  # Small for collectibles
        elif category == "environment":
            if name == "platform":
                size = (64, 16)  # Wide for platforms
            elif name == "background":
                size = (800, 600)  # Full screen
            else:
                size = (32, 32)  # Default
        elif category == "ui":
            size = (200, 50)  # UI elements
        else:
            size = (32, 32)  # Default

        # Get color
        color = self.COLORS.get(name, (128, 128, 128))  # Default gray

        # Create image
        image = Image.new("RGBA", size, color + (255,))
        draw = ImageDraw.Draw(image)

        # Add border
        border_color = tuple(max(0, c - 40) for c in color) + (255,)
        draw.rectangle([0, 0, size[0] - 1, size[1] - 1], outline=border_color, width=2)

        # Add label (for MVP, helps identify sprites)
        if size[0] > 30:  # Only if sprite is big enough
            try:
                # Try to load a basic font, fallback to default
                font = ImageFont.load_default()
            except:
                font = None

            label = name.upper()[:8]  # Truncate if too long
            text_color = (255, 255, 255) if sum(color) < 400 else (0, 0, 0)

            # Center text
            text_bbox = draw.textbbox((0, 0), label, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            text_x = (size[0] - text_width) // 2
            text_y = (size[1] - text_height) // 2

            draw.text((text_x, text_y), label, fill=text_color, font=font)

        logger.debug("sprite_generated", name=name, size=size, color=color)

        return SpriteAsset(name, category, image)

    def _generate_sprite_ai(self, name: str, category: str, art_style: str) -> SpriteAsset:
        """Generate sprite using AI (Stable Diffusion) - Phase 2."""
        # TODO: Implement in Phase 2
        # Will use Stability AI API or local Stable Diffusion
        logger.warning("ai_sprite_generation_not_implemented", falling_back="placeholder")
        return self._generate_sprite_placeholder(name, category)


# CLI for testing
if __name__ == "__main__":
    import argparse
    from dotenv import load_dotenv
    import json

    load_dotenv()

    parser = argparse.ArgumentParser(description="Test 2D Artist Agent")
    parser.add_argument("game_yaml", help="Path to game definition YAML")
    parser.add_argument("--story-json", help="Path to story JSON (optional)")
    parser.add_argument("--output-dir", default="test_sprites", help="Output directory")

    args = parser.parse_args()

    # Load game definition
    game_def = GameDefinition.from_yaml(args.game_yaml)

    # Load story if provided
    story_data = None
    if args.story_json:
        with open(args.story_json) as f:
            story_data = StoryData(**json.load(f))

    print(f"🎨 Generating sprites for: {game_def.game_title}")
    print(f"Art Style: {game_def.art_style}\n")

    # Generate assets
    agent = Artist2DAgent(use_ai=False)  # MVP mode
    output_path = Path(args.output_dir)
    assets = agent.generate_assets(game_def, story_data, output_path)

    # Display results
    print("=" * 60)
    print("Generated Sprites:")
    print("=" * 60)
    for category, paths in assets.items():
        print(f"\n{category.upper()}:")
        for path in paths:
            print(f"  - {path.name}")

    total = sum(len(v) for v in assets.values())
    print(f"\n✅ Generated {total} sprites in: {output_path}")
