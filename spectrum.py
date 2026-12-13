"""Estimate a dominant real tone from a short noisy sensor frame."""

from dataclasses import dataclass

import numpy as np

FS = 1024.0
N = 256


@dataclass(frozen=True)
class Estimator:
    window: str
    pad: int = 1
    interpolate: bool = False

    def spectrum(self, x, fs=FS):
        x = np.asarray(x, dtype=float)
        if (
            x.ndim != 1
            or x.size < 8
            or not np.isfinite(x).all()
            or not np.isfinite(fs)
            or fs <= 0
        ):
            raise ValueError("expected a finite 1D record and positive sample rate")
        if (
            self.window not in ("hann", "box")
            or self.pad < 1
            or not isinstance(self.pad, int)
        ):
            raise ValueError("invalid window or pad factor")
        w = np.hanning(len(x)) if self.window == "hann" else np.ones(len(x))
        nfft = self.pad * len(x)
        mag = abs(np.fft.rfft((x - x.mean()) * w, nfft)) / w.sum()
        return np.fft.rfftfreq(nfft, 1 / fs), mag

    def estimate(self, x, fs=FS, band=(45.0, 330.0)):
        f, mag = self.spectrum(x, fs)
        valid = np.flatnonzero((f >= band[0]) & (f <= band[1]))
        if not valid.size or max(mag[valid]) <= 0:
            raise ValueError("no usable spectral peak")
        k = valid[np.argmax(mag[valid])]
        shift = 0.0
        if self.interpolate and 0 < k < len(mag) - 1:
            left, center, right = np.log(np.maximum(mag[k - 1 : k + 2], 1e-30))
            curvature = left - 2 * center + right
            if curvature < 0:
                shift = np.clip(0.5 * (left - right) / curvature, -0.5, 0.5)
        return float(np.clip((k + shift) * f[1], *band))


METHODS = {
    "Box": Estimator("box"),
    "Hann": Estimator("hann"),
    "QIFFT": Estimator("hann", 1, True),
    "Pad4": Estimator("hann", 4, True),
}


def frame(seed, snr, spacing):
    """Noise power is relative to the target alone, before windowing."""
    rng = np.random.default_rng(seed)
    frequency = rng.uniform(80, 280)
    p, q = rng.uniform(0, 2 * np.pi, 2)
    time = np.arange(N) / FS
    x = np.sin(2 * np.pi * frequency * time + p)
    if spacing:
        x += 0.65 * np.sin(2 * np.pi * (frequency + spacing * FS / N) * time + q)
    noise = rng.normal(size=N) * np.sqrt(0.5 * 10 ** (-snr / 10))
    return x + noise, frequency


def trial(seed, condition):
    snr, spacing = map(float, condition.split("/"))
    x, f = frame(seed, snr, spacing)
    for name, method in METHODS.items():
        estimate = method.estimate(x)
        err = estimate - f
        yield (
            name,
            {
                "mae": abs(err),
                "bias": err,
                "miss": int(abs(err) > FS / N),
                "truth": f,
                "estimate": estimate,
            },
        )
