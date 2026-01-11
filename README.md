# AI Game Studio

**Generate complete playable games from simple descriptions. 100% free, runs locally, unlimited usage.**

Transform game ideas into playable games automatically using specialized AI agents that replace entire production teams.

## 🎮 What Is AI Game Studio?

AI Game Studio is a platform that generates complete games from YAML descriptions. Describe your game idea, and the platform coordinates multiple AI agents to create:

- Complete narrative with characters and dialogue
- Game sprites and visual assets
- Working game code with mechanics
- (Coming soon: Music, sound effects, voice acting, cinematics)

**No game development experience required.**

## 📊 Current Status

**Phase:** Week 3.5 - Foundation Complete ✅

**What Works Now:**
- ✅ Story Designer Agent (excellent quality with llama3.1:70b)
- ✅ 2D Artist Agent (placeholder sprites - MVP mode)
- ✅ Code Generator Agent (working Pygame platformers)
- ✅ Free local AI (Ollama integration, no API costs)
- ✅ Hardware auto-detection (optimizes for your system)
- ✅ Automatic model download
- ✅ CLI interface with professional commands

**Current Output:**
- Simple 2D platformer games (10-minute gameplay)
- Generation time: 5-10 minutes
- Cost: $0 (free local AI)
- Quality: Playable demos

