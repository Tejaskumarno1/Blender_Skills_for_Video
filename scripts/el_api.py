"""
Small ElevenLabs API helper (no MCP needed). The API key is read from the Windows
user environment variable ELEVENLABS_API_KEY and is never printed or written anywhere.

  python el_api.py voices
  python el_api.py tts <voice_id> <model_id> <out.mp3> "<text>"
  python el_api.py sfx <out.mp3> <seconds> "<prompt>"
  python el_api.py music <out.mp3> <milliseconds> "<prompt>"
"""
import json, os, sys, urllib.request, urllib.error

def api_key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k and os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
            k = winreg.QueryValueEx(h, "ELEVENLABS_API_KEY")[0]
    if not k: raise SystemExit("ELEVENLABS_API_KEY is not set")
    return k

BASE = "https://api.elevenlabs.io"

def call(method, path, body=None, accept="application/json"):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"xi-api-key": api_key(), "Content-Type": "application/json", "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        raise SystemExit("HTTP %d: %s" % (e.code, e.read().decode(errors="replace")[:500]))

def save(data, out):
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "wb").write(data); print("SAVED", out, len(data), "bytes")

cmd = sys.argv[1] if __name__ == "__main__" and len(sys.argv) > 1 else ""
if cmd == "voices":
    d = json.loads(call("GET", "/v1/voices"))
    for v in d.get("voices", []):
        lab = v.get("labels") or {}
        print("VOICE | %s | %s | %s | %s %s %s" % (v["name"], v["voice_id"], v.get("category"),
              lab.get("gender", ""), lab.get("accent", ""), lab.get("age", "")))
    u = json.loads(call("GET", "/v1/user/subscription"))
    print("CREDITS used %s of %s (tier %s)" % (u.get("character_count"), u.get("character_limit"), u.get("tier")))
elif cmd == "tts":
    voice, model, out, text = sys.argv[2:6]
    save(call("POST", "/v1/text-to-speech/%s?output_format=mp3_44100_128" % voice,
              {"text": text, "model_id": model}, accept="audio/mpeg"), out)
elif cmd == "sfx":
    out, secs, prompt = sys.argv[2:5]
    save(call("POST", "/v1/sound-generation?output_format=mp3_44100_128",
              {"text": prompt, "duration_seconds": float(secs), "prompt_influence": 0.5}, accept="audio/mpeg"), out)
elif cmd == "music":
    out, ms, prompt = sys.argv[2:5]
    save(call("POST", "/v1/music?output_format=mp3_44100_128",
              {"prompt": prompt, "music_length_ms": int(ms)}, accept="audio/mpeg"), out)
