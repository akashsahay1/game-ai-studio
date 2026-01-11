"""Data models for story generation output."""

from typing import List, Optional, Dict
from pydantic import BaseModel, Field


class Character(BaseModel):
    """Character definition."""

    name: str = Field(description="Character name")
    role: str = Field(description="Role in story (protagonist, antagonist, mentor, etc.)")
    description: str = Field(description="Physical and personality description")
    motivation: str = Field(description="What drives this character")
    arc: Optional[str] = Field(default=None, description="Character arc/development")


class StoryBeat(BaseModel):
    """A single story moment/beat."""

    location: str = Field(description="Where this happens (level/area name)")
    event: str = Field(description="What happens")
    emotional_tone: str = Field(description="Emotional tone (tense, hopeful, scary, etc.)")
    gameplay_context: Optional[str] = Field(
        default=None, description="Related gameplay (optional)"
    )


class DialogueMoment(BaseModel):
    """A dialogue exchange."""

    location: str = Field(description="Where this occurs")
    speaker: str = Field(description="Who speaks")
    text: str = Field(description="The dialogue text")
    context: Optional[str] = Field(default=None, description="Context/stage direction")


class CinematicSequence(BaseModel):
    """A cinematic/cutscene."""

    name: str = Field(description="Cinematic name")
    timing: str = Field(description="When it occurs (start, mid-game, end, etc.)")
    duration: str = Field(description="Approximate duration")
    description: str = Field(description="What happens in this sequence")
    shots: List[str] = Field(description="List of camera shots/moments")


class StoryData(BaseModel):
    """Complete story structure for a game."""

    # Core Narrative
    title: str = Field(description="Game title")
    genre: str = Field(description="Genre")
    theme: str = Field(description="Central theme")

    # Story Structure
    setup: str = Field(description="Opening/setup")
    inciting_incident: str = Field(description="Event that kicks off the main story")
    rising_action: str = Field(description="Building tension")
    climax: str = Field(description="Peak of the story")
    resolution: str = Field(description="How it ends")
    twist: Optional[str] = Field(default=None, description="Plot twist if any")

    # Characters
    characters: List[Character] = Field(description="Main characters")

    # Story Beats (progression through game)
    story_beats: List[StoryBeat] = Field(description="Key story moments")

    # Dialogue
    dialogue_moments: List[DialogueMoment] = Field(
        default_factory=list, description="Important dialogue"
    )

    # Cinematics
    cinematics: List[CinematicSequence] = Field(
        default_factory=list, description="Cutscene descriptions"
    )

    # Metadata
    target_duration: str = Field(description="Target gameplay duration")
    estimated_word_count: Optional[int] = Field(
        default=None, description="Estimated total dialogue words"
    )

    def to_text_summary(self) -> str:
        """Generate human-readable text summary."""
        lines = [
            f"# {self.title}",
            f"Genre: {self.genre}",
            f"Theme: {self.theme}\n",
            "## Story Arc",
            f"Setup: {self.setup}",
            f"Inciting Incident: {self.inciting_incident}",
            f"Rising Action: {self.rising_action}",
            f"Climax: {self.climax}",
            f"Resolution: {self.resolution}",
        ]

        if self.twist:
            lines.append(f"Twist: {self.twist}")

        lines.append("\n## Characters")
        for char in self.characters:
            lines.append(f"- {char.name} ({char.role}): {char.description}")

        lines.append("\n## Story Beats")
        for i, beat in enumerate(self.story_beats, 1):
            lines.append(f"{i}. [{beat.location}] {beat.event}")

        if self.dialogue_moments:
            lines.append("\n## Key Dialogue")
            for dialogue in self.dialogue_moments:
                lines.append(f'- {dialogue.speaker}: "{dialogue.text}"')

        return "\n".join(lines)


# Example for testing
if __name__ == "__main__":
    example = StoryData(
        title="Temple Explorer 2D",
        genre="2D Platformer",
        theme="Adventure and discovery",
        setup="An archaeologist finds an ancient temple entrance in the jungle.",
        inciting_incident="The temple door mysteriously opens, inviting exploration.",
        rising_action="Navigate dangerous platforms and collect ancient coins.",
        climax="Reach the sacred altar and discover the golden idol.",
        resolution="Escape the temple with the treasure as it begins to collapse.",
        characters=[
            Character(
                name="Dr. Alex Stone",
                role="Protagonist",
                description="Brave archaeologist with a thirst for adventure",
                motivation="Discover ancient treasures and prove their worth",
            )
        ],
        story_beats=[
            StoryBeat(
                location="Temple Entrance",
                event="Discover the temple and step inside",
                emotional_tone="Wonder and anticipation",
            ),
            StoryBeat(
                location="Ancient Chamber",
                event="Navigate spike traps and collect coins",
                emotional_tone="Tense and focused",
            ),
            StoryBeat(
                location="Sacred Altar Room",
                event="Obtain the golden idol",
                emotional_tone="Triumphant",
            ),
        ],
        target_duration="10 minutes",
    )

    print(example.to_text_summary())
