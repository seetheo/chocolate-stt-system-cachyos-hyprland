#  (The Professional Recorder)
import os
import wave
import sounddevice as sd
import numpy as np
import csv
import json
import sys
import re
import vosk
from colorama import Fore, Style, init

# Initialize Colorama
init(autoreset=True)

# ================= CONFIGURATION =================
INPUT_TEXT_FILE = "training_script.txt"
AUDIO_DIR = "wavs"
CSV_FILE = "training_data.csv"
PROGRESS_FILE = "recording_progress.json"
REPETITIONS = 3
MAX_RECORDING_SECONDS = 6
VERIFICATION_MODEL_PATH = "model/base" 
# =================================================

def ensure_dir(directory):
    os.makedirs(directory, exist_ok=True)

def get_existing_csv_count(csv_file):
    if not os.path.exists(csv_file):
        return 0
    with open(csv_file, 'r', encoding='utf-8') as f:
        return sum(1 for _ in f) - 1

def load_progress():
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"{Fore.YELLOW}⚠️  Could not load progress: {e}{Style.RESET_ALL}")
            return {"rep": 0, "line": 0}
    return {"rep": 0, "line": 0}

def save_progress(rep, line):
    try:
        with open(PROGRESS_FILE, 'w', encoding='utf-8') as f:
            json.dump({"rep": rep, "line": line}, f)
    except IOError as e:
        print(f"{Fore.YELLOW}⚠️  Could not save progress: {e}{Style.RESET_ALL}")

def split_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if s.strip()]

def record_audio(filename):
    print(f"{Fore.RED}[🔴 RECORDING]{Style.RESET_ALL} {MAX_RECORDING_SECONDS}sec ", end="", flush=True)
    
    frames = []
    
    def callback(indata, frames_out, time_info, status):
        if status:
            print(f"Stream status: {status}", file=sys.stderr)
        frames.append(indata.copy())
    
    try:
        # Record audio using sounddevice
        with sd.InputStream(samplerate=16000, channels=1, dtype='int16',
                             blocksize=1024, callback=callback):
            sd.sleep(int(MAX_RECORDING_SECONDS * 1000))  # Record for specified seconds
        
        print(" [DONE]")
        
    except Exception as e:
        print(f"\n{Fore.RED}❌ Recording error: {e}{Style.RESET_ALL}")
        raise

    # Write audio file
    try:
        wf = wave.open(os.path.join(AUDIO_DIR, filename), 'wb')
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit audio = 2 bytes
        wf.setframerate(16000)
        # Concatenate all frames and write
        audio_data = b''.join([frame.tobytes() for frame in frames])
        wf.writeframes(audio_data)
        wf.close()
    except Exception as e:
        print(f"\n{Fore.RED}❌ Could not save audio file: {e}{Style.RESET_ALL}")
        raise

def verify_audio(filepath):
    if not os.path.exists(VERIFICATION_MODEL_PATH):
        return None 

    try:
        model = vosk.Model(VERIFICATION_MODEL_PATH)
        wf = wave.open(filepath, "rb")
        
        if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
            wf.close()
            return None

        rec = vosk.KaldiRecognizer(model, wf.getframerate())
        recognized_text = ""
        while True:
            data = wf.readframes(4000)
            if len(data) == 0:
                break
            if rec.AcceptWaveform(data):
                res = json.loads(rec.Result())
                recognized_text += res.get("text", "")
        
        res = json.loads(rec.FinalResult())
        recognized_text += res.get("text", "")
        wf.close()
        return recognized_text.lower()
        
    except OSError as e:
        # File I/O errors
        print(f"{Fore.YELLOW}⚠️  Verification error (file): {e}{Style.RESET_ALL}")
        return None
    except json.JSONDecodeError as e:
        # Vosk result parsing errors
        print(f"{Fore.YELLOW}⚠️  Verification error (parsing): {e}{Style.RESET_ALL}")
        return None
    except Exception as e:
        # Other errors (model loading, recognition, etc.)
        print(f"{Fore.YELLOW}⚠️  Verification failed: {e}{Style.RESET_ALL}")
        return None

