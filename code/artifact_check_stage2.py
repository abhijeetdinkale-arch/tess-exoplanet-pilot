"""Exploratory release-note-informed check for a common sector-4 transient.
Does not silently change the completed primary search or its ranking.
"""
from pathlib import Path
import json,numpy as np,pandas as pd
import analyze as base
from analyze_stage2 import search,configure_tls
from vet_stage2 import noise_beta,event_coverage
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'stage2';D=OUT/'data';P=OUT/'plots'
RESET=[1418.54,1424.21]
SOURCE='https://heasarc.gsfc.nasa.gov/docs/tess/sector4_summary.html'
def main():
    sample=json.loads((D/'sample.json').read_text());rows=[];common=[]
    fig,ax=base.plt.subplots(figsize=(11,7));offset=0
    for target in sample['targets']:
        tic=target['tic'];a=np.load(D/f'{tic}_processed.npz')['array']
        if 4 in a[:,3]:
            m=(a[:,3]==4)&(a[:,0]>1421.2)&(a[:,0]<1422.2)
            if m.sum()>20:
                local=a[m];j=int(np.argmin(local[:,1]));common.append({'tic':tic,'minimum_btjd':float(local[j,0]),'minimum_flat_flux':float(local[j,1])})
                if tic in [262875656,358247731,237928675,176875890,55746206,32153468]:
                    ax.plot(local[:,0],(local[:,1]-1)*1e3+offset,'.',ms=2,label=str(tic));offset+=7
        masked=a[~((a[:,3]==4)&(a[:,0]>=RESET[0])&(a[:,0]<=RESET[1]))]
        _,r,k=search(masked);p,t0,d=map(float,[r.period[k],r.transit_time[k],r.duration[k]])
        t,y,e=masked[:,:3].T;dep,se,n=base.depth(t,y,e,p,t0,d);beta,scales=noise_beta(masked,p,t0,d)
        odd=base.depth(t,y,e,p,t0,d,parity=1);even=base.depth(t,y,e,p,t0,d,parity=0);sec=base.depth(t,y,e,p,t0,d,offset=.5)
        events=[]
        for epoch in np.unique(np.rint((t-t0)/p).astype(int)):
            m=abs(t-(t0+epoch*p))<d/2
            if m.sum()>=3:events.append({'epoch':int(epoch),'sector':int(np.median(masked[m,3]))})
        summary={'tic':tic,'masked_points':len(a)-len(masked),'period_days':p,'epoch_btjd':t0,'duration_hours':24*d,'depth_ppm':dep*1e6,'white_snr':dep/se,'beta':beta,'red_snr':dep/se/beta,'odd_even_sigma':abs(odd[0]-even[0])/np.hypot(odd[1],even[1]),'phase_half_sigma':sec[0]/sec[1],'events':events}
        coverage=event_coverage(masked,summary);summary['bracketed_events']=sum(v['bracketed'] for v in coverage)
        # Only peaks satisfying the non-TLS checks get an additional independent TLS run.
        tier_pass=summary['red_snr']>=8 and summary['odd_even_sigma']<3 and abs(summary['phase_half_sigma'])<3 and summary['bracketed_events']>=3
        summary['additional_tls_executed']=bool(tier_pass)
        if tier_pass:
            configure_tls(target);result=base.transitleastsquares(t,y,e).power(period_min=.6,period_max=20,n_transits_min=3,use_threads=2,show_progress_bar=False,verbose=False,oversampling_factor=3,duration_grid_step=1.2)
            summary['tls_period_days']=float(result.period);summary['tls_sde']=float(result.SDE);summary['methods_agree_1pct']=abs(float(result.period)/p-1)<.01
        rows.append(summary);print('masked',tic,'red SNR',round(summary['red_snr'],2),'additional TLS',tier_pass,flush=True)
    ax.set(xlabel='BTJD',ylabel='Detrended flux deviation (ppt), vertically offset',title='Unrelated stars share a transient after the documented sector-4 reset');ax.legend(title='TIC');fig.tight_layout();fig.savefig(P/'common_sector4_transient.png',dpi=150);base.plt.close(fig)
    result={'source':SOURCE,'mask_sector':4,'excluded_btjd_interval':RESET,'reason':'NASA sector summary: instrument off at 1418.54 until 1421.21; temperatures returned to nominal within three days after restart. Conservative exploratory interval derived from notes, not fitted per star.','selection_status':'Adaptive follow-up, not preregistered; the original primary-search results remain unchanged.','common_transient_measurements':common,'masked_searches':rows}
    (D/'artifact_mask_check.json').write_text(json.dumps(result,indent=2))
    pd.DataFrame([{k:v for k,v in r.items() if k!='events'} for r in rows]).to_csv(OUT/'artifact_masked_screen.csv',index=False)
if __name__=='__main__':main()
