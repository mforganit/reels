#!/usr/bin/env python3
"""AI Awaaz TTS batch: python3 aia_tts.py batch.json
batch = [[folder, line_id, voice, text], ...]  -> folder/lines/<line_id>.wav
Key is read from ~/.mfg/aiawaaz (never stored in repo)."""
import json, os, sys, subprocess, urllib.request, time
VOICES = {  # voice -> (voice_id, emotion tag prefix, suffix)
 "sir":      ("AIA-VE43-VRCV-AT63", "", ""),   # Bunty - Fun podcast host (Ganit Sir)
 "sirteach": ("AIA-VE43-VRCV-AT63", "", ""),
 "pinki":    ("AIA-FADZ-59AZ-WDKN", "[excited] ", ""),
 "gullu":    ("AIA-SSVK-RTUD-HST4", "[giggles] ", " [giggles]"),
 "chiku":    ("AIA-XGW4-TNTT-4HNS", "[mischievously] ", ""),
}
KEY = open(os.path.expanduser("~/.mfg/aiawaaz")).read().strip()
def tts(folder, lid, voice, text):
    vid, pre, suf = VOICES[voice]
    out = os.path.join(folder, "lines", lid + ".wav")
    if os.path.exists(out) and os.path.getsize(out) > 1000: return out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    body = json.dumps({"text": pre + text + suf, "model_id": "v2", "language_code": "hi-IN",
                       "output_format": "mp3_44100_192",
                       "title": f"mfg-{os.path.basename(folder.rstrip('/'))}-{lid}"}).encode()
    for attempt in range(3):
        try:
            req = urllib.request.Request(f"https://app.aiawaaz.io/api/v1/text-to-speech/{vid}", data=body,
                  headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
            data = urllib.request.urlopen(req, timeout=120).read()
            mp3 = out[:-4] + ".mp3"; open(mp3, "wb").write(data)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ar", "44100", "-ac", "1", out], check=True)
            os.remove(mp3); return out
        except Exception as e:
            print("retry", lid, e, file=sys.stderr); time.sleep(3)
    raise SystemExit(f"TTS failed: {folder} {lid}")
if __name__ == "__main__":
    for folder, lid, voice, text in json.load(open(sys.argv[1])):
        print(tts(folder, lid, voice, text), flush=True)
