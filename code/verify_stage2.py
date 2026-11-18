"""Verify completed expanded-search outputs without hiding source warnings."""
from pathlib import Path
import json,hashlib,numpy as np,pandas as pd
from astropy.io import fits
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'stage2';D=OUT/'data'
def main():
    sample=json.loads((D/'sample.json').read_text());targets=sample['targets'];raw=json.loads((D/'results.json').read_text());vetted=json.loads((D/'vetted_results.json').read_text());catalog=json.loads((D/'planets.json').read_text());cross=json.loads((D/'crosschecks.json').read_text())['targets']
    assert len(targets)==24 and len(raw)==26 and len(vetted)==24 and len(cross)==24
    assert len({t['tic'] for t in targets})==24
    source_rows=[];embedded=[];processed=[]
    controls=[t for t in json.loads((ROOT/'data/sample.json').read_text())['targets'] if t['role']=='control']
    hold=json.loads((D/'holdout_sample.json').read_text())['target']
    for target in targets+controls+[hold]:
        tic=target['tic']
        if target in targets:
            assert len({f['sector'] for f in target['files']})>=3
            s=target['stellar_metadata'];assert .25<=s['rad']<=1.5 and 8<=s['Tmag']<=12.5 and 2800<=s['Teff']<=6500 and s['logg']>=4 and 0<=s['contratio']<=.1
        for f in target['files']:
            p=D/f['file'];assert p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==f['sha256']
            with fits.open(p) as hdus:
                hdus.verify('exception');assert hdus[0].header['TICID']==tic and hdus[0].header['SECTOR']==f['sector'] and hdus[1].header['BJDREFI']==2457000
                for h in hdus:embedded.append({'file':p.name,'hdu':h.name,'checksum':h.verify_checksum(),'datasum':h.verify_datasum()})
            source_rows.append({'tic':tic,'sector':f['sector'],'file':f['file'],'sha256':f['sha256']})
    for r in raw:
        a=np.load(D/f'{r["tic"]}_processed.npz')['array'];assert a.shape[0]==r['n_bins'] and np.isfinite(a).all() and (np.diff(a[:,0])>0).all() and (a[:,2]>0).all()
        if r['role']=='control':
            p0=next(x['pl_orbper'] for x in catalog if x['pl_name']==r['name']);assert abs(r['period_days']/p0-1)<.01 and abs(r['tls_period_days']/p0-1)<.01
    for r in cross:assert not r['toi_matches'] and not r['confirmed_matches'] and r['displayed_counts']=={'toi':0,'ctoi':0}
    inj=pd.read_csv(OUT/'injection_recovery.csv');assert len(inj)==16 and inj.tic.nunique()==4
    assert len(pd.read_csv(OUT/'ranked_signals.csv'))==24
    promoted=pd.read_csv(OUT/'unvalidated_followup_signals.csv');assert len(promoted)==sum(r['extended_triage_pass'] for r in vetted)
    assert {f['sector'] for f in hold['files']}.isdisjoint({f['sector'] for f in next(t for t in targets if t['tic']==hold['tic'])['files']})
    hresult=json.loads((OUT/'holdout/data/holdout_result.json').read_text());assert hresult['target']['tic']==hold['tic']
    assert len(list((OUT/'plots').glob('*_diagnostics.png')))==26 and (OUT/'holdout/plots/original_ephemeris_holdout.png').exists()
    pub=json.loads((D/'published_catalog_matches.json').read_text());assert len(pub['targets'])==24
    match=next(r for r in pub['targets'] if r['tic']==316976676);assert float(match['newton2018_matches'][0]['Per'])==1.641
    artifact=json.loads((D/'artifact_mask_check.json').read_text());assert len(artifact['masked_searches'])==24 and artifact['excluded_btjd_interval']==[1418.54,1424.21]
    assert (OUT/'plots/common_sector4_transient.png').exists()
    assert len(pd.read_csv(OUT/'artifact_mask_injections.csv'))==2
    prov=json.loads((OUT/'provenance.json').read_text())
    for name,sha in prov['code_sha256'].items():assert hashlib.sha256((ROOT/'code'/name).read_bytes()).hexdigest()==sha
    invalid=sum(e['checksum']==0 for e in embedded);missing=sum(e['datasum']==2 for e in embedded)
    (D/'embedded_checksums.json').write_text(json.dumps({'status_codes':{'0':'failed','1':'passed','2':'keyword absent'},'hdus':embedded},indent=2))
    (D/'verified_sources.json').write_text(json.dumps(source_rows,indent=2))
    result={'status':'passed_with_source_integrity_warnings' if invalid or missing else 'passed','n_unique_source_files':len({r['file'] for r in source_rows}),'checks_passed':['24 frozen metadata-selected stars; at least 3 sectors each','raw FITS SHA-256 stability, structural validity and target/sector/time identity','26 complete finite, ordered primary-search arrays','two extended BLS/TLS known-planet recoveries','all 24 ExoFOP/TOI/confirmed identity checks','16 injections on 4 stars','ranked and promoted table counts','independent holdout sectors and heldout diagnostics','26 main detection plots','published-catalog identities and known 1.641-day reference','report code provenance hashes'],'source_integrity_warnings':[f'{invalid} invalid embedded HDU CHECKSUM values; {missing} absent DATASUM keywords. Source bytes retained unchanged. No independent source certification or checksum repair performed.']}
    (OUT/'verification.json').write_text(json.dumps(result,indent=2));print(result['status'],';',result['n_unique_source_files'],'source files;',len(result['checks_passed']),'checks')
if __name__=='__main__':main()
