"""The trailer's sound: every line of the voice on its picture, the big band's fanfare on Freddy's entrance (9.5 s) and its last
chord just before the glitch (42.5 s), then the sung jingle.  mix.py [picture.mp4 out.mp4]
Also writes a/voix.js, the voice's loudness at 24 frames a second: it opens Freddy's mouth."""
import json, os, subprocess, sys
import numpy as np
V = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/") + "/"
SR, DUR = 48000, 61.0
def load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", V + "audio/" + f + ".mp3", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
N = int(DUR * SR); T = np.arange(N) / SR
music, voice, fx = (np.zeros((N, 2)) for _ in range(3))
def smooth(x, sec):
    k = int(sec * SR); c = np.cumsum(np.pad(x, (k // 2 + 1, k - k // 2 - 1))); return np.append(c[k:] - c[:-k], 0)[:len(x)] / k
def put(bus, clip, at, gain=1.0, pan=0.0):
    i = round(at * SR); clip = clip[max(0, -i):]; i = max(0, i); clip = clip[:N - i]
    bus[i:i + len(clip)] += clip * gain * np.array([1 - max(0, pan), 1 + min(0, pan)])
def part(c, a, b, fin=.01, fout=.03):
    c = c[int(a * SR):int(b * SR)].copy(); n, m = int(fin * SR), int(fout * SR); c[:n] *= np.linspace(0, 1, n)[:, None]; c[-m:] *= np.linspace(1, 0, m)[:, None]; return c

band, bright, dark, sung = load("b2"), load("b1"), load("m1"), load("j1")
# Everything runs at 120 BPM: each cut starts on a beat of its own track.
put(music, part(band, 2.22, 44.74, .4, .06), 0)
put(music, part(dark, 2.46, 8.02, .3, .05), 42.5, 1.7)
put(music, part(bright, 30.479, 33.479, .005, .04), 48)
put(music, part(sung, .22, 9.6, .005, .3), 51, 1.15)

v = load("voix")
# (from, to) in the recording -> second in the trailer
LINES = [(0, 1.3, .7), (1.44, 3.7, 2.1), (4.48, 5.95, 4.7), (6.19, 7.0, 6.4), (7.41, 8.7, 7.7), (8.8, 9.95, 9.1), (10.17, 12.75, 10.7), (12.99, 14.4, 13.7), (14.75, 15.1, 15.2), (15.33, 16.5, 15.6),
         (16.76, 17.25, 17.1), (17.45, 19.05, 17.7), (19.36, 20.2, 19.7), (20.39, 22.1, 20.7), (22.34, 23.8, 22.8), (23.96, 24.95, 24.4), (25.19, 26.15, 26.0), (26.44, 27.0, 29.2), (27.18, 28.22, 29.9),
         (28.33, 29.55, 31.1), (29.79, 31.15, 32.7), (31.25, 32.42, 34.2), (32.63, 33.7, 35.7), (33.92, 34.78, 37.2), (34.95, 37.15, 38.7), (37.38, 38.72, 41.2), (38.98, 40.75, 43.7),
         (41.29, 41.95, 48.2), (42.0, 43.36, 48.8), (43.38, 44.25, 50.2), (44.48, 46.5, 58.5)]
for a, b, at in LINES: put(voice, part(v, a, b), at)
# A little compression keeps every word above the band.
env = np.abs(voice).max(1); env = np.sqrt(np.maximum(smooth(env ** 2, .03), 0))
voice *= np.minimum(1, (np.maximum(env, 1e-6) / .12) ** -.4)[:, None] * 1.9
mouth = np.sqrt(np.maximum(smooth(np.abs(voice).max(1) ** 2, .05), 0))[::SR // 24]
json_mouth = [round(float(x), 2) for x in np.clip(mouth / np.percentile(mouth[mouth > .02], 90), 0, 1)]
open(V + "a/voix.js", "w").write("window.voix=" + json.dumps(json_mouth))

boom, imp, w1, w2, glass, key, ting, crt, glitch, clap, stamp, pop = (load(f) for f in ["boom", "impact", "whoosh1", "whoosh2", "glass", "key", "ting", "crt", "glitch", "clap", "stamp", "pop"])
for t in (.12, 60.35): put(fx, crt, t, 2.2)
for i, t in enumerate((2.0, 4.5, 7.5, 13.5, 15.0, 19.5, 22.5, 29.0, 32.5, 35.5, 37.0, 38.5, 41.0)): put(fx, (w1, w2)[i % 2], t - (.15, .34)[i % 2], .16, (-.3, .3)[i % 2])
for t in (6.5, 18.5, 26.6): put(fx, stamp, t - .2, .9)
for t in (9.5, 26.0, 48.0): put(fx, imp, t - .02, .2)
for t in (10.35, 49.9, 58.05): put(fx, ting, t - .05, 2.4)
for t in (11.0, 15.0, 17.0, 35.6, 37.1, 57.5): put(fx, pop, t, .45)
for i in range(10): put(fx, pop, 38.9 + i * .125, .22, (i % 5 - 2) * .2)
for i in range(7): put(fx, key, 2.3 + i * .25 - .16, .7, -.3 + .1 * i)                                                  # seven days, by hand
for i in range(22): put(fx, key, 15.35 + i * .072 - .16, .42, (i % 3 - 1) * .15)                                        # the typewriter
for i in range(6): put(fx, key, 22.6 + i * .5 - .16, .5)                                                               # the clock
for t in (30.0, 34.25): put(fx, key, t - .16, 1.7)
for t in (34.25, 34.75, 35.25): put(fx, glass, t - .34, .4)
put(fx, clap, 26.5, 3.2); put(fx, clap, 9.9, 2.2)
put(fx, glitch, 42.5 - .1, .5); put(fx, boom, 42.5, .6); put(fx, boom, 47.4, .5)

# The band steps back while someone speaks.
g = smooth((np.abs(voice).max(1) > .015).astype(float), .3).clip(0, 1) ** .5
music *= (.62 * (1 - .55 * g))[:, None]
mix = np.tanh((music + voice + fx * .8) * .8)
# A clean end as the set goes off.
mix *= np.clip((DUR - T) / .3, 0, 1)[:, None]
for name, bus in (("music", music), ("voice", voice), ("effects", fx * .8)): print(f"{name}: {20 * np.log10(np.sqrt((bus[bus != 0] ** 2).mean())):.1f} dB")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), V + "a/mix.wav"], input=mix.astype(np.float32).tobytes(), check=True)
if len(sys.argv) == 3:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", sys.argv[1], "-i", V + "a/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", sys.argv[2]], check=True)
