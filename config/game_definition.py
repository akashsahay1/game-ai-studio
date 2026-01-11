"""Game definition models using Pydantic for type safety and validation."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import yaml


class GameplayElement(BaseModel):
    """Individual gameplay element specification."""

    type: str = Field(description="Type of gameplay (e.g., 'shooting', 'platforming', 'puzzle')")
    details: Dict[str, Any] = Field(
        default_factory=dict, description="Specific details about this gameplay element"
    )


class GameDefinition(BaseModel):
    """Complete game definition from user input."""

    # Basic Info
    game_title: str = Field(description="Title of the game")
    genre: str = Field(description="Game genre (e.g., '2D Platformer', '3D FPS')")

    # Story
    story_summary: str = Field(description="Complete story summary")

    # Gameplay
    gameplay_elements: List[Dict[str, Any]] = Field(
        description="List of gameplay elements with details"
    )

    # Art & Audio
    art_style: str = Field(
        default="pixel art",
        description="Visual art style (e.g., 'pixel art', 'low-poly 3D', 'realistic')",
    )
    audio_mood: str = Field(
        default="upbeat",
        description="Audio mood/theme (e.g., 'mysterious', 'cheerful', 'intense')",
    )

    # Technical
    target_duration: str = Field(
        default="10-15 minutes", description="Target gameplay duration"
    )
    difficulty: str = Field(
        default="medium", description="Difficulty level (easy, medium, hard)"
    )

    # Optional Advanced Settings
    custom_mechanics: Optional[str] = Field(
        default=None, description="Custom mechanics description"
    )
    special_requirements: Optional[str] = Field(
        default=None, description="Any special requirements or constraints"
    )

    @classmethod
    def from_yaml(cls, yaml_path: str) -> "GameDefinition":
        """
        Load game definition from YAML file.

        Args:
            yaml_path: Path to YAML file

        Returns:
            GameDefinition instance
        """
        with open(yaml_path, "r") as f:
            data = yaml.safe_load(f)
        return cls(**data)

    def to_yaml(self, yaml_path: str):
        """
        Save game definition to YAML file.

        Args:
            yaml_path: Path to save YAML file
        """
        with open(yaml_path, "w") as f:
            yaml.dump(self.model_dump(), f, default_flow_style=False, sort_keys=False)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return self.model_dump()

    def is_2d_game(self) -> bool:
        """Check if this is a 2D game."""
        return "2D" in self.genre or "2d" in self.genre.lower()

    def is_3d_game(self) -> bool:
        """Check if this is a 3D game."""
        return "3D" in self.genre or "3d" in self.genre.lower()

    def __str__(self) -> str:
        """Human-readable string representation."""
        return f"GameDefinition(title='{self.game_title}', genre='{self.genre}')"


# Example for testing
if __name__ == "__main__":
    # Create example game definition
    example = GameDefinition(
        game_title="Temple Runner",
        genre="2D Platformer",
        story_summary="A brave adventurer explores an ancient temple to find lost treasure.",
        gameplay_elements=[
            {"movement": {"run": True, "jump": True, "crouch": False}},
            {"combat": {"weapon": "none"}},
            {"collectibles": {"coins": True, "powerups": False}},
        ],
        art_style="pixel art",
        audio_mood="adventurous",
        target_duration="10 minutes",
    )

    print(example)
    print("\nYAML Output:")
    print(yaml.dump(example.to_dict(), default_flow_style=False))
