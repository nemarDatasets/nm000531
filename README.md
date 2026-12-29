[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000531-blue)](https://doi.org/10.82901/nemar.nm000531)

# ECoG+TTL: human ECoG recordings with hand motor kinematic and kinetic data

This raw BIDS conversion contains one intraoperative ECoG recording with a TTL synchronization signal from one participant performing hand tasks during an awake craniotomy. It also includes 37 CyberGlove kinematic tables and 16 TekScan kinetic tables. The task label `handmotor` covers all three measurements.

## Source

The four Figshare releases are version 1 and licensed under CC BY 4.0 (CC-BY-4.0, see LICENSE).

- [ECoG+TTL](https://doi.org/10.6084/m9.figshare.22056560.v1) supplies one ECoG and TTL file.
- [CyberGlove MATLAB Kinematic Data](https://doi.org/10.6084/m9.figshare.22009292.v1) supplies 37 hand movement files.
- [Tekscan FSocket Kinetic Data](https://doi.org/10.6084/m9.figshare.22056563.v1) supplies 16 force files.
- [ReadMe.txt](https://doi.org/10.6084/m9.figshare.22056572.v1) describes the source variables and synchronization.

Leon Taquet, Brian Conway, Tim Boerger, Sarah Young, Stephanie Schwartz, Brian Schmit and Max Krucoff released the three data records. Leon Taquet authored the accompanying ReadMe. The native MATLAB files, source manifests and original ReadMe are omitted from the current tree. Consult the linked records for the originals.

## Directory layout

- `sub-01/ieeg/` contains one BrainVision run with 2 channels (ECoG and TTL) at 1000 Hz, channel metadata and events.
- `sub-01/beh/` contains 53 behavioral TSV files with JSON sidecars.
- `code/` contains original conversion scripts, review notes and the conversion report.
- `derivatives/neuralreport/` contains the quality report and summary.
- `participants.tsv` and `participants.json` describe the participant fields.

## Conversion and timing

The BrainVision run contains 5,729,000 samples per channel over 5,729 seconds at 1000 Hz. Interleaving the two source vectors as little-endian float32 reproduces the recording’s SHA-256 checksum. The authors used a Nihon Kohden EEG-1200AA. The source does not specify the ECoG reference. `code/ecog_ttl_conversion.py` writes the released chEEG and TTL vectors as unscaled float32 values. The events table gives 36 `ttl_window` intervals and one `first_ttl_spike_drop`. The original conversion script used MATLAB indices. The distributed event table applies the correction in version 1.0.1. Each sample index is the MATLAB index minus one. Onset in seconds is the zero-based sample divided by 1,000. The paper describes direct cortical stimulation during some trials without assigning stimulation parameters to individual TTL intervals.

`code/cyberglove_beh.py` converts 23 joint angles in degrees per window. The scripts in `code/` document the original conversion, including native copying and the original glove clock field. Running them alone does not reproduce the subsequent privacy edits. The distributed tables use elapsed seconds within a window and since the earliest glove sample. They omit acquisition clock time. The authors report 90 Hz for the glove. Raw sensor counts, radians and filtered copies remain upstream.

`code/tekscan_beh.py` converts frame, frameST and summed force from each force window. The authors report 200 Hz for TekScan. Force units are unspecified. Per-sensor maps and derived variables remain upstream.

Acquisition labels combine the source movement (index, hoc for hand open/close, mvc for squeeze, or pinch) with nostim or stim followed by frequency in Hz. A tekscan suffix identifies force tables. Run numbers indicate repetitions. The glove has no TTL input. The authors give an example alignment but no complete correspondence between 37 glove windows and 36 TTL intervals. The force tables lack a TTL channel. Neither set of tables is aligned to ECoG here.

## Privacy and quality control

The ECoG channel is at its lowest or highest value in 14.1% of the samples (11.1% at the minimum, 3.0% at the maximum), so the signal is probably clipped there. Of the 5,729 seconds, 257 are at these limits throughout, and the longest stretch lasts 8.8 seconds. Almost all of this lies in the first half of the recording, with up to 45% of the samples between about 1,146 and 1,719 seconds. Exclude these stretches before analysis. The channel is still marked `good`, because less than half of the recording is affected.

The original string flag came from the MATLAB file creation timestamp in the ECoG header. The earlier copy coarsened the creation day to 01. The current tree contains zero MATLAB files. Earlier commits reference 54 MATLAB files (1 ECoG, 37 glove and 16 force files), including glove objects with a MATLAB data type the identifier screen cannot fully inspect. All 54 files were therefore decoded separately. In the 37 glove files that object is `data_time`, a string array with one clock time of day per sample (26,508 in total) and no date. The other variables in the 54 files are numeric. No name, contact detail, calendar date or file path was found inside them, and the file headers give only month and year. Earlier commits of the glove tables also contain these clock times, which the current tables replace with elapsed seconds. The conversion report in `code/conversion_report.json` records the resolution without the timestamp. The BrainVision marker file contains no acquisition date. The quality report is in `derivatives/neuralreport/report.html`.

## Ethics

Taquet et al. (2023), [Methods](https://doi.org/10.1371/journal.pone.0283460) report the following.

> The protocol was developed as part of a study approved by the Medical College of Wisconsin and Froedtert Hospitals IRB with the identifier PRO00040251. Written consent was received by participants.
