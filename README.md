# 🎙️ Chocolate STT System

<div align="center">

**Local Speech-to-Text Training and Real-Time Dictation for Linux/Wayland**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Linux%2FWayland-lightgrey.svg)](https://wayland.freedesktop.org/)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-success.svg)]()

*A privacy-focused, offline speech recognition system inspired by Dragon Naturally Speaking*

</div>

---

## 📖 Overview

Chocolate STT System is a complete offline speech-to-text solution designed specifically for Linux with Wayland (optimized for CachyOS/Hyprland). It enables you to:

- **Train** custom language models on technical vocabulary
- **Dictate** in real-time with punctuation restoration
- **Run entirely offline** - no cloud services required
- **Type directly** into any application via Wayland text injection

The system uses Vosk for speech recognition and can be fine-tuned to understand specialized terminology, making it perfect for developers, technical writers, and researchers.

---

## ✨ Features

### 🎯 Core Capabilities

| Feature | Description |
|---------|-------------|
| **Offline Recognition** | Zero cloud dependencies - runs completely locally |
| **Custom Training** | Build language models from your own text corpus |
| **Real-Time Dictation** | Type as you speak with automatic punctuation |
| **Progress Tracking** | Resume recording sessions where you left off |
| **Audio Verification** | Preview what the computer heard before saving |
| **Technical Vocabulary** | Optimized for programming, ML, DevOps terminology |

### 🛠️ System Components

- **record.py** - Interactive training data recorder with verification
- **train.py** - Custom language model builder (scorer generation)
- **dictate.py** - Real-time speech-to-text with punctuation restoration
- **setup.sh** - Automated model downloader

---

## 📋 System Requirements

### Operating System
- **Linux** with Wayland display server
- Tested on CachyOS/Hyprland (compatible with other Wayland compositors)

### Dependencies
```toml
vosk >= 0.3.45          # Offline speech recognition
pyaudio >= 0.2.13       # Audio capture (or sounddevice)
deepmultilingualpunctuation  # Punctuation restoration
colorama >= 0.4.6       # Terminal formatting
sounddevice >= 0.4.6    # Alternative audio backend
kenlm (optional)        # Language model training
```

### Required CLI Tools
- **wtype** - Wayland text injection tool
  ```bash
  sudo pacman -S wtype  # Arch/CachyOS
  ```
- **uv** - Fast Python package manager (recommended)
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

### Storage Space
- **~1.5 GB** for the base Vosk English model
- **~100-500 MB** for training audio files (depends on corpus size)

---

## 🚀 Quick Start

### 1. Clone or Setup

```bash
# If you have this project locally, navigate to the directory
cd chocolate-stt-system-cachyos-hyprland

# Or clone from GitHub
git clone <repository-url>
cd chocolate-stt-system-cachyos-hyprland
```

### 2. Download the Model

```bash
chmod +x setup.sh
./setup.sh
```

*This downloads the ~1.5GB Vosk English model to `model/base/`*

### 3. Install Dependencies

```bash
uv sync
```

### 4. (Optional) Customize Training Corpus

Edit `training_script.txt` with your own technical vocabulary and phrases.

---

## 💻 Usage Guide

### Phase 1: Record Training Data

Record yourself reading the training corpus to create custom language models.

```bash
uv run python record.py
```

**Recording Controls:**
- Press `ENTER` to start recording
- Press `s` to skip current sentence
- Press `q` to quit and save progress
- After recording: `Y` to keep, `n` to discard, `s` to save anyway

**Recording Tips:**
- Speak clearly at 80% of your normal speed
- Use natural pauses for punctuation
- Treat technical terms as distinct "islands" (e.g., "Terraform")
- See the [Pronunciation Guide](#🗣️-pronunciation-guide) below

**Process:**
- System splits text into sentences
- Records each sentence 3 times (configurable)
- Verifies audio quality with base model
- Saves to `training_data.csv` and `wavs/` directory
- Progress saved automatically - resume anytime

### Phase 2: Build Custom Language Model

Create a scorer file that improves recognition for your vocabulary.

```bash
uv run python train.py
```

**Requirements:**
- `kenlm` binary installed system-wide:
  ```bash
  sudo pacman -S kenlm  # Arch/CachyOS
  ```
  OR
  ```bash
  uv pip install 'kenlm @ https://github.com/kpu/kenlm/archive/master.zip'
  ```

**Process:**
1. Creates ARPA language model from `training_script.txt`
2. Builds Vosk scorer using base model vocabulary
3. Outputs `model/custom.scorer`

### Phase 3: Real-Time Dictation

Start dictating into any application!

```bash
uv run python dictate.py
```

**Controls:**
- `Ctrl+C` to stop listening

**How It Works:**
1. System loads model + custom scorer + punctuation model
2. Listens for speech (16kHz, 16-bit, mono)
3. Transcribes audio in real-time
4. Restores punctuation automatically
5. Types text directly into focused window via `wtype`

---

## 🗣️ Pronunciation Guide

### Technical Terms

| Term | Pronunciation | Notes |
|------|--------------|-------|
| **IaC** | "Eye-ack" | Treat as a word |
| **CI/CD** | "C-I-C-D" | Spell letters out |
| **AWS** | "A-W-S" | Spell letters out |
| **Azure** | "Azh-yer" | Standard pronunciation |
| **Terraform** | "Terra-form" | Emphasis on "Terra" |
| **Ansible** | "An-si-ble" | Clear syllables |
| **Prometheus** | "Pro-mee-thee-us" | Emphasis on "mee" |
| **Grafana** | "Graf-ana" | Pick one pronunciation |
| **Elasticsearch** | "E-las-tic-search" | Articulate clearly |

### Punctuation as Time

| Punctuation | Duration | Voice Action |
|-------------|----------|--------------|
| **Comma (,)** | 0.2-0.3s | Flat or slightly rising pitch |
| **Period (.)** | 0.5-0.7s | Drop pitch at end |
| **Colon (:)** | 0.4s | Medium pause, stretch vowel |
| **Slash (/)** | Instant | No sound (e.g., "C-I-C-D") |
| **Quotes ("")** | N/A | Slightly emphasize words |

### Pro Tips

1. **Isolate Product Names**: Slow down slightly for tools like "Terraform" or "Jenkins"
2. **Handle Acronyms**: Spell out consonant-heavy ones (AWS), say word-like ones (IaC, YAML)
3. **The Colon Pause**: Treat colons as full stops before lists
4. **Intonation**: Slightly raise pitch at list start, drop at end
5. **Plosives**: Turn head from mic for P, B, K sounds if you hear popping

### Recording Quality Checklist

- [ ] No stumbling or restarts in sentence
- [ ] No breathing over microphone
- [ ] No background noise (fans, dogs, traffic)
- [ ] Clear enunciation of technical terms
- [ ] Natural pauses for punctuation
- [ ] Consistent pronunciation across repetitions

---

## 🏗️ Architecture

```
chocolate-stt-system-cachyos-hyprland/
├── pyproject.toml          # Project configuration & dependencies
├── README.md               # This file
├── setup.sh                # Model downloader
│
├── record.py              # Training data recorder
│   ├── Audio capture (16kHz, 16-bit, mono)
│   ├── Vosk verification
│   ├── Progress tracking
│   └── CSV metadata export
│
├── train.py                # Language model builder
│   ├── ARPA model creation (KenLM)
│   ├── Scorer generation (Vosk)
│   └── Vocabulary extraction
│
├── dictate.py              # Real-time dictator
│   ├── Audio streaming
│   ├── Speech recognition
│   ├── Punctuation restoration
│   └── Wayland text injection
│
├── training_script.txt     # Training corpus
│   └── Technical vocabulary (~12 sections)
│
├── model/                  # Model directory
│   ├── base/               # Vosk English model (~1.5GB)
│   └── custom.scorer       # Custom language model
│
├── wavs/                   # Recorded audio files
│   └── r{pass}_l{line}.wav
│
├── training_data.csv       # Training metadata
└── recording_progress.json # Session resume data
```

### Data Flow

```
User Speech → Microphone → record.py
                      ↓
                Audio Verification (Vosk)
                      ↓
                User Confirmation
                      ↓
          CSV + WAV Files (Training Data)
                      ↓
              train.py (KenLM + Vosk)
                      ↓
              custom.scorer (Language Model)
                      ↓
              dictate.py (Real-time)
                      ↓
              Punctuation Restoration
                      ↓
              wtype → Application Window
```

---

## 🔧 Configuration

### Recording Settings (record.py)

```python
INPUT_TEXT_FILE = "training_script.txt"    # Training corpus
AUDIO_DIR = "wavs"                         # Audio output directory
CSV_FILE = "training_data.csv"             # Metadata file
PROGRESS_FILE = "recording_progress.json"  # Resume data
REPETITIONS = 3                            # Passes through text
MAX_RECORDING_SECONDS = 6                  # Max clip duration
VERIFICATION_MODEL_PATH = "model/base"     # Base model
```

### Model Paths (dictate.py)

```python
MODEL_PATH = "model/base"              # Vosk model
SCORER_PATH = "model/custom.scorer"    # Custom scorer (from train.py)
```

### Training Settings (train.py)

```python
INPUT_TEXT = "training_script.txt"    # Corpus for ARPA model
OUTPUT_SCORER = "model/custom.scorer"  # Output file
BASE_MODEL_DIR = "model/base"          # Vocabulary source
```

---

## 🐛 Troubleshooting

### Installation Issues

**"Module not found: vosk"**
```bash
uv sync  # Ensure dependencies are installed
```

**"wtype command not found"**
```bash
sudo pacman -S wtype  # Arch/CachyOS
```

**"lmplz: command not found" (during training)**
```bash
sudo pacman -S kenlm  # Arch/CachyOS
# OR
uv pip install 'kenlm @ https://github.com/kpu/kenlm/archive/master.zip'
```

### Recording Issues

**"No audio device found"**
- Check microphone permissions: `pavucontrol` (PulseAudio) or `helvum` (PipeWire)
- Ensure microphone is not muted
- Try `sounddevice` instead of `pyaudio` by modifying imports

**"Verification shows wrong text"**
- This is normal with the base model
- Custom scorer will improve accuracy after training
- Focus on clear pronunciation and pauses

### Dictation Issues

**"Nothing types when I speak"**
- Ensure `wtype` is installed
- Check application has keyboard focus
- Verify microphone is not muted
- Try running with audio output to see if speech is detected

**"Poor recognition accuracy"**
- Run training pipeline with your corpus
- Ensure custom.scorer is generated
- Speak at 80% speed with clear pauses
- Add more training data with your vocabulary

### Model Issues

**"Model download fails"**
```bash
# Manually download:
wget https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip
unzip vosk-model-en-us-0.22.zip
mv vosk-model-en-us-0.22 model/base
```

**"Training fails with vocab error"**
- Ensure base model is downloaded: `./setup.sh`
- Check `model/base/graph/words.txt` exists
- Verify KenLM is installed: `lmplz --help`

---

## 📊 Performance Tips

### For Better Accuracy

1. **More Training Data**: Record multiple passes through your corpus
2. **High-Quality Audio**: Use a good USB microphone
3. **Quiet Environment**: Minimize background noise
4. **Consistent Speech**: Use same pronunciation each recording
5. **Domain-Specific Corpus**: Customize training_script.txt for your field

### For Faster Performance

1. **Use GPU**: Vosk supports GPU acceleration (requires compilation)
2. **Reduce Vocabulary**: Remove unused sections from training corpus
3. **Lower Audio Quality**: Test with 8kHz if 16kHz is too slow

---

## 🔄 Advanced Usage

### Custom Training Corpus

Create your own `training_script.txt`:

```text
Your domain-specific sentences here.
Keep each sentence on its own line or separated by periods.
Include technical terms specific to your field.
```

Tips:
- 1000+ sentences recommended for good accuracy
- Repeat important terms in different contexts
- Include full sentences, not just vocabulary lists
- Maintain natural sentence structure

### Batch Recording

Modify `record.py` to automate without prompts:

```python
# Remove user confirmation
# Auto-save all recordings
# Useful for large corpora
```

### Multiple Language Models

Switch between models in `dictate.py`:

```python
# Load different models based on domain
MODEL_PATH = f"model/{language}_base"
SCORER_PATH = f"model/{language}_custom.scorer"
```

---

## 📝 Development

### Project Structure

This project follows Python best practices:
- Type hints where applicable
- Comprehensive error handling
- Progress persistence
- Modular architecture
- Clear documentation

### Dependencies

- **Vosk**: Offline speech recognition engine
- **KenLM**: Language modeling toolkit
- **PyAudio/ Sounddevice**: Audio I/O
- **DeepMultilingualPunctuation**: Punctuation restoration
- **Colorama**: Terminal formatting

### Testing

```bash
# Test microphone input
python -m sounddevice

# Test Vosk model
python -c "import vosk; print('Vosk OK')"

# Test punctuation model
python -c "from deepmultilingualpunctuation import PunctuationModel; print('Punctuation OK')"
```

---

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- **UI Enhancements**: Add GUI for recording/training
- **Language Support**: Add models for other languages
- **Optimization**: GPU acceleration support
- **Features**: Voice commands, macros, hotkeys
- **Documentation**: Add video tutorials, examples

---

## 📄 License

This project is open source and available under the MIT License.

---

## 🙏 Acknowledgments

- **Vosk** - Offline speech recognition
- **KenLM** - Language modeling
- **wtype** - Wayland text injection
- **Python** & open-source community

---

## 📞 Support

For issues, questions, or suggestions:
1. Check the [Troubleshooting](#-troubleshooting) section
2. Review existing GitHub issues
3. Create a new issue with details about your system and problem

---

<div align="center">

**Built with ❤️ for the Linux/Wayland community**

*Offline. Private. Powerful.*

</div>