"""Meaningful integrity, selection, recovery-gate and report consistency checks."""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
from astropy.io import fits
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'data'
def main():
    sample=json.loads((D/'sample.json').read_text());rows=json.loads((D/'results.json').read_text());cat=json.loads((D/'planets.json').read_text()); checks=[]; embedded=[]
    recheck=json.loads((D/'source_recheck.json').read_text())['files']
    assert len(recheck)==19 and all(r['matches_original_download'] for r in recheck)
    assert len(sample['targets'])==10 and len(rows)==10
    for target in sample['targets']:
        for f in target['files']:
            p=D/f['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==f['sha256']
            with fits.open(p) as h:
                assert int(h[0].header['TICID'])==target['tic']
                assert int(h[0].header['SECTOR'])==f['sector']
                assert h[1].header['BJDREFI']==2457000
                for ext in h:
                    embedded.append({'file':p.name,'hdu':ext.name,'checksum_status':ext.verify_checksum(),'datasum_status':ext.verify_datasum()})
        if target['role']=='search':assert {f['sector'] for f in target['files']}=={1,2}
        a=np.load(D/f'{target["tic"]}_processed.npz')['array'];assert np.isfinite(a).all() and (a[:,2]>0).all() and (np.diff(a[:,0])>0).all()
    for name in ['WASP-18 b','WASP-126 b']:
        r=next(x for x in rows if x['name']==name);p=next(x['pl_orbper'] for x in cat if x['pl_name']==name)
        assert abs(r['period_days']/p-1)<.01 and abs(r['tls_period_days']/p-1)<.01
    cross=json.loads((D/'crosschecks.json').read_text())['targets']
    for r in cross:
        if r['tic'] in [t['tic'] for t in sample['targets'] if t['role']=='search']:
            assert not r['toi_matches'] and not r['confirmed_matches'] and r['displayed_counts']=={'toi':0,'ctoi':0}
    inj=pd.read_csv(ROOT/'injection_recovery.csv');assert len(inj)==32 and inj.tic.nunique()==8
    candidates=pd.read_csv(ROOT/'candidate_list.csv');assert len(candidates)==sum(r['triage_pass'] for r in rows if r['role']=='search')
    assert len(list((ROOT/'plots').glob('*_diagnostics.png')))==10
    assert len(list((ROOT/'plots').glob('*_ancillary.png')))==8
    assert len(json.loads((D/'block_nulls.json').read_text()))==3
    checks=['19 source FITS SHA-256 values match manifest and repeated independent downloads','target/sector/time-reference identity','processed finite values, positive errors, strictly increasing times','two known planets recovered within 1% by both methods','eight multi-sector search targets with no matched TOI/confirmed entry and zero displayed ExoFOP TOI/CTOI counts','32 injection tests across eight stars','candidate-table consistency','ten search and eight ancillary diagnostic plots','three completed block-permutation experiments']
    (D/'embedded_checksums.json').write_text(json.dumps({'status_codes':{'0':'failed','1':'passed','2':'keyword absent'},'hdus':embedded},indent=2))
    invalid=sum(r['checksum_status']==0 for r in embedded);absent=sum(r['datasum_status']==2 for r in embedded)
    warnings=[f'{invalid} HDUs have invalid embedded CHECKSUM values; {absent} HDUs lack DATASUM. Repeated retrievals match all original SHA-256 values; upstream checksum cause unresolved. No source bytes were altered or checksum cards repaired.'] if invalid or absent else []
    (ROOT/'verification.json').write_text(json.dumps({'status':'passed_with_source_integrity_warnings' if warnings else 'passed','checks_passed':checks,'warnings':warnings},indent=2));print('PASS:',len(checks),'consistency checks;',len(warnings),'unresolved source integrity warning')
if __name__=='__main__':main()
