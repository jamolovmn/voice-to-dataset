#!/usr/bin/env python3
"""
Uzun audio yozuvlarini GAPLARGA bo'ladi (jim pauza bo'yicha) + qoralama matn yasaydi.

Whisper so'z-darajadagi vaqt belgilaridan (word timestamps) foydalanadi:
so'zlar orasida PAUSE_S dan uzoq jimlik bo'lsa — yangi bo'lak boshlaydi.
Boshidagi/oxiridagi jimlik avtomatik kesiladi (bo'lak birinchi so'zdan boshlanadi).
Gap o'rtasi HECH QACHON kesilmaydi — faqat haqiqiy pauzada bo'linadi.

Kirish:  data/raw/*.wav        (yozuvlaringizni shu yerga tashlang)
Chiqish: data/segments/<nom>_segNNN.wav  +  data/drafts.tsv (yo'l<TAB>qoralama matn)
Ishlangan xom fayl → data/done/

Ishlatish:  python3 segment.py
Sozlash:    env  STT_MODEL=small|medium|large-v3  yoki HF/CT2 model yo'li
"""
import sys
import os
import glob
import wave
import numpy as np

BASE   = os.path.dirname(os.path.abspath(__file__))
RAW    = os.path.join(BASE, "data", "raw")
SEG    = os.path.join(BASE, "data", "segments")
DONE   = os.path.join(BASE, "data", "done")
DRAFTS = os.path.join(BASE, "data", "drafts.tsv")

# Model: standart "small" (tez). Aniqroq uchun "medium"/"large-v3", yoki o'z CT2 yo'lingiz.
MODEL   = os.environ.get("STT_MODEL", "small")
LANG    = os.environ.get("STT_LANG", "uz")     # o'z tilingiz (uz, kk, tr, ...)
PAUSE_S = float(os.environ.get("PAUSE_S", "0.6"))   # shundan uzoq jimlik → yangi bo'lak
MIN_S   = float(os.environ.get("MIN_S", "0.5"))
MAX_S   = float(os.environ.get("MAX_S", "20.0"))
SR = 16000

_model = None


def load_model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(MODEL, device="cpu", compute_type="int8", cpu_threads=4)
    return _model


def _write_wav(path, arr):
    pcm = (np.clip(arr, -1.0, 1.0) * 32767).astype("<i2").tobytes()
    wf = wave.open(path, "wb")
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes(pcm); wf.close()


def _groups_from_words(words):
    """So'zlarni pauza bo'yicha guruhlaydi → [(start, end, text), ...]."""
    groups, cur = [], []
    for w in words:
        if cur and (w.start - cur[-1].end) > PAUSE_S:
            groups.append(cur); cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    out = []
    for g in groups:
        start, end = g[0].start, g[-1].end
        text = "".join(x.word for x in g).strip()
        letters = sum(c.isalpha() for c in text)
        if letters >= 3 and MIN_S <= (end - start) <= MAX_S:
            out.append((start, end, text))
    return out


def segment_one(model, path) -> int:
    """Bitta xom faylni gaplarga bo'ladi. Yasalgan bo'laklar sonini qaytaradi."""
    from faster_whisper import decode_audio
    audio = decode_audio(path)
    segments, _ = model.transcribe(audio, language=LANG, beam_size=1,
                                   vad_filter=True, word_timestamps=True)
    # Sifat filtri: nutq bo'lmagan (jim/shovqin) bo'laklarni tashlaymiz.
    words = []
    for s in segments:
        if s.no_speech_prob > 0.7:
            continue
        for w in (s.words or []):
            words.append(w)

    if words:
        spans = _groups_from_words(words)
    else:   # so'z vaqtlari yo'q bo'lsa — segment darajasiga qaytamiz
        spans = []
        for s in segments:
            t = s.text.strip()
            if (s.no_speech_prob <= 0.7
                    and sum(c.isalpha() for c in t) >= 3
                    and MIN_S <= (s.end - s.start) <= MAX_S):
                spans.append((s.start, s.end, t))

    base = os.path.splitext(os.path.basename(path))[0]
    os.makedirs(SEG, exist_ok=True)
    n = 0
    with open(DRAFTS, "a", encoding="utf-8") as drafts:
        for (start, end, text) in spans:
            clip = audio[int(start * SR): int(end * SR)]
            if len(clip) < int(MIN_S * SR):
                continue
            name = f"{base}_seg{n:03d}.wav"
            _write_wav(os.path.join(SEG, name), clip)
            drafts.write(f"{name}\t{text}\n")
            drafts.flush()
            n += 1
    return n


def process_all(model=None, log=print) -> int:
    files = sorted(glob.glob(os.path.join(RAW, "*.wav")))
    if not files:
        return 0
    model = model or load_model()
    os.makedirs(DONE, exist_ok=True)
    total = 0
    for f in files:
        base = os.path.basename(f)
        try:
            n = segment_one(model, f)
            total += n
            log(f"  {base}: {n} ta gap")
            os.replace(f, os.path.join(DONE, base))
        except Exception as e:
            log(f"  {base}: XATO {e}")
    return total


if __name__ == "__main__":
    print(f"Model yuklanmoqda ({MODEL}, til={LANG}) …")
    m = load_model()
    files = glob.glob(os.path.join(RAW, "*.wav"))
    print(f"Tayyor. {len(files)} ta xom yozuv.\n")
    total = process_all(m)
    print(f"\n✓ Jami {total} ta gap-bo'lak → {SEG}")
    print("Endi:  python3 app.py  → brauzerda eshitib matnlarni to'g'rilang.")
