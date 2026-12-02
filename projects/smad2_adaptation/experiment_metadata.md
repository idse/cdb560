# Experiment metadata: 

# SMAD2 response to a dose series of Activin A

Original data folder: `20261027_Smad2Cit ACT dose_H2BRFP Smad2Cit`
(raw files in its `raw/` subfolder).

## Experiment
A live-cell timelapse of human embryonic stem cells carrying a fluorescent SMAD2
reporter and a nuclear marker. The cells were treated with 11 different doses of
Activin A (plus an untreated control) and imaged every 12 minutes for 16 hours.

## Cells and channels
Cell line: RUES2 human embryonic stem cells (RUES2-mCit-SMAD2 with an H2B-mCherry
nuclear marker, as in Yoney et al. 2018; see below).

| Channel index | Name in the .nd2 file | Label | Marks |
|---|---|---|---|
| 0 | `561-CYRI` | H2B-RFP (called `H2BCherry` in the analysis scripts) | nuclei |
| 1 | `514-CYRI` | mCitrine-SMAD2 (called `Smad2Cit`) | SMAD2 |

- The SMAD2 reporter is a fusion of mCitrine to SMAD2 (citrine::SMAD2), and the nuclear marker is H2B fused to a
  red fluorescent protein (RFP::H2B).
- Yoney et al., eLife 2018 describes this combination: RUES2 cells with mCitrine
  fused to the N-terminus of endogenous SMAD2 (CRISPR/Cas9), plus an ePiggyBac
  H2B-mCherry nuclear marker ("RUES2-mCit-SMAD2" with H2B-mCherry in the Activin
  video, Figure 2, video 3).
- When SMAD2 is activated by Activin it moves into the nucleus, so the response is
  measured as the **nuclear / cytoplasmic ratio** of the mCitrine signal
  (the analysis scripts call it `NCratio`).

## Conditions and positions
12 conditions with 4 positions each, so 48 positions. Each position is one file,
and the file number is the position number, counting from 1. The files are
numbered in the order of the conditions below, which is the order they were imaged
in. This is **not** in order of dose.

| Condition (script name) | Activin A dose (ng/mL) | Positions (= files) |
|---|---|---|
| CTRL | 0 (no Activin) | 1-4 (`01.nd2` - `04.nd2`) |
| ACT001 | 0.01 | 5-8 |
| ACT003 | 0.03 | 9-12 |
| ACT1 | 1 | 13-16 |
| ACT03 | 0.3 | 17-20 |
| ACT01 | 0.1 | 21-24 |
| ACT3 | 3 | 25-28 |
| ACT10 | 10 | 29-32 |
| ACT30 | 30 | 33-36 |
| ACT1000 | 1000 | 37-40 |
| ACT300 | 300 | 41-44 |
| ACT100 | 100 | 45-48 (`45.nd2` - `48.nd2`) |

The same table sorted by dose:
0 (CTRL), 0.01, 0.03, 0.1, 0.3, 1, 3, 10, 30, 100, 300, 1000 ng/mL.

The doses come from the condition names, where the number is the dose in ng/mL
with the decimal point left out (`ACT001` = 0.01, `ACT03` = 0.3, `ACT1` = 1). The
units (ng/mL) are the ones used in the analysis README.

## Acquisition
| | |
|---|---|
| Files | 48 `.nd2` files, about 485 MB each, `raw/01.nd2` - `raw/48.nd2` |
| Dimensions per file | T = 81 frames, Z = 4 planes, C = 2 channels, Y = 690, X = 540 pixels (16-bit) |
| Frame interval | 12 min (720 s); the 81 frames span 16 h |
| Z step | 4 um (4 planes, so a 12 um range) |
| Pixel size | 0.654 um (field of view about 353 x 451 um) |
| Treatment | Activin was added at "frame 4", which the analysis scripts use as time zero. It is not yet known whether the frames are numbered from 0 (Python style, first image = frame 0) or from 1 (MATLAB style, first image = frame 1). If from 0, 4 images were taken before treatment (frames 0-3) and treatment was at 48 min. If from 1, 3 images were taken before treatment and treatment was at 36 min. |
| Microscope | Nikon Ti2 with a spinning disk (CSU) confocal, Andor DU-888 camera, 1x1 binning |
| Objective | numerical aperture 0.75; the pixel size is consistent with a 20x objective |
| Exposure | 100 ms for the 561 channel (H2B), 300 ms for the 514 channel (SMAD2) |

Dimensions, pixel size, z step, channel names and frame interval were read from the
`.nd2` metadata of a sample of the files (1, 2, 3, 12, 24, 36 and 48) and were identical
in all of them; the other files were not opened.



## To fill in (not in the files or scripts)
- The passage of the cells and how they were plated.
- The medium, the Activin A supplier, and how and when it was added (the metadata
  only says the treatment frame is 4).
- Whether the frames are numbered from 0 or from 1, i.e. exactly when Activin was added
  (see "Treatment" above). 3 frames untreated, then treated, or 4 frames untreated



## Exercises
Please do these **one by one**, and don't just feed the whole list into Claude.
Try each step yourself first, and ask Claude when you are stuck or want something
explained. Write down your answers to the questions in your notebook (in a markdown cell).

1. Load 01.nd2. What are its dimensions (its `shape`)?
2. Show the first slice with `imshow`.
1. What does the third dimension represent?
