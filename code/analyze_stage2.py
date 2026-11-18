"""Extended search, reusing the pilot's read/plot/triage implementation.
Runs locally; no external submissions. All overridden settings are saved.
"""
import analyze as base
from pathlib import Path
import json,shutil,numpy as np
from astropy.timeseries import BoxLeastSquares
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'stage2';D=OUT/'data';P=OUT/'plots'
ORIGINAL_TLS=base.transitleastsquares
SETTINGS={'period_min':.6,'period_max':20,'durations_days':[.025,.04,.06,.09,.13,.18,.24],'bls_frequency_factor':2,'bls_oversample':15,'tls_oversampling_factor':3,'tls_duration_grid_step':1.2,'threads':2,'trends_days':[1,2]}
def search(arr):
    b=BoxLeastSquares(*arr[:,:3].T)
    r=b.autopower(SETTINGS['durations_days'],minimum_period=.6,maximum_period=20,frequency_factor=2,oversample=15)
    k=int(np.argmax(r.power))
    # Refine the winning grid cell; do not treat the refined estimate as an uncertainty.
    pp=float(r.period[k]); lo=max(.6,pp-.002*pp);hi=min(20,pp+.002*pp)
    fine=b.power(np.linspace(lo,hi,401),SETTINGS['durations_days'],oversample=20)
    j=int(np.argmax(fine.power))
    for key in ['period','power','depth','depth_err','duration','transit_time','depth_snr','log_likelihood']:
        if key in r and key in fine:r[key][k]=fine[key][j]
    return b,r,k
def configure_tls(target):
    star=target.get('stellar_metadata',{}); radius=star.get('rad');mass=star.get('mass')
    kwargs={'period_max':20,'oversampling_factor':3,'duration_grid_step':1.2}
    if radius and np.isfinite(float(radius)):
        kwargs.update(R_star=float(radius),R_star_min=.8*float(radius),R_star_max=1.2*float(radius))
    if mass and np.isfinite(float(mass)):
        kwargs.update(M_star=float(mass),M_star_min=.8*float(mass),M_star_max=1.2*float(mass))
    class ConfiguredTLS:
        def __init__(self,*args):self.model=ORIGINAL_TLS(*args)
        def power(self,**options):return self.model.power(**{**options,**kwargs})
    base.transitleastsquares=ConfiguredTLS
    return kwargs
def main():
    # Fail closed unless the first pilot's two controls were recovered.
    original=json.loads((ROOT/'data/results.json').read_text())
    catalog=json.loads((ROOT/'data/planets.json').read_text())
    for name in ['WASP-18 b','WASP-126 b']:
        c=next(r for r in original if r['name']==name);p0=next(r['pl_orbper'] for r in catalog if r['pl_name']==name)
        assert abs(c['period_days']/p0-1)<.01 and abs(c['tls_period_days']/p0-1)<.01
    sample=json.loads((D/'sample.json').read_text());targets=sample['targets']
    controls=[t for t in json.loads((ROOT/'data/sample.json').read_text())['targets'] if t['role']=='control']
    for target in controls:
        for f in target['files']:
            if not (D/f['file']).exists():shutil.copy2(ROOT/'data'/f['file'],D/f['file'])
    base.ROOT=OUT;base.D=D;base.P=P;base.search=search
    rows=[]
    for target in controls+targets:
        path=D/f'{target["tic"]}_result.json';kw=configure_tls(target)
        if path.exists():row=json.loads(path.read_text())
        else:row=base.run(target)
        row['tls_template_options']=kw;row['stellar_metadata']=target.get('stellar_metadata',{})
        if target['role']=='control':
            p0=next(r['pl_orbper'] for r in catalog if r['pl_name']==target['name'])
            assert abs(row['period_days']/p0-1)<.01 and abs(row['tls_period_days']/p0-1)<.01, 'Extended control recovery gate failed'
        row=base.classify(row);path.write_text(json.dumps(row,indent=2));rows.append(row)
        (D/'results.json').write_text(json.dumps(rows,indent=2));print('completed',target['tic'],'pass',row['triage_pass'],flush=True)
    (D/'settings.json').write_text(json.dumps(SETTINGS,indent=2))
    simple=[{k:v for k,v in row.items() if k not in ['sector_tests','headers','events','stellar_metadata','tls_template_options']} for row in rows]
    base.pd.DataFrame(simple).sort_values(['role','triage_pass','depth_snr_white'],ascending=[True,False,False]).to_csv(OUT/'ranked_signals.csv',index=False)
if __name__=='__main__':main()
