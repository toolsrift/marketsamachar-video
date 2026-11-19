#!/usr/bin/env python3
"""Make the voice clips for an episode with Sarvam AI (Bulbul) text-to-speech.

Run on any machine with internet (Python 3, no extra packages):
    set SARVAM_API_KEY=your_key            (Windows)   |   export SARVAM_API_KEY=your_key   (Mac/Linux)
    python sarvam_tts.py wrap-2026-11-18-te.json            -> all clips into ./audio/<slug>/
    python sarvam_tts.py wrap-2026-11-18-te.json --sample   -> one short line per host (cheap voice check)
Then zip the audio/<slug> folder and send it back; the render uses these clips for lip-sync and the mix.

Voices come from the episode's "sarvam" block: model, language, and a speaker per host
(n = Priya, a = Arjun, b = Meera, c = Kabir, r = Dr. Rao). A speaker can be "name" (uses the default
model) or "model:name", e.g. "bulbul:v2:karun". Preview and swap speakers at dashboard.sarvam.ai.
"""
import base64, json, os, pathlib, sys, time, urllib.request, urllib.error

API = "https://api.sarvam.ai/text-to-speech"

def tts(text, speaker, model, lang, pace, key, temperature=None):
    body = {"text": text, "target_language_code": lang, "speaker": speaker, "model": model,
            "pace": pace, "speech_sample_rate": 24000}
    if temperature is not None: body["temperature"] = temperature   # bulbul:v3: 0.01-1.0, higher = more expressive
    req = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST",
                                 headers={"api-subscription-key": key, "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return base64.b64decode("".join(json.load(r)["audios"]))
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="ignore")[:300]
            if e.code in (429, 500, 502, 503) and attempt < 3: time.sleep(3 * (attempt + 1)); continue
            sys.exit(f"Sarvam error {e.code} for speaker '{speaker}' ({model}): {msg}")

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    ep = json.load(open(sys.argv[1], encoding="utf-8")); cfg = ep.get("sarvam", {})
    key = os.environ.get("SARVAM_API_KEY") or sys.exit("Set SARVAM_API_KEY first.")
    model0, lang = cfg.get("model", "bulbul:v3"), cfg.get("language", "te-IN")
    spk, pace, temp = cfg.get("speakers", {}), cfg.get("pace", {}), cfg.get("temperature", {})
    def voice(who):
        s = spk.get(who, spk.get("n", "priya")); parts = s.split(":")
        return (":".join(parts[:2]), parts[2]) if len(parts) == 3 else (model0, s)
    out = pathlib.Path("audio") / ep["slug"]; out.mkdir(parents=True, exist_ok=True)
    if "--sample" in sys.argv:
        names = {h: v.get("name", h) for h, v in ep.get("hosts", {}).items()}
        for who in ["n", "a", "b", "c", "r"]:
            m, s = voice(who)
            line = next((l[1] for sc in ep["scenes"] for l in sc["lines"] if l[0] == who), "నమస్కారం")
            (out / f"sample_{who}_{s}.wav").write_bytes(tts(line, s, m, lang, pace.get(who, 1.0), key, temp.get(who)))
            print("sample", names.get(who, who), m, s)
        print("Samples saved in", out); return
    n = 0
    for i, sc in enumerate(ep["scenes"]):
        for j, line in enumerate(sc["lines"]):
            who, txt = line[0], line[1]
            if who == "pause": continue
            fn = out / f"v{i:02d}_{j}.wav"
            if fn.exists(): continue
            m, s = voice(who)
            fn.write_bytes(tts(txt, s, m, lang, pace.get(who, 1.0), key, temp.get(who))); n += 1
            print(f"{fn.name}  {who}:{s}  {txt[:50]}")
    print(f"Done: {n} new clips in {out}. Zip this folder and send it back.")

if __name__ == "__main__":
    main()
