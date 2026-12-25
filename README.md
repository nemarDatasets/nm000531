# ECoG+TTL (figshare:22056560)

The original source files (sourcedata/) are not part of this NEMAR copy: they were removed on 2026-12-25. Statements below about sourcedata/ describe earlier versions.

One intraoperative recording (awake craniotomy, hand trials) released as `ECoG_TTL.mat`: one ECoG channel (`chEEG`) and the TTL sync line
(`TTL`), 5729 s at 1 kHz (`EEGtime`). Converted to one BrainVision run (float32, values as released, unit V as the release
calls them voltage signals; amplitudes are about ±3 mV). The 36 `TTLwindow` rows (start/end samples) and `firstTTLSpikeDrop` are events; the release indices are MATLAB
1-based, so `sample` = release index - 1 and `onset` = `sample` / 1000 (`EEGtime` starts at 0 s).

Direct cortical stimulation was applied during some hand trials (Taquet et al. 2023, PLoS One, doi:10.1371/journal.pone.0283460,
Figs 3-4), so `ElectricalStimulation` is true. The release does not say which TTL windows include stimulation or with which
parameters.

In `ttl_window` rows 8-36 (from 4922 s) the ECoG spectrum has narrow-band peaks at 90, 100, 120 or 200 Hz (highest peak 29-1,726
times the median of the band 3-10 Hz away, Welch 2 s); in rows 1-7 this ratio is at most 3.8 (method in
`code/receipts/2026-10-22_ttl-window-spectral-peaks.md`).

Not in the release: electrode location, reference, filters, stimulation parameters, participant age/sex, line frequency (n/a). The readme with variable contents that the figshare description refers to is a separate public figshare item of the
same deposit, `ReadMe.txt` (doi:10.6084/m9.figshare.22056572, CC BY 4.0); it is included unchanged since 1.0.4
(`sourcedata/figshare-22056572/`). MAT header export dates in sourcedata are coarsened to day 01. The single original conversion-report string flag was the MATLAB 5.0 file-creation header timestamp of ECoG_TTL.mat (no participant identifier; day coarsened to 01; value removed from code/conversion_report.json). All 54 retained MAT files and the BrainVision recording were reviewed for identifiers and contain only signal, kinematic, kinetic, and timing arrays (0 participant identifiers).
Licence CC BY 4.0 (figshare record).

## Hand kinematics (CyberGlove, added in 1.0.3)
The authors released the glove data as a separate figshare item, "CyberGlove MATLAB Kinematic Data"
(doi:10.6084/m9.figshare.22009292, CC BY 4.0, same authors): 37 MAT files, one per hand-task window, named
`AWAKE001_<mm>_<ss>_<stimulation><movement><repetition>.mat`. They are now included:
- `sourcedata/figshare-22009292/`: the 37 release files, unchanged except the MAT text-header creation date (day set to 01);
  `DEIDENTIFICATION_MANIFEST.tsv` lists the figshare md5 and the sha256 before and after.
- `sub-01/beh/sub-01_task-handmotor_acq-<movement><stimulation>_run-<repetition>_beh.tsv`: the release `angles_deg` matrix
  (23 CyberGlove III joint angles in degrees, unfiltered, values unchanged) as columns `angle01`-`angle23`, plus
  `elapsed_time_s` (elapsed seconds from the start of each task window) and `session_elapsed_time_s` (elapsed seconds from the earliest CyberGlove sample across the 37 windows), derived from the source 90 Hz `data_time` field so wall-clock acquisition time-of-day is not retained in the BIDS tables.
  `<stimulation>` is `nostim` for the file-name token `n` and `stim<f>hz` for the tokens 10, 30, 60 and 100 (the figshare
  description: "kinematic joint angle data from an awake craniotomy paired with varied stimulation frequencies"); movement
  tokens Index, HOC, MVC and Pinch are kept as released. The release names no joints; 90 Hz is the glove rate stated in the
  article, not a release value. The release also has `angles` (radians), filtered copies (`*_f`) and `rawData` (sensor
  counts); these stay in the MAT files.
- The glove has no TTL input (article), so these files are not time-locked to the ECoG run: there are 37 glove files and 36
  `ttl_window` rows. The deposit ReadMe (added in 1.0.4) says that the TTL windows correspond to the CyberGlove
  files by task name and timestamp, with one example (the fourth TTL window is `nHOC2`, the fourth glove file in time
  order). It does not say which of the 37 files has no TTL window, so no per-window mapping is written here.
  (Corrected in 1.0.4: 1.0.3 said that the release gives no mapping and that the TekScan data were not public.)
Conversion: `code/cyberglove_beh.py`.

## Hand kinetics (TekScan, added in 1.0.4)
The authors released the force-mat data as a separate public figshare item of the same deposit, "Tekscan FSocket Kinetic
Data" (doi:10.6084/m9.figshare.22056563, v1, CC BY 4.0, same seven authors): 16 MAT files, one per kinetic task window
(MVC = squeeze, Pinch; two repetitions each) at no stimulation and at 10, 30 and 60 Hz, named
`<stimulation><movement><repetition>_A<nn>_M.mat` (the `A<nn>` token is not explained in the release). They are now included:
- `sourcedata/figshare-22056563/`: the 16 release files, unchanged except the MAT text-header creation date (day set to 01);
  `DEIDENTIFICATION_MANIFEST.tsv` lists the figshare md5 and the sha256 before and after.
