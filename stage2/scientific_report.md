# Extended independent TESS transit search: 24 metadata-screened dwarf stars

**Abhijeet Shivaji Dinkale**  
Independent research · 19 November 2026  
Exploratory computational report; not peer reviewed. No NASA affiliation or endorsement is implied.

## Result

We executed a second, better-selected search of **24 stars and 84 sector light curves**, following the original eight-star pilot. All selected stars have at least three SPOC observations among sectors 1–4. Both known-planet controls were recovered with the extended search configuration. **1 search signal(s) passed the initial white-noise triage; 0 passed the additional correlated-noise and event-coverage checks.** Initial screening passes are not discoveries. A weak lead received a separate test using two later sectors chosen without examining their flux. No new discovery is established by this report.

The two batches together search 32 distinct non-control stars. This is still a small, selected experiment, not an all-TESS survey. The objective is to find defensible original signals, not to obtain a predetermined positive result or certificate. No external submissions or announcements were made.

## Target selection and provenance

Using official sector manifests, we formed a pool of 6,644 TIC IDs observed in at least three of sectors 1–4, excluding the original pilot and every TIC host in the archived TOI and confirmed-planet snapshots. A fixed random subset of 512 IDs (seed 20261120) was queried through the MAST TIC catalog service. 192 satisfied radius 0.25–1.5 solar radii, TESS magnitude 8–12.5, effective temperature 2800–6500 K, log g ≥4 and catalog contamination ratio ≤0.1. The 24 smallest values of Tmag + 10 log10(radius) were selected. This is a rough fixed-planet-radius photon-noise ranking, not a calibrated sensitivity or occurrence model. Catalog errors and binarity can invalidate these estimates.

Selection was frozen before viewing the new light curves. Raw query responses, the complete 512-ID pool, the exact ranking rule, source URLs and SHA-256 values are retained in `data/`. Acquisition completed at 2026-11-18T22:50:31.749541+00:00. The old TOI/confirmed snapshots were reused to retain a single catalog epoch. Absence from planet catalogs does not imply that a star is understudied; the rotation recovery below demonstrates this explicitly.

## Detection, validation and false-positive screening

The original pilot's QUALITY=0, positive finite PDCSAP selection, one-day gap-aware median detrending, upward-only excursion rejection and weighted ten-minute binning are reused. The alternative detrending window remains two days. BLS now covers 0.6–20 days with durations 0.025, 0.04, 0.06, 0.09, 0.13, 0.18 and 0.24 day, frequency factor 2 and oversample 15. Its strongest cell is refined over a ±0.2% local period interval using 401 trials and oversample 20. Machine-readable precision is not a fitted uncertainty.

TLS independently searches 0.6–20 days with oversampling factor 3 and duration-grid step 1.2. For search targets it uses TIC radius and mass estimates, with template bounds ±20%; this is a chosen template range, not a measured confidence interval. The models share preprocessing, so agreement does not provide statistically independent evidence. Only the strongest peak is examined; no iterative multi-planet or single-transit search was performed.

Before searching the new stars, the extended configuration recovered WASP-18 b and WASP-126 b within 1% by both methods. Controls are labeled recoveries and excluded from original-signal ranking.

| Known control | BLS period (d) | TLS period (d) |
|---|---:|---:|
| WASP-18 b | 0.9416824 | 0.9410199 |
| WASP-126 b | 3.2886552 | 3.2891032 |

The initial promotion rules are unchanged: approximate depth S/N ≥8, TLS SDE ≥7, BLS/TLS agreement within 1%, approximate odd/even difference <3 sigma, absolute phase-0.5 deviation <3 sigma, at least three sampled events, alternate-trend period agreement within 1%, and depth S/N ≥3 in every observed sector. These are conservative screening heuristics, not calibrated false-alarm probabilities.

For additional time-correlation screening, we compare scatter of out-of-transit means in 1-, 2- and 4-hour bins with the scatter expected from independent samples. Bins require at least 75% nominal coverage. The largest ratio, floored at one, is beta; the diagnostic red S/N is the initial S/N divided by beta and must remain ≥8. This gate was specified before looking at stage-2 results. Beta is an approximate noise proxy and can include stellar variability; it is not a replacement for a likelihood with correlated noise.

