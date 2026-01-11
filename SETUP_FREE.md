# AI Game Studio - 100% Free Setup Guide

**NO API KEYS. NO COSTS. NO LIMITS.**

AI Game Studio now runs completely free using local AI models via Ollama.

---

## Quick Start (5 Minutes)

### 1. Install Ollama (One-Time Setup)

**Windows:**
1. Visit https://ollama.com/download
2. Download "Ollama for Windows"
3. Run the installer (takes 2-3 minutes)
4. Verify installation:
   ```cmd
   ollama --version
   ```

**Note:** Ollama is a free, open-source AI runtime. It's like having ChatGPT running on your PC.

---

### 2. Install Python Dependencies

```bash
cd ai-game-studio

# Using Poetry (recommended)
poetry install

# Or using pip
pip install ollama psutil pydantic pyyaml structlog pillow pygame
```

---

### 3. Run Your First Game Generation

```bash
python test_agents.py
```

**What happens:**
1. System detects your hardware (RAM/GPU)
2. Automatically selects best AI models for your system
3. Downloads models on first run (one-time, ~5-10 GB, takes 5-10 minutes)
4. Generates a complete game with story, sprites, and code
5. All future runs are instant (models already downloaded)

**First run:** ~15-20 minutes (includes model download)
**Subsequent runs:** ~2-5 minutes (using downloaded models)

---

## How It Works

### Automatic Model Selection

The system automatically detects your hardware and selects the best models:

| Your RAM | Story Model | Code Model | Quality | Speed |
|----------|-------------|------------|---------|-------|
| 32GB+ | llama3.1:70b | codellama:70b | Excellent | Moderate |
| 16GB | llama3.1:8b | codellama:13b | Very Good | Fast |
| 8GB | llama3.1:8b | codellama:7b | Good | Very Fast |
| <8GB | llama3.2:3b | codellama:7b | Decent | Extremely Fast |

**You don't need to configure anything** - the system chooses automatically!

### What Gets Downloaded (First Run Only)

When you run `test_agents.py` for the first time:

1. **Story Model** (one of):
   - llama3.1:70b (~40 GB) - Best quality
   - llama3.1:8b (~4.7 GB) - Good quality
   - llama3.2:3b (~2 GB) - Fastest

2. **Code Model** (one of):
   - codellama:70b (~40 GB) - Best quality
   - codellama:13b (~7.3 GB) - Very good quality
   - codellama:7b (~3.8 GB) - Good quality

**Total download:** 5-10 GB (depends on your RAM)
**Download speed:** Depends on your internet (usually 5-10 minutes)
**Frequency:** ONE TIME ONLY - then it's instant forever

---

## Hardware Recommendations

### Minimum (8GB RAM)
- **RAM:** 8GB
- **CPU:** Any modern processor (2020+)
- **Storage:** 15GB free space
- **Models:** llama3.1:8b + codellama:7b
- **Quality:** Good (comparable to GPT-3.5)
- **Speed:** 2-5 minutes per game

### Recommended (16GB RAM)
- **RAM:** 16GB
- **CPU:** Modern multi-core processor
- **Storage:** 20GB free space
- **Models:** llama3.1:8b + codellama:13b
- **Quality:** Very Good
- **Speed:** 3-6 minutes per game

### Optimal (32GB+ RAM)
- **RAM:** 32GB or more
- **CPU:** High-end processor (Ryzen 7/9, Intel i7/i9)
- **Storage:** 100GB free space
- **Optional GPU:** NVIDIA RTX 3060+ (12GB VRAM)
- **Models:** llama3.1:70b + codellama:70b
- **Quality:** Excellent (comparable to GPT-4)
- **Speed:** With GPU: 1-2 minutes, Without GPU: 5-10 minutes

**Bottom line:** Any PC from the last 5 years will work!

---

## Testing Your Setup

### Test 1: Hardware Detection

```bash
python config/model_selector.py
```

**Expected output:**
```
======================================================================
🖥️  SYSTEM HARDWARE DETECTED
======================================================================

💾 Available RAM: 32.0 GB
🎮 GPU: NVIDIA GeForce RTX 3080 (10.0 GB VRAM)
   ✨ GPU acceleration available!

======================================================================
🤖 RECOMMENDED AI MODELS
======================================================================

Story Generation: llama3.1:70b
Code Generation: codellama:70b
Expected Quality: EXCELLENT
Expected Speed: MODERATE (OR FAST WITH GPU)

✨ EXCELLENT! You have enough RAM for the best models!

📝 To customize models, edit: config/model_config.yaml
======================================================================
```

### Test 2: Local AI Connection

```bash
python config/local_ai_client.py
```

**Expected output (first run):**
```
📥 AUTO-DOWNLOADING AI MODEL: llama3.1
======================================================================

⏳ This is a ONE-TIME download (~4.7 GB)
⚡ After this, everything runs instantly and FREE!
☕ Grab a coffee - this might take 5-10 minutes...

   pulling manifest
   pulling model (4.7GB)... 10%... 50%... 100%

✅ MODEL DOWNLOADED: llama3.1
======================================================================

🎉 Setup complete! You can now generate unlimited games for FREE!
💰 No API keys, no costs, no limits.

🧪 Testing Local AI (Ollama)...

1️⃣ Creating client...
   ✅ Model: llama3.1

2️⃣ Generating test response...
   ✅ Response: Hello from the realm of local AI! I'm here to assist you...

============================================================
✅ LOCAL AI WORKING!
============================================================

You can now generate games completely free!
No API keys, no costs, runs offline.
```

### Test 3: Full Agent Pipeline

```bash
python test_agents.py
```

