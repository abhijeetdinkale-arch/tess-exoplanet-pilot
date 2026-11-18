"""Limited pre-detrending injection recovery; not survey completeness.
Also performs block-permutation maximum-BLS checks on the top three search peaks.
"""
from analyze import *
def main():
    targets=json.loads((D/'sample.json').read_text())['targets']; tests=[]
    rng=np.random.default_rng(20261119)
    for target in targets:
        if target['role']!='search':continue
        base,_=read(target); t0=base[0,0]+.37
        for period in [3.1,7.3]:
            for amplitude in [.0005,.002]:
                print('inject',target['tic'],period,amplitude,flush=True)
                a,_=read(target,injection=(period,t0,amplitude,.12));_,r,k=search(a)
                recovered=float(r.period[k]); match=abs(recovered/period-1)<.01
                tests.append({'tic':target['tic'],'injected_period_days':period,'injected_depth_ppm':amplitude*1e6,'injected_duration_days':.12,'recovered_period_days':recovered,'fundamental_recovered_1pct':bool(match)})
    pd.DataFrame(tests).to_csv(ROOT/'injection_recovery.csv',index=False)
    rows=json.loads((D/'results.json').read_text()); top=sorted([r for r in rows if r['role']=='search'],key=lambda r:r['depth_snr_white'],reverse=True)[:3]; nulls=[]
    for row in top:
        a=np.load(D/f'{row["tic"]}_processed.npz')['array'];_,r,k=search(a); observed=float(r.power[k]); values=[]
        for trial in range(32):
            z=a.copy()
            for sector in np.unique(a[:,3]):
                ix=np.where(a[:,3]==sector)[0]; blocks=[ix[j:j+72] for j in range(0,len(ix),72)]
                order=np.concatenate([blocks[j] for j in rng.permutation(len(blocks))])
                z[ix,1:3]=a[order,1:3]
            _,nr,nk=search(z);values.append(float(nr.power[nk]))
        nulls.append({'tic':row['tic'],'observed_max_bls_power':observed,'null_max_powers':values,'empirical_exceedance_plus_one':(1+sum(v>=observed for v in values))/33,'warning':'32 within-sector permutations of 72 successive bins (~0.5 day); exploratory only. Assumes block exchangeability; not calibrated planet probability.'})
        print('null done',row['tic'],flush=True)
    (D/'block_nulls.json').write_text(json.dumps(nulls,indent=2))
if __name__=='__main__':main()
