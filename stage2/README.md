# Expanded TESS discovery search

Researcher: **Abhijeet Shivaji Dinkale** · 19 November 2026

Start with `scientific_report.md`. This is a real, executed second search, not a discovery announcement. It searches 24 additional metadata-screened dwarf stars with at least three sectors each, and follows one weak lead into two later sectors. A repeatable 1.641-day stellar signal was traced to published rotation measurements rather than labeled new.

The report and `ranked_signals.csv` distinguish initial screening passes, correlated-noise checks, unbracketed events and the final follow-up status. A signal table is not proof of a planet or originality. An empty `unvalidated_followup_signals.csv` means no signal passed all extended screening rules.

Files are supplementary to the first pilot. Python scripts are in the parent `code/` directory; environment versions are in the parent `requirements-lock.txt`. Exact reproduction commands and limitations are in the report. Do not move this directory alone if rerunning scripts that use parent inputs. All raw FITS files, metadata selection responses, catalog snapshots, ExoFOP pages and later-sector observations used here are included.

The code never submits observations, publishes a result or contacts a person. Any external scientific submission would need separate authorization. Source-integrity warnings are explicitly recorded in `verification.json` and `data/embedded_checksums.json`.
