#!/usr/bin/env python3
"""Original synthesised sleigh-bell bed (North Pole ambience): jingle-bell shakes in a trotting rhythm + soft wind.
100 % generated here (no samples, no copyright). Usage: python3 tools/sleigh_bells.py out.wav <seconds> [seed]"""
import sys, wave
import numpy as np

out, dur = sys.argv[1], float(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1225
rng = np.random.default_rng(seed); SR = 48000; N = int(dur * SR)
L = np.zeros(N); R = np.zeros(N)

def bell(f, amp, dec):
    n = int(0.35 * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for ratio, a in ((1, 1), (1.48, .6), (2.11, .45), (2.63, .3), (3.27, .2)):  # inharmonic metal partials
        s += a * np.sin(2 * np.pi * f * ratio * t + rng.uniform(0, 6.28)) * np.exp(-t / (dec / ratio ** .5))
    s[:int(.003 * SR)] += rng.normal(0, .5, int(.003 * SR))  # tiny click of the ball inside the bell
    return amp * s

def shake(t0, amp):
    for _ in range(rng.integers(7, 13)):  # several bells on the strap hit within ~70 ms
        st = int((t0 + rng.uniform(0, .07)) * SR); b = bell(rng.uniform(2600, 5200), amp * rng.uniform(.4, 1), rng.uniform(.05, .12))
        e = min(N, st + len(b)); pan = rng.uniform(.25, .75)
        if st < N: L[st:e] += b[:e - st] * (1 - pan); R[st:e] += b[:e - st] * pan

t, k = 0.05, 0
while t < dur:  # sleigh trot: strong-weak-medium-weak, slight human swing
    shake(t, (1.0, .45, .75, .45)[k % 4]); t += .24 + rng.uniform(-.012, .012); k += 1

wind = np.convolve(rng.normal(0, 1, N), np.ones(400) / 400, 'same')  # low-passed noise
wind *= .35 * (0.6 + 0.4 * np.sin(2 * np.pi * np.arange(N) / SR / 3.7))
L += wind; R += np.roll(wind, 900)
m = np.max(np.abs(np.concatenate([L, R]))) or 1
fade = np.ones(N); fl = int(.6 * SR); fade[-fl:] = np.linspace(1, 0, fl); fade[:int(.05 * SR)] = np.linspace(0, 1, int(.05 * SR))
st = (np.stack([L, R], 1) / m * .8 * fade[:, None] * 32767).astype(np.int16)
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print('bells', out, dur)
