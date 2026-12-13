# Tone Bench · Experiment notes

Can a denser FFT grid separate a weak neighbor from the target?

## Experimental design

Sample 256 points at 1,024 Hz. Draw the target frequency uniformly from 80 to 280 Hz and two independent random phases. Add white Gaussian noise with variance 0.5 × 10^(−SNR/10) relative to the unit-amplitude target. Gap zero means no interferer. Gaps one and three place a sinusoid of amplitude 0.65 at +4 or +12 Hz. The same seed shares phases, target and standardized noise across conditions.

Subtract the sample mean and search 45–330 Hz. Box and Hann select a maximum bin using rectangular and symmetric Hann windows. QIFFT fits a parabola through three log magnitudes around the Hann peak. Pad4 applies that fit on a 1,024-point zero-padded transform. With neighboring log magnitudes L, C, R, the fractional correction is 0.5 (L − R)/(L − 2C + R), clipped to half a bin.

Each trial records absolute and signed frequency errors and a miss flag for errors strictly above 4 Hz. The mean of the mae column is MAE. The amplitude spectrum exported for inspection is one-sided without doubling, normalized by the window sum.

## Results

Mean across seeds for **absolute frequency error (hz)**. Lower is better for this outcome.

| SNR (dB) / gap (bins) | Box | Hann | QIFFT | Pad4 |
|---|---:|---:|---:|---:|
| -5/0 | 1.0083 | 1.0336 | 0.3577 | 0.2974 |
| 5/0 | 0.9901 | 0.9922 | 0.1181 | 0.0921 |
| 20/0 | 0.9883 | 0.9884 | 0.0448 | 0.0164 |
| -5/1 | 1.4578 | 1.4726 | 1.2596 | 1.1648 |
| 5/1 | 1.3689 | 1.3118 | 1.0832 | 1.0167 |
| 20/1 | 1.3137 | 1.3423 | 1.0690 | 1.0072 |
| -5/3 | 1.6192 | 1.3112 | 0.6441 | 0.5887 |
| 5/3 | 0.9934 | 0.9950 | 0.1204 | 0.1038 |
| 20/3 | 0.9941 | 0.9890 | 0.0477 | 0.0545 |

At 20 dB with a one-bin neighbor, Pad4 reduced absolute error relative to QIFFT in 371 of 512 frames. The mean difference was −0.0618 Hz (95% interval −0.0835 to −0.0405 Hz). Inspect seed 368 to see the largest difference. The nearby component distorts the local maximum, so interpolation can accurately locate a displaced peak.

At three bins and 20 dB the direction reversed. Pad4 lost on 286 frames with a mean disadvantage of 0.0068 Hz (interval 0.0028 to 0.0106 Hz). That difference is small beside the native 4 Hz bin spacing. Padding is useful for interpolation but cannot add observation time.

## Uncertainty and replication

The unit of replication is one simulated case. Each condition uses seeds 0 through 511 and evaluates all four methods on the same realization. This gives 4,608 seed–condition combinations and 18,432 method evaluations. Seeds recur across conditions. Treat conditions as related, and avoid pooling the rows as independent observations.

The [summary](summary.csv) uses Box as the reference. Within each condition, subtract reference values before resampling paired differences with replacement. Use 2,000 draws of the original sample size, random seed 2026 and the 2.5th and 97.5th percentiles of the simulated means. These are pointwise exploratory intervals. They do not correct for multiple comparisons or capture uncertainty about the simulator itself.

To check another pair or run on new seeds, use

```bash
python inspect_trial.py 20/1 --compare Pad4 QIFFT --metric mae
python study.py --first 10000 --runs 64 --out replication
python inspect_trial.py 20/1 --compare Pad4 QIFFT --metric mae --data replication/trials.csv
```

## Limits and next experiment

The experiment assumes stationary frequencies, a stronger target and interference only above it. It scores one frequency estimate and cannot establish two-tone detection performance. Repeat with symmetric offsets and a two-component fit to study resolution.

## Background

[Julius O. Smith III, Spectrum Analysis of Sinusoids](https://www.dsprelated.com/freebooks/sasp/Spectrum_Analysis_Sinusoids.html) discusses quadratic interpolation bias and zero padding. The numbers above come from this repository's simulator. They are independent of the reference's examples.
