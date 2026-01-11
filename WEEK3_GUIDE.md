# Week 3 Complete - Testing Your AI Agents

All three AI agents are now implemented! Here's how to test them.

## ✅ What's Been Built (Week 3)

### 1. Story Designer Agent (`agents/story_designer.py`)
- Uses Claude to generate complete game narratives
- Creates characters, story beats, dialogue, cinematics
- Outputs structured JSON with full story data

### 2. 2D Artist Agent (`agents/artist_2d.py`)
- Generates sprite assets for games
- MVP Mode: Colored placeholder rectangles with labels
- Phase 2: Will integrate Stable Diffusion for real sprites
- Creates characters, items, environment, and UI sprites

### 3. Code Generator Agent (`agents/code_generator.py`)
- Generates working Pygame code
- Uses AI to design interesting level layouts
- Template-based system ensures code runs correctly
- Creates platformer games with physics, collision, scoring

## 🧪 Testing the Agents

### Quick Test (All Three Agents)

```bash
cd C:\Users\Akash\Desktop\thelosttemple\ai-game-studio

# Make sure .env has your ANTHROPIC_API_KEY

# Test all agents at once
python test_agents.py

# Or specify a different game
python test_agents.py examples/simple_platformer.yaml --output-dir my_test
```

**What happens:**
1. Story Agent generates narrative (~30 seconds)
2. Artist Agent creates sprites (~5 seconds)
3. Code Agent generates game code (~20 seconds)
4. All outputs saved to `test_output/`

**Cost:** ~$0.05 per test run

### Test Individual Agents

**Story Designer:**
```bash
python agents/story_designer.py examples/simple_platformer.yaml --output story.json
```

**2D Artist:**
```bash
python agents/artist_2d.py examples/simple_platformer.yaml --output-dir sprites
```

**Code Generator:**
```bash
# Needs story JSON first
python agents/story_designer.py examples/simple_platformer.yaml --output story.json
python agents/code_generator.py examples/simple_platformer.yaml story.json --output-dir game_code
```

## 📂 Output Structure

After running `test_agents.py`, you'll have:

```
test_output/
├── story.json              # Complete story data (JSON)
├── story_summary.txt       # Human-readable story
├── sprites/                # All generated sprites
│   ├── characters_player.png
│   ├── items_coin.png
│   ├── environment_platform.png
│   └── ...
└── game_code/              # Playable game!
    ├── main.py
    └── requirements.txt
```

## 🎮 Run the Generated Game

```bash
cd test_output/game_code

# Install pygame (if not already installed)
pip install pygame

# Run the game!
python main.py
```

**Controls:**
- Arrow Keys or A/D: Move left/right
- Space: Jump
- Goal: Collect coins and reach the green goal square

## 🔍 What Each Agent Does

### Story Designer Agent

**Input:**
- Game definition YAML (title, genre, story concept, gameplay)

**Process:**
- Sends detailed prompt to Claude
- Requests structured JSON output
- Validates and parses response

**Output:**
- Complete narrative arc (setup, climax, resolution, twist)
- Character profiles with motivations
- Story beats for each level/area
- Dialogue moments
- Cinematic sequence descriptions

**Example Output:**
```json
{
  "title": "Temple Explorer 2D",
  "theme": "Discovery and adventure",
  "setup": "An archaeologist finds a mysterious temple...",
  "characters": [
    {
      "name": "Dr. Alex Stone",
      "role": "protagonist",
      "description": "Brave archaeologist...",
      "motivation": "Discover ancient treasures"
    }
  ],
  "story_beats": [...]
}
```

### 2D Artist Agent

**Input:**
- Game definition (to know what sprites are needed)
- Story data (for context)

**Process:**
- Analyzes gameplay elements (platforms, coins, enemies, etc.)
- Determines required sprites
- Generates each sprite (MVP: colored rectangles, Phase 2: AI art)
- Saves to organized folders

**Output:**
- PNG images for all game objects
- Organized by category (characters, items, environment, ui)
- Labeled for easy identification

**MVP Sprites:**
- Player: Blue 32x48 rectangle with "PLAYER" text
- Coins: Gold 24x24 squares with "COIN" text
- Platforms: Gray rectangles with "PLATFORM" text
- etc.

### Code Generator Agent

**Input:**
- Game definition
- Story data

**Process:**
1. Uses AI to design level layout (platform positions, coin placement)
2. Validates layout (keeps everything on screen)
3. Fills Pygame template with designed data
4. Adds story elements (title, narrative in comments)

**Output:**
- Complete Python game code (main.py)
- Working physics (gravity, jumping, collision)
- Sprite rendering
- Score tracking
- Win condition

## 📊 Week 3 Metrics

**Lines of Code Written:** ~1,200+
**New Files Created:** 6
**AI Models Used:** Claude Sonnet 4.5
**Tokens Per Generation:** ~15,000 (story + code)
**Cost Per Game:** ~$0.08

## 🐛 Troubleshooting

### "ANTHROPIC_API_KEY not found"
- Check `.env` file exists
- Verify API key is correct
- Make sure you ran `cp .env.example .env` and edited it

### "Module not found"
- Install dependencies: `pip install -r requirements.txt`
- Or: `poetry install`

### Story generation fails
- Check API quota (console.anthropic.com)
- Verify internet connection
- Check logs for specific error

### Generated game doesn't run
- Install pygame: `pip install pygame`
- Make sure you're in the game_code directory
- Check Python version (3.11+ recommended)

## 🎯 Next Steps (Week 4)

Week 3 built the agents. Week 4-6 will:

1. **Week 4:** Integrate agents into orchestrator
2. **Week 5:** Build game assembly system
3. **Week 6:** Add packaging to create .exe files

## 💡 Tips

**Experiment with Difficulty:**
Edit `examples/simple_platformer.yaml`:
- `difficulty: easy` → fewer platforms, easier jumps
- `difficulty: hard` → more platforms, harder level

**Try Different Stories:**
Change the `story_summary` in the YAML to generate different narratives!

**Check Generated Story:**
Open `test_output/story_summary.txt` to read the full narrative.

**Inspect Level Layout:**
The generated `main.py` has comments showing platform positions.

---

**Week 3 Status:** ✅ Complete
**All 3 Agents:** Working independently
**Ready for:** Integration (Week 4-5)

Test your agents and report any issues!