- `sub-01/beh/sub-01_task-handmotor_acq-<movement><stimulation>tekscan_run-<repetition>_beh.tsv`: the release `frame`,
  `frameST` and `sumF` (as `sum_force`; the deposit ReadMe: "force summed across mat across task time") per frame, values
  unchanged. The release states no force unit (`n/a`). 200 Hz is the F-Socket rate stated in the article (Fig 1 legend),
  not a release value. The per-sensor maps `data` and `data_f` (ReadMe: "filtered pressure/force at each sensor across task
  time") and the authors' derived variables (`dat2d`, `pcaDat`, `datfilt`, `datmu`, `datSTD`, `datCV`) stay in the MAT files.
- The article says the TekScan recording received the TTL pulse, but the release files hold only the task window and no
  TTL channel, and the release maps no TekScan file to a `ttl_window` row; these tables are therefore not time-locked to
  the ECoG run here.
- `sourcedata/figshare-22056572/ReadMe.txt`: the deposit ReadMe (doi:10.6084/m9.figshare.22056572, CC BY 4.0), unchanged.
Conversion: `code/tekscan_beh.py`.

## Ethics

From the article (Methods): Taquet L, Conway BJ, Boerger TF, Young SC, Schwartz S, Schmit BD, Krucoff MO (2023). Synchronization of kinetic and kinematic hand tasks with electrocorticography and cortical stimulation during awake craniotomies. PLoS One 18(3): e0283460, doi:10.1371/journal.pone.0283460 (PMC10042330):

> The protocol was developed as part of a study approved by the Medical College of Wisconsin and Froedtert Hospitals IRB with the identifier PRO00040251. Written consent was received by participants.

`EthicsApprovals` in dataset_description.json gives the board and protocol number as printed there.

## Citation and contact

Leon Taquet, Brian Conway, Tim Boerger, Sarah Young, Stephanie Schwartz, Brian Schmit, Max Krucoff (2023). "ECoG+TTL". Figshare, https://doi.org/10.6084/m9.figshare.22056560.v1 (CC-BY-4.0), with companion items 10.6084/m9.figshare.22009292.v1 (CyberGlove), 10.6084/m9.figshare.22056563.v1 (TekScan), and 10.6084/m9.figshare.22056572.v1 (ReadMe), and article Taquet et al. (2023), PLoS One, https://doi.org/10.1371/journal.pone.0283460. This deposit is a BIDS-converted BIDS conversion of those releases.

## Conversion

- iEEG/TTL (`sub-01/ieeg/`): converted from `ECoG_TTL.mat` via `code/ecog_ttl_conversion.py` into one float32 BrainVision run (1 kHz, 5729 s, values unscaled) with `TTLwindow` events.
- Behavioral tables (`sub-01/beh/`): 37 CyberGlove kinematic tables (`code/cyberglove_beh.py`, with acquisition clock time-of-day replaced by `elapsed_time_s` and `session_elapsed_time_s` in version 1.0.7) and 16 TekScan kinetic tables (`code/tekscan_beh.py`).
- Identifier review: all 54 MAT files under `sourcedata/` and the BrainVision header/marker files were inspected and contain no participant identifiers. The current-tree MAT audit inspected all 54 files, found zero identifying strings, and verified that every MAT header is coarsened to `day->01` (the observed headers are `Dec 01 2022 [day->01]`, `Feb 01 2022 [day->01]`, or `Mar 01 2022 [day->01]`).

## Licence and ethics status (2026-12-02)

- Licence recorded for this deposit: CC-BY-4.0, matching all four cited Figshare v1 releases (CC-BY-4.0).
- Ethics approvals recorded in dataset_description.json: Medical College of Wisconsin and Froedtert Hospitals IRB, identifier PRO00040251.

## At a glance

- 1 participant(s); 1 BrainVision iEEG recording (2 channels: ECoG, TTL; 1000 Hz) and 53 behavioral tables (37 CyberGlove, 16 TekScan); task(s): handmotor (conversion is BIDS-converted; details in Conversion above).

## Dataset counts and sampling

- Subjects: `1` (`sub-01`); sessions: `0`.
- BrainVision ECoG+TTL recording: `1` recording with `2` channels (`1` ECoG and `1` TTL).
- Neuralreport `channel_counts`: `min=2`, `max=2`, `median=2.0`, `unique=[2]`.
- Sampling rates: `sampling_frequencies_hz=[1000.0]`; the iEEG sidecar reports `SamplingFrequency=1000.0` Hz. Behavioral sidecars report `90` Hz for CyberGlove tables and `200` Hz for TekScan tables.

## MAT privacy audit

The current tree contains `54` MAT files under `sourcedata/`. The verified audit found `0` internal identifying strings across all 54 files. All 54 MAT text headers are coarsened to `day->01`; the observed coarsened dates are `Dec 01 2022 [day->01]`, `Feb 01 2022 [day->01]`, and `Mar 01 2022 [day->01]`.

## Directory layout

```text
LICENSE                         CC-BY-4.0 license
README.md                       dataset description and usage notes
CHANGES                         release history
dataset_description.json        BIDS dataset metadata
participants.json/.tsv          participant metadata
sourcedata/                     54 privacy-audited MAT files and source manifests
sub-01/                         BIDS behavioral and iEEG data for the sole subject
code/                           conversion scripts, receipts, and conversion report
derivatives/neuralreport/       neuralreport QC derivative, including report.html annex pointer
```
