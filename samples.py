import subprocess
import sys
import tempfile
import wave
from pathlib import Path

from piper_tts import PiperVoice, SynthesisConfig

ROOT = Path(__file__).parent
OUT = ROOT / "audio" / "samples"
TEXT = "Rewind fifteen years, to 2007: the smartphone puts the web in billions of pockets."

voice = PiperVoice.load(ROOT / "voices" / "en_US-libritts_r-medium.onnx")
total = voice.config.num_speakers
ids = [int(a) for a in sys.argv[1:]] or range(0, total, total // 20)
OUT.mkdir(parents=True, exist_ok=True)
for sid in ids:
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        with wave.open(tmp.name, "wb") as w:
            voice.synthesize_wav(TEXT, w, syn_config=SynthesisConfig(speaker_id=sid))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name, "-q:a", "4", str(OUT / f"speaker_{sid}.mp3")], check=True)
    print(OUT / f"speaker_{sid}.mp3")
