# Independent TESS transit pilot

**Expanded search:** a second, executed 24-star study is in [stage2/scientific_report.md](stage2/scientific_report.md), with independent later-sector follow-up, correlated-noise checks and release-note-informed artifact tests. Neither study establishes a new discovery. The original pilot below is retained unchanged as a separate experiment.

Researcher: **Abhijeet Shivaji Dinkale**  
Date: 19 November 2026 (India)

This package contains an executed, bounded pilot using actual public NASA TESS observations. Start with `scientific_report.md`. A ranked signal table is not a list of discovered planets. No external submission has been made.

## Reproduce

Python 3.9 was used on macOS arm64. Package versions are in `requirements-lock.txt`; a different platform may require compatible versions. From this directory:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-lock.txt
.venv/bin/python code/acquire.py
OMP_NUM_THREADS=2 .venv/bin/python code/analyze.py
.venv/bin/python code/crosscheck.py
.venv/bin/python code/source_recheck.py
OMP_NUM_THREADS=2 .venv/bin/python code/robustness.py
OMP_NUM_THREADS=2 .venv/bin/python code/ancillary.py
.venv/bin/python code/report.py
.venv/bin/python code/verify.py
```

`acquire.py` needs internet access only for absent files. All observations and catalog snapshots used here are included under `data/`, with FITS URLs and SHA-256 hashes in `sample.json`. The sector manifests are downloaded as text, never executed. All analysis scripts operate locally. They make no external submissions and require no credentials.

`source_recheck.py` deliberately re-downloads all 19 sources to audit byte identity and needs internet access. The delivered recheck record lets `verify.py` run offline. **Source integrity caveat:** the served products have invalid embedded CHECKSUM values in 38 extension HDUs and no DATASUM keywords. All 19 repeated downloads match their original SHA-256 hashes. The upstream cause remains unresolved; the warning is retained in the report and verification record. Source FITS bytes were not modified.

`analyze.py` reuses per-target result JSON files to resume. To recompute searches after changing code, delete `data/*_result.json` and `data/results.json`, then rerun the analysis and subsequent scripts. Do not delete the catalog snapshots if reproducing the original selection. To construct a new sample against refreshed catalogs, use a separate copy of the package and remove the cached catalog JSON files; results will differ.

## Files

- `scientific_report.md`: methods, validation, ranked results, limitations, sources.
- `ranked_signals.csv`: all eight search peaks and two controls, with explicit statuses.
- `candidate_list.csv`: only search signals passing pilot triage, with rank; an empty table means none passed.
- `injection_recovery.csv`: 32 pre-detrending, box-transit BLS recovery experiments.
- `plots/`: ten detection diagnostic figures and eight SAP/background/centroid figures, plus summary plots.
- `data/`: 19 source light curves, catalog snapshots, ExoFOP HTML pages, per-target results, processed arrays, exploratory block nulls, ancillary checks and literature-screening log.
- `code/`: acquisition, analysis, robustness, cross-check, ancillary diagnostics, reporting and integrity verification scripts.

The period domain is 0.6–12 days. Only the strongest BLS/TLS peaks are compared. This is not an exhaustive multi-planet, single-transit, long-period, or all-TESS search. Periods, depths and white-noise S/N are screening measurements; no posterior uncertainties or astrophysical false-positive probabilities are claimed.


> **Repository Note:** Raw NASA MAST `.fits` lightcurves and zipped release archives are excluded from Git tracking via `.gitignore`. Run `code/acquire.py` and `code/acquire_stage2.py` to fetch them deterministically from `sample.json` / sector manifests.
