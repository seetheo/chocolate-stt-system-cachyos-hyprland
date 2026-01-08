#  (The Typist)
import os
import sys
import json
import queue
import subprocess
import shutil
import vosk
import sounddevice as sd
from deepmultilingualpunctuation import PunctuationModel
from colorama import Fore, Style, init

init(autoreset=True)

MODEL_PATH = "model/base" 
SCORER_PATH = "model/custom.scorer" # Will be created by train.py

print("🎙️  Loading Models...")

# Check if model exists
if not os.path.exists(MODEL_PATH):
    print(f"{Fore.RED}❌ Model directory not found: {MODEL_PATH}{Style.RESET_ALL}")
    print("   Please run ./setup.sh to download the base model.")
    sys.exit(1)

# Check if custom scorer exists
use_custom_scorer = False
if os.path.exists(SCORER_PATH):
    print(f"{Fore.BLUE}📦 Custom scorer found: {SCORER_PATH}{Style.RESET_ALL}")
    use_custom_scorer = True
else:
    print(f"{Fore.YELLOW}⚠️  Custom scorer not found: {SCORER_PATH}{Style.RESET_ALL}")
    print("   Using base model only. Run 'uv run python train.py' to create custom scorer.")
    print("   Press Enter to continue, or Ctrl+C to cancel...")
    try:
        input()
    except KeyboardInterrupt:
        print("\n🛑 Cancelled.")
        sys.exit(0)

try:
    model = vosk.Model(MODEL_PATH)
    punct_model = PunctuationModel()
    print(f"{Fore.GREEN}✅ Models Loaded.{Style.RESET_ALL}")
except Exception as e:
    print(f"{Fore.RED}❌ Error loading models: {e}{Style.RESET_ALL}")
    sys.exit(1)

q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(f"Stream status: {status}", file=sys.stderr)
    q.put(bytes(indata))

def type_text(text):
    if not text.strip(): return
    
    # Check if wtype is available on first call
    if not hasattr(type_text, '_wtype_available'):
        if shutil.which('wtype'):
            type_text._wtype_available = True
        else:
            type_text._wtype_available = False
            print(f"{Fore.YELLOW}⚠️  'wtype' not found. Text will not be typed.{Style.RESET_ALL}")
            print(f"   Install with: sudo pacman -S wtype")
    
    if not type_text._wtype_available:
        return  # Skip typing if wtype is not available
    
    try:
        subprocess.run(["wtype", text.strip()], check=True)
    except subprocess.CalledProcessError as e:
        print(f"{Fore.YELLOW}⚠️  Failed to type text (exit code: {e.returncode}){Style.RESET_ALL}")
    except FileNotFoundError:
        print(f"{Fore.YELLOW}⚠️  'wtype' not found. Text will not be typed.{Style.RESET_ALL}")
        type_text._wtype_available = False

def main():
    try:
        with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                               channels=1, callback=callback):
            print(f"{Fore.GREEN}▶️  LISTENING (Press Ctrl+C to Stop){Style.RESET_ALL}")
            
            # Initialize recognizer with or without custom scorer
            if use_custom_scorer:
                print(f"📦 Using custom scorer: {SCORER_PATH}")
                rec = vosk.KaldiRecognizer(model, 16000, SCORER_PATH)
            else:
                print(f"📦 Using base model only")
                rec = vosk.KaldiRecognizer(model, 16000)
            
            while True:
                data = q.get()
                if rec.AcceptWaveform(data):
                    result_json = rec.Result()
                    # Use json.loads instead of eval for security
                    result = json.loads(result_json)
                    text = result.get("text", "")
                    if text:
                        final = punct_model.restore_punctuation(text)
                        print(f"🗣️  {final}")
                        type_text(final + " ")
    except KeyboardInterrupt:
        print("\n🛑 Stopped.")
    except OSError as e:
        print(f"\n{Fore.RED}❌ Audio device error: {e}{Style.RESET_ALL}")
        print("   Please check microphone permissions and audio device.")
        sys.exit(1)
    except Exception as e:
        print(f"\n{Fore.RED}❌ Unexpected error: {e}{Style.RESET_ALL}")
        sys.exit(1)

if __name__ == "__main__":
    main()