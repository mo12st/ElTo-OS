#!/usr/bin/env python3
"""Generate the ElTo Classic sound theme.

Every sound is an original composition synthesized here with Karplus-Strong
string plucks (soft, wooden, field-note character) - no sampled or copied
audio, so the theme is original work and license-clean by construction.

Output: stereo/*.wav, converted to .oga by ffmpeg in sync-assets.sh.
Names follow the freedesktop/KDE sound naming used by Plasma (Ocean set).
"""
import math, os, random, struct, sys, wave

SR = 44100
OUT = sys.argv[1] if len(sys.argv) > 1 else 'stereo'
os.makedirs(OUT, exist_ok=True)
random.seed(42)  # deterministic

def pluck(freq, dur, bright=0.5, vol=1.0):
    """Karplus-Strong plucked string."""
    n = int(SR * dur)
    period = max(2, int(SR / freq))
    buf = [(random.random() * 2 - 1) if i < period else 0.0 for i in range(n + period)]
    # brighten/darken: blend factor in the lowpass
    blend = 0.5 + 0.45 * (1 - bright)
    for i in range(n):
        buf[i + period] = (buf[i] * blend + buf[i + 1] * (1 - blend)) * 0.996
    out = buf[period:period + n]
    # soft attack + exponential release
    for i in range(n):
        t = i / SR
        env = min(1.0, t / 0.008) * math.exp(-2.6 * t / dur)
        out[i] *= env * vol
    return out

def sine(freq, dur, vol=1.0):
    n = int(SR * dur)
    return [math.sin(2 * math.pi * freq * i / SR) * math.exp(-3.2 * i / SR / dur) * min(1, i / SR / 0.01) * vol
            for i in range(n)]

def mix(*voices):
    n = max(len(v) for v in voices)
    out = [0.0] * n
    for v in voices:
        for i, s in enumerate(v):
            out[i] += s
    return out

def at(offset_s, sig, base_len):
    pad = [0.0] * int(offset_s * SR)
    v = pad + sig
    return v + [0.0] * max(0, base_len - len(v))

def render(events, dur, gain=0.85, warmth=True):
    """events: list of (offset_s, signal). Mix, gentle room echo, normalize."""
    n = int(SR * dur)
    out = [0.0] * n
    for off, sig in events:
        start = int(off * SR)
        for i, s in enumerate(sig):
            if start + i < n:
                out[start + i] += s
    if warmth:  # tiny room: two short echoes
        for dly, g in ((0.045, 0.16), (0.11, 0.09)):
            d = int(dly * SR)
            for i in range(d, n):
                out[i] += out[i - d] * g
    peak = max(1e-6, max(abs(s) for s in out))
    k = gain / peak
    return [max(-1.0, min(1.0, s * k)) for s in out]

def save(name, samples):
    path = os.path.join(OUT, name + '.wav')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b''.join(struct.pack('<h', int(s * 32767)) for s in samples))
    print('wrote', path)

N = {'C2': 65.41, 'E2': 82.41, 'G2': 98.00, 'A2': 110.0, 'C3': 130.81,
     'E3': 164.81, 'G3': 196.0, 'A3': 220.0, 'C4': 261.63, 'D4': 293.66,
     'E4': 329.63, 'G4': 392.0, 'A4': 440.0, 'C5': 523.25, 'D5': 587.33,
     'E5': 659.25, 'G5': 783.99, 'A5': 880.0, 'B5': 987.77}

def p(note, dur, bright=0.5, vol=1.0):
    return pluck(N[note], dur, bright, vol)

# login: gentle rising garden-gate phrase  C4 E4 G4 -> C5 (with soft fifth under)
save('desktop-login', render([
    (0.00, p('C4', 1.2, 0.45, 0.9)), (0.14, p('E4', 1.1, 0.45, 0.9)),
    (0.28, p('G4', 1.1, 0.5, 0.9)), (0.42, p('C5', 1.5, 0.55, 1.0)),
    (0.42, p('G2', 1.6, 0.3, 0.35))], 2.2))

