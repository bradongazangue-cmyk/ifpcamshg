"""Musique funk/pop libre de droits générée (112 BPM) : musique_funk.py sortie.wav"""
import sys, numpy as np, soundfile as sf
SR = 44100; BPM = 112; b = 60 / BPM; bars = 16
N = int(SR * b * 4 * bars); out = np.zeros((N, 2), np.float32); rng = np.random.default_rng(3)
def add(s, t0, pan=0.5):
    i = int(t0 * SR); j = min(N, i + len(s)); out[i:j, 0] += s[:j-i] * (1.1 - pan); out[i:j, 1] += s[:j-i] * (0.1 + pan)
def tone(f, d, kind):
    n = int(d * SR); t = np.arange(n) / SR
    if kind == "bass":  # basse slap
        w = np.tanh(2.5 * (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*2*f*t)*np.exp(-t*20))); env = np.exp(-t*5) * (1-np.exp(-t*400)); a = .30
    elif kind == "stab":  # accord cuivré court
        w = sum(np.sign(np.sin(2*np.pi*f*k*t))/k for k in (1, 1.5, 2)) * 0.4 + np.sin(2*np.pi*f*t); env = np.exp(-t*14) * (1-np.exp(-t*300)); a = .05
    elif kind == "keys":
        w = np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*3*f*t)*np.exp(-t*8); env = np.exp(-t*3); a = .045
    else:
        w = np.sin(2*np.pi*f*t) + .2*np.sin(2*np.pi*2*f*t); env = np.exp(-t*7); a = .05
    return (w * env * a).astype(np.float32)
def drum(kind):
    n = int(.35 * SR); t = np.arange(n) / SR
    if kind == "kick": return (np.sin(2*np.pi*(45 + 110*np.exp(-t*35))*t) * np.exp(-t*10) * .6).astype(np.float32)
    if kind == "clap": return (rng.standard_normal(n) * (np.exp(-t*25) + .5*np.exp(-np.abs(t-.012)*300)) * .18).astype(np.float32)
    if kind == "hat": return (rng.standard_normal(n) * np.exp(-t*70) * .06).astype(np.float32)
    return (rng.standard_normal(n) * np.exp(-t*12) * .035).astype(np.float32)  # open hat
m = lambda k: 440 * 2 ** ((k - 69) / 12)
prog = [(50, [62, 65, 69, 72]), (50, [62, 65, 69, 72]), (55, [59, 62, 65, 69]), (57, [60, 64, 67, 71])]  # Dm9 Dm9 G7 Am7
bassline = [0, None, 0, 12, None, 10, None, 7, 0, None, 3, None, 5, None, 7, 10]  # 16 doubles-croches
mel = [74, 76, 77, 81, 79, 77, 76, 74]
for bar in range(bars):
    root, ch = prog[bar % 4]; t0 = bar * 4 * b
    for q in range(16):
        tq = t0 + q * b / 4
        if q in (0, 6, 10): add(drum("kick"), tq)
        if q in (4, 12): add(drum("clap"), tq, .45)
        if q % 2 == 0: add(drum("hat"), tq, .7)
        if q == 14: add(drum("open"), tq, .65)
        n = bassline[q]
        if n is not None: add(tone(m(root - 12 + n), b / 4 * 1.6, "bass"), tq, .5)
    for st in (1.5, 3.5):
        for k, nn in enumerate(ch): add(tone(m(nn), .25, "stab"), t0 + st * b + k * .005, .3 + .1 * k)
    for k, nn in enumerate(ch): add(tone(m(nn - 12), b * 4, "keys"), t0, .4 + .05 * k)
    if bar >= 4 and bar % 2 == 0:
        for k, nn in enumerate(mel): add(tone(m(nn), b * .45, "lead"), t0 + k * b / 2, .6)
out /= np.abs(out).max() * 1.15
sf.write(sys.argv[1], out, SR)
