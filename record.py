#  (The Professional Recorder)
import os
import wave
import pyaudio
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
    if not os.path.exists(directory):
        os.makedirs(directory)

def get_existing_csv_count(csv_file):
    if not os.path.exists(csv_file):
        return 0
    with open(csv_file, 'r') as f:
        return sum(1 for _ in f) - 1

def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, 'r') as f:
            return json.load(f)
    return {"rep": 0, "line": 0}

def save_progress(rep, line):
    with open(PROGRESS_FILE, 'w') as f:
        json.dump({"rep": rep, "line": line}, f)

def split_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if s.strip()]

def record_audio(filename):
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=16000,
                    input=True,
                    frames_per_buffer=1024)

    print(f"{Fore.RED}[🔴 RECORDING]{Style.RESET_ALL} {MAX_RECORDING_SECONDS}sec ", end="", flush=True)
    
    frames = []
    for i in range(0, int(16000 / 1024 * MAX_RECORDING_SECONDS)):
        data = stream.read(1024)
        frames.append(data)
        if i % 10 == 0: print(".", end="", flush=True)
            
    print(" [DONE]")
    stream.stop_stream()
    stream.close()
    p.terminate()

    wf = wave.open(os.path.join(AUDIO_DIR, filename), 'wb')
    wf.setnchannels(1)
    wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))
    wf.setframerate(16000)
    wf.writeframes(b''.join(frames))
    wf.close()

def verify_audio(filepath):
    if not os.path.exists(VERIFICATION_MODEL_PATH):
        return None 

    try:
        model = vosk.Model(VERIFICATION_MODEL_PATH)
        wf = wave.open(filepath, "rb")
        
        if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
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
        
    except Exception:
        return None

def main():
    ensure_dir(AUDIO_DIR)
    
    if not os.path.exists(INPUT_TEXT_FILE):
        print(f"{Fore.RED}❌ '{INPUT_TEXT_FILE}' not found.{Style.RESET_ALL}")
        sys.exit(1)
        
    with open(INPUT_TEXT_FILE, 'r') as f:
        raw_text = f.read()
    
    sentences = split_sentences(raw_text)
    previous_total = get_existing_csv_count(CSV_FILE)
    
    print(f"📂 Loaded {len(sentences)} sentences.")
    print(f"🔁 Repeating {REPETITIONS} times.")
    print(f"📊 {Fore.BLUE}History:{Style.RESET_ALL} {previous_total} lines recorded previously.\n")
    
    file_exists = os.path.isfile(CSV_FILE)
    csv_file = open(CSV_FILE, 'a', newline='')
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