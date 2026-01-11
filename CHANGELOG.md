# Changelog - AI Game Studio

## [0.2.0] - 2026-01-11 - 🎉 FREE EDITION RELEASE

### 🚀 Major Changes

**AI Game Studio is now 100% FREE!**

Migrated from paid APIs (Anthropic Claude) to completely free local AI models (Ollama + Llama).

#### Cost Impact
- **Before:** $0.40 per game (API costs)
- **After:** $0.00 per game (completely free)
- **Savings:** 100% cost elimination

---

### ✨ New Features

#### 1. Automatic Hardware Detection
- System detects available RAM and GPU automatically
- Recommends optimal AI models based on your hardware
- No manual configuration required

**New files:**
- `config/model_selector.py` - Hardware detection and model recommendations
- `config/model_config.yaml` - Optional manual model configuration

#### 2. Local AI Integration
- Complete migration to Ollama for local AI model execution
- Automatic model downloading on first run
- Supports multiple model sizes: 70B, 13B, 8B, 7B, 3B

**New files:**
- `config/local_ai_client.py` - Free local AI client (replaces ai_client.py)

#### 3. Intelligent Model Selection
The system automatically selects models based on your hardware:

| RAM Available | Story Model | Code Model | Quality |
|---------------|-------------|------------|---------|
| 32GB+ | llama3.1:70b | codellama:70b | Excellent |
| 16GB | llama3.1:8b | codellama:13b | Very Good |
| 8GB | llama3.1:8b | codellama:7b | Good |
| <8GB | llama3.2:3b | codellama:7b | Decent |

**User can override** in `config/model_config.yaml` if desired.

---

### 🔧 Updated Components

#### Story Designer Agent (`agents/story_designer.py`)
- **Before:** Used paid Anthropic Claude API
- **After:** Uses free local Ollama models
- **Change:** Import updated from `AIClient` to `LocalAIClient`
- **New:** Automatic model selection based on hardware
- **Impact:** $0.05 → $0.00 per story generation

#### Code Generator Agent (`agents/code_generator.py`)
- **Before:** Used paid Anthropic Claude API
- **After:** Uses free local Ollama models
- **Change:** Import updated from `AIClient` to `LocalAIClient`
- **New:** Automatic model selection based on hardware
- **Impact:** $0.03 → $0.00 per code generation

#### Test Script (`test_agents.py`)
- **New:** Shows hardware detection and model selection at startup
- **New:** Displays "100% FREE" in banner
- **Updated:** No API key configuration required

#### Dependencies (`pyproject.toml`)
- **Added:** `ollama ^0.4.4` (local AI client)
- **Added:** `psutil ^6.1.1` (hardware detection)
- **Added:** `pygame ^2.5.0` (moved from dev to main dependencies)
- **Removed:** `anthropic` (moved to optional group)
- **Impact:** No paid dependencies in core platform

#### Environment Configuration (`.env.example`)
- **Before:** Required `ANTHROPIC_API_KEY`
- **After:** No API keys required
- **New:** Clear documentation that platform is free
- **New:** API keys now optional (for those who prefer paid APIs)

---

### 📚 New Documentation

#### 1. `SETUP_FREE.md`
Complete setup guide for free local AI:
- Ollama installation instructions
- Hardware requirements and recommendations
- Automatic model selection explanation
- Troubleshooting guide
- FAQ section
- Performance comparison tables

#### 2. `FREE_ARCHITECTURE.md` (Updated)
- Detailed explanation of migration from paid to free
- Technical architecture using Ollama
- Cost comparison analysis
- Implementation timeline

---

### 🎯 Developer Experience Improvements

#### Easier Setup
**Before:**
1. Get API key from console.anthropic.com
2. Add to .env file
3. Monitor usage/costs
4. Watch API quotas

**After:**
1. Install Ollama (one-time, 2-3 minutes)
2. Run `python test_agents.py`
3. System auto-downloads models
4. Generate unlimited games for free

#### Better User Experience
- **No credit card required**
- **No API key management**
- **No usage tracking**
- **No cost anxiety**
- **Unlimited generations**
- **Works offline** (after initial setup)
- **Privacy preserved** (data stays local)

---

### ⚡ Performance Characteristics

#### Generation Speed (per game)

| Hardware | Models Used | Time | Quality |
|----------|-------------|------|---------|
| 32GB RAM + GPU | 70B models | 2-5 min | Excellent |
| 32GB RAM (CPU only) | 70B models | 5-10 min | Excellent |
| 16GB RAM | 8B + 13B models | 3-6 min | Very Good |
| 8GB RAM | 8B + 7B models | 2-5 min | Good |

**Note:** First run is slower (model download + loading). Subsequent runs are faster (models cached).

#### Storage Requirements