After inspecting the holdout lead's gap-truncated profiles, we added an exploratory coverage safeguard: at least three events must have ≥70% of their nominal in-event samples and ≥50% of nominal baseline samples on both sides, in windows from 0.75 to 2 durations before/after center. This rule was not preregistered and is disclosed as adaptive vetting. It prevents a set of unbracketed dimmings from being promoted as complete transits. A failure does not prove that a star has no planets.

## Ranked search signals

Ranking uses the diagnostic red S/N, with any extended-triage passes first. It is not a planet probability or novelty score. All 24 rows, rather than just favorable cases, are retained in `ranked_signals.csv`. `unvalidated_followup_signals.csv` contains only extended passes and may be header-only. Even a nonempty table would require pixel-level, physical and literature vetting before a planet-candidate claim.

| Rank | TIC | BLS P (d) | TLS P (d) | White S/N | Beta | Red S/N | Bracketed events | Failed checks |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | 262875656 | 17.77223 | 17.77940 | 55.34 | 2.22 | 24.89 | 1 | odd/even inconsistency; phase-0.5 deviation; detrending-sensitive period; insufficient in-event data in at least one sector; fewer than 3 bracketed events |
| 2 | 358247731 | 18.07579 | 18.07960 | 35.08 | 1.98 | 17.76 | 1 | odd/even inconsistency; weak sector support; fewer than 3 bracketed events |
| 3 | 316976676 | 1.64110 | 1.64120 | 43.59 | 3.43 | 12.70 | 49 | phase-0.5 deviation |
| 4 | 260638705 | 14.47387 | 14.47244 | 14.76 | 1.40 | 10.54 | 1 | odd/even inconsistency; insufficient in-event data in at least one sector; fewer than 3 bracketed events |
| 5 | 237928675 | 18.12015 | 15.07353 | 20.27 | 1.98 | 10.25 | 1 | BLS/TLS disagree; odd/even inconsistency; phase-0.5 deviation; weak sector support; fewer than 3 bracketed events |
| 6 | 32153468 | 13.78179 | 13.78581 | 14.33 | 1.53 | 9.34 | 2 | odd/even inconsistency; insufficient in-event data in at least one sector; fewer than 3 bracketed events |
| 7 | 407621011 | 13.98939 | 14.02841 | 14.06 | 1.53 | 9.18 | 0 | fewer than 3 sampled events; insufficient in-event data in at least one sector; fewer than 3 bracketed events |
| 8 | 300513188 | 14.01359 | 13.37630 | 21.90 | 2.51 | 8.74 | 0 | BLS/TLS disagree; fewer than 3 sampled events; insufficient in-event data in at least one sector; fewer than 3 bracketed events |
| 9 | 278824412 | 14.05170 | 13.86382 | 17.75 | 2.05 | 8.65 | 0 | BLS/TLS disagree; fewer than 3 sampled events; insufficient in-event data in at least one sector; fewer than 3 bracketed events |
| 10 | 358403148 | 13.48858 | 13.43692 | 13.88 | 1.69 | 8.22 | 3 | insufficient in-event data in at least one sector |
| 11 | 295072161 | 14.31544 | 14.32739 | 12.59 | 1.59 | 7.91 | 0 | detrending-sensitive period; fewer than 3 sampled events; insufficient in-event data in at least one sector; red S/N <8; fewer than 3 bracketed events |
| 12 | 393491843 | 13.78917 | 13.80366 | 13.64 | 1.75 | 7.78 | 0 | weak sector support; fewer than 3 sampled events; insufficient in-event data in at least one sector; red S/N <8; fewer than 3 bracketed events |
| 13 | 166970183 | 14.26558 | 14.26601 | 11.85 | 1.53 | 7.76 | 1 | odd/even inconsistency; insufficient in-event data in at least one sector; red S/N <8; fewer than 3 bracketed events |
| 14 | 167343765 | 17.62937 | 17.62334 | 13.64 | 1.76 | 7.74 | 1 | odd/even inconsistency; insufficient in-event data in at least one sector; red S/N <8; fewer than 3 bracketed events |
| 15 | 140894185 | 18.44452 | 18.42972 | 12.27 | 1.65 | 7.44 | 2 | odd/even inconsistency; detrending-sensitive period; weak sector support; red S/N <8; fewer than 3 bracketed events |
| 16 | 207172739 | 13.40486 | 12.48658 | 10.34 | 1.48 | 7.00 | 2 | BLS/TLS disagree; odd/even inconsistency; insufficient in-event data in at least one sector; red S/N <8; fewer than 3 bracketed events |
| 17 | 140760006 | 13.85867 | 10.61288 | 11.12 | 1.59 | 6.98 | 1 | BLS/TLS disagree; detrending-sensitive period; insufficient in-event data in at least one sector; red S/N <8; fewer than 3 bracketed events |
| 18 | 55746206 | 13.97617 | 13.94222 | 11.10 | 1.61 | 6.89 | 0 | fewer than 3 sampled events; insufficient in-event data in at least one sector; red S/N <8; fewer than 3 bracketed events |
| 19 | 176958231 | 16.28494 | 16.27601 | 15.78 | 2.39 | 6.61 | 2 | odd/even inconsistency; detrending-sensitive period; weak sector support; red S/N <8; fewer than 3 bracketed events |
| 20 | 176875890 | 14.40111 | 11.47377 | 11.76 | 1.82 | 6.48 | 1 | BLS/TLS disagree; odd/even inconsistency; detrending-sensitive period; fewer than 3 sampled events; insufficient in-event data in at least one sector; red S/N <8; fewer than 3 bracketed events |
| 21 | 141543744 | 12.56485 | 12.56102 | 8.87 | 1.42 | 6.26 | 4 | odd/even inconsistency; detrending-sensitive period; weak sector support; red S/N <8 |
| 22 | 349766265 | 14.33624 | 14.32425 | 11.40 | 1.93 | 5.92 | 0 | detrending-sensitive period; fewer than 3 sampled events; insufficient in-event data in at least one sector; red S/N <8; fewer than 3 bracketed events |
| 23 | 141621885 | 10.60841 | 10.61664 | 9.02 | 1.72 | 5.24 | 6 | detrending-sensitive period; weak sector support; red S/N <8 |
| 24 | 31779649 | 14.35111 | 14.33561 | 8.53 | 1.70 | 5.02 | 3 | red S/N <8 |

