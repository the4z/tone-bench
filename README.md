# Tone Bench

**Can a denser FFT grid separate a weak neighbor from the target?**

At 20 dB, the padded estimator averaged **0.016 Hz** absolute error for an isolated sinusoid. Adding a weaker tone one native bin away raised the error to **1.007 Hz**. A finer grid still samples the same short observation.

![Absolute frequency error (Hz) across snr (db) / gap (bins) conditions](results.svg)

[Study design and limitations](REPORT.md) · [Raw trials](trials.csv) · [Paired intervals](summary.csv) · [Portfolio](https://github.com/the4z)

## Reproduce the experiment

Use a fresh Python 3.13 environment. From this directory run

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python study.py
python inspect_trial.py 20/1 --compare Pad4 QIFFT
python inspect_trial.py 20/1 --seed 368
```

The study writes fresh CSV files under `results/`. Compare them with the root snapshots. Add `--data results/trials.csv` to the comparison command to analyze the new run. For a quick smoke test use `python study.py --runs 4 --out smoke`.

Open [explore.html](explore.html) **locally after downloading** to switch metrics, compare means and medians, and inspect a selected condition. It embeds the published summary and works offline. The final command writes `trace.csv`. Each method exports frequency bins, normalized magnitudes, true target and estimated frequency. The padded transform has more rows for the same observation.

## Read the experiment

- [Core model](spectrum.py) implements the scenario and all four methods.
- [Runner](study.py) pairs trials by seed and computes bootstrap intervals.
- [Trace and pair comparison](inspect_trial.py) lets you inspect a single case or change the reference method.
- [Model tests](test_spectrum.py) and [study tests](test_study.py) cover numerical behavior and reproducibility.

## Tóm tắt tiếng Việt

Ở 20 dB, phương pháp nội suy với FFT đệm số 0 có sai số trung bình 0,016 Hz khi chỉ có một tín hiệu. Thêm một thành phần cách 4 Hz làm sai số tăng lên 1,007 Hz dù giữ nguyên số mẫu và mức nhiễu.

This is an AI-assisted computational study with synthetic data. No hardware measurements or peer review are claimed.
