"""The flutes a kite carries: one bamboo note for each pigment, on the scale hò xự xang xê cống. Usage: flute.py <folder for the MP3s>"""
import os, re, subprocess, sys
import numpy as np

SR = 48000
NOTES = dict(indigo=293.66, verdigris=329.63, leaf=392.00, azure=440.00, violet=493.88, ochre=587.33, peach=659.26, vermilion=783.99)   # D E G A B d e g: cool pigments low, warm ones high
ORDER = list(NOTES)


def smooth(t, a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def pipe(freq, env, breath, partials, seed):
    """One bamboo pipe: a few harmonics that open with the breath, and the breath itself, blown through the same pipe."""
    r = np.random.default_rng(seed); phase = 2 * np.pi * np.cumsum(freq) / SR; tone = np.zeros_like(freq)
    for n, a in enumerate(partials, 1): tone += a * np.sin(phase * n + r.uniform(0, 6.28)) * env ** (1 + .55 * (n - 1))
    n = len(freq); spec = np.fft.rfft(r.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); mid = float(np.median(freq))
    shape = sum(g * np.exp(-((f - mid * k) / (mid * w)) ** 2) for k, g, w in ((1, .9, .16), (2, .8, .2), (3, .55, .28), (5, .30, .9)))
    air = np.fft.irfft(spec * shape, n); return tone + air / np.abs(air).max() * breath


def note(f0, below, seed):
    t = np.arange(int(SR * 2.5)) / SR
    slide = smooth(t, .085, .155)   # luyến: touched from the note below, then up
    cents = 1200 * np.log2(below / f0) * (1 - slide) + 15 * smooth(t, .42, .95) * np.sin(2 * np.pi * 5.1 * t) - 34 * smooth(t, 1.12, 1.5)
    freq = f0 * 2 ** (cents / 1200)
    env = smooth(t, .0, .075) * (1 - .16 * np.exp(-((t - .12) / .03) ** 2)) * (1 - smooth(t, .98, 1.52)) * (1 + .07 * smooth(t, .42, .95) * np.sin(2 * np.pi * 5.1 * t + .6))
    chiff = np.exp(-((t - .035) / .026) ** 2) * .16 + env * .040
    lead = pipe(freq, env, chiff, (1, .30, .15, .045, .022), seed)
    hum = pipe(freq / 2 * 2 ** (2.2 / 1200), env * smooth(t, .05, .35), env * .02, (1, .42, .12), seed + 50)   # the big pipe under it, a hair out of tune: they beat like the wind
    dry = lead + hum * .20
    r = np.random.default_rng(9); n = int(SR * 1.3); tail = r.standard_normal(n) * np.exp(-np.arange(n) / SR / .30); f = np.fft.rfftfreq(n, 1 / SR)
    tail = np.fft.irfft(np.fft.rfft(tail) / (1 + (f / 2100) ** 2), n); tail[: int(SR * .018)] = 0; tail /= np.sqrt((tail ** 2).sum())
    size = len(dry) + n; wet = np.fft.irfft(np.fft.rfft(dry, size) * np.fft.rfft(tail, size), size)[: len(dry)]
    out = (dry + wet * .34) * (1 - smooth(t, 2.1, 2.5)); return out / np.abs(out).max()


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); scale = [246.94] + [NOTES[p] for p in ORDER]
    for i, p in enumerate(ORDER):
        s = note(NOTES[p], scale[i], 11 + i)
        raw = ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-']
        said = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *raw, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=(s * .3).astype('<f4').tobytes(), capture_output=True, check=True).stderr.decode()
        s *= .3 * 10 ** ((-25 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', said)[-1])) / 20)   # as loud as the system's own alerts, all the same
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *raw, '-c:a', 'libmp3lame', '-b:a', '96k', '-map_metadata', '-1', f'{out}/{p}.mp3'], input=s.astype('<f4').tobytes(), check=True)
