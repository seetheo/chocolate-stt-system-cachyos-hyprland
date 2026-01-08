#  (The Scorer Builder)
import os
import sys
import subprocess
import shutil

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
    
    # Ensure output directory exists
    output_dir = os.path.dirname(OUTPUT_SCORER)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    # 1. Create ARPA file using KenLM
    print("📝 Step 1: Creating ARPA model...")
    
    # Check if lmplz is available
    lmplz_paths = ["lmplz"]
    # Also check common pip installation locations
    home = os.path.expanduser("~")
    lmplz_paths.extend([
        os.path.join(home, ".local", "bin", "lmplz"),
        os.path.join(home, ".local", "uv", "bin", "lmplz"),
    ])
    
    lmplz_cmd = None
    for path in lmplz_paths:
        if os.path.exists(path) or shutil.which(path):
            lmplz_cmd = path
            break
    
    if not lmplz_cmd:
        print("❌ 'lmplz' not found. Please install KenLM.")
        print("   Arch: sudo pacman -S kenlm")
        print("   Pip: uv pip install 'kenlm @ https://github.com/kpu/kenlm/archive/master.zip'")
        sys.exit(1)
    
    cmd_arpa = [
        lmplz_cmd, 
        "-o", "5", 
        "--text", INPUT_TEXT, 
        "--arpa", "temp.arpa"
    ]
    
    try:
        result = subprocess.run(cmd_arpa, check=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creating ARPA model")
        print(f"   Return code: {e.returncode}")
        if e.stdout:
            print(f"   Stdout: {e.stdout}")
        if e.stderr:
            print(f"   Stderr: {e.stderr}")
        sys.exit(1)

    # 2. Build Scorer using Vosk tools
    print("🎁 Step 2: Creating Scorer...")
    
    # Check for vocab file in base model
    vocab_path = os.path.join(BASE_MODEL_DIR, "graph", "words.txt")
    
    if not os.path.exists(vocab_path):
        print(f"❌ Vocabulary file not found: {vocab_path}")
        print(f"   Please run ./setup.sh to download the base model.")
        sys.exit(1)
    
    if not os.path.exists("temp.arpa"):
        print(f"❌ ARPA file not found: temp.arpa")
        print(f"   Step 1 failed to create the ARPA model.")
        sys.exit(1)
    
    cmd_scorer = [
        "python", "-m", "vosk.lm", 
        "--model-path", "temp.arpa",
        "--vocab", vocab_path,
        "--output", OUTPUT_SCORER
    ]
    
    try:
        result = subprocess.run(cmd_scorer, check=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creating Scorer")
        print(f"   Return code: {e.returncode}")
        if e.stdout:
            print(f"   Stdout: {e.stdout}")
        if e.stderr:
            print(f"   Stderr: {e.stderr}")
        print("   (Often due to missing system dependencies for Vosk builder)")
        sys.exit(1)
    finally:
        # Cleanup
        if os.path.exists("temp.arpa"):
            os.remove("temp.arpa")

    print(f"✅ Success! Custom Scorer saved to: {OUTPUT_SCORER}")
    print(f"👉 Update your 'dictate.py' SCORER_PATH to use this file.")

if __name__ == "__main__":
    main()