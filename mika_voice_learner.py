import os, json, datetime

MEM_PATH = os.path.expanduser("~/mika_core/voice/mika_learned_lexicon.json")
os.makedirs(os.path.dirname(MEM_PATH), exist_ok=True)

def learn_from_nick(text: str, samples: list[int], rate: int = 48000) -> dict:
    data = {"words": {}, "phrases": [], "samples_count": 0, "avg_wps": 1.8, "avg_zcr": 0.08}
    if os.path.exists(MEM_PATH):
        try:
            data = json.load(open(MEM_PATH, "r", encoding="utf-8"))
        except Exception:
            pass
    words = [w.strip(".,!?;:\"'()").lower() for w in text.split() if len(w.strip(".,!?;:\"'()")) > 1]
    for w in words:
        data["words"][w] = data["words"].get(w, 0) + 1
    dur_s = max(0.5, len(samples) / rate)
    wps = len(words) / dur_s
    zcr = sum(1 for i in range(1, len(samples), 4) if (samples[i-1] >= 0) != (samples[i] >= 0)) / max(1, len(samples)//4)
    n = data["samples_count"]
    data["avg_wps"] = round((data["avg_wps"] * n + wps) / (n + 1), 2)
    data["avg_zcr"] = round((data["avg_zcr"] * n + zcr) / (n + 1), 4)
    data["samples_count"] = n + 1
    data["phrases"] = (data["phrases"] + [{"t": datetime.datetime.now().strftime("%H:%M"), "s": text}])[-30:]
    json.dump(data, open(MEM_PATH, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    return {"vocab": len(data["words"]), "total": data["samples_count"], "wps": data["avg_wps"]}