![Extended search summary](plots/stage2_summary.png)

## A real signal that is already known: TIC 316976676

BLS and TLS recover an approximately 1.641-day modulation. It is broad, with changing amplitude and phase-dependent brightening, not an isolated stable transit profile. Exact-TIC indexed searches alone returned no results, but an alias/bibliography check led to the published MEarth-South catalog. Newton et al. (2018) list **2MASS 03420604−6123290 with period 1.641 days**; Günther et al. (2020) list the same TIC as a flaring star with TESS rotation period **1.640040 days**. The tables are included and matched reproducibly by identifier. This is an independent recovery of known stellar variability, not a new rotation discovery or exoplanet.

## Investigated weak lead: TIC 31779649

In sectors 1–3, its initial BLS period is 14.351110 days, TLS period 14.335612 days and box depth 1326 ppm. The approximate white S/N is 8.53, but beta=1.70 reduces the diagnostic red S/N to **5.02**, below the threshold of 8. Of five sampled events, 3 have sufficient before/after baseline under the exploratory coverage definition. Several deeper-looking samples occur near gaps. The Günther catalog already lists the star as flaring, without a rotation period in that table; this does not itself rule out a planet.

We queried all available SPOC observations and selected the first two distinct sectors after sector 4, **sectors 6 and 10**, without inspecting their flux. At the original, unadjusted ephemeris, the later data give depth **45.2 ± 178.8 ppm** (approximate white error) and white S/N 0.25. The original period has no fitted uncertainty, so extrapolation error limits this fixed-epoch test: its non-detection alone does not falsify the lead.

An independent search of the later sectors selects a different period: BLS 13.191882 days, TLS 13.179369 days. Although that later peak passes the simple initial thresholds, **0 of its 3 sampled events have adequate baseline on both sides**. Every sampled later event lacks the required post-event baseline, with the data ending immediately after the low points. Thus the holdout result does not independently confirm a stable transit ephemeris. The origin of these dimmings is unclassified. There is no basis here to announce this object as a new planet, confirmed false positive, or original discovery.

![Weak lead at original ephemeris in later sectors](holdout/plots/original_ephemeris_holdout.png)

## Catalog and published-research cross-checks

All 24 search IDs have zero TOI/confirmed-planet identifier matches in the retained archive snapshots. Archived ExoFOP pages show zero TOIs and zero CTOIs for these IDs at retrieval time. No target matches the specific MAST TESS-EB v1 catalog used here. These results do not exclude unpublished candidates, alternate identities, coordinates matching other sources, or entries in newer/larger binary catalogs.

