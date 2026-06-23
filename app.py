#!/usr/bin/env python3
"""
STT dataset to'g'rilash web-ilovasi (mustaqil, Asterisk/telefoniya talab qilmaydi).

Brauzerda har bir ovoz bo'lagini eshitib, qoralama matnni to'g'rilaysiz.
To'g'rilangan matnlar  data/labels.tsv  ga saqlanadi → keyin prepare_dataset.py.

Ishlatish:
    python3 app.py                # http://localhost:8080/correct
    PORT=9000 python3 app.py
"""
import os
import asyncio
from aiohttp import web

BASE   = os.path.dirname(os.path.abspath(__file__))
SEG    = os.path.join(BASE, "data", "segments")
DRAFTS = os.path.join(BASE, "data", "drafts.tsv")
LABELS = os.path.join(BASE, "data", "labels.tsv")
PORT   = int(os.environ.get("PORT", "8080"))


def _read_tsv(path):
    out = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                if "\t" in line:
                    k, v = line.rstrip("\n").split("\t", 1)
                    out[os.path.basename(k)] = v
    return out


def _write_labels(labels):
    os.makedirs(os.path.dirname(LABELS), exist_ok=True)
    with open(LABELS, "w", encoding="utf-8") as f:
        for k, v in labels.items():
            f.write(f"{k}\t{v}\n")


async def handle_list(request):
    drafts = _read_tsv(DRAFTS)
    labels = _read_tsv(LABELS)
    try:
        files = sorted(f for f in os.listdir(SEG) if f.endswith(".wav"))
    except OSError:
        files = []
    items = [{"file": fn,
              "draft": drafts.get(fn, ""),
              "text": labels.get(fn, drafts.get(fn, "")),
              "done": fn in labels} for fn in files]
    return web.json_response({"items": items, "total": len(files),
                              "done": sum(1 for f in files if f in labels)})


async def handle_audio(request):
    fn = os.path.basename(request.match_info.get("file", ""))
    path = os.path.join(SEG, fn)
    if not fn.endswith(".wav") or not os.path.isfile(path):
        return web.json_response({"error": "topilmadi"}, status=404)
    return web.FileResponse(path)


async def handle_save(request):
    try:
        data = await request.json()
    except Exception:
        data = {}
    fn = os.path.basename((data or {}).get("file", ""))
    text = ((data or {}).get("text") or "").strip()
    if not fn:
        return web.json_response({"ok": False}, status=400)
    labels = _read_tsv(LABELS)
    if text:
        labels[fn] = text
    else:
        labels.pop(fn, None)
    _write_labels(labels)
    return web.json_response({"ok": True, "done": len(labels)})


async def handle_delete(request):
    try:
        data = await request.json()
    except Exception:
        data = {}
    fn = os.path.basename((data or {}).get("file", ""))
    if fn:
        try:
            os.remove(os.path.join(SEG, fn))
        except OSError:
            pass
        labels = _read_tsv(LABELS)
        if labels.pop(fn, None) is not None:
            _write_labels(labels)
    return web.json_response({"ok": True})


async def handle_segment(request):
    """data/raw/ ichidagi yangi yozuvlarni gaplarga bo'ladi (fon-vazifa)."""
    import segment as S
    loop = asyncio.get_running_loop()
    n = await loop.run_in_executor(None, lambda: S.process_all(log=print))
    return web.json_response({"ok": True, "yangi_bolaklar": n})


async def handle_page(request):
    return web.Response(content_type="text/html", text=PAGE)


def make_app():
    app = web.Application()
    app.router.add_get("/", lambda r: web.HTTPFound("/correct"))
    app.router.add_get("/correct", handle_page)
    app.router.add_get("/api/list", handle_list)
    app.router.add_get("/api/audio/{file}", handle_audio)
    app.router.add_post("/api/save", handle_save)
    app.router.add_post("/api/delete", handle_delete)
    app.router.add_post("/api/segment", handle_segment)
    return app


