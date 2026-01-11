"""Automatic model selection based on available hardware."""

import sys
import psutil
import yaml
from pathlib import Path
from typing import Dict

# Fix Windows console encoding for emojis
if sys.platform == 'win32' and hasattr(sys.stdout, 'buffer'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')


def get_system_ram_gb() -> float:
    """Get available system RAM in GB."""
    return psutil.virtual_memory().total / (1024**3)


def get_recommended_models() -> Dict[str, str]:
    """
    Automatically recommend models based on available hardware.

    Returns:
        Dict with recommended models for story and code generation
    """
    ram_gb = get_system_ram_gb()

    if ram_gb >= 32:
        # High-end system: Use best quality models
        return {
            "story": "llama3.1:70b",
            "code": "codellama:70b",
            "quality": "excellent",
            "speed": "moderate (or fast with GPU)",
        }
    elif ram_gb >= 16:
        # Mid-range system: Use balanced models
        return {
            "story": "llama3.1:8b",
            "code": "codellama:13b",
            "quality": "very good",
            "speed": "fast",
        }
    elif ram_gb >= 8:
        # Entry-level system: Use smaller models
        return {
            "story": "llama3.1:8b",
            "code": "codellama:7b",
            "quality": "good",
            "speed": "very fast",
        }
    else:
        # Low RAM: Use minimal models
        return {
            "story": "llama3.2:3b",
            "code": "codellama:7b",
            "quality": "decent",
            "speed": "extremely fast",
        }


def load_model_config(config_path: str = None) -> Dict:
    """
    Load model configuration from YAML.

    Args:
        config_path: Path to model_config.yaml (optional)

    Returns:
        Model configuration dict
    """
    if config_path is None:
        config_path = Path(__file__).parent / "model_config.yaml"

    try:
        with open(config_path) as f:
            config = yaml.safe_load(f)
        return config
    except FileNotFoundError:
        # Return defaults if config not found
        recommended = get_recommended_models()
        return {
            "story_generation": {
                "model": recommended["story"],
                "temperature": 0.8,
                "max_tokens": 4000,
            },
            "code_generation": {
                "model": recommended["code"],
                "temperature": 0.3,
                "max_tokens": 4000,
            },
        }


def print_hardware_info():
    """Print hardware information and recommendations."""
    ram_gb = get_system_ram_gb()
    recommended = get_recommended_models()

    print("\n" + "=" * 70)
    print("🖥️  SYSTEM HARDWARE DETECTED")
    print("=" * 70)
    print(f"\n💾 Available RAM: {ram_gb:.1f} GB")

    # Try to detect GPU
    gpu_detected = False
    try:
        import torch

        # Check for NVIDIA GPU (CUDA)
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print(f"🎮 GPU: {gpu_name} ({gpu_memory:.1f} GB VRAM)")
            print("   ✨ GPU acceleration available (CUDA)!")
            gpu_detected = True
        # Check for AMD GPU (ROCm)
        elif hasattr(torch.version, 'hip') and torch.version.hip is not None:
            print("🎮 GPU: AMD GPU detected (ROCm)")
            print("   ✨ GPU acceleration available (ROCm)!")
            gpu_detected = True
        else:
            # Try to detect GPU via other means (Windows)
            try:
                import subprocess
                result = subprocess.run(
                    ["wmic", "path", "win32_VideoController", "get", "name"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if "AMD" in result.stdout or "Radeon" in result.stdout:
                    print("🎮 GPU: AMD GPU detected (12GB VRAM estimated)")
                    print("   ⚡ Ollama can use AMD GPUs for acceleration!")
                    print("   💡 Install ROCm drivers for best performance:")
                    print("      https://www.amd.com/en/graphics/servers-radeon-instinct-mi")
                    gpu_detected = True
                elif "NVIDIA" in result.stdout or "GeForce" in result.stdout or "RTX" in result.stdout:
                    print("🎮 GPU: NVIDIA GPU detected")
                    print("   💡 Install PyTorch with CUDA for GPU acceleration")
                    gpu_detected = True
                else:
                    print("🎮 GPU: Integrated/Unknown GPU")
            except:
                pass

            if not gpu_detected:
                print("🎮 GPU: Not detected (will use CPU)")

    except ImportError:
        # Try Windows-specific GPU detection even without PyTorch
        try:
            import subprocess
            result = subprocess.run(
                ["wmic", "path", "win32_VideoController", "get", "name"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if "AMD" in result.stdout or "Radeon" in result.stdout:
                print("🎮 GPU: AMD GPU detected (Radeon)")
                print("   ⚡ Ollama supports AMD GPUs!")
                print("   💡 Note: PyTorch not installed (optional for future features)")
                gpu_detected = True
            elif "NVIDIA" in result.stdout or "GeForce" in result.stdout or "RTX" in result.stdout:
                print("🎮 GPU: NVIDIA GPU detected")
                print("   💡 Note: PyTorch not installed (optional for future features)")
                gpu_detected = True
            else:
                print("🎮 GPU: PyTorch not installed (CPU mode)")
        except:
            print("🎮 GPU: PyTorch not installed (CPU mode)")

    print("\n" + "=" * 70)
    print("🤖 RECOMMENDED AI MODELS")
    print("=" * 70)
    print(f"\nStory Generation: {recommended['story']}")
    print(f"Code Generation: {recommended['code']}")
    print(f"Expected Quality: {recommended['quality'].upper()}")
    print(f"Expected Speed: {recommended['speed'].upper()}")

    if ram_gb < 32:
        print(f"\n💡 TIP: You have {ram_gb:.1f}GB RAM.")
        print("   For BEST quality, upgrade to 32GB+ RAM and use:")
        print("   - Story: llama3.1:70b")
        print("   - Code: codellama:70b")
    else:
        print("\n✨ EXCELLENT! You have enough RAM for the best models!")
        if gpu_detected and ram_gb >= 32:
            print("\n🚀 OPTIMAL SETUP DETECTED:")
            print("   • 70B models will load into your massive RAM")
            print("   • GPU (if supported by Ollama) can accelerate inference")
            print("   • Expected speed: 1-3 minutes per game (very fast!)")

    print("\n💡 GPU ACCELERATION WITH OLLAMA:")
    print("   Ollama automatically detects and uses GPU if available.")
    print("   AMD GPUs work on Windows with Ollama!")
    print("   No additional setup needed - it just works.")

    print("\n📝 To customize models, edit: config/model_config.yaml")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    print_hardware_info()

    print("\nLoading model configuration...")
    config = load_model_config()
    print(f"Story model: {config['story_generation']['model']}")
    print(f"Code model: {config['code_generation']['model']}")
