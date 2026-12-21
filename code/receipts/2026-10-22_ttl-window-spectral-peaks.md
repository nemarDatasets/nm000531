# Narrow-band spectral peaks in the ECoG channel during `ttl_window` rows 8-36

**Claim**: README: in `ttl_window` rows 8-36 (from 4922 s) the ECoG spectrum has narrow-band peaks at 90, 100, 120 or 200 Hz,
the highest 29-1,726 times the band 3-10 Hz away; at most 3.8 times in rows 1-7.

**Source**
- NEMAR nm000531 `origin/main` `2af5b60c3fea29d810cb818c1d75cdd559ec410e` (identical at PR commit
  `a99531508a426d4b32535b94bd997a5f7f3ab003`; no commit of this PR changes a data file):
  `sub-01/ieeg/sub-01_task-handmotor_run-01_ieeg.eeg`, `.vhdr`, `.vmrk`, `_events.tsv` and `_channels.tsv`. The `.eeg` and
  `.vhdr` were fetched from the NEMAR S3 remote by annex key; for all 5 files the sha256 equals the SHA256E git-annex key or
  the bytes equal the git blob, at both commits.
- Upstream: figshare 22056560 `ECoG_TTL.mat`; the converter (`code/ecog_ttl_conversion.py`) writes `chEEG` unscaled as float32 and the
  36 `TTLwindow` rows as `ttl_window` events (`sample` and `end_sample` = release index - 1).

**Method**: MNE 1.13.2 `read_raw_brainvision`, channel `ECoG`, `get_data()` (header unit V, resolution 1; the ratios do not depend on
scale). Each `ttl_window` row is the samples `sample` to `end_sample` inclusive. PSD: `scipy.signal.welch`, 2 s Hann segments
(2000 samples, 50 % overlap, constant detrend, 0.5 Hz bins). For each candidate f0 in 90, 100, 120 and 200 Hz: ratio = maximum PSD
over the bins within 1 Hz of f0 / median PSD over the bins 3-10 Hz from f0 on both sides. The row's value ("max") is the highest of
the four ratios. The README figures are the min-max of "max" over rows 8-36, rounded to integers, and the maximum of "max" over
rows 1-7, rounded to 0.1.

**Result**

