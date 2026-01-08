#  (The Scorer Builder)
import os
import sys
import subprocess

# ================= CONFIGURATION =================
INPUT_TEXT = "training_script.txt"
OUTPUT_SCORER = "model/custom.scorer"
BASE_MODEL_DIR = "model/base"
# =================================================

def main():
    print("🛠️  Building Custom Language Model (Scorer)...")
    
    if not os.path.exists(INPUT_TEXT):
        print(f"❌ {INPUT_TEXT} not found.")
        sys.exit(1)

    # 1. Create ARPA file using KenLM
    print("📝 Step 1: Creating ARPA model...")
    # We use 'kenlm' command line tool. 
    # If you installed via pip, the binary might be in .local/bin
    cmd_arpa = [
        "lmplz", 
        "-o", "5", 
        "--text", INPUT_TEXT, 
        "--arpa", "temp.arpa"
    ]
    
    try:
        subprocess.run(cmd_arpa, check=True)
    except FileNotFoundError:
        print("❌ 'lmplz' not found. Please install KenLM.")
        print("   Arch: sudo pacman -S kenlm")
        print("   Pip: uv pip install 'kenlm @ https://github.com/kpu/kenlm/archive/master.zip'")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creating ARPA: {e}")
        sys.exit(1)

    # 2. Build Scorer using Vosk tools
    print("🎁 Step 2: Creating Scorer...")
    # Check for vocab file in base model
    vocab_path = os.path.join(BASE_MODEL_DIR, "graph", "words.txt")
    
    cmd_scorer = [
        "python", "-m", "vosk.lm", 
        "--model-path", "temp.arpa",
        "--vocab", vocab_path,
        "--output", OUTPUT_SCORER
    ]
    
    try:
        subprocess.run(cmd_scorer, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creating Scorer: {e}")
        print("   (Often due to missing system dependencies for Vosk builder)")
        sys.exit(1)
        
    # Cleanup
    if os.path.exists("temp.arpa"):
        os.remove("temp.arpa")

    print(f"✅ Success! Custom Scorer saved to: {OUTPUT_SCORER}")
    print(f"👉 Update your 'dictate.py' SCORER_PATH to use this file.")

if __name__ == "__main__":
    main()