# logout: falling farewell  G4 E4 C4, last note warm and long
save('desktop-logout', render([
    (0.00, p('G4', 1.0, 0.45, 0.9)), (0.16, p('E4', 1.0, 0.45, 0.9)),
    (0.32, p('C4', 1.8, 0.4, 1.0)), (0.32, p('C2', 1.8, 0.3, 0.3))], 2.4))

# notification: two soft marimba notes E5 G5
save('message-new-instant', render([
    (0.00, p('E5', 0.6, 0.6, 0.9)), (0.13, p('G5', 0.8, 0.6, 1.0))], 1.1))

# bell: single soft chime A5 with a fifth shimmer
save('bell-window-system', render([
    (0.00, p('A5', 1.0, 0.7, 0.9)), (0.00, p('E5', 1.0, 0.5, 0.4))], 1.3))

# volume tick: one short dry pluck
save('audio-volume-change', render([(0.00, p('D5', 0.3, 0.65, 1.0))], 0.35, warmth=False))

# error: two low muted thuds, no harshness
save('dialog-error', render([
    (0.00, p('A2', 0.5, 0.25, 1.0)), (0.22, p('E2', 0.7, 0.22, 1.0))], 1.1))

# warning: single low pluck + soft high
save('dialog-warning', render([
    (0.00, p('A3', 0.7, 0.4, 0.9)), (0.16, p('D4', 0.7, 0.4, 0.8))], 1.1))

# attention: quick double note
save('message-attention', render([
    (0.00, p('G5', 0.5, 0.6, 0.9)), (0.11, p('G5', 0.7, 0.6, 1.0))], 1.0))

# complete: small ascending cadence C5 E5
save('complete', render([
    (0.00, p('C5', 0.7, 0.55, 0.9)), (0.12, p('E5', 0.9, 0.55, 1.0))], 1.2))

# information: single neutral note
save('dialog-information', render([(0.00, p('C5', 0.8, 0.5, 1.0))], 1.0))

# network up/down: two-note rise / fall
save('network-connectivity-established', render([
    (0.00, p('C5', 0.6, 0.55, 0.9)), (0.12, p('G5', 0.9, 0.55, 1.0))], 1.2))
save('network-connectivity-lost', render([
    (0.00, p('G4', 0.6, 0.5, 0.9)), (0.14, p('C4', 0.9, 0.45, 1.0))], 1.3))

# devices
save('device-added', render([(0.00, p('G5', 0.6, 0.6, 1.0))], 0.8))
save('device-removed', render([(0.00, p('D4', 0.7, 0.45, 1.0))], 0.9))

# power
save('power-plug', render([
    (0.00, p('E4', 0.7, 0.5, 0.9)), (0.10, p('B5' if 'B5' in N else 'G5', 0.8, 0.55, 0.9))], 1.1))
save('power-unplug', render([(0.00, p('E4', 0.8, 0.4, 1.0))], 1.0))

# battery low: two low pulses
save('battery-low', render([
    (0.00, p('E3', 0.5, 0.3, 1.0)), (0.35, p('E3', 0.6, 0.3, 1.0))], 1.3))

# message sent: tiny up-flick
save('message-sent', render([(0.00, p('D5', 0.5, 0.6, 0.9)), (0.08, p('A5', 0.5, 0.6, 0.8))], 0.8))

# contact in/out (chat apps)
save('message-contact-in', render([(0.00, p('E5', 0.6, 0.55, 0.9))], 0.8))
save('message-contact-out', render([(0.00, p('C4', 0.6, 0.45, 0.9))], 0.8))

# trash empty: dry woody tap + fall
save('trash-empty', render([
    (0.00, p('C3', 0.4, 0.2, 1.0)), (0.10, p('G2', 0.6, 0.2, 0.9))], 1.0, warmth=False))

# question: soft rising pair
save('dialog-question', render([
    (0.00, p('D5', 0.6, 0.55, 0.9)), (0.12, p('G5', 0.8, 0.55, 0.9))], 1.1))

print('done - convert with: for f in stereo/*.wav; do ffmpeg -y -i "$f" -c:a libvorbis "${f%.wav}.oga"; done')
