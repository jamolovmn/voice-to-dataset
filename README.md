# 🎧 voice-to-dataset — speech-to-text fine-tuning dataset builder

> **Turn your audio recordings into a ready-to-train STT dataset for your own language.**
> Auto-segment with Whisper → correct transcripts in your browser → export `dataset.zip` for Colab.

Built for **low-resource languages** (Uzbek, Kazakh, Turkish, …) and **noisy real-world audio** such as phone/intercom calls — where ready-made open tools are scarce. This small, focused template saves you the plumbing.

---

## Pipeline

```
   data/raw/*.wav            (1) drop your recordings here
        │
        ▼  segment.py        (2) Whisper word-timestamps split audio into
   data/segments/*.wav           sentences by PAUSE (silence trimmed,
        │                        never cut mid-sentence) + draft transcripts
        ▼  app.py            (3) listen to each clip in the browser and fix
   data/labels.tsv               the text (delete bad/noise clips)
        │
        ▼  prepare_dataset.py (4) HuggingFace 'audiofolder' + dataset.zip
   data/dataset.zip
        │
        ▼  finetune_whisper.ipynb (5) fine-tune on Google Colab (free GPU)
   your own STT model
```

---

## Quick start

```bash
# 1. Install
pip install -r requirements.txt

# 2. Add your recordings (mono WAV recommended)
cp /path/*.wav data/raw/

# 3. Segment into sentences  (default model: Whisper "small", lang: uz)
python3 segment.py
#   other language/model:   STT_LANG=kk STT_MODEL=medium python3 segment.py

# 4. Correct transcripts in the browser
python3 app.py            # open: http://localhost:8080/correct

# 5. Build the dataset
python3 prepare_dataset.py   # → data/dataset.zip

# 6. Upload dataset.zip to Google Colab and run finetune_whisper.ipynb
```

---

## Correction UI (`app.py`)

- Each clip: **audio player + draft text box + Save / Delete**.
- Audio loads **only when you press Play** (`preload="none"`) — stays smooth even with thousands of clips.
- Two tabs: **"To fix"** and **"Saved"**.
- Saved rows go to `data/labels.tsv` (`file<TAB>text`).

---

## Configuration (env vars)

| Variable | Default | Description |
|---|---|---|
| `STT_MODEL` | `small` | Whisper model: `small`/`medium`/`large-v3`, or your own CT2 path |
| `STT_LANG`  | `uz`    | Language code (`uz`, `kk`, `tr`, …) |
| `PAUSE_S`   | `0.6`   | Silence longer than this between words → new sentence |
| `MIN_S` / `MAX_S` | `0.5` / `20.0` | Clip length bounds (seconds) |
| `PORT`      | `8080`  | `app.py` port |

---

## 🔒 Privacy & security

- **Your audio is private.** `.gitignore` blocks everything under `data/` (audio + text) from being committed — don't leak personal recordings.
- Never commit API keys or passwords.

## Requirements

- Python 3.9+
- `faster-whisper`, `numpy`, `aiohttp` (see `requirements.txt`)
- CPU is enough for segmentation (slower); use Colab GPU for fine-tuning.

## License

MIT — see [LICENSE](LICENSE).
