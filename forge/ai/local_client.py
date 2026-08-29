"""Local AI client using Ollama (free, runs locally, no API costs)."""

import subprocess
from typing import Optional
import structlog

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("⚠️  ollama package not installed. Install with: pip install ollama")

logger = structlog.get_logger()


class LocalAIClient:
    """
    Client for local AI models using Ollama.

    This is completely FREE - no API keys, no costs, runs offline.

    Requires:
    1. Ollama installed (https://ollama.com)
    2. Model downloaded (ollama pull llama3.1)
    """

    def __init__(self, model: str = "llama3.1"):
        """
        Initialize local AI client.

        Args:
            model: Ollama model name (default: llama3.1)
        """
        if not OLLAMA_AVAILABLE:
            raise ImportError(
                "Ollama package not installed. Run: pip install ollama"
            )

        self.model = model
        self._check_ollama_installed()
        self._check_model_available()
        logger.info("local_ai_client_initialized", model=model, cost="$0 (free!)")

    def _check_ollama_installed(self):
        """Check if Ollama is installed, guide user to install if not."""
        try:
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=5,
            )
            if result.returncode != 0:
                raise RuntimeError("Ollama command failed")

            logger.info("ollama_detected", status="installed")

        except (FileNotFoundError, subprocess.TimeoutExpired, RuntimeError):
            print("\n" + "=" * 70)
            print("📥 OLLAMA NOT FOUND - AUTOMATIC SETUP REQUIRED")
            print("=" * 70)
            print("\nOllama is a free, local AI runtime. You need it to run AI Game Studio.")
            print("Don't worry - it's quick and completely free!\n")

            print("🔧 AUTO-SETUP STEPS:")
            print("1. Visit: https://ollama.com/download")
            print("2. Download Ollama for Windows (one-click installer)")
            print("3. Run the installer")
            print("4. Come back and run this script again\n")

            print("⏱️  Estimated time: 2-3 minutes")
            print("💰 Cost: $0 (free forever)")
            print("📦 Size: ~500MB\n")

            print("After installing Ollama, this app will auto-download the AI model.")
            print("=" * 70 + "\n")

            raise RuntimeError(
                "Ollama not installed. Please follow the setup steps above."
            )

    def _check_model_available(self):
        """Check if the model is downloaded, auto-download if not."""
        try:
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=5,
            )
            models = result.stdout.lower()

            if self.model.lower() not in models:
                print("\n" + "=" * 70)
                print(f"[DOWNLOAD] AUTO-DOWNLOADING AI MODEL: {self.model}")
                print("=" * 70)
                print(f"\n[INFO] This is a ONE-TIME download (~4.7 GB)")
                print("[INFO] After this, everything runs instantly and FREE!")
                print("[INFO] Grab a coffee - this might take 5-10 minutes...\n")

                logger.info(
                    "model_auto_downloading",
                    model=self.model,
                    size="~4.7GB",
                )

                # Auto-download the model
                download_process = subprocess.Popen(
                    ["ollama", "pull", self.model],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding='utf-8',
                    errors='replace'  # Replace characters that can't be decoded
                )

                # Show progress (filter out Unicode spinner chars for Windows)
                for line in download_process.stdout:
                    # Remove Unicode characters that Windows console can't handle
                    safe_line = line.encode('ascii', errors='ignore').decode('ascii').strip()
                    if safe_line and not safe_line.startswith('pulling manifest'):
                        print(f"   {safe_line}")

                download_process.wait()

                if download_process.returncode == 0:
                    print("\n" + "=" * 70)
                    print(f"[SUCCESS] MODEL DOWNLOADED: {self.model}")
                    print("=" * 70)
                    print("\n[INFO] Setup complete! You can now generate unlimited games for FREE!")
                    print("[INFO] No API keys, no costs, no limits.\n")
                    logger.info("model_downloaded_successfully", model=self.model)
                else:
                    raise RuntimeError(f"Failed to download model: {self.model}")
            else:
                logger.info("model_available", model=self.model)

        except Exception as e:
            logger.error("model_setup_failed", error=str(e))
            raise RuntimeError(
                f"Failed to set up model {self.model}. Error: {e}"
            )

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        num_predict: Optional[int] = None,
    ) -> str:
        """
        Generate text using local Ollama model.

        Args:
            prompt: The user prompt
            system: Optional system prompt
            temperature: Sampling temperature (0.0 to 1.0)
            num_predict: Maximum number of tokens to generate

        Returns:
            Generated text
        """
        try:
            logger.info(
                "llm_generate_start_local",
                prompt_length=len(prompt),
                model=self.model,
            )

            # Build messages
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})

            # Build options
            options = {"temperature": temperature}
            if num_predict:
                options["num_predict"] = num_predict

            # Call Ollama
            response = ollama.chat(
                model=self.model,
                messages=messages,
                options=options,
            )

            response_text = response["message"]["content"]

            logger.info(
                "llm_generate_complete_local",
                response_length=len(response_text),
                model=self.model,
                cost="$0.00",
            )

            return response_text

        except Exception as e:
            logger.error("llm_generate_failed_local", error=str(e))
            raise

    async def generate_async(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
    ) -> str:
        """
        Generate text asynchronously (Ollama doesn't support async yet, so we fake it).

        Args:
            prompt: The user prompt
            system: Optional system prompt
            temperature: Sampling temperature

        Returns:
            Generated text
        """
        # Ollama Python client doesn't have async support yet
        # For now, just call synchronous version
        return self.generate(prompt, system, temperature)


# Test function
def test_local_ai():
    """Test local AI connection."""
    try:
        print("🧪 Testing Local AI (Ollama)...\n")

        print("1️⃣ Creating client...")
        client = LocalAIClient()
        print(f"   ✅ Model: {client.model}")

        print("\n2️⃣ Generating test response...")
        response = client.generate("Say 'Hello from local AI!' in one creative sentence.")
        print(f"   ✅ Response: {response}\n")

        print("=" * 60)
        print("✅ LOCAL AI WORKING!")
        print("=" * 60)
        print("\nYou can now generate games completely free!")
        print("No API keys, no costs, runs offline.\n")
        return True

    except Exception as e:
        print(f"\n❌ Local AI test failed: {e}\n")
        print("Setup instructions:")
        print("1. Install Ollama: https://ollama.com/download")
        print("2. Download model: ollama pull llama3.1")
        print("3. Install Python client: pip install ollama\n")
        return False


if __name__ == "__main__":
    test_local_ai()
