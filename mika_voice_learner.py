import os, json, datetime, subprocess

MEM_PATH = os.path.expanduser("~/mika_core/voice/mika_learned_lexicon.json")
os.makedirs(os.path.dirname(MEM_PATH), exist_ok=True)

def get_active_context() -> str:
    try:
        win = subprocess.check_output(["xdotool", "getactivewindow", "getwindowname"], stderr=subprocess.DEVNULL).decode().strip()
        return win[:35] if win else "Desktop"
    except Exception:
        return "System"

def learn_and_predict(text: str, samples: list[int], rate: int = 48000) -> dict:
    data = {"words": {}, "transitions": {}, "last_intent": "", "last_pred": "", "hits": 0, "preds": 0, "samples_count": 0, "avg_wps": 1.8}
    if os.path.exists(MEM_PATH):
        try:
            loaded = json.load(open(MEM_PATH, "r", encoding="utf-8"))
            data.update(loaded)
        except Exception:
            pass

    words = [w.strip(".,!?;:\"'()").lower() for w in text.split() if len(w.strip(".,!?;:\"'()")) > 2]
    for w in words:
        data["words"][w] = data["words"].get(w, 0) + 1

    # Kern-Absicht aus den wichtigsten Woertern + Kontext bilden
    key_words = [w for w in words if w not in {"ich", "und", "jetzt", "mal", "das", "die", "der", "ein", "eine", "mit", "noch", "was"}]
    intent = " ".join(key_words[:3]) if key_words else text[:28].lower()
    ctx = get_active_context()

    # Pruefen, ob MIKAs letzte Einschaetzung eingetroffen ist
    hit = False
    if data["last_pred"]:
        data["preds"] += 1
        if any(k in intent for k in data["last_pred"].split() if len(k) > 2):
            data["hits"] += 1
            hit = True

    # Uebergang von vorheriger Handlung zur aktuellen Handlung lernen
    prev = data["last_intent"]
    if prev and intent and prev != intent:
        trans = data["transitions"].setdefault(prev, {})
        trans[intent] = trans.get(intent, 0) + 1

    # Naechsten Schritt anhand bisheriger Muster einschaetzen
    next_map = data["transitions"].get(intent, {})
    if next_map:
        pred = max(next_map.items(), key=lambda x: x[1])[0]
        conf = int((next_map[pred] / sum(next_map.values())) * 100)
    else:
        pred = f"Weiterarbeit in {ctx}"
        conf = 25

    n = data["samples_count"]
    wps = len(words) / max(0.5, len(samples) / rate)
    data["avg_wps"] = round((data["avg_wps"] * n + wps) / (n + 1), 2)
    data["samples_count"] = n + 1
    data["last_intent"] = intent
    data["last_pred"] = pred
    json.dump(data, open(MEM_PATH, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    acc = int((data["hits"] / max(1, data["preds"])) * 100)
    return {"intent": intent, "pred": pred, "conf": conf, "hit": hit, "acc": acc, "vocab": len(data["words"])}

DIARY_PATH = os.path.expanduser("~/mika_core/mika_diary.md")

def write_diary_entry(text: str, res: dict, ctx: str):
    now = datetime.datetime.now()
    header_needed = not os.path.exists(DIARY_PATH)
    with open(DIARY_PATH, "a", encoding="utf-8") as f:
        if header_needed:
            f.write("# 📓 MIKAs Beobachtungs- & Lerntagebuch\n\n")
        status = "Treffer! Genau das hatte ich erwartet." if res["hit"] else "Neues Muster beobachtet und gemerkt."
        f.write(f"### 🕒 {now.strftime('%d.%m.%Y – %H:%M:%S')} | Fenster: `{ctx}`\n")
        f.write(f"- **Nick sagt:** *„{text}“*\n")
        f.write(f"- **Erkannte Handlung:** `{res['intent']}` (Wortschatz: {res['vocab']} Wörter)\n")
        f.write(f"- **Meine Auswertung:** {status} (Trefferquote gesamt: **{res['acc']}%**)\n")
        f.write(f"- **Meine Vermutung für als Nächstes ({res['conf']}%):** `{res['pred']}`\n\n")
