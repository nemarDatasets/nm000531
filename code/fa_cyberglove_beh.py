#!/usr/bin/env python3
"""nm000531: add the CyberGlove kinematic release (figshare 22009292, CC BY 4.0) to the BIDS tree.

usage: fa_cyberglove_beh.py <release dir with the 37 MAT files + ../files.tsv> <BIDS root>

1. sourcedata/figshare-22009292/<file>.mat: the release MAT files, byte-identical except the 116-byte MAT text header,
   where 'Created on: Www Mmm dd hh:mm:ss yyyy' becomes 'Created on: Mmm 01 yyyy [day->01]' (same length;
   code/b3w3_common.py scrub_mat_header, as for ECoG_TTL.mat). DEIDENTIFICATION_MANIFEST.tsv lists the md5 published by
   figshare, the sha256 of the original and of the copy.
2. sub-01/beh/sub-01_task-handmotor_acq-<movement><stim>_run-<n>_beh.tsv (+ one .json per file): the release
   `angles_deg` matrix (samples x 23 CyberGlove III joint angles, degrees, unfiltered as released) as columns
   angle01..angle23, plus `release_time` = the release `data_time` string of each sample (time of day, no date) when the
   number of strings equals the number of samples. File-name tokens: n = no stimulation, 10/30/60/100 = stimulation
   frequency in Hz (the figshare description: "varied stimulation frequencies"); movement Index/HOC/MVC/Pinch and the
   trailing repetition number are kept as in the release name.
The glove has no TTL input (Taquet et al. 2023): its files are not time-locked to the ECoG run, so they are behavioural
files, not physio of the ieeg run. 90 Hz is the glove rate stated in the article (Fig 1 legend), not a release value.
"""
import csv, hashlib, json, re, sys
from pathlib import Path

import numpy as np
import scipy.io as sio

sys.path.insert(0, str(Path(__file__).resolve().parent))
MAT_DATE = re.compile(rb"Created on: [A-Z][a-z]{2} ([A-Z][a-z]{2}) +(\d{1,2}) (\d\d:\d\d:\d\d) (\d{4})")


def scrub_mat_header(b):
    head = b[:116]
    m = MAT_DATE.search(head)
    if not m:
        return b, False
    rep = b"Created on: " + m.group(1) + b" 01 " + m.group(4) + b" [day->01]"
    span = m.end() - m.start()
    rep = rep[:span].ljust(span, b" ")
    nh = head[:m.start()] + rep + head[m.end():]
    assert len(nh) == 116
    return nh + b[116:], True


NAME = re.compile(r"^AWAKE001_(\d\d)_(\d\d)_(n|10|30|60|100)(Index|HOC|MVC|Pinch)(\d)\.mat$")
TIME = re.compile(r"\d\d:\d\d:\d\d:\d\d:\d")


def times(mat_path):
    d = sio.loadmat(mat_path)
    fw = d.get("__function_workspace__")
    if fw is None:
        return []
    s = np.asarray(fw).ravel().tobytes().decode("utf-16-le", errors="ignore")
    return TIME.findall(s)


def main(rel, root):
    rel = Path(rel); root = Path(root)
    md5pub = {}
    with open(rel.parent / "files.tsv") as f:
        for row in csv.reader(f, delimiter="\t"):
            md5pub[row[1]] = (row[0], int(row[2]), row[3])
    files = sorted(p for p in rel.glob("*.mat"))
    assert len(files) == 37 == len(md5pub), (len(files), len(md5pub))
    sd = root / "sourcedata" / "figshare-22009292"; sd.mkdir(parents=True, exist_ok=True)
    bd = root / "sub-01" / "beh"; bd.mkdir(parents=True, exist_ok=True)
    man = [("path", "figshare_file_id", "bytes_original", "md5_figshare", "sha256_original", "sha256_here", "change")]
    summary = []
    for p in files:
        b = p.read_bytes()
        fid, size, md5 = md5pub[p.name]
        assert len(b) == size and hashlib.md5(b).hexdigest() == md5, p.name
        nb, ch = scrub_mat_header(b)
        (sd / p.name).write_bytes(nb)
        man.append((p.name, fid, str(size), md5, hashlib.sha256(b).hexdigest(), hashlib.sha256(nb).hexdigest(),
                    "MAT text header date -> Mmm 01 yyyy" if ch else "none"))
        m = NAME.match(p.name); assert m, p.name
        stim, mov, rep = m.group(3), m.group(4), int(m.group(5))
        stim_lab = "nostim" if stim == "n" else f"stim{stim}hz"
        acq = f"{mov.lower()}{stim_lab}"
        d = sio.loadmat(p, squeeze_me=False)
        a = np.asarray(d["angles_deg"], dtype=float)
        assert a.ndim == 2 and a.shape[1] == 23, (p.name, a.shape)
        t = times(p)
        use_t = len(t) == a.shape[0]
        stem = f"sub-01_task-handmotor_acq-{acq}_run-{rep:02d}_beh"
        with open(bd / f"{stem}.tsv", "w", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow((["release_time"] if use_t else []) + [f"angle{k:02d}" for k in range(1, 24)])
            for i in range(a.shape[0]):
                w.writerow(([t[i]] if use_t else []) + [repr(float(x)) if np.isfinite(x) else "n/a" for x in a[i]])
        meta = {
            "TaskName": "handmotor",
            "Description": "CyberGlove III joint angles of one hand-task window, from the release file "
                           f"{p.name} (figshare 22009292, variable angles_deg, unfiltered, degrees; copied unchanged). "
                           "Not time-locked to the ieeg run: the glove has no TTL input (Taquet et al. 2023).",
            "ReleaseFile": f"sourcedata/figshare-22009292/{p.name}",
            "Stimulation": "none" if stim == "n" else f"{stim} Hz (release file-name token)",
            "Movement": f"{mov} (release file-name token)",
            "Repetition": rep,
            "SamplingFrequency": 90,
            "SamplingFrequencyNote": "CyberGlove III rate stated in Taquet et al. 2023 (Fig 1 legend); the release states none.",
        }
        if use_t:
            meta["release_time"] = {"Description": "release data_time string of the sample (time of day as stored by the "
                                                   "authors' MATLAB acquisition; no date). Format as released."}
        for k in range(1, 24):
            meta[f"angle{k:02d}"] = {"Description": f"CyberGlove III joint angle column {k} of the release angles_deg "
                                                    "(the release names no joints)", "Units": "deg"}
        (bd / f"{stem}.json").write_text(json.dumps(meta, indent=2) + "\n")
        summary.append((p.name, stem, a.shape[0], use_t, len(t)))
    with open(sd / "DEIDENTIFICATION_MANIFEST.tsv", "w", newline="") as f:
        csv.writer(f, delimiter="\t", lineterminator="\n").writerows(man)
    for s in summary:
        print("BEH", *s)
    print("FILES", len(summary), "rows", sum(s[2] for s in summary), "with_time", sum(1 for s in summary if s[3]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
