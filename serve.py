import itertools
import json
import random
import re
import subprocess
import sys
import tempfile
import wave
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from piper_tts import PiperVoice, SynthesisConfig

ROOT = Path(__file__).parent
AUDIO = ROOT / "audio"
VOICES = ROOT / "voices"
VOICE = "en_US-libritts_r-medium"
SPEAKERS = [0, 90, 180, 225, 360, 585, 855]
PORT = 8000

model = VOICES / f"{VOICE}.onnx"
if not model.exists():
    subprocess.run([sys.executable, "-m", "piper_tts.download_voices", VOICE, "--data-dir", str(VOICES)], check=True)
voice = PiperVoice.load(model)
speakers = itertools.cycle(random.sample(SPEAKERS, len(SPEAKERS)))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_POST(self):
        if self.path != "/narrate":
            return self.send_error(404)
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        node, direction, segments = body.get("node", ""), body.get("dir", ""), body.get("segments", [])
        if not re.fullmatch(r"[a-z0-9_]+", node) or direction not in ("forward", "reverse") or not segments:
            return self.send_error(400)
        AUDIO.mkdir(exist_ok=True)
        name = f"human_walkthrough_{node}_{direction}"
        out = AUDIO / f"{name}.mp3"
        cues, speaker = [], next(speakers)
        config = SynthesisConfig(speaker_id=speaker)
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            with wave.open(tmp.name, "wb") as w:
                for i, seg in enumerate(segments):
                    cues.append([round(w.tell() / voice.config.sample_rate, 2), seg.get("id")])
                    voice.synthesize_wav(seg["text"], w, syn_config=config, set_wav_format=i == 0)
                    w.writeframes(bytes(2 * voice.config.sample_rate // 2))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name, "-q:a", "4", str(out)], check=True)
        (AUDIO / f"{name}.js").write_text(f"narrationCues({json.dumps(name)}, {json.dumps(cues)}, {speaker});\n")
        reply = json.dumps({"url": f"audio/{out.name}"}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "null")
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)


print(f"http://localhost:{PORT}")
ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
