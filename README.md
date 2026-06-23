# 🎧 STT Dataset Tool — kam resursli til uchun nutq-dataset quvuri

> **Audio yozuvlaringizdan o'z tilingiz uchun nutqni-matnga (STT) modelini fine-tune qilish uchun tayyor dataset yarating.**
> Whisper bilan avtomatik gaplarga bo'ladi → brauzerda eshitib to'g'rilaysiz → Colab uchun `dataset.zip`.

O'zbek, qozoq, turk va boshqa **kam resursli (low-resource)** tillar uchun, ayniqsa **telefon/domofon ovozi** kabi shovqinli ma'lumotlar uchun mo'ljallangan. Tayyor ochiq vositalar bu sohada juda kam — shuning uchun bu kichik, sodda shablon vaqtni tejaydi.

---

## Nima qiladi (quvur / pipeline)

```
   data/raw/*.wav            (1) yozuvlaringizni shu yerga tashlaysiz
        │
        ▼  segment.py        (2) Whisper so'z-vaqtlari bilan PAUZA bo'yicha
   data/segments/*.wav           gaplarga bo'ladi + qoralama matn yasaydi
        │                        (jim joylar kesiladi, gap o'rtasi kesilmaydi)
        ▼  app.py            (3) brauzerda har bo'lakni ESHITIB matnni to'g'rilaysiz
   data/labels.tsv               (yomon/shovqin bo'laklarni o'chirasiz)
        │
        ▼  prepare_dataset.py (4) HuggingFace 'audiofolder' + dataset.zip
   data/dataset.zip
        │
        ▼  finetune_whisper.ipynb (5) Google Colab (bepul GPU) da fine-tune
   o'zingizning STT modelingiz
```

---

## Tez boshlash (Quick start)

```bash
# 1. O'rnatish
pip install -r requirements.txt

# 2. Yozuvlaringizni qo'ying  (mono WAV tavsiya etiladi)
cp /yo'l/*.wav data/raw/

# 3. Gaplarga bo'lish  (standart model: Whisper "small", til: uz)
python3 segment.py
#   boshqa til/model:   STT_LANG=kk STT_MODEL=medium python3 segment.py

# 4. Brauzerda to'g'rilash
python3 app.py            # ochish: http://localhost:8080/correct

# 5. Datasetni tayyorlash
python3 prepare_dataset.py   # → data/dataset.zip

# 6. dataset.zip ni Google Colab'ga yuklab, finetune_whisper.ipynb ni ishga tushiring
```

---

## To'g'rilash UI (`app.py`)

- Har bo'lak: **ovoz pleyeri + qoralama matn maydoni + Saqlash / O'chirish**.
- Ovoz **faqat Play bosilganda** yuklanadi (`preload="none"`) — minglab bo'lak bo'lsa ham brauzer qotmaydi.
- Ikki bo'lim: **"To'g'rilash kerak"** va **"Saqlangan"**.
- Saqlanganlar `data/labels.tsv` ga yoziladi (`fayl<TAB>matn`).

---

## Sozlamalar (env)

| O'zgaruvchi | Standart | Izoh |
|---|---|---|
| `STT_MODEL` | `small` | Whisper modeli: `small`/`medium`/`large-v3` yoki o'z CT2 yo'lingiz |
| `STT_LANG`  | `uz`    | Til kodi (`uz`, `kk`, `tr`, …) |
| `PAUSE_S`   | `0.6`   | So'zlar orasida shundan uzoq jimlik → yangi gap |
| `MIN_S` / `MAX_S` | `0.5` / `20.0` | Bo'lak uzunligi chegaralari (sekund) |
| `PORT`      | `8080`  | `app.py` porti |

---

## 🔒 Xavfsizlik

- **Ovoz ma'lumotlari shaxsiy.** `.gitignore` `data/` ichidagi audio/matnlarni commit qilishni **bloklaydi** — jamoatchilikka shaxsiy yozuvlarni chiqarib yubormang.
- Hech qachon API kalit / parolni repoga qo'shmang.

## Talablar

- Python 3.9+
- `faster-whisper`, `numpy`, `aiohttp` (qarang `requirements.txt`)
- CPU yetarli (segmentlash sekinroq); fine-tune uchun Colab GPU.

## Litsenziya

MIT — qarang [LICENSE](LICENSE).