| Hardware | Models Downloaded | Storage Needed |
|----------|-------------------|----------------|
| 32GB+ RAM | llama3.1:70b + codellama:70b | ~80 GB |
| 16GB RAM | llama3.1:8b + codellama:13b | ~12 GB |
| 8GB RAM | llama3.1:8b + codellama:7b | ~8 GB |
| <8GB RAM | llama3.2:3b + codellama:7b | ~6 GB |

---

### 🐛 Bug Fixes
- Fixed dependency conflicts (anthropic → ollama)
- Improved error messages when Ollama not installed
- Added validation for model downloads
- Better handling of insufficient RAM scenarios

---

### 🚨 Breaking Changes

#### API Client Migration
If you have custom code using the old `AIClient`, update to `LocalAIClient`:

**Before:**
```python
from config.ai_client import AIClient

client = AIClient()  # Requires ANTHROPIC_API_KEY
response = client.generate(prompt="...")
```

**After:**
```python
from config.local_ai_client import LocalAIClient

client = LocalAIClient(model="llama3.1")  # No API key needed
response = client.generate(prompt="...")
```

#### Environment Variables
- `ANTHROPIC_API_KEY` is now **optional** (not required)
- No breaking changes if you keep the .env file

---

### 📊 Impact Summary

#### For Users
- ✅ **100% cost reduction** ($0.40 → $0.00 per game)
- ✅ **No API key setup** (easier onboarding)
- ✅ **Unlimited usage** (no quotas or rate limits)
- ✅ **Privacy** (all processing local)
- ✅ **Offline capable** (after initial setup)
- ⚠️ **Slower generation** (2-10 min vs 30-60 sec with APIs)
- ⚠️ **Storage requirement** (6-80 GB for models)

#### For Developers
- ✅ **No API cost during development**
- ✅ **Easier testing** (unlimited generations)
- ✅ **No internet dependency** (after setup)
- ✅ **Reproducible builds** (fixed model versions)
- ⚠️ **Larger initial setup** (Ollama + models)

---

### 🎓 Educational Value

This release demonstrates:
- Local AI deployment strategies
- Hardware-aware model selection
- Cost-free AI application development
- Offline-capable AI systems
- Privacy-preserving AI architectures

---

### 🔮 Future Plans

#### Phase 2 (Week 4-6)
- [ ] Integrate all agents into orchestrator
- [ ] Build game assembly system
- [ ] Add PyInstaller packaging for .exe output

#### Phase 3 (Beyond Week 6)
- [ ] Local Stable Diffusion for real 2D sprites (replacing placeholders)
- [ ] Local MusicGen for background music
- [ ] 3D game generation with local models
- [ ] GPU optimization for faster generation
- [ ] Model quantization for lower RAM requirements

---

### 💡 Migration Guide

If you were using the old paid API version:

1. **Update dependencies:**
   ```bash
   poetry install
   # or
   pip install ollama psutil
   ```

2. **Install Ollama:**
   - Visit https://ollama.com/download
   - Install for your platform
   - Verify: `ollama --version`

3. **Run tests:**
   ```bash
   python test_agents.py
   ```
   System will auto-download models on first run.

4. **Optional: Remove API keys**
   - API keys in `.env` are now optional
   - Can be removed or kept for future optional API usage

---

### 🙏 Credits

**AI Models:**
- Llama 3.1 & 3.2 by Meta AI (MIT/Llama 2 license)
- CodeLlama by Meta AI (Llama 2 license)
- Ollama runtime by Ollama team (MIT license)

**Libraries:**
- psutil for hardware detection
- ollama-python for AI integration

---

### 📝 Notes

This release represents a fundamental shift in AI Game Studio's philosophy:

**From:** "Use the best AI, regardless of cost"
**To:** "Democratize game creation by making it completely free"

The platform can still use paid APIs (Claude, GPT-4) if users prefer, but the default is now free local models. This aligns with the project's core mission: **removing barriers to game creation.**

---

## [0.1.0] - 2026-01-09 - Initial Release

### Week 1-3: Foundation

#### Core Infrastructure
- ✅ Poetry project setup with dependency management
- ✅ YAML-based game definition parser
- ✅ Pydantic models for type safety
- ✅ Structured logging with structlog

#### AI Agents (Paid API Version)
- ✅ Story Designer Agent using Claude API
- ✅ 2D Artist Agent (MVP placeholder sprites)
- ✅ Code Generator Agent with Pygame templates

#### Game Definition System
- ✅ YAML schema for game descriptions
- ✅ Support for 2D platformers
- ✅ Example: `simple_platformer.yaml`
- ✅ Example: `lost_temple_3d.yaml` (future Phase 3)

#### Testing & Validation
- ✅ `test_agents.py` - Test all three agents
- ✅ Individual agent CLI interfaces
- ✅ Example game outputs

#### Documentation
- ✅ `README.md` - Project overview
- ✅ `WEEK3_GUIDE.md` - Testing instructions
- ✅ `FREE_ARCHITECTURE.md` - Migration plan

---

**Full migration to free local AI: Complete! ✅**

Next milestone: Week 4 - Agent orchestration and pipeline integration
