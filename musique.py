"""Génère une musique de fond libre de droits (boucle pop douce, 100 BPM) : musique.py sortie.wav"""
import sys, numpy as np, soundfile as sf
SR = 44100; BPM = 100; beat = 60 / BPM; bars = 16
N = int(SR * beat * 4 * bars); out = np.zeros((N, 2), np.float32)
def note(f, t0, dur, amp, pan=0.5, kind="ep"):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == "ep":
        w = np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*6) + 0.1*np.sin(2*np.pi*3*f*t)
        env = np.exp(-t*2.2) * (1 - np.exp(-t*200))
    elif kind == "bass":
        w = np.sin(2*np.pi*f*t) + 0.2*np.sin(2*np.pi*2*f*t); env = np.exp(-t*3) * (1 - np.exp(-t*300))
    elif kind == "pluck":
        w = np.sign(np.sin(2*np.pi*f*t))*0.3 + np.sin(2*np.pi*f*t); env = np.exp(-t*9)
    s = (w * env * amp).astype(np.float32); i = int(t0 * SR); j = min(N, i + n)
    out[i:j, 0] += s[:j-i] * (1 - pan); out[i:j, 1] += s[:j-i] * pan
def drum(t0, kind):
    n = int(0.3 * SR); t = np.arange(n) / SR
    if kind == "kick": s = np.sin(2*np.pi*(50 + 90*np.exp(-t*30))*t) * np.exp(-t*12) * 0.55
    elif kind == "hat": s = np.random.randn(n) * np.exp(-t*60) * 0.05
    else: s = (np.random.randn(n) * 0.5 + np.sin(2*np.pi*190*t)) * np.exp(-t*18) * 0.16
    i = int(t0 * SR); j = min(N, i + n); out[i:j] += s[:j-i, None].astype(np.float32)
m = lambda k: 440 * 2 ** ((k - 69) / 12)
prog = [(60, [60, 64, 67, 72]), (55, [59, 62, 67, 74]), (57, [57, 60, 64, 69]), (53, [57, 60, 65, 69])]  # C G Am F
mel = [76, 74, 72, 74, 76, 79, 76, 74, 72, 71, 72, 74, 72, 69, 67, 69]
for b in range(bars):
    root, ch = prog[b % 4]; t0 = b * 4 * beat
    for k, nn in enumerate(ch): note(m(nn), t0 + k*0.02, beat*3.8, 0.07, 0.3 + 0.13*k)
    for q in range(4):
        note(m(root - 24), t0 + q*beat, beat*0.9, 0.22, 0.5, "bass")
        drum(t0 + q*beat, "kick" if q % 2 == 0 else "snare")
        drum(t0 + q*beat + beat/2, "hat"); drum(t0 + q*beat + beat*0.75, "hat")
    if b >= 4:
        for q in range(4): note(m(mel[(b*4+q) % 16] + 12), t0 + q*beat + beat*0.5, beat*0.6, 0.05, 0.65, "pluck")
out /= np.abs(out).max() * 1.2
sf.write(sys.argv[1], out, SR)
