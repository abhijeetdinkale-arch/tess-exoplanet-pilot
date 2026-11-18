"""Independent later-sector search and a fixed-ephemeris check for a weak lead."""
from pathlib import Path
import json,shutil,numpy as np
import analyze as base
from analyze_stage2 import search,configure_tls
from vet_stage2 import noise_beta
ROOT=Path(__file__).resolve().parents[1];D0=ROOT/'stage2/data';OUT=ROOT/'stage2/holdout';D=OUT/'data';P=OUT/'plots'
def main():
    D.mkdir(parents=True,exist_ok=True);P.mkdir(exist_ok=True)
    spec=json.loads((D0/'holdout_sample.json').read_text());target=spec['target']
    if len(target['files'])<2:raise RuntimeError('Insufficient holdout sectors')
    for f in target['files']:shutil.copy2(D0/f['file'],D/f['file'])
    base.ROOT=OUT;base.D=D;base.P=P;base.search=search;configure_tls(target)
    row=base.run(target);a=np.load(D/f'{target["tic"]}_processed.npz')['array'];original=json.loads((D0/f'{target["tic"]}_result.json').read_text())
    p,t0,d=original['period_days'],original['epoch_btjd'],original['duration_hours']/24
    depth,error,n=base.depth(*a[:,:3].T,p,t0,d)
    beta,scales=noise_beta(a,p,t0,d)
    fixed={'period_days':p,'epoch_btjd':t0,'duration_days':d,'depth_ppm':depth*1e6,'error_ppm_white':error*1e6,'white_snr':depth/error,'red_snr_diagnostic':depth/error/beta,'noise_beta':beta,'in_transit_bins':n,'caveat':'The original period has no fitted uncertainty. A non-detection at the unadjusted epoch does not alone falsify it.'}
    result={'target':target,'independent_search':row,'original_ephemeris_test':fixed,'original_measurement':{k:original[k] for k in ['period_days','depth_ppm','depth_snr_white','epoch_btjd','duration_hours']}}
    (D/'holdout_result.json').write_text(json.dumps(result,indent=2));print(json.dumps(fixed,indent=2))
    fig,ax=base.plt.subplots(figsize=(10,4));phase=(a[:,0]-t0+p/2)%p-p/2
    for sector in np.unique(a[:,3]):
        m=a[:,3]==sector;ax.plot(phase[m]*24,a[m,1],'.',ms=2,label=f'Sector {int(sector)}')
    ax.set(xlim=(-24*d*3,24*d*3),xlabel='Hours from original predicted transit',ylabel='Detrended flux',title=f'TIC {target["tic"]}: later observations at original ephemeris')
    ax.legend();fig.tight_layout();fig.savefig(P/'original_ephemeris_holdout.png',dpi=150);base.plt.close(fig)
if __name__=='__main__':main()
