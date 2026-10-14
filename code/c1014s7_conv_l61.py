"""src-literature-61 (figshare 22056560 'ECoG+TTL', CC BY 4.0, Taquet et al.) -> BIDS-iEEG.
Release: ECoG_TTL.mat (MAT v5): chEEG (1 x N, one ECoG channel), TTL (1 x N), EEGtime (s, 0..N/1000), TTLwindow (36 x 2 sample indices),
firstTTLSpikeDrop (sample index). Figshare description: 'ECoG and TTL voltage signals ... for the kinematic and kinetic intraoperative hand trials'
(awake craniotomy, direct cortical stimulation keywords).
Usage: python c1014s7_conv_l61.py <record dir> <bids root>"""
import json, os, sys
import numpy as np, scipy.io as sio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1014s7_common import add_electrodes_na, write_run, wtsv, wjson, mat_strings, flag_strings, finalize_common, src_copy, copy_code7, GEN

REC, OUT = sys.argv[1], sys.argv[2]
p = os.path.join(REC, "files", "ECoG_TTL.mat")
m = sio.loadmat(p, squeeze_me=True)
t = np.asarray(m["EEGtime"], float).ravel(); x = np.asarray(m["chEEG"], float).ravel(); ttl = np.asarray(m["TTL"], float).ravel()
dt = float(np.median(np.diff(t[:10000]))); fs = float(round(1.0 / dt, 6))
assert abs(fs - 1000) < 1e-3, fs
win = np.atleast_2d(np.asarray(m["TTLwindow"], int)); first = int(np.asarray(m["firstTTLSpikeDrop"]).ravel()[0])
sub = "sub-01"; D = os.path.join(OUT, sub, "ieeg"); stem = f"{sub}_task-handmotor_run-01"
X = np.stack([x, ttl], axis=1)
r = write_run(D, stem, X, fs, ["ECoG", "TTL"], ["V", "V"], ["ECOG", "TRIG"], {
    "TaskName": "handmotor",
    "TaskDescription": "Intraoperative hand trials (kinematic and kinetic) during awake craniotomy (figshare 22056560 description: 'ECoG and TTL voltage signals as MATLAB mat files for the kinematic and kinetic intraoperative hand trials').",
    "Instructions": "n/a", "PowerLineFrequency": "n/a", "SoftwareFilters": "n/a", "HardwareFilters": "n/a",
    "iEEGReference": "n/a (not stated in the release)", "iEEGPlacementScheme": "single intraoperative ECoG channel (location not stated in the release)",
    "ElectricalStimulation": False, "RecordingType": "continuous"},
    ch_extra=[{"description": "release variable chEEG (voltage; written unscaled, unit V as released)"},
              {"description": "release variable TTL (voltage of the TTL sync line, unscaled)"}],
    comment="c1014s7_conv_l61.py: ECoG_TTL.mat chEEG/TTL float64 -> float32, unscaled")
rows = [[round(a / fs, 6), round((b - a) / fs, 6), "ttl_window", int(a), int(b)] for a, b in win]
rows.append([round(first / fs, 6), 0.0, "first_ttl_spike_drop", first, "n/a"])
rows.sort(key=lambda z: z[0])
wtsv(os.path.join(D, stem + "_events.tsv"), ["onset", "duration", "trial_type", "sample", "end_sample"], rows)
wjson(os.path.join(D, stem + "_events.json"), {
    "trial_type": {"Levels": {"ttl_window": "release TTLwindow row (start/end sample of a TTL window, 36 rows)", "first_ttl_spike_drop": "release variable firstTTLSpikeDrop"}},
    "sample": {"Description": "start sample index (release value, 1 kHz)"}, "end_sample": {"Description": "end sample index of the TTL window (release value)"}})
wtsv(os.path.join(OUT, sub, f"{sub}_scans.tsv"), ["filename", "acq_time"], [[f"ieeg/{stem}_ieeg.vhdr", "n/a"]])
wtsv(os.path.join(OUT, "participants.tsv"), ["participant_id", "age", "sex"], [[sub, "n/a", "n/a"]])
wjson(os.path.join(OUT, "participants.json"), {"age": {"Description": "not in the release"}, "sex": {"Description": "not in the release"}})
add_electrodes_na(OUT, 'No electrode position is released (single intraoperative ECoG channel); x/y/z n/a.')
flags = flag_strings(mat_strings(p))
src_copy([(p, "ECoG_TTL.mat")], os.path.join(OUT, "sourcedata", "figshare-22056560"))
copy_code7(OUT, __file__)
finalize_common(OUT, name="ECoG+TTL: single-channel intraoperative ECoG with TTL sync during hand trials (figshare 22056560)", dtype="raw",
    license_="CC-BY-4.0",
    authors=["Leon Taquet", "Brian Conway", "Tim Boerger", "Sarah Young", "Stephanie Schwartz", "Brian Schmit", "Max Krucoff"],
    refs=["https://doi.org/10.6084/m9.figshare.22056560.v1"],
    howto="Cite Taquet, L.; Conway, B.; Boerger, T.; Young, S.; Schwartz, S.; Schmit, B.; Krucoff, M. (2023). ECoG+TTL. figshare. https://doi.org/10.6084/m9.figshare.22056560.v1",
    keywords=["electrocorticography", "awake craniotomy", "intraoperative", "hand movement", "TTL"],
    source=[{"URL": "https://doi.org/10.6084/m9.figshare.22056560.v1", "DOI": "10.6084/m9.figshare.22056560.v1", "Version": "v1 (md5 52c8d3fa5513c3412af2e14274bec64f)"}],
    generated_by=GEN("c1014s7_conv_l61.py", "Release chEEG and TTL vectors written as one BrainVision float32 run (1 kHz); TTLwindow rows as events."),
    readme=f"""# ECoG+TTL (figshare 22056560)

One intraoperative recording (awake craniotomy, hand trials) released as `ECoG_TTL.mat`: one ECoG channel (`chEEG`) and the TTL sync line
(`TTL`), {len(x) / fs:.0f} s at 1 kHz (`EEGtime`). Converted to one BrainVision run (float32, values as released, unit V as the release
calls them voltage signals; amplitudes are about ±3 mV). The 36 `TTLwindow` rows (start/end samples) and `firstTTLSpikeDrop` are events.

Not in the release: electrode location, reference, filters, participant age/sex, line frequency (n/a). The figshare description refers to a
readme with variable contents that is not among the released files. MAT header export date in sourcedata set to day 01. String scan flags: {len(flags)}.
Licence CC BY 4.0 (figshare record).
""", changes_note="BIDS conversion of figshare 22056560 for NEMAR (convert_20261014 slice 7).")
json.dump({"recording": r, "privacy_flags": flags, "n_events": len(rows)}, open(os.path.join(OUT, "code", "conversion_report.json"), "w"), indent=1, default=str)
print(json.dumps(r), flags)
print("CONVERT_DONE")
