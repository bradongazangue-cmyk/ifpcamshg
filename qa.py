#!/usr/bin/env python3
"""Vérifie une piste voix : la transcrit (Whisper) pour repérer les mots mal prononcés.
Usage : qa.py fichier_audio_ou_video"""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", sys.argv[1], "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
W = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = W.transcribe(np.frombuffer(raw, np.float32), language="fr", vad_filter=True)
for s in segs:
    print(f"{s.start:6.1f}  {s.text.strip()}")