PAGE = r"""<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>STT datasetni to'g'rilash</title>
<style>
  :root{--bg:#f4f6fa;--card:#fff;--border:#e2e7ef;--text:#1a2230;--muted:#6b7689;--accent:#2f6df6;--ok:#16a34a;--red:#e5484d}
  *{box-sizing:border-box} body{margin:0;font-family:system-ui,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--text)}
  header{position:sticky;top:0;background:var(--card);border-bottom:1px solid var(--border);padding:12px 18px;display:flex;align-items:center;gap:14px;z-index:5}
  header h1{font-size:16px;margin:0}
  main{max-width:820px;margin:0 auto;padding:16px}
  .card{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:13px 15px;margin-bottom:12px}
  .card.done{border-color:#bfe3c8;background:#f5fcf7}
  .fn{font-size:11.5px;color:var(--muted);margin-bottom:7px;word-break:break-all}
  audio{width:100%;height:34px;margin-bottom:9px}
  textarea{width:100%;min-height:62px;border:1px solid var(--border);border-radius:9px;padding:9px 11px;font-size:14.5px;font-family:inherit;color:var(--text);resize:vertical;outline:none}
  textarea:focus{border-color:var(--accent)}
  .row{display:flex;gap:8px;margin-top:8px;align-items:center}
  button{border:none;border-radius:9px;padding:8px 14px;font-size:13px;font-weight:600;cursor:pointer}
  .save{background:var(--accent);color:#fff} .del{background:#fff;border:1px solid var(--red);color:var(--red)}
  .st{font-size:12px;color:var(--muted);margin-left:auto} .st.ok{color:var(--ok)}
  .empty{text-align:center;color:var(--muted);padding:50px 20px}
  .tabs{display:flex;gap:8px;margin-left:auto}
  .tab{background:var(--bg);border:1px solid var(--border);border-radius:20px;padding:6px 14px;font-size:13px;font-weight:600;color:var(--muted);cursor:pointer}
  .tab.on{background:var(--accent);color:#fff;border-color:var(--accent)}
  .hidden{display:none}
</style></head>
<body>
<header>
  <h1>🎧 STT datasetni to'g'rilash</h1>
  <div class="tabs">
    <button class="tab on" id="tabPending" onclick="showTab('pending')">To'g'rilash kerak (<span id="cntP">0</span>)</button>
    <button class="tab" id="tabSaved" onclick="showTab('saved')">Saqlangan (<span id="cntS">0</span>)</button>
  </div>
</header>
<main>
  <div id="pending"><div class="empty" id="emptyP">Yuklanmoqda…</div></div>
  <div id="saved" class="hidden"><div class="empty" id="emptyS">Hali saqlangan yo'q.</div></div>
</main>
<script>
const elPending = document.getElementById('pending');
const elSaved   = document.getElementById('saved');
const cntP = document.getElementById('cntP'), cntS = document.getElementById('cntS');
const cards = new Map();

function showTab(t){
  document.getElementById('tabPending').classList.toggle('on', t==='pending');
  document.getElementById('tabSaved').classList.toggle('on', t==='saved');
  elPending.classList.toggle('hidden', t!=='pending');
  elSaved.classList.toggle('hidden', t!=='saved');
}
function esc(s){return String(s==null?'':s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));}

function updateCounts(){
  const p = elPending.querySelectorAll('.card').length;
  const s = elSaved.querySelectorAll('.card').length;
  cntP.textContent = p; cntS.textContent = s;
  document.getElementById('emptyP').classList.toggle('hidden', p>0);
  document.getElementById('emptyS').classList.toggle('hidden', s>0);
}

function makeCard(it){
  const c = document.createElement('div');
  c.className = 'card' + (it.done ? ' done' : '');
  // preload="none": ovoz faqat Play bosilganda yuklanadi (ko'p fayl bo'lsa qotmaydi)
  c.innerHTML = `<div class="fn">${esc(it.file)}</div>
    <audio controls preload="none" src="/api/audio/${encodeURIComponent(it.file)}"></audio>
    <textarea>${esc(it.text||'')}</textarea>
    <div class="row"><button class="save">Saqlash</button><button class="del">O'chirish</button><span class="st"></span></div>`;
  const ta = c.querySelector('textarea'), st = c.querySelector('.st');
  const saveBtn = c.querySelector('.save');
  if (it.done) { saveBtn.style.display = 'none'; st.textContent = '✓ saqlangan'; st.className = 'st ok'; }
  saveBtn.onclick = async () => {
    await fetch('/api/save', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({file:it.file, text:ta.value})});
    c.classList.add('done'); st.textContent='✓ saqlangan'; st.className='st ok';
    saveBtn.style.display = 'none';
    elSaved.appendChild(c);
    updateCounts();
  };
  c.querySelector('.del').onclick = async () => {
    await fetch('/api/delete', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({file:it.file})});
    c.remove(); cards.delete(it.file); updateCounts();
  };
  return c;
}

async function poll(){
  try{
    const r = await fetch('/api/list'); const d = await r.json();
    for(const it of d.items){
      if(cards.has(it.file)) continue;
      const c = makeCard(it);
      cards.set(it.file, c);
      (it.done ? elSaved : elPending).appendChild(c);
    }
    updateCounts();
  }catch(e){}
  setTimeout(poll, 5000);
}
poll();
</script>
</body></html>"""


if __name__ == "__main__":
    print(f"➜  http://localhost:{PORT}/correct")
    web.run_app(make_app(), host="0.0.0.0", port=PORT, print=None)