**Next Phase (Weeks 4-6):**
- Orchestrator with parallel agent execution
- 2-3x speed improvement
- Real-time progress tracking

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- 64GB+ RAM recommended (128GB+ for best quality)
- Ollama installed ([download here](https://ollama.com/download))
- ~150GB free storage for AI models

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/ai-game-studio.git
cd ai-game-studio

# Install dependencies
pip install -r requirements.txt

# On first run, models auto-download (~80GB)
# This takes 1-2 hours but only happens once
```

### Generate Your First Game

```bash
# Check system status and models
python studio.py status

# Generate a game from example definition
python studio.py generate examples/simple_platformer.yaml

# List all generated games
python studio.py list

# Play your generated game
cd generated_games/simple_platformer/game
pip install pygame
python main.py
```

### Create Your Own Game

Create a YAML file describing your game:

```yaml
game_title: "Mystic Cave Adventure"
genre: "2D Platformer"
story_summary: |
  You are a young explorer searching for ancient crystals in a mysterious cave system.
  Navigate dangerous caverns and discover the cave's secrets.
gameplay_elements:
  - movement: "Run, jump, wall-jump"
  - collectibles: "Magic crystals"
  - hazards: "Lava pits, falling rocks"
  - enemies: "Cave bats, slimes"
  - goal: "Collect all 10 crystals"
art_style: "Pixel art, dark caves with glowing crystals"
target_duration: "15 minutes"
```

Save as `examples/my_game.yaml` and generate:

```bash
python studio.py generate examples/my_game.yaml --output my_cave_game
```

## 🏗️ Architecture

### Multi-Agent System

AI Game Studio uses specialized agents that work like a game production team:

```
                    ORCHESTRATOR
                         ↓
        ┌────────────────┼────────────────┐
        ↓                ↓                ↓
  Story Designer    2D Artist      Code Generator
  (Narrative)       (Sprites)      (Gameplay)
        ↓                ↓                ↓
        └────────────────┼────────────────┘
                         ↓
                 Generated Game
```

**Current Agents (Week 3.5):**
- **Story Designer:** Creates narrative, characters, dialogue, story beats
- **2D Artist:** Generates sprites (placeholder mode - upgrade in Phase 3)
- **Code Generator:** Writes complete game code with mechanics

**Coming Soon:**
- **Music Composer:** Background music and themes (Phase 2)
- **SFX Designer:** Sound effects for all game events (Phase 2)
- **Voice Actor:** Character dialogue voice acting (Phase 2)
- **Cinematic Director:** Opening/ending cinematics (Phase 3)
- **3D Artist:** 3D models and environments (Phase 4)
- **QA Tester:** Automated playtesting and bug detection (Phase 5)
- **Polish Agent:** Particle effects, screen shake, juice (Phase 5)

### Technology Stack

**AI Models (All Free & Local):**
- Story: `llama3.1:70b` via Ollama
- Code: `codellama:70b` via Ollama
- (Phase 2+) Graphics: Stable Diffusion XL
- (Phase 2+) Audio: MusicGen, AudioCraft, Coqui TTS
- (Phase 4+) 3D: TripoSR

**Platform:**
- Language: Python 3.11+
- CLI: argparse with professional commands
- Async: asyncio for parallel execution (Phase 1)
- Game Engine: Pygame (current), Godot (Phase 2+)

## 📁 Project Structure

```
ai-game-studio/
├── studio.py                 # Main CLI interface
├── test_agents.py           # Agent testing harness
│
├── agents/                   # AI agents
│   ├── story_designer.py    # Narrative generation ✅
│   ├── artist_2d.py         # Sprite generation ✅
│   └── code_generator.py    # Code generation ✅
│
├── config/                   # Configuration
│   ├── game_definition.py   # YAML game definitions
│   ├── model_selector.py    # Hardware detection
│   └── local_ai_client.py   # Ollama integration
│
├── examples/                 # Example game YAMLs
│   └── simple_platformer.yaml
│
├── generated_games/          # Output directory
│   └── [your_games]/
│
├── orchestrator/             # Phase 1: Parallel execution
├── engines/                  # Game engine integration
└── requirements.txt          # Dependencies
```

## 💻 Hardware Requirements

### Detected System (Your Setup)
- **RAM:** 128GB ✅ (Perfect for all phases)
- **GPU:** AMD RX 6700 XT (12GB VRAM) ✅
- **Storage:** ~150GB needed for all AI models

### Model Storage by Phase
| Phase | Models | Size | Your System |
|-------|--------|------|-------------|
| **Phase 0** (Current) | llama3.1:70b, codellama:70b | 80 GB | ✅ Ready |
| **Phase 2** (Audio) | MusicGen, AudioCraft, Coqui TTS | +15 GB | ✅ Ready |
| **Phase 3** (Graphics) | SDXL, Stable Video Diffusion | +27 GB | ✅ Ready |
| **Phase 4** (3D) | TripoSR | +5 GB | ✅ Ready |
| **Total** | All models | ~127 GB | ✅ Plenty of space |

**Your hardware can handle all phases!** ✅

### Expected Performance
- Story generation: 1-3 minutes
- Code generation: 1-2 minutes
- Full game (Phase 0): 5-10 minutes
- Full game (Phase 1+): 2-3 minutes (parallel execution)

## 🎯 Development Roadmap

### ✅ Phase 0: Foundation (Weeks 1-3.5) - COMPLETE
**Goal:** Working game generation pipeline with free local AI

**Achievements:**
- Multi-agent architecture
- Free local AI (Ollama integration)
- Hardware auto-detection
- 3 core agents (Story, 2D Art, Code)
- CLI interface

**Output:** 10-minute 2D platformer demos

---

### 🎯 Phase 1: Orchestrator & Parallel Execution (Weeks 4-6) - NEXT
**Goal:** Speed up generation with parallel agent coordination

**Implementation:**
- Orchestrator agent to coordinate all agents
- Async agent support (asyncio)
- Parallel execution (agents run simultaneously)
- Dependency management (Story → Art/Code)
- Progress tracking with real-time updates

**Expected Improvement:**
- Before: 8-10 minutes (sequential)
- After: 3-5 minutes (parallel)

---

### 🎵 Phase 2: Complete Audio Production (Weeks 7-12)
**Goal:** Add professional-quality audio package

**New Agents:**
- Music Composer (MusicGen) - background music, themes
- SFX Designer (AudioCraft) - 50-100 sound effects per game
- Voice Actor (Coqui TTS) - character dialogue

**Output:** Games with full soundtrack, SFX, voice acting

---

### 🎨 Phase 3: Professional Graphics & Cinematics (Weeks 13-20)
**Goal:** Professional-quality visuals and video cinematics

**Upgrades:**
- 2D Artist upgrade (Stable Diffusion XL)
- Cinematic Director agent (video generation)
- 5-10 minute opening/ending cinematics
- 90-second marketing trailer

**Output:** Professional graphics, film-quality cinematics

---

### 🎮 Phase 4: 3D Game Support (Weeks 21-28)
**Goal:** Generate 3D first-person/third-person games

**New Capabilities:**
- 3D Artist Agent (TripoSR)
- 3D Code Generator
- Godot 3D integration
- First-person controller
- 3D level assembly

**Output:** Generate "The Lost Temple" (3D FPS mystery)

---

### ✨ Phase 5: Quality & Polish (Weeks 29-32)
**Goal:** Bug-free, polished, publishable games

**New Agents:**
- QA Testing Agent (automated playtesting)
- Polish Agent (particle effects, screen shake, juice)

**Output:** Professional, bug-free, publishable games

---

### 📦 Phase 6: Publishing & Distribution (Weeks 33-36)
**Goal:** Prepare games for commercial release

**Features:**
- Marketing Agent (Steam store page, promotional materials)
- Multi-platform export (Windows, Mac, Linux)
- Steam integration
- itch.io integration

**Output:** Games ready for commercial sale

---

**Total Timeline:** 36 weeks (9 months) to complete vision

## 🎬 Complete Production House Vision

### Current Output (Week 3.5)
```
Input:  YAML game description
Time:   5-10 minutes
Output: Simple playable demo
Cost:   $0
```

### Target Output (Week 36)
```
Input:  "Create a mystery game in an ancient temple"
Time:   2-4 hours (automated)
Output: Complete Game Package:
        ├── Game.exe (1-2 hour gameplay)
        ├── Professional graphics
        ├── Full soundtrack (10-15 music tracks)
        ├── 100+ sound effects
        ├── Voice acting (all dialogue)
        ├── 5-10 min opening cinematic
        ├── 5-10 min ending cinematic
        ├── Multiple in-game cutscenes
        ├── 90-second trailer
        ├── Polished gameplay
        ├── Bug-free
        └── Steam/itch.io ready
Cost:   $0 (all free local AI)
```

**Replaces:**
- 20-50 person team
- $500K - $2M budget
- 1-2 years development

## 🎨 CLI Commands

```bash
# Generate a game from YAML definition
python studio.py generate <yaml_file> [--output <name>]

# Show system status and available models
python studio.py status

# List all generated games
python studio.py list

# Clean up generated games directory
python studio.py clean
```

### Example Session

```bash
$ python studio.py status
╔══════════════════════════════════════════════════════════════════╗
║              🎮  AI GAME STUDIO v0.2.0  🎮                       ║
║          Generate Complete Games with AI - 100% Free            ║
╚══════════════════════════════════════════════════════════════════╝

📊 SYSTEM STATUS

💻 HARDWARE DETECTED
  RAM: 127.8 GB
  GPU: AMD RX 6700 XT

📦 AVAILABLE MODELS
NAME                    ID              SIZE      MODIFIED
llama3.1:70b           3e19218e97b2    42 GB     2 hours ago
codellama:70b          73ef5e9ddb22    38 GB     1 hour ago

$ python studio.py generate examples/simple_platformer.yaml
╔══════════════════════════════════════════════════════════════════╗
║              🎮  AI GAME STUDIO v0.2.0  🎮                       ║
║          Generate Complete Games with AI - 100% Free            ║
╚══════════════════════════════════════════════════════════════════╝

🚀 Starting game generation...

📋 Game: Temple Explorer
   Genre: 2D Platformer
   Target Duration: 10 minutes

======================================================================
📖 PHASE 1: STORY GENERATION
======================================================================
Generating narrative, characters, and dialogue...

✅ Story complete!
   Characters: 3
   Story Beats: 5
   Saved to: generated_games/temple_explorer/story.json

======================================================================
🎨 PHASE 2: ART GENERATION
======================================================================
Generating game sprites and assets...

✅ Art complete!
   Total sprites: 15
   Saved to: generated_games/temple_explorer/sprites

======================================================================
💻 PHASE 3: CODE GENERATION
======================================================================
Generating game code and mechanics...

✅ Code complete!
   Main file: generated_games/temple_explorer/game/main.py

======================================================================
✨ GAME GENERATION COMPLETE!
======================================================================

📦 Game package: generated_games/temple_explorer

Generated files:
  📖 Story: story.json
  🎨 Sprites: sprites/ (15 files)
  💻 Code: game/main.py

🎮 To play your game:
   cd generated_games/temple_explorer/game
   pip install pygame
   python main.py
```

## 🤝 Contributing

This project is in active development. Current focus: **Phase 1 - Orchestrator implementation**

Interested in contributing? Areas we're working on:
- Orchestrator with parallel execution
- Agent async support
- Progress tracking system

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- **Ollama** - Free local LLM runtime
- **Meta** - Open-source AI models (LLaMA, MusicGen, AudioCraft)
- **Stability AI** - Stable Diffusion
- **Anthropic** - Claude (planning & architecture)

---

**Status:** Week 3.5 Complete ✅ | **Next:** Phase 1 Orchestrator
**Hardware:** 128GB RAM + AMD RX 6700 XT = Perfect ✅
**Cost:** $0 (all free local AI) ✅
**Vision:** Replace entire game studios with AI agents ✅
