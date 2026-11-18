"""Build an honest scientific pilot report and ranked tables from executed results."""
from analyze import *
from bs4 import BeautifulSoup
import hashlib,platform
def reasons(r):
    why=[]
    if r['depth_snr_white']<8:why.append('S/N below 8')
    if not r['methods_agree_1pct']:why.append('BLS/TLS disagree')
    if r['tls_sde']<7:why.append('TLS SDE below 7')
    if r['odd_even_sigma']>=3:why.append('odd/even inconsistency')
    if abs(r['secondary_sigma'])>=3:why.append('phase-0.5 deviation')
    if not r['trend_stable_1pct']:why.append('detrending-sensitive period')
    if any(s['snr']<3 for s in r['sector_tests']):why.append('weak sector support')
    if r['observed_events']<3:why.append('fewer than 3 sampled events')
    return '; '.join(why) or 'triage passed; further vetting required'
def main():
    sample=json.loads((D/'sample.json').read_text());rows=json.loads((D/'results.json').read_text());cat=json.loads((D/'planets.json').read_text())
    controls=[r for r in rows if r['role']=='control'];searchrows=sorted([r for r in rows if r['role']=='search'],key=lambda r:(r['triage_pass'],r['depth_snr_white']),reverse=True)
    simple=[]
    for rank,r in enumerate(searchrows,1):simple.append({'rank':rank,**{k:v for k,v in r.items() if k not in ['events','headers','sector_tests']},'triage_reasons':reasons(r)})
    pd.DataFrame(simple+[{k:v for k,v in r.items() if k not in ['events','headers','sector_tests']} for r in controls]).to_csv(ROOT/'ranked_signals.csv',index=False)
    fields=['rank','tic','period_days','epoch_btjd','duration_hours','depth_ppm','status']
    pd.DataFrame([{k:r[k] for k in fields} for r in simple if r['triage_pass']],columns=fields).to_csv(ROOT/'candidate_list.csv',index=False)
    inj=pd.read_csv(ROOT/'injection_recovery.csv');null=json.loads((D/'block_nulls.json').read_text());cross=json.loads((D/'crosschecks.json').read_text())['targets']
    # Summary figure: rank is diagnostic S/N, never a planet probability.
    fig,ax=plt.subplots(1,2,figsize=(12,5));ax[0].barh([str(r['tic']) for r in searchrows][::-1],[r['depth_snr_white'] for r in searchrows][::-1],color='#467088');ax[0].set(xlabel='Depth / empirical white-noise error',ylabel='TIC',title='Search peaks: none pass triage')
    g=inj.groupby('injected_depth_ppm').fundamental_recovered_1pct.agg(['sum','count']);ax[1].bar([str(int(v)) for v in g.index],g['sum']/g['count'],color='#467088');ax[1].set(ylim=(0,1.1),xlabel='Injected box depth (ppm)',ylabel='BLS fundamental recovery fraction',title='Limited injections; not completeness')
    for i,(_,v) in enumerate(g.iterrows()):ax[1].text(i,v['sum']/v['count']+.03,f'{int(v["sum"])}/{int(v["count"])}',ha='center')
    fig.tight_layout();fig.savefig(P/'pilot_summary.png',dpi=150);plt.close(fig)
    text='''# Independent search for transit-like signals in public TESS observations: a negative pilot study

**Abhijeet Shivaji Dinkale**  
Independent research · 19 November 2026  
Status: computational research report, not peer reviewed; no discovery announcement or external submission.

## Abstract

We analyzed 19 public SPOC TESS light curves: three sector light curves covering two known-planet controls and 16 light curves covering eight catalog-screened stars in sectors 1 and 2. Both control planets were recovered by Box Least Squares (BLS) and Transit Least Squares (TLS). None of the eight search targets passed the combined pilot triage. Apparent peaks showed inconsistent odd/even depths, disagreement between methods, detrending dependence, or insufficient strength. No compelling previously unreported exoplanet transit signal was identified. This result concerns only this small sample and search configuration; it does not establish the absence of planets. Reproducible code, source observations, catalog snapshots, diagnostic plots and all ranked peaks are provided.

## 1. Data and target selection

Source observations are NASA TESS two-minute-cadence SPOC light-curve products distributed through MAST. The exact files, URLs and SHA-256 checksums are in `data/sample.json`. These are real observations, not simulated replacements. Sector download manifests were retrieved as text and parsed without executing their shell commands. We downloaded current NASA Exoplanet Archive `toi` and `pscomppars` snapshots through TAP, including all TOI dispositions. The selection excludes any TIC ID occurring in either snapshot. The confirmed-host exclusion is an identifier match, not an exhaustive coordinate/alias exclusion.

'''
    text+=f"The intersection of sector-1 and sector-2 manifests contained **{sample['eligible_count']:,} eligible IDs after these exclusions**. Eight were selected uniformly without replacement using Python's `random.Random(20261119)` and sorted input IDs. The sample was fixed before examining its light curves. Acquisition completed at {sample['retrieved_utc']}; local report date is 19 November 2026 in India. The two controls were WASP-18 b (sector 2) and WASP-126 b (sectors 1 and 2).\n\n"
    text+='''“Understudied” here means initially absent from the two planet catalogs, followed by limited literature screening. It does **not** mean previously unobserved, unpublished, or without known variability. Uniform selection did not filter stellar radius or brightness: the sample includes giants, very bright stars, uncertain stellar parameters and crowded apertures. That limits discovery efficiency. A larger campaign should prioritize well-characterized dwarfs with low crowding and additional sectors after explicit bibliography screening.

## 2. Processing and independent detection

We retain only QUALITY=0 observations with finite positive PDCSAP flux and uncertainty. Each sector is median-normalized. A one-day running median estimates the trend separately within segments divided at gaps exceeding 0.3 day; flux and uncertainty are divided by the trend. Only upward excursions beyond eight robust scatter estimates are removed; there is no downward sigma clipping. Weighted ten-minute bins reduce computing cost without filling data gaps. BTJD is BJD_TDB minus 2457000.0. Cleaned arrays and column descriptions are saved as NPZ files.

BLS uses Astropy's likelihood objective and automatic period grid with frequency factor 1, oversample 10, periods 0.6–12 days and durations 0.04, 0.06, 0.09, 0.13, 0.18 and 0.24 day. TLS independently searches the same period range with at least three transits, oversampling factor 3 and duration-grid step 1.2, using two CPU threads. TLS uses its default solar template assumptions, not independently measured stellar properties. The methods use different signal shapes/implementations but the same photometry and preprocessing, so their agreement is not independent statistical evidence.

Only the strongest peak of each method is compared; we do not iteratively subtract signals or exhaustively resolve aliases. A second BLS search with a two-day detrending window tests period sensitivity. No continuous physical transit fit, limb-darkening inference, orbital posterior, or planet-radius measurement is performed. Reported periods are grid estimates without fitted uncertainties. Ten-minute binning and duration limits reduce sensitivity to very short transits.

## 3. Validation before the search

The pipeline halts before search targets if either control is not recovered within 1% of its archived period by both methods. This recovery gate passed.

| Control | Archive period (d) | BLS period (d) | TLS period (d) | TLS SDE |
|---|---:|---:|---:|---:|
'''
    for r in controls:
        ref=next(x['pl_orbper'] for x in cat if x['pl_name']==r['name']);text+=f"| {r['name']} | {ref:.8f} | {r['period_days']:.8f} | {r['tls_period_days']:.8f} | {r['tls_sde']:.2f} |\n"
    text+='''
This validates period recovery for two deep, short-period signals, not sensitivity to Earth-size planets. WASP-18 is observed here in only one sector and its simplified odd/even statistic exceeds 3; it would fail the generic promotion criteria. That is a warning that the triage is conservative and approximate, not proof that a failing peak is astrophysically false. Control rows are always labeled known-planet recoveries, never original candidates.

## 4. Triage and ranked results

Promotion requires depth S/N ≥8, BLS/TLS periods agreeing within 1%, TLS SDE ≥7, odd/even difference <3 approximate sigma, absolute phase-0.5 excursion <3 approximate sigma, at least three sampled events, period agreement within 1% under the alternate trend, and depth S/N ≥3 in each of at least two sectors. An event is counted only if at least three bins sample its predicted transit interval. Phase-0.5 tests do not exclude eccentric secondary eclipses at other phases.

Depths compare weighted in-transit and out-of-transit flux. Uncertainty uses formal errors inflated by the out-of-transit point scatter when larger. These errors neglect time correlation: neither the quoted S/N nor odd/even “sigma” is a calibrated significance. TLS SDE thresholds are screening choices. No astrophysical false-positive probability is computed.

The following ranking is by decreasing diagnostic white-noise S/N, not planet probability or originality. **No search signal passed. `candidate_list.csv` therefore contains its header and zero data rows.** All peaks remain available in `ranked_signals.csv`.

| Rank | TIC | BLS P (d) | TLS P (d) | Depth (ppm) | S/N | Odd/even σ | Main failed checks |
|---:|---|---:|---:|---:|---:|---:|---|
'''
    for rank,r in enumerate(searchrows,1):text+=f"| {rank} | {r['tic']} | {r['period_days']:.5f} | {r['tls_period_days']:.5f} | {r['depth_ppm']:.1f} | {r['depth_snr_white']:.2f} | {r['odd_even_sigma']:.2f} | {reasons(r)} |\n"
    text+='''
The strongest peak, TIC 300162674, is broad and associated with substantial smooth variability. Its BLS period changes from about 9.13 to 5.18 days with the detrending window, and its odd/even depths disagree. The source header reports a stellar radius of about 33 solar radii; this metadata should be independently verified before any physical orbital interpretation. TIC 382581130 has an approximately 61-solar-radius header value and a strong odd/even discrepancy. It is HIP 11177, which appears in the Hipparcos unsolved-variable compilation as an M4III star. These findings undermine a simple planetary interpretation; they do not determine the precise origin of the variability.

TIC 350480967 and TIC 141823041 have CROWDSAP values around 0.58 and 0.49 respectively. That flags substantial aperture contamination even though PDCSAP applies pipeline crowding corrections. Such corrections do not localize a transit source. Sector depths, header quantities, predicted event samples, SAP/background/moment-centroid plots and raw Spearman correlations are archived. The ancillary plots are diagnostics only; no absence of centroid shift or pixel-level validation is claimed.

![Pilot summary](plots/pilot_summary.png)

![Strongest rejected search peak](plots/300162674_diagnostics.png)

## 5. Injection recovery and exploratory noise checks

Synthetic multiplicative box transits were inserted before detrending and binning into each search target's real, quality-filtered normalized flux. We tested periods 3.1 and 7.3 days, depths 500 and 2000 ppm, duration 0.12 day and a fixed offset epoch: 32 trials. A recovery means the strongest BLS period matches the injected fundamental within 1%; harmonic recoveries are not counted. No TLS injection-recovery claim is made.

| Depth (ppm) | Period (d) | Fundamental recovered / trials |
|---:|---:|---:|
'''
    for (amp,period),g in inj.groupby(['injected_depth_ppm','injected_period_days']):text+=f"| {amp:.0f} | {period:.1f} | {g.fundamental_recovered_1pct.sum()} / {len(g)} |\n"
    text+='''
These few box-shape injections demonstrate end-to-end recoverability in selected cases, not completeness. They lack randomized phases, physical transit shapes, radius/period coverage, injection into pixels or raw SAP, and sensitivity to pipeline PDC removal. Existing real variability remains in each test. Non-recovery, especially for the faint target, shows why the negative result is limited.

We additionally performed 32 within-sector block permutations for each of the three largest search S/N peaks. Each block contains 72 successive ten-minute bins, approximately half a day except across gaps. Flux and error pairs are permuted together, time stamps remain fixed, and the maximum BLS power over the full search grid is recomputed. This preserves some short-time correlation while breaking long-time ordering. Block exchangeability is an assumption; coherent stellar variability, differing error patterns and gaps can invalidate a formal null interpretation.

| TIC | Exploratory exceedance (plus-one estimate) |
|---|---:|
'''
    for r in null:text+=f"| {r['tic']} | {r['empirical_exceedance_plus_one']:.4f} |\n"
    text+='''
The minimum resolvable value is 1/33 ≈0.0303. These experiments do not establish discovery significance, address all trial factors, or distinguish planets from coherent stellar variability. The full null powers are saved in `data/block_nulls.json`.

## 6. Catalog, ExoFOP and literature checks

All eight search TIC IDs have zero identity matches in the downloaded TOI and confirmed-planet snapshots, and their archived ExoFOP pages display zero TOIs and zero CTOIs. The two controls have the expected known-planet matches. Query strings and snapshots are retained. This is an identifier-based check at retrieval time, not a claim about all catalog aliases or later updates. TOI and ExoFOP are overlapping resources and are not independent completeness guarantees.

Four paired exact-TIC indexed-web searches returned no results. Additional alias searches covered HIP 35228, HIP 11177, HIP 32011 and 2MASS J06121566-5640453. Primary Hipparcos documentation lists HIP 35228 (TIC 300162674) as F6II and includes HIP 11177 in its unsolved-variable tables. Thus the most conspicuous targets are already studied stars, despite lacking TOIs. Search terms, findings, source links and limitations are saved in `data/literature_screening.json`.

No exhaustive ADS bibliography, coordinate-based cross-match, all-alias preprint search, TESS eclipsing-binary catalog query, Gaia neighbor dilution model or SPOC TCE/DV review was completed. Since no signal survived even preliminary photometric triage, no originality claim is warranted. Any future surviving signal would require these checks before being called potentially unreported.

## 7. Interpretation and next research stage

The defensible outcome is **zero promoted candidates in this pilot**, not zero planets in these stars and not a new exoplanet discovery. The strongest features are inconsistent with a stable, simple transit interpretation under this workflow. Their exact astrophysical or instrumental causes remain unclassified. Rejected peaks should not be published as confirmed false positives solely on this evidence.

A follow-on campaign should select well-characterized, low-crowding dwarf stars with three or more sectors, search later sectors and all viable aliases, calibrate red-noise and false-alarm behavior on a much larger control set, and run randomized physical injection-recovery before reporting occurrence constraints. A surviving signal should receive independent aperture/PSF extraction, target-pixel difference images, event-by-event centroid localization, Gaia-neighbor contamination modeling, detrending/model comparison, stellar-density/duration checks, secondary/eclipse tests at arbitrary phase, and external follow-up planning.

No compelling original result emerged, so the condition for preparing a discovery publication or NASA-affiliated scientific submission was not met. This report is an independent pilot using NASA data; no NASA affiliation, endorsement or authorship is implied. Nothing was announced, uploaded to ExoFOP, submitted to NASA, or sent to a journal.

## 8. Reproducibility and provenance

See `README.md` for commands. Source FITS hashes, embedded checksum status, input identities, time references, processed-array validity, the known-planet gate, catalog exclusions, trial counts and output consistency are checked by `code/verify.py`; results are recorded in `verification.json`. The environment lockfile records the executed package versions. BLS/TLS numerical precision and grid choices limit exact period precision; no unsupported decimal-level accuracy is implied by machine-readable output.

**Unresolved source-integrity warning:** all 19 files have valid primary-HDU CHECKSUM values, but their 38 extension HDUs fail embedded CHECKSUM verification in Astropy; DATASUM keywords are absent in all 57 HDUs. We independently re-downloaded all 19 files from their public MAST URLs and obtained byte-identical SHA-256 values, as recorded in `data/source_recheck.json`. This rules out a transient mismatch between the two retrievals but does not establish why the served checksums are invalid or independently certify the original NASA bytes. The files have not been modified or repaired. `data/embedded_checksums.json` retains every status, and the verification outcome is explicitly **passed with source-integrity warnings**, not an unqualified integrity pass. Results remain provisional pending resolution of this upstream warning; this further precludes discovery-level claims.

The researcher name was supplied by the requester. Computational assistance was used for code, analysis and report drafting. Independent scientific review is needed before publication. All source observations are credited to NASA TESS, SPOC and MAST; archives and software retain their respective citations and terms.

## References and data services

1. [MAST TESS bulk data access](https://archive.stsci.edu/tess/bulk_downloads.html) and [sector LC manifests](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_ffi-tp-lc-dv.html).
2. [NASA Exoplanet Archive TAP documentation](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html), tables `toi` and `pscomppars` (exact SQL in `code/acquire.py`).
3. [ExoFOP programmatic access](https://exofop.ipac.caltech.edu/tess/Introduction_to_ExoFOP_php_functions.php). Target-specific links are in `data/crosschecks.json`.
4. [Kovács, Zucker & Mazeh (2002), A box-fitting algorithm in the search for periodic transits](https://arxiv.org/abs/astro-ph/0206099).
5. [Hippke & Heller (2019), Optimized transit detection algorithm to search for periodic transits of small planets](https://www.aanda.org/articles/aa/pdf/2019/03/aa34672-18.pdf).
6. [Astropy BLS documentation](https://docs.astropy.org/en/stable/timeseries/bls.html).
7. [NASA TESS crowding guidance](https://heasarc.gsfc.nasa.gov/docs/tess/UnderstandingCrowdingv2.html) and [MAST product overview](https://outerspace.stsci.edu/spaces/TESS/pages/14563420/2.0%2B-%2BData%2BProduct%2BOverview).
8. [ESA Hipparcos spectral-type compilation, HIP 35228](https://cdsarc.u-strasbg.fr/ftp/cats/more/HIP/cdroms/docs/vol11sp.pdf), and [Hipparcos unsolved-variable compilation, HIP 11177](https://cdsarc.cds.unistra.fr/ftp/pub/more/HIP/cdroms/docs/vol11u.pdf).
'''
    (ROOT/'scientific_report.md').write_text(text)
    provenance={'python':platform.python_version(),'platform':platform.platform(),'source_files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'code').glob('*.py')},'catalog_files':{name:hashlib.sha256((D/name).read_bytes()).hexdigest() for name in ['toi.json','planets.json']},'scope':'executed eight-target pilot, not a full-sky discovery campaign'}
    (ROOT/'provenance.json').write_text(json.dumps(provenance,indent=2));print('Report and ranked tables written')
if __name__=='__main__':main()
