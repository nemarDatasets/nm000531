#!/usr/bin/env python3
"""nm000531 issue #2 (Julien Gadonneix, 1 Nov 2026): add the public TekScan kinetic item (figshare 22056563, CC BY 4.0)
and the deposit ReadMe (figshare 22056572, CC BY 4.0) the same way the CyberGlove item (22009292) was added in 1.0.3, and
correct the README statements that said neither was public.

usage: jn531_tekscan_build.py <stage dir (from jn531_stage.py)> <BIDS repo work tree>

1. sourcedata/figshare-22056563/<file>.mat: the 16 release MAT files, byte-identical except the 116-byte MAT text header,
   where 'Created on: Www Mmm dd hh:mm:ss yyyy' becomes 'Created on: Mmm 01 yyyy [day->01]' (same length; identical to
   scrub_mat_header in code/fa_cyberglove_beh.py). DEIDENTIFICATION_MANIFEST.tsv: figshare file id, bytes, figshare md5,
   sha256 of the original and of the copy.
2. sourcedata/figshare-22056572/ReadMe.txt: unchanged (md5 = figshare), with a manifest line.
3. sub-01/beh/sub-01_task-handmotor_acq-<movement><stim>tekscan_run-<n>_beh.tsv (+ .json): per release file, the release
   frame index `frame`, `frameST` and `sumF` (ReadMe: "force summed across mat across task time"; unit not stated, so n/a),
   copied unchanged. The sensor maps (`data`, `data_f`) and the authors' derived variables stay in the MAT files.
   File-name tokens: n = no stimulation, 10/30/60 = stimulation frequency in Hz; MVC/Pinch and the repetition number as
   released; the `_A<nn>_M` suffix is kept in ReleaseFile only (not explained by the release).
4. README, CHANGES (1.0.4), dataset_description.json (Version, ReferencesAndLinks, SourceDatasets).
Prints NEW/CHANGED file lists into <out dir> for the push Job.
"""
import csv, hashlib, json, re, shutil, sys
from pathlib import Path
import numpy as np
import scipy.io as sio

MAT_DATE = re.compile(rb"Created on: [A-Z][a-z]{2} ([A-Z][a-z]{2}) +(\d{1,2}) (\d\d:\d\d:\d\d) (\d{4})")
NAME = re.compile(r"^(n|10|30|60)(MVC|Pinch)(\d)_(A\d\d)_M\.mat$")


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


def num(x):
    x = float(x)
    if not np.isfinite(x):
        return "n/a"
    return repr(int(x)) if x == int(x) and abs(x) < 2**53 else repr(x)