| row | onset (s) | samples | Welch segments | 90 Hz | 100 Hz | 120 Hz | 200 Hz | max | at |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 4643.915 | 8404 | 7 | 0.8 | 1.5 | 2.2 | 1.2 | 2.2 | 120 Hz |
| 2 | 4664.613 | 7261 | 6 | 1.0 | 1.4 | 2.1 | 3.2 | 3.2 | 200 Hz |
| 3 | 4679.817 | 9185 | 8 | 1.4 | 3.8 | 1.2 | 1.7 | 3.8 | 100 Hz |
| 4 | 4716.254 | 8648 | 7 | 1.2 | 2.4 | 2.3 | 2.0 | 2.4 | 100 Hz |
| 5 | 4745.037 | 10261 | 9 | 1.2 | 1.9 | 1.7 | 1.7 | 1.9 | 100 Hz |
| 6 | 4806.626 | 18630 | 17 | 1.4 | 1.0 | 1.1 | 1.3 | 1.4 | 90 Hz |
| 7 | 4837.891 | 9814 | 8 | 1.0 | 0.8 | 3.4 | 1.5 | 3.4 | 120 Hz |
| 8 | 4922.230 | 9159 | 8 | 1.6 | 26.8 | 1125.6 | 3.2 | 1125.6 | 120 Hz |
| 9 | 4943.622 | 9086 | 8 | 1.4 | 28.4 | 979.0 | 1.4 | 979.0 | 120 Hz |
| 10 | 4976.679 | 8862 | 7 | 1.1 | 20.0 | 720.7 | 2.9 | 720.7 | 120 Hz |
| 11 | 4994.190 | 9290 | 8 | 1.1 | 7.9 | 576.9 | 1.1 | 576.9 | 120 Hz |
| 12 | 5025.292 | 8987 | 7 | 1.6 | 5.4 | 153.5 | 2.1 | 153.5 | 120 Hz |
| 13 | 5049.780 | 9063 | 8 | 1.4 | 22.5 | 815.8 | 3.2 | 815.8 | 120 Hz |
| 14 | 5073.905 | 9977 | 8 | 2.0 | 21.9 | 525.2 | 4.4 | 525.2 | 120 Hz |
| 15 | 5094.306 | 7924 | 6 | 1.1 | 5.6 | 431.9 | 2.0 | 431.9 | 120 Hz |
| 16 | 5150.840 | 11477 | 10 | 137.8 | 4.0 | 306.1 | 1.0 | 306.1 | 120 Hz |
| 17 | 5172.976 | 9358 | 8 | 193.0 | 3.0 | 513.9 | 0.5 | 513.9 | 120 Hz |
| 18 | 5195.450 | 9082 | 8 | 450.3 | 9.0 | 673.7 | 1.0 | 673.7 | 120 Hz |
| 19 | 5212.247 | 10273 | 9 | 277.3 | 5.3 | 451.8 | 0.6 | 451.8 | 120 Hz |
| 20 | 5238.975 | 9721 | 8 | 153.6 | 4.6 | 359.7 | 1.7 | 359.7 | 120 Hz |
| 21 | 5257.778 | 9445 | 8 | 218.1 | 7.3 | 547.9 | 0.7 | 547.9 | 120 Hz |
| 22 | 5281.196 | 8686 | 7 | 340.7 | 3.8 | 441.3 | 0.9 | 441.3 | 120 Hz |
| 23 | 5303.080 | 8408 | 7 | 267.5 | 4.6 | 744.6 | 0.7 | 744.6 | 120 Hz |
| 24 | 5377.397 | 14964 | 13 | 5.7 | 6.9 | 8.2 | 29.1 | 29.1 | 200 Hz |
| 25 | 5401.399 | 9093 | 8 | 25.5 | 27.5 | 43.0 | 197.7 | 197.7 | 200 Hz |
| 26 | 5420.487 | 10082 | 9 | 14.2 | 17.1 | 29.8 | 94.3 | 94.3 | 200 Hz |
| 27 | 5442.831 | 10509 | 9 | 21.4 | 40.9 | 53.3 | 174.4 | 174.4 | 200 Hz |
| 28 | 5466.460 | 10214 | 9 | 34.6 | 44.6 | 71.8 | 334.3 | 334.3 | 200 Hz |
| 29 | 5489.795 | 11320 | 10 | 41.7 | 45.9 | 60.0 | 186.6 | 186.6 | 200 Hz |
| 30 | 5514.913 | 9288 | 8 | 28.8 | 53.5 | 62.1 | 184.3 | 184.3 | 200 Hz |
| 31 | 5534.208 | 9698 | 8 | 27.4 | 50.1 | 56.7 | 261.3 | 261.3 | 200 Hz |
| 32 | 5588.317 | 8709 | 7 | 0.4 | 197.9 | 4.0 | 230.3 | 230.3 | 200 Hz |
| 33 | 5604.681 | 8058 | 7 | 1.1 | 410.8 | 1.2 | 1221.0 | 1221.0 | 200 Hz |
| 34 | 5626.500 | 9668 | 8 | 2.0 | 659.8 | 2.4 | 816.0 | 816.0 | 200 Hz |
| 35 | 5642.438 | 11430 | 10 | 1.0 | 749.0 | 1.1 | 1726.1 | 1726.1 | 200 Hz |
| 36 | 5675.758 | 11616 | 10 | 1.1 | 1020.3 | 1.6 | 1537.6 | 1537.6 | 200 Hz |

- rows 8-36 (from 4922 s): max ratio 29-1,726 times
- rows 1-7: max ratio at most 3.8 times
- rows 1-7: highest candidate 90 Hz x1, 100 Hz x3, 120 Hz x2, 200 Hz x1
- rows 8-36: highest candidate 120 Hz x16, 200 Hz x13

**Coverage**: 36 of 36 `ttl_window` rows of the dataset's one recording (all samples of each window).

Reproduce: `python code/receipts/2026-10-22_ttl-window-spectral-peaks.py <nm000531 root>` (Python 3.12.15, MNE 1.13.2, numpy
2.5.4, scipy 1.18.1, pandas 3.1.0); Slurm job 13455583, run with the same script bytes under its earlier name
`2026-10-22_stim-artefact-contact.py`.
