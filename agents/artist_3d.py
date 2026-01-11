#!/usr/bin/env python3
"""
3D Artist Agent - Generates 3D models and assets for games

For MVP (Phase 0): Uses procedural/primitive 3D shapes
Future (Phase 4): Will use TripoSR AI model for text-to-3D generation
"""

from pathlib import Path
from typing import Dict, List
import json


class Artist3DAgent:
    """AI agent for generating 3D game assets."""

    def __init__(self, use_ai: bool = False):
        """
        Initialize 3D Artist Agent.

        Args:
            use_ai: If True, use AI models for generation (Phase 4+)
                   If False, use procedural/primitive shapes (MVP mode)
        """
        self.use_ai = use_ai

    def generate_assets(
        self,
        game_def,
        story_data,
        output_dir: Path
    ) -> Dict[str, List[Path]]:
        """
        Generate 3D assets for the game.

        Args:
            game_def: Game definition with art style specs
            story_data: Story data with character/environment descriptions
            output_dir: Directory to save generated models

        Returns:
            Dictionary mapping asset types to file paths
        """
        output_dir.mkdir(exist_ok=True, parents=True)

        print(f"🎨 3D Artist Agent: Generating assets...")
        print(f"   Mode: {'AI-powered' if self.use_ai else 'Procedural (MVP)'}")
        print(f"   Output: {output_dir}")

        assets = {}

        if self.use_ai:
            # Phase 4: Use TripoSR for AI-generated 3D models
            assets = self._generate_with_ai(game_def, story_data, output_dir)
        else:
            # MVP Phase 0: Create asset manifest for Godot to use primitives
            assets = self._generate_procedural_manifest(game_def, story_data, output_dir)

        return assets

    def _generate_procedural_manifest(
        self,
        game_def,
        story_data,
        output_dir: Path
    ) -> Dict[str, List[Path]]:
        """
        Generate manifest file for procedural 3D assets.

        Godot will create these using primitive shapes (cubes, spheres, cylinders).
        This is the MVP approach - fast and works without AI models.
        """
        manifest = {
            "player": {
                "type": "capsule",
                "height": 1.8,
                "radius": 0.4,
                "color": "#3498db"
            },
            "weapons": [
                {
                    "name": "pistol",
                    "type": "composite",
                    "parts": [
                        {"type": "box", "size": [0.3, 0.15, 0.05], "color": "#2c3e50"},
                        {"type": "cylinder", "radius": 0.03, "height": 0.15, "color": "#34495e"}
                    ]
                },
                {
                    "name": "shotgun",
                    "type": "composite",
                    "parts": [
                        {"type": "box", "size": [0.6, 0.2, 0.08], "color": "#2c3e50"},
                        {"type": "cylinder", "radius": 0.04, "height": 0.4, "color": "#34495e"}
                    ]
                }
            ],
            "enemies": [
                {
                    "name": "temple_guard",
                    "type": "capsule",
                    "height": 1.9,
                    "radius": 0.45,
                    "color": "#c0392b"
                }
            ],
            "environment": {
                "floor_tile": {
                    "type": "box",
                    "size": [4, 0.2, 4],
                    "texture": "stone",
                    "color": "#7f8c8d"
                },
                "wall": {
                    "type": "box",
                    "size": [4, 3, 0.2],
                    "texture": "stone",
                    "color": "#95a5a6"
                },
                "pillar": {
                    "type": "cylinder",
                    "radius": 0.3,
                    "height": 3,
                    "texture": "carved_stone",
                    "color": "#bdc3c7"
                },
                "door": {
                    "type": "box",
                    "size": [1.5, 2.5, 0.1],
                    "texture": "wood",
                    "color": "#8b4513"
                }
            },
            "props": {
                "torch": {
                    "type": "composite",
                    "parts": [
                        {"type": "cylinder", "radius": 0.05, "height": 0.8, "color": "#654321"},
                        {"type": "sphere", "radius": 0.15, "color": "#ff6b00", "emissive": True}
                    ]
                },
                "crate": {
                    "type": "box",
                    "size": [0.8, 0.8, 0.8],
                    "texture": "wood_crate",
                    "color": "#8b7355"
                },
                "collectible": {
                    "type": "sphere",
                    "radius": 0.2,
                    "color": "#f1c40f",
                    "emissive": True,
                    "rotate": True
                }
            },
            "puzzles": {
                "lever": {
                    "type": "composite",
                    "parts": [
                        {"type": "box", "size": [0.2, 0.5, 0.2], "color": "#7f8c8d"},
                        {"type": "cylinder", "radius": 0.05, "height": 0.3, "color": "#e74c3c"}
                    ]
                },
                "pressure_plate": {
                    "type": "box",
                    "size": [1.5, 0.1, 1.5],
                    "color": "#95a5a6",
                    "interactive": True
                }
            }
        }

        # Save manifest
        manifest_file = output_dir / "asset_manifest.json"
        with open(manifest_file, "w") as f:
            json.dump(manifest, f, indent=2)

        print(f"   ✓ Generated asset manifest: {manifest_file}")
        print(f"   ✓ Assets: Player, Weapons (2), Enemies (1), Environment (4), Props (3), Puzzles (2)")

        return {
            "manifest": [manifest_file]
        }

    def _generate_with_ai(
        self,
        game_def,
        story_data,
        output_dir: Path
    ) -> Dict[str, List[Path]]:
        """
        Generate 3D models using AI (TripoSR).

        Phase 4 implementation - requires TripoSR model download.
        """
        # TODO: Phase 4 implementation
        # This will use TripoSR to generate actual 3D models (.glb files)
        # from text descriptions

        raise NotImplementedError(
            "AI-powered 3D generation requires TripoSR model (Phase 4). "
            "Use use_ai=False for procedural generation."
        )


if __name__ == "__main__":
    # Test the 3D artist agent
    print("Testing 3D Artist Agent (Procedural Mode)...")

    # Mock game definition
    class MockGameDef:
        game_title = "Test Temple"
        genre = "3D First-Person Shooter"
        art_style = "Dark atmospheric 3D"

    # Mock story data
    class MockStory:
        pass

    agent = Artist3DAgent(use_ai=False)
    test_dir = Path("test_3d_assets")

    assets = agent.generate_assets(MockGameDef(), MockStory(), test_dir)

    print("\n✅ Test complete!")
    print(f"Generated {len(assets)} asset categories")
