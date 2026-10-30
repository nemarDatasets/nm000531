import argparse
import pathlib
import sys

import mne
import numpy as np
import pandas as pd
import scipy
import scipy.signal

parser = argparse.ArgumentParser()
parser.add_argument("root", type=pathlib.Path, help="nm000531 BIDS root")
root = parser.parse_args().root

stem = root / "sub-01" / "ieeg" / "sub-01_task-handmotor_run-01"
raw = mne.io.read_raw_brainvision(f"{stem}_ieeg.vhdr", preload=True, verbose="error")
ecog = raw.get_data(picks="ECoG")[0]
fs = raw.info["sfreq"]
events = pd.read_csv(f"{stem}_events.tsv", sep="\t")
windows = events[events["trial_type"] == "ttl_window"].reset_index(drop=True)
candidates = (90, 100, 120, 200)

print(
    f"Python {sys.version.split()[0]}, MNE {mne.__version__}, numpy {np.__version__}, "
    f"scipy {scipy.__version__}, pandas {pd.__version__}; sfreq {fs:g} Hz, ttl_window rows {len(windows)}\n"
)
print("| row | onset (s) | samples | Welch segments | " + " | ".join(f"{f0} Hz" for f0 in candidates) + " | max | at |")
print("|---:|---:|---:|---:|" + "---:|" * len(candidates) + "---:|---:|")
best = []
for row, w in enumerate(windows.itertuples(), start=1):
    seg = ecog[int(w.sample) : int(w.end_sample) + 1]  # end_sample inclusive
    freqs, psd = scipy.signal.welch(seg, fs=fs, window="hann", nperseg=int(2 * fs))
    offset = np.abs(freqs[:, None] - np.array(candidates))
    peak = np.array([psd[offset[:, k] <= 1].max() for k in range(len(candidates))])
    band = np.array([np.median(psd[(offset[:, k] >= 3) & (offset[:, k] <= 10)]) for k in range(len(candidates))])
    ratio = peak / band
    k = int(np.argmax(ratio))
    best.append((ratio[k], candidates[k]))
    n_seg = (len(seg) - int(fs)) // int(fs)
    cells = " | ".join(f"{r:.1f}" for r in ratio)
    print(f"| {row} | {w.onset:.3f} | {len(seg)} | {n_seg} | {cells} | {ratio[k]:.1f} | {candidates[k]} Hz |")

before, after = best[:7], best[7:]
lo, hi = min(r for r, _ in after), max(r for r, _ in after)
print(f"\nrows 8-{len(best)} (from {windows.onset[7]:.0f} s): max ratio {round(lo):,}-{round(hi):,} times")
print(f"rows 1-7: max ratio at most {max(r for r, _ in before):.1f} times")
for name, rows in (("rows 1-7", before), (f"rows 8-{len(best)}", after)):
    counts = pd.Series([f0 for _, f0 in rows]).value_counts().sort_index()
    print(f"{name}: highest candidate " + ", ".join(f"{f0} Hz x{n}" for f0, n in counts.items()))