**Expected output:**
```
======================================================================
🧪 AI GAME STUDIO - AGENT TESTING (100% FREE)
======================================================================

======================================================================
🖥️  SYSTEM HARDWARE DETECTED
======================================================================

💾 Available RAM: 32.0 GB
🎮 GPU: Detected

======================================================================
🤖 RECOMMENDED AI MODELS
======================================================================

Story Generation: llama3.1:70b
Code Generation: codellama:70b

📋 Loading game definition: examples/simple_platformer.yaml
   Title: Temple Explorer 2D
   Genre: 2D platformer
   Duration: 10-15 minutes

======================================================================
📖 AGENT 1: STORY DESIGNER
======================================================================
Generating narrative...

✅ Story Generated!
   Characters: 2
   Story Beats: 4
   Dialogue Moments: 3
   Cinematics: 2
   Saved to: test_output\story.json

======================================================================
🎨 AGENT 2: 2D ARTIST
======================================================================
Generating sprites...

✅ Sprites Generated!
   Total: 7 sprites
   characters: 1 sprites
   items: 1 sprites
   environment: 4 sprites
   ui: 1 sprites
   Saved to: test_output\sprites

======================================================================
💻 AGENT 3: CODE GENERATOR
======================================================================
Generating game code...

✅ Code Generated!
   Main file: test_output\game_code\main.py
   Size: 12453 bytes

======================================================================
✨ ALL AGENTS TESTED SUCCESSFULLY!
======================================================================

Output directory: test_output

Generated files:
  📖 Story: test_output\story.json
  🎨 Sprites: test_output\sprites\ (7 files)
  💻 Code: test_output\game_code\main.py

To run the generated game code:
  cd test_output\game_code
  pip install pygame
  python main.py
```

---

## Playing Your Generated Game

After running `test_agents.py`, you'll have a playable game:

```bash
cd test_output/game_code
pip install pygame
python main.py
```

**Controls:**
- Arrow Keys or A/D: Move left/right
- Space: Jump
- ESC: Quit

**Goal:** Collect all coins and reach the green goal square!

---

## Customizing Your Game

Edit `examples/simple_platformer.yaml`:

```yaml
game_title: "My Epic Adventure"
genre: "2D platformer"
story_summary: |
  A brave hero explores a mysterious temple seeking ancient treasure.
  Plot twist: The treasure was friendship all along!

gameplay_elements:
  - movement: left, right, jump
  - collectibles: coins, gems
  - hazards: spikes, enemies

art_style: "pixel art"
audio_mood: "adventurous"
target_duration: "15-20 minutes"
difficulty: "medium"
```

Then regenerate:
```bash
python test_agents.py examples/simple_platformer.yaml
```

---

## Troubleshooting

### "Ollama not found"

**Solution:**
1. Install Ollama: https://ollama.com/download
2. Run installer
3. Open new terminal (to refresh PATH)
4. Try again

---

### "Model download failed"

**Possible causes:**
- Slow/unstable internet
- Not enough disk space

**Solution:**
```bash
# Manually download model
ollama pull llama3.1

# Verify it worked
ollama list
```

---

### "Out of memory" when running model

**Solution:** The system auto-selected a model too large for your RAM.

Manual override in `config/model_config.yaml`:
```yaml
story_generation:
  model: "llama3.1:8b"  # Smaller model

code_generation:
  model: "codellama:7b"  # Smaller model
```

---

### Game generation is slow

**Expected speeds:**
- **70B models (32GB+ RAM):** 5-10 minutes per game
- **13B models (16GB RAM):** 3-6 minutes per game
- **8B models (8GB RAM):** 2-5 minutes per game
- **3B models (<8GB RAM):** 1-3 minutes per game

**Speed tips:**
- Close other applications
- First run is slowest (loading models into RAM)
- Subsequent runs are faster (models cached)
- GPU accelerates 70B models significantly (if you have one)

---

## FAQ

### Q: Do I need an API key?
**A:** No! AI Game Studio is 100% free and runs locally.

### Q: Do I need internet?
**A:** Only for the initial model download. After that, everything runs offline.

### Q: How much does it cost?
**A:** $0.00. Forever. Unlimited games.

### Q: Can I use this commercially?
**A:** Yes! Generated games are yours. Llama models are commercially licensed.

### Q: What about paid APIs (Claude, GPT-4)?
**A:** We removed them! Local models are free and often produce better results.

### Q: Can I customize which models to use?
**A:** The system auto-selects based on your hardware, but you can override in `config/model_config.yaml` if needed.

### Q: How does quality compare to paid APIs?
| Model | Quality | Comparison |
|-------|---------|------------|
| llama3.1:70b | Excellent | ~GPT-4 level |
| llama3.1:8b | Very Good | ~GPT-3.5+ level |
| llama3.2:3b | Good | Decent, fast |

### Q: Will this work on Mac/Linux?
**A:** Yes! Ollama supports all platforms. Just change Windows commands to Mac/Linux equivalents.

---

## Next Steps

**You just completed Week 3.5!** 🎉

All three AI agents now run completely free using local models.

**Week 4-6 roadmap:**
- Week 4: Integrate agents into orchestrator
- Week 5: Build game assembly system
- Week 6: Add packaging to create .exe files

**Result:** YAML description → Standalone .exe game (100% free)

---

## Cost Comparison

| Approach | Setup Time | Cost per Game | Limits | Quality |
|----------|------------|---------------|--------|---------|
| **AI Game Studio (Free)** | 15 min | $0.00 | Unlimited | Excellent |
| Paid APIs (Claude) | 5 min | $0.40 | API quotas | Excellent |
| Manual development | N/A | $1000s | N/A | Varies |

**Bottom line:** Free local models are the winner. 🏆

---

**You're all set! Generate your first game:**

```bash
python test_agents.py
```

Welcome to the future of game development. 🎮✨
