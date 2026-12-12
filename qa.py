"""qa.py fichiers.wav... : transcrit (Whisper small, local) pour vérifier la prononciation."""
import sys, subprocess, numpy as np, sherpa_onnx as so
d = "/opt/voix/sherpa-onnx-whisper-small/small-"
r = so.OfflineRecognizer.from_whisper(encoder=d + "encoder.int8.onnx", decoder=d + "decoder.int8.onnx", tokens=d + "tokens.txt", language="fr", task="transcribe", num_threads=4)
for f in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    out = []
    for i in range(0, len(a), 16000 * 28):
        s = r.create_stream(); s.accept_waveform(16000, a[i:i + 16000 * 28]); r.decode_stream(s); out.append(s.result.text.strip())
    print(f.split("/")[-1], "→", " ".join(out))
