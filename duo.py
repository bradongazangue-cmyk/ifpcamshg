#!/usr/bin/env python3
"""Voix off en dialogue (homme / femme), calée sur un minutage, mixée sur une vidéo.

cues.tsv : une ligne par réplique, séparée par des tabulations :
    temps_en_secondes  voix  texte
voix = F (femme, Kokoro ff_siwis) ou H (homme, Piper tom), avec un débit optionnel : F:0.95, H:1.1
       (>1 = plus rapide). Ajouter « ! » à la voix pour une réplique énergique : H!:1.05

Usage : duo.py cues.tsv video.mp4 sortie.mp4 [--music 0.8]
"""
import argparse, subprocess, sys, os
import numpy as np, soundfile as sf

SR = 48000
H = os.path.dirname(os.path.abspath(__file__))


def resample(a, sr):
    if sr == SR:
        return a.astype(np.float32)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                          "-af", "aresample=resampler=soxr", "-ar", str(SR), "-f", "f32le", "-"],
                         input=a.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def master(a, male):
    """Chaîne « studio » : nettoyage, chaleur, présence, compression douce, petite ambiance."""
    eq = ("highpass=f=75,equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=320:t=q:w=1.2:g=-1.5,"
          "equalizer=f=3200:t=q:w=1.5:g=2.5,equalizer=f=7000:t=q:w=2:g=-2" if male else
          "highpass=f=110,equalizer=f=250:t=q:w=1:g=1,equalizer=f=400:t=q:w=1.2:g=-1.5,"
          "equalizer=f=4000:t=q:w=1.5:g=2,equalizer=f=8500:t=q:w=2:g=-2.5")
    af = (eq + ",acompressor=threshold=0.08:ratio=3:attack=8:release=120:makeup=2,"
          "aecho=0.9:0.6:28|47:0.10|0.06,alimiter=limit=0.9")
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                          "-af", af, "-f", "f32le", "-"],
                         input=a.tobytes(), capture_output=True, check=True).stdout
    out = np.frombuffer(raw, np.float32).copy()
    rms = np.sqrt(np.mean(out[np.abs(out) > 0.01] ** 2)) if np.any(np.abs(out) > 0.01) else 1
    return out * (0.12 / rms)  # même niveau perçu pour les deux voix


class Voices:
    def __init__(self):
        self.k = self.p = None

    def say(self, voice, text, speed):
        energetic = "!" in voice
        if voice.startswith("F"):
            if not self.k:
                from kokoro_onnx import Kokoro
                self.k = Kokoro(f"{H}/models/kokoro-v1.0.onnx", f"{H}/models/voices-v1.0.bin")
            a, sr = self.k.create(text, voice="ff_siwis", speed=speed * (1.04 if energetic else 1), lang="fr-fr")
            return master(resample(a, sr), male=False)
        if not self.p:
            from piper import PiperVoice
            self.p = PiperVoice.load(f"{H}/piper/fr_FR-tom-medium.onnx")
        from piper import SynthesisConfig
        cfg = SynthesisConfig(length_scale=1 / (speed * (1.04 if energetic else 1)),
                              noise_scale=0.8 if energetic else 0.7, noise_w_scale=0.9)
        ch = list(self.p.synthesize(text, syn_config=cfg))
        a = np.concatenate([c.audio_float_array for c in ch])
        return master(resample(a, ch[0].sample_rate), male=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cues"); ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--music", type=float, default=0.8, help="volume du son d'origine (0 = coupé)")
    a = ap.parse_args()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                a.video], capture_output=True, text=True).stdout)
    cues = []
    for line in open(a.cues, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            t, v, txt = line.rstrip("\n").split("\t", 2)
            sp = float(v.split(":")[1]) if ":" in v else 1.0
            cues.append([float(t), v.split(":")[0].upper(), sp, txt])
    V = Voices()
    segs = []
    for i, (t, v, sp, txt) in enumerate(cues):
        nxt = cues[i + 1][0] if i + 1 < len(cues) else dur
        au = V.say(v, txt, sp)
        # Si la réplique déborde sur la suivante, on accélère un peu (au plus +25 %)
        tries = 0
        while t + len(au) / SR > nxt - 0.15 and tries < 4:
            sp *= 1.07; tries += 1
            au = V.say(v, txt, sp)
        end = t + len(au) / SR
        flag = "  ⚠ DÉBORDE" if end > nxt else ""
        print(f"{t:6.1f}-{end:6.1f} {v:3s} x{sp:.2f} {txt[:60]}{flag}")
        segs.append((t, au))
    track = np.zeros(int(dur * SR) + SR, np.float32)
    for t, au in segs:
        s = int(t * SR); track[s:s + len(au)] += au[:len(track) - s]
    wav = os.path.splitext(a.out)[0] + "_voix.wav"
    sf.write(wav, np.stack([track, track], 1), SR)
    fc = (f"[1:a]asplit=2[v1][v2];[0:a]aresample={SR},aformat=channel_layouts=stereo,volume={a.music}[m];"
          "[m][v1]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=500[duck];"
          "[duck][v2]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=9[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.video, "-i", wav, "-filter_complex", fc,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", a.out], check=True)
    print(a.out)


if __name__ == "__main__":
    main()
