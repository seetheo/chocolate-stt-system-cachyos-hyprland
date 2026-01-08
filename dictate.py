#  (The Typist)
import os
import sys
import queue
import subprocess
import vosk
import sounddevice as sd
from deepmultilingualpunctuation import PunctuationModel
from colorama import Fore, Style, init

init(autoreset=True)

MODEL_PATH = "model/base" 
SCORER_PATH = "model/custom.scorer" # Will be created by train.py

print("🎙️  Loading Models...")
try:
    model = vosk.Model(MODEL_PATH)
    punct_model = PunctuationModel()
    print(f"{Fore.GREEN}✅ Models Loaded.{Style.RESET_ALL}")
except Exception as e:
    print(f"{Fore.RED}❌ Error: {e}{Style.RESET_ALL}")
    sys.exit(1)

q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(status, file=sys.stderr)
    q.put(bytes(indata))

def type_text(text):
    if not text.strip(): return
    try:
        subprocess.run(["wtype", text.strip()])
    except FileNotFoundError:
        print(f"{Fore.YELLOW}⚠️  'wtype' not found.{Style.RESET_ALL}")

def main():
    try:
        with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                               channels=1, callback=callback):
            print(f"{Fore.GREEN}▶️  LISTENING (Press Ctrl+C to Stop){Style.RESET_ALL}")
            rec = vosk.KaldiRecognizer(model, 16000)
            
            while True:
                data = q.get()
                if rec.AcceptWaveform(data):
                    result_json = rec.Result()
                    text = eval(result_json).get("text", "")
                    if text:
                        final = punct_model.restore_punctuation(text)
                        print(f"🗣️  {final}")
                        type_text(final + " ")
    except KeyboardInterrupt:
        print("\n🛑 Stopped.")

if __name__ == "__main__":
    main()