We cross-matched all 24 targets against Newton et al. (2018) by 2MASS identifier and Günther et al. (2020) by TIC, retaining complete matching rows. The known rotation of TIC 316976676 and prior flare listing of TIC 31779649 illustrate why catalog screening and indexed TIC searches are inadequate to establish originality. Six grouped exact-TIC web searches covering all 24 stars returned no indexed results. Alias follow-up was targeted rather than exhaustive. No comprehensive ADS/VSX/Gaia variability or coordinate-based literature survey was completed.

## Limited injection tests

Sixteen multiplicative box transits were inserted before detrending/binning into four fixed stars: the first two selected stars, the weak lead, and the final selected star. Trials use periods 3.1 and 14.35 days, depths 500 and 2000 ppm, duration 0.08 day and epoch offset 0.37 day from the first retained time. A period match means the strongest extended BLS peak is within 1% of the injected fundamental. The weak lead already has a baseline peak at 14.35 days: its two matching trials cannot be credited to the injected signal. We flag every baseline period match and exclude those from the new-match count below. No TLS injection-recovery claim or all-stage selection completeness is made.

| Injected depth (ppm) | Period (d) | New matches not already present / trials |
|---:|---:|---:|
| 500 | 3.10 | 0 / 4 |
| 500 | 14.35 | 0 / 4 |
| 2000 | 3.10 | 3 / 4 |
| 2000 | 14.35 | 0 / 4 |

These experiments are deliberately limited: fixed phases, box shapes, four stars, insertion after PDC, no pixel injection, no realistic population and no confidence interval on completeness. Recovery is poor: the strongest-peak workflow often selects pre-existing variability or artifacts instead of injected shallow or long-period transits. It therefore needs improved activity/systematics treatment and multi-peak searches before a large discovery campaign. The genuine known-planet controls are deep signals. Negative results cannot exclude weaker planets, other period ranges, transits lost by quality cuts/detrending, or secondary peaks hidden by stronger variability.

## Additional release-note-informed artifact check