def main():
    ensure_dir(AUDIO_DIR)
    
    if not os.path.exists(INPUT_TEXT_FILE):
        print(f"{Fore.RED}❌ '{INPUT_TEXT_FILE}' not found.{Style.RESET_ALL}")
        sys.exit(1)
        
    with open(INPUT_TEXT_FILE, 'r', encoding='utf-8') as f:
        raw_text = f.read()
    
    sentences = split_sentences(raw_text)
    previous_total = get_existing_csv_count(CSV_FILE)
    
    print(f"📂 Loaded {len(sentences)} sentences.")
    print(f"🔁 Repeating {REPETITIONS} times.")
    print(f"📊 {Fore.BLUE}History:{Style.RESET_ALL} {previous_total} lines recorded previously.\n")
    
    file_exists = os.path.isfile(CSV_FILE)
    csv_file = open(CSV_FILE, 'a', newline='', encoding='utf-8')
    writer = csv.writer(csv_file)
    if not file_exists:
        writer.writerow(['wav_filename', 'wav_filesize', 'wav_duration', 'transcript'])

    progress = load_progress()
    start_rep = progress['rep']
    start_line = progress['line']
    session_count = 0

    try:
        for rep in range(start_rep, REPETITIONS):
            print(f"{'='*60}")
            print(f"{Fore.YELLOW}PASS {rep + 1} of {REPETITIONS}{Style.RESET_ALL}")
            print(f"{'='*60}")
            
            for i in range(start_line, len(sentences)):
                sentence = sentences[i]
                
                print(f"\n📖 Read: \"{sentence}\"")
                user_input = input("Press ENTER to record, 's' to skip, 'q' to quit: ")
                
                if user_input.lower() == 'q':
                    raise SystemExit
                elif user_input.lower() == 's':
                    print("⏭️  Skipped.")
                    continue
                
                filename = f"r{rep+1}_l{i+1:05d}.wav"
                filepath = os.path.join(AUDIO_DIR, filename)
                
                try:
                    record_audio(filename)
                except Exception as e:
                    print(f"{Fore.RED}❌ Recording failed for sentence {i+1}: {e}{Style.RESET_ALL}")
                    confirm = input("Try again? [Y/n]: ")
                    if confirm.lower() == 'n':
                        continue
                    else:
                        # Retry
                        record_audio(filename)
                
                heard = verify_audio(filepath)
                if heard:
                    print(f"👂 Computer heard: {Fore.RED}{heard}{Style.RESET_ALL}")
                else:
                    print(f"👂 (Verification Skipped)")
                
                confirm = input(f"Keep this recording? [Y/n/s(ave anyway)]: ")
                
                if confirm.lower() == 'n':
                    print(f"{Fore.RED}❌ Discarding.{Style.RESET_ALL}")
                    os.remove(filepath)
                    continue 
                
                file_size = os.path.getsize(filepath)
                wf = wave.open(filepath, 'r')
                duration = wf.getnframes() / float(wf.getframerate())
                wf.close()
                
                writer.writerow([filepath, file_size, f"{duration:.2f}", sentence])
                csv_file.flush()
                
                session_count += 1
                cumulative_total = previous_total + session_count
                print(f"{Fore.GREEN}✅ Saved!{Style.RESET_ALL} (Session: {session_count} | Cumulative: {cumulative_total})")
                
                save_progress(rep, i + 1)

            start_line = 0

        print(f"\n{Fore.GREEN}🎉 ALL RECORDINGS COMPLETE!{Style.RESET_ALL}")
        
    except SystemExit:
        print(f"\n⏸️  Paused. Session Progress: {session_count} lines.")
    finally:
        csv_file.close()

if __name__ == "__main__":
    main()