def main(stage, root, out):
    stage, root, out = Path(stage), Path(root), Path(out)
    inv = json.load(open(stage / "inventory.json"))
    new, changed = [], []
    # 1. TekScan MAT files
    sd = root / "sourcedata" / "figshare-22056563"; sd.mkdir(parents=True, exist_ok=False)
    bd = root / "sub-01" / "beh"
    man = [("path", "figshare_file_id", "bytes_original", "md5_figshare", "sha256_original", "sha256_here", "change")]
    beh = []
    files = sorted((stage / "figshare-22056563").glob("*.mat"))
    assert len(files) == 16, len(files)
    for p in files:
        rel = "figshare-22056563/" + p.name
        meta = inv[rel]
        b = p.read_bytes()
        assert len(b) == meta["size"] and hashlib.md5(b).hexdigest() == meta["md5"] and meta["md5_ok"], p.name
        nb, ch = scrub_mat_header(b)
        assert ch, p.name
        (sd / p.name).write_bytes(nb)
        new.append(str((sd / p.name).relative_to(root)))
        man.append((p.name, str(meta["id"]), str(meta["size"]), meta["md5"], hashlib.sha256(b).hexdigest(),
                    hashlib.sha256(nb).hexdigest(), "MAT text header date -> Mmm 01 yyyy"))
        m = NAME.match(p.name); assert m, p.name
        stim, mov, rep, atok = m.group(1), m.group(2), int(m.group(3)), m.group(4)
        stim_lab = "nostim" if stim == "n" else f"stim{stim}hz"
        acq = f"{mov.lower()}{stim_lab}tekscan"
        d = sio.loadmat(p)
        sumF = np.asarray(d["sumF"], dtype=float).ravel()
        frame = np.asarray(d["frame"]).ravel(); frameST = np.asarray(d["frameST"]).ravel()
        n = sumF.size
        assert frame.size == n == frameST.size, (p.name, frame.size, frameST.size, n)
        # copy check: data_f summed over sensors vs sumF is NOT asserted (authors' definition unknown); recorded only
        stem = f"sub-01_task-handmotor_acq-{acq}_run-{rep:02d}_beh"
        assert not (bd / f"{stem}.tsv").exists(), stem
        with open(bd / f"{stem}.tsv", "w", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["frame", "frameST", "sum_force"])
            for i in range(n):
                w.writerow([num(frame[i]), num(frameST[i]), num(sumF[i])])
        js = {
            "TaskName": "handmotor",
            "Description": "TekScan F-Socket summed force of one kinetic hand-task window, from the release file "
                           f"{p.name} (figshare 22056563, variables frame, frameST and sumF; copied unchanged). The per-sensor "
                           "maps (data, data_f) and the authors' derived variables are in the MAT file.",
            "ReleaseFile": f"sourcedata/figshare-22056563/{p.name}",
            "Stimulation": "none" if stim == "n" else f"{stim} Hz (release file-name token)",
            "Movement": f"{mov} (release file-name token)",
            "Repetition": rep,
            "SamplingFrequency": 200,
            "SamplingFrequencyNote": "TekScan F-Socket rate stated in Taquet et al. 2023 (Fig 1 legend: 'force recordings of hand grips at 200 Hz'); the release states none.",
            "frame": {"Description": "release variable frame (frame number within the file, 1-based as released)"},
            "frameST": {"Description": "release variable frameST, as released (the release does not define it)"},
            "sum_force": {"Description": "release variable sumF; deposit ReadMe: 'force summed across mat across task time'. "
                                         "The release states no unit.", "Units": "n/a"},
        }
        (bd / f"{stem}.json").write_text(json.dumps(js, indent=2) + "\n")
        new += [str((bd / f"{stem}.tsv").relative_to(root)), str((bd / f"{stem}.json").relative_to(root))]
        beh.append((p.name, stem, n))
    with open(sd / "DEIDENTIFICATION_MANIFEST.tsv", "w", newline="") as f:
        csv.writer(f, delimiter="\t", lineterminator="\n").writerows(man)
    new.append(str((sd / "DEIDENTIFICATION_MANIFEST.tsv").relative_to(root)))
    # 2. ReadMe.txt
    rd = root / "sourcedata" / "figshare-22056572"; rd.mkdir(parents=True, exist_ok=False)
    meta = inv["figshare-22056572/ReadMe.txt"]
    b = (stage / "figshare-22056572" / "ReadMe.txt").read_bytes()
    assert hashlib.md5(b).hexdigest() == meta["md5"] and len(b) == meta["size"]
    (rd / "ReadMe.txt").write_bytes(b)
    with open(rd / "DEIDENTIFICATION_MANIFEST.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(man[0]); w.writerow(("ReadMe.txt", str(meta["id"]), str(meta["size"]), meta["md5"],
                                        hashlib.sha256(b).hexdigest(), hashlib.sha256(b).hexdigest(), "none"))
    new += [str((rd / "ReadMe.txt").relative_to(root)), str((rd / "DEIDENTIFICATION_MANIFEST.tsv").relative_to(root))]
    # 3. code copy
    cd = root / "code" / "jn1102_tekscan_beh.py"
    shutil.copyfile(__file__, cd); new.append(str(cd.relative_to(root)))
    # 4. README
    rp = root / "README"; t = rp.read_text()
    old1 = ("The figshare description refers to a\nreadme with variable contents that is not among the released files.")
    if old1 not in t:
        old1 = "The figshare description refers to a readme with variable contents that is not among the released files."
    assert old1 in t, "README sentence 1 not found"
    t = t.replace(old1, "The readme with variable contents that the figshare description refers to is a separate public figshare item of the\n"
                        "same deposit, `ReadMe.txt` (doi:10.6084/m9.figshare.22056572, CC BY 4.0); it is included unchanged since 1.0.4\n"
                        "(`sourcedata/figshare-22056572/`).")
    old2 = ("there are 37 glove files and 36\n  `ttl_window` rows, and the release gives no mapping between them. The TekScan pressure data are not in any public release\n"
            "  found (figshare search, Oct 2026).")
    assert old2 in t, "README sentence 2 not found"
    t = t.replace(old2, "there are 37 glove files and 36\n  `ttl_window` rows. The deposit ReadMe (added in 1.0.4) says that the TTL windows correspond to the CyberGlove\n"
                        "  files by task name and timestamp, with one example (the fourth TTL window is `nHOC2`, the fourth glove file in time\n"
                        "  order). It does not say which of the 37 files has no TTL window, so no per-window mapping is written here.\n"
                        "  (Corrected in 1.0.4: 1.0.3 said that the release gives no mapping and that the TekScan data were not public.)")
    old3 = "\n## Ethics\n"
    assert old3 in t
    sec = ("\n## Hand kinetics (TekScan, added in 1.0.4)\n"
           "The authors released the force-mat data as a separate public figshare item of the same deposit, \"Tekscan FSocket Kinetic\n"
           "Data\" (doi:10.6084/m9.figshare.22056563, v1, CC BY 4.0, same seven authors): 16 MAT files, one per kinetic task window\n"
           "(MVC = squeeze, Pinch; two repetitions each) at no stimulation and at 10, 30 and 60 Hz, named\n"
           "`<stimulation><movement><repetition>_A<nn>_M.mat` (the `A<nn>` token is not explained in the release). They are now included:\n"
           "- `sourcedata/figshare-22056563/`: the 16 release files, unchanged except the MAT text-header creation date (day set to 01);\n"
           "  `DEIDENTIFICATION_MANIFEST.tsv` lists the figshare md5 and the sha256 before and after.\n"
           "- `sub-01/beh/sub-01_task-handmotor_acq-<movement><stimulation>tekscan_run-<repetition>_beh.tsv`: the release `frame`,\n"
           "  `frameST` and `sumF` (as `sum_force`; the deposit ReadMe: \"force summed across mat across task time\") per frame, values\n"
           "  unchanged. The release states no force unit (`n/a`). 200 Hz is the F-Socket rate stated in the article (Fig 1 legend),\n"
           "  not a release value. The per-sensor maps `data` and `data_f` (ReadMe: \"filtered pressure/force at each sensor across task\n"
           "  time\") and the authors' derived variables (`dat2d`, `pcaDat`, `datfilt`, `datmu`, `datSTD`, `datCV`) stay in the MAT files.\n"
           "- The article says the TekScan recording received the TTL pulse, but the release files hold only the task window and no\n"
           "  TTL channel, and the release maps no TekScan file to a `ttl_window` row; these tables are therefore not time-locked to\n"
           "  the ECoG run here.\n"
           "- `sourcedata/figshare-22056572/ReadMe.txt`: the deposit ReadMe (doi:10.6084/m9.figshare.22056572, CC BY 4.0), unchanged.\n"
           "Conversion: `code/jn1102_tekscan_beh.py`.\n")
    t = t.replace(old3, sec + old3, 1)
    rp.write_text(t); changed.append("README")
    # CHANGES
    cp = root / "CHANGES"; c = cp.read_text()
    c = ("1.0.4 Nov 2026\n"
         "  - Added the public TekScan kinetic item (figshare 22056563, CC BY 4.0): 16 release MAT files under\n"
         "    sourcedata/figshare-22056563 (MAT header date day -> 01) and 16 sub-01/beh *tekscan_beh.tsv files with the release\n"
         "    frame, frameST and sumF; and the deposit ReadMe (figshare 22056572) under sourcedata/figshare-22056572.\n"
         "  - README corrected: 1.0.3 said the TekScan data and the readme were not public, and that the release gives no mapping\n"
         "    between glove files and TTL windows (the ReadMe states one by task name and timestamp; reported by Julien Gadonneix,\n"
         "    nm000531 issue #2). Code: code/jn1102_tekscan_beh.py.\n\n") + c
    cp.write_text(c); changed.append("CHANGES")
    # dataset_description
    dp = root / "dataset_description.json"; dd = json.load(open(dp))
    dd["Version"] = "1.0.4"
    refs = dd.setdefault("ReferencesAndLinks", [])
    for u in ("https://doi.org/10.6084/m9.figshare.22009292.v1", "https://doi.org/10.6084/m9.figshare.22056563.v1",
              "https://doi.org/10.6084/m9.figshare.22056572.v1"):
        if u not in refs:
            refs.append(u)
    sds = dd.setdefault("SourceDatasets", [])
    have = {s.get("DOI") for s in sds}
    for doi, ver in (("10.6084/m9.figshare.22009292.v1", "v1 (37 MAT files; md5 per file in sourcedata/figshare-22009292/DEIDENTIFICATION_MANIFEST.tsv)"),
                     ("10.6084/m9.figshare.22056563.v1", "v1 (16 MAT files; md5 per file in sourcedata/figshare-22056563/DEIDENTIFICATION_MANIFEST.tsv)"),
                     ("10.6084/m9.figshare.22056572.v1", "v1 (ReadMe.txt, md5 324d179457a5a7ad613810e078ac69a2)")):
        if doi not in have:
            sds.append({"URL": "https://doi.org/" + doi, "DOI": doi, "Version": ver})
    dp.write_text(json.dumps(dd, indent=2, ensure_ascii=False) + "\n"); changed.append("dataset_description.json")
    out.mkdir(parents=True, exist_ok=True)
    (out / "NEW_FILES").write_text("\n".join(sorted(new)) + "\n")
    (out / "CHANGED_FILES").write_text("\n".join(sorted(changed)) + "\n")
    (out / "ANNEX_FILES").write_text("\n".join(sorted(x for x in new if x.endswith(".mat"))) + "\n")
    (out / "COMMIT_MSG").write_text(
        "Add TekScan kinetic data (figshare 22056563) and the deposit ReadMe (22056572), CC BY 4.0; correct README (v1.0.4)\n\n"
        "16 release MAT files in sourcedata (MAT header date day -> 01; manifest with figshare md5 and sha256), 16 sub-01/beh\n"
        "tekscan tables (frame, frameST, sumF unchanged), ReadMe.txt unchanged. README: the TekScan item and the readme are\n"
        "public (1.0.3 said otherwise); the ReadMe maps TTL windows to glove files by task name and timestamp.\n"
        "Reported by Julien Gadonneix in nm000531 issue #2. julien-new-1102 lane, Nov 2026.\n")
    for b_ in beh:
        print("BEH", *b_)
    print("BUILD_OK new=%d changed=%d annex=%d" % (len(new), len(changed), sum(1 for x in new if x.endswith(".mat"))))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