Inspection of the largest diagnostic S/N peaks showed deep sector-4 dimming in several unrelated stars at approximately BTJD 1421.4. In particular, the fitted event centers for TIC 262875656, TIC 358247731 and TIC 237928675 cluster near 1421.42–1421.46, despite different selected periods. This common time is a strong warning of an instrumental effect. [NASA's sector-4 summary](https://heasarc.gsfc.nasa.gov/docs/tess/sector4_summary.html) documents an instrument reset from TJD 1418.54 to 1421.21 and a thermal recovery lasting up to three days after restart. Association with that documented event is an inference from timing and shared behavior, not a new astrophysical discovery.

We therefore executed an explicitly **adaptive secondary screen** excluding sector-4 samples in BTJD 1418.54–1424.21 for every target, with boundaries based on the release notes rather than optimized per star. This does not overwrite the primary results. All 24 BLS searches were repeated. Only peaks satisfying red S/N ≥8, odd/even <3, absolute phase-0.5 deviation <3 and at least three bracketed events received another TLS search. This tiered follow-up is not a complete second TLS survey, a recalibrated detection pipeline or a preregistered hypothesis test. 0 secondary peak(s) met that non-TLS tier; 0 also met the method-agreement/SDE checks. Even those checks would not establish a planet or novelty.

| TIC | Original BLS period (d) | Artifact-excluded BLS period (d) | New diagnostic red S/N |
|---|---:|---:|---:|
| 262875656 | 17.77223 | 19.98482 | 7.18 |
| 358247731 | 18.07579 | 14.37609 | 7.75 |
| 237928675 | 18.12015 | 14.38482 | 10.35 |

The full secondary results and the exact interval are saved in `artifact_masked_screen.csv` and `data/artifact_mask_check.json`. Removing these epochs is a diagnostic intervention, not proof that all residual systematics have been removed. Other gap edges and stellar variability still require better modeling. The injection results above refer to the **original unmasked** extended workflow and must not be used to claim completeness for this secondary screen.

![Common sector-4 transient in unrelated stars](plots/common_sector4_transient.png)

Two additional, explicitly targeted diagnostic injections into TIC 262875656 test the anomaly mask's effect: a 500-ppm, 3.1-day box and a 2000-ppm, 14.35-day box, both 0.08 day long. Without the exclusion, both trials selected the pre-existing 17.772-day artifact peak. With the fixed release-note exclusion, **2 of 2** select the injected fundamental within 1%, and neither is counted when the masked no-injection baseline already matches that period. This controlled comparison shows how a known anomaly can hide injected signals in this workflow. It does not demonstrate population-wide sensitivity or validate any real planet. Exact measurements are in `artifact_mask_injections.csv`.

## Integrity, limitations and publication decision

`verification.json` checks source hash stability, target/sector identities, finite and ordered processed arrays, the two control recoveries, all 24 completed searches, exact catalog exclusions, injection counts and holdout independence. Embedded FITS checksum statuses are retained separately. The earlier pilot found invalid embedded extension CHECKSUM values even in byte-identical repeated archive downloads; source-integrity warnings are not silently repaired or treated as an unqualified pass. Source bytes are kept unchanged. New-file SHA-256 values document the downloaded bytes, not independent certification of the original NASA files. Results are provisional where integrity warnings remain.

The search omits physical transit fitting, uncertainties in ephemerides, iterative multi-signal removal, robust activity modeling, complete pixel-level localization, independent photometric reductions, exhaustive alias handling and survey-calibrated false-alarm probabilities. The five-sector weak-lead data were not used to optimize a single joint physical model; any future investigation would have to do so with explicit competing variability/systematics hypotheses and look-elsewhere control. No omission is interpreted as a clean validation test.

No discovery is established, so a discovery manuscript or NASA-affiliated scientific submission is not warranted. This is an independent report under the requested researcher's name, using NASA data with computational assistance. Recognition or certificates cannot be inferred from it. An original finding would require surviving stronger validation and showing a defensible distinction from prior work.

## Reproduction

Run from the parent outputs directory using the same environment as the first pilot:

```sh
python code/acquire_stage2.py
OMP_NUM_THREADS=2 python code/analyze_stage2.py
python code/crosscheck_stage2.py
python code/literature_stage2.py
python code/acquire_holdout.py
OMP_NUM_THREADS=2 python code/analyze_holdout.py
OMP_NUM_THREADS=2 python code/inject_stage2.py
python code/vet_stage2.py
OMP_NUM_THREADS=2 python code/artifact_check_stage2.py
OMP_NUM_THREADS=2 python code/check_mask_injections.py
python code/report_stage2.py
python code/verify_stage2.py
```

Acquisition/cross-check scripts access public services only for absent cached inputs, except the MAST holdout observation query, which is rerun. The saved holdout selection and raw files are included for exact offline reproduction of its analysis. Per-target result JSON files allow resumption. To recompute a changed extended analysis, delete only `stage2/data/*_result.json` and `stage2/data/results.json`, then rerun analysis and dependent reporting. The holdout resides in its own directory and never overwrites the original lead's results. `requirements-lock.txt` in the parent directory records package versions.

## Sources

- [MAST public TESS products and manifests](https://archive.stsci.edu/tess/bulk_downloads.html).
- [MAST TIC API documentation](https://mast.stsci.edu/api/v0/pyex.html) and [TIC fields](https://mast.stsci.edu/api/v0/_t_i_cfields.html).
- [NASA Exoplanet Archive TAP](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) and [ExoFOP](https://exofop.ipac.caltech.edu/tess/).
- [MAST TESS-EB catalog](https://archive.stsci.edu/hlsp/tess-ebs), v1 snapshot used here.
- [Newton et al. 2018 published rotation table](https://vizier.cds.unistra.fr/viz-bin/w/VizieR-3?-source=J%2FAJ%2F156%2F217).
- [Günther et al. 2020 flare-star catalog](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=J%2FAJ%2F159%2F60).
- [Kovács, Zucker & Mazeh 2002, BLS](https://arxiv.org/abs/astro-ph/0206099), [Hippke & Heller 2019, TLS](https://www.aanda.org/articles/aa/pdf/2019/03/aa34672-18.pdf), and [Astropy BLS implementation](https://docs.astropy.org/en/stable/timeseries/bls.html).

This research used VizieR, CDS, Strasbourg, France ([DOI](https://doi.org/10.26093/cds/vizier)). NASA TESS, SPOC, MAST and the contributing catalog authors retain their data and software credits. Independent scientific review is needed before publication.
