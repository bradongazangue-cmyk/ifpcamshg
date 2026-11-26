import argparse, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
H = os.path.dirname(os.path.abspath(__file__))
K = Kokoro(f"{H}/models/kokoro-v1.0.onnx", f"{H}/models/voices-v1.0.bin")
LANG = {"f": "fr-fr", "a": "en-us", "b": "en-gb", "e": "es", "i": "it", "p": "pt-br", "h": "hi", "j": "ja", "z": "cmn"}
def chunks(t, n=350):
    out, cur = [], ""
    for s in re.split(r"(?<=[.!?…;:])\s+", t.strip()):
        if cur and len(cur) + len(s) > n: out.append(cur); cur = s
        else: cur = f"{cur} {s}".strip()
    return out + [cur] if cur else out
ap = argparse.ArgumentParser()
ap.add_argument("text", nargs="?"); ap.add_argument("-f", "--file"); ap.add_argument("-o", "--out", default="voixoff.mp3")
ap.add_argument("--voice", default="ff_siwis"); ap.add_argument("--speed", type=float, default=1.0)
ap.add_argument("--video"); ap.add_argument("--keep-audio", action="store_true"); ap.add_argument("--list-voices", action="store_true")
a = ap.parse_args()
if a.list_voices: print("\n".join(sorted(K.get_voices()))); sys.exit()
text = open(a.file, encoding="utf-8").read() if a.file else a.text
if not text: sys.exit("Donne un texte ou -f fichier.txt")
parts = []
for para in [p for p in re.split(r"\n\s*\n", text) if p.strip()]:
    for c in chunks(para):
        au, sr = K.create(c, voice=a.voice, speed=a.speed, lang=LANG.get(a.voice[0], "fr-fr"))
        parts += [au, np.zeros(int(sr * 0.25), au.dtype)]
    parts.append(np.zeros(int(sr * 0.35), au.dtype))
wav = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
sf.write(wav, np.concatenate(parts), sr)
ff = ["ffmpeg", "-y", "-loglevel", "error"]
if a.video and a.keep_audio:
    mix = "[0:a]volume=0.25[bg];[bg][1:a]amix=inputs=2:duration=first:normalize=0[a]"
    cmd = ff + ["-i", a.video, "-i", wav, "-filter_complex", mix, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", a.out]
elif a.video:
    cmd = ff + ["-i", a.video, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", a.out]
else:
    cmd = ff + ["-i", wav, "-b:a", "192k", a.out]
subprocess.run(cmd, check=True); os.remove(wav); print(a.out)
