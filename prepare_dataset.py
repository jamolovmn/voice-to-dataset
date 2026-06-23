#!/usr/bin/env python3
"""
To'g'rilangan matnlardan (data/labels.tsv) Whisper fine-tune uchun dataset yasaydi.

Chiqish: data/dataset/ (audio + metadata.csv, HuggingFace 'audiofolder' formati)
         + data/dataset.zip  → Google Colab'ga yuklash uchun.

Ishlatish:  python3 prepare_dataset.py
"""
import os
import csv
import shutil
import zipfile

BASE   = os.path.dirname(os.path.abspath(__file__))
SEG    = os.path.join(BASE, "data", "segments")
LABELS = os.path.join(BASE, "data", "labels.tsv")
OUT    = os.path.join(BASE, "data", "dataset")
DATA   = os.path.join(OUT, "data")


def main():
    if not os.path.isfile(LABELS):
        print(f"labels.tsv topilmadi: {LABELS}")
        print("Avval:  python3 app.py  → brauzerda matnlarni to'g'rilab saqlang.")
        raise SystemExit(1)

    os.makedirs(DATA, exist_ok=True)
    rows, skipped = [], 0
    with open(LABELS, encoding="utf-8") as f:
        for line in f:
            if "\t" not in line:
                continue
            fn, text = line.rstrip("\n").split("\t", 1)
            fn, text = os.path.basename(fn), text.strip()
            src = os.path.join(SEG, fn)
            if not text or not os.path.isfile(src):
                skipped += 1
                continue
            shutil.copy(src, os.path.join(DATA, fn))
            rows.append((fn, text))

    if not rows:
        print("Yaroqli namuna yo'q (matn bo'sh yoki audio topilmadi).")
        raise SystemExit(1)

    with open(os.path.join(DATA, "metadata.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file_name", "sentence"])
        for fn, text in rows:
            w.writerow([fn, text])

    zpath = OUT + ".zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(DATA, "metadata.csv"), "data/metadata.csv")
        for fn, _ in rows:
            z.write(os.path.join(DATA, fn), f"data/{fn}")

    total_min = sum(os.path.getsize(os.path.join(DATA, fn)) for fn, _ in rows) / (32000 * 60)
    print(f"✓ {len(rows)} ta namuna (~{total_min:.1f} daqiqa), {skipped} ta tashlandi.")
    print(f"✓ Dataset:      {OUT}/")
    print(f"✓ Colab uchun:  {zpath}")
    print("\nKeyingi: dataset.zip ni Colab'ga yuklang va finetune_whisper.ipynb ni ishga tushiring.")


if __name__ == "__main__":
    main()
