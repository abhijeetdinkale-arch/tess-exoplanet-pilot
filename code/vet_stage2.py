"""Time-correlated-noise screening and event/sector consistency diagnostics.
Does not calculate an astrophysical false-positive probability.
"""
import analyze as base
from pathlib import Path
import json,numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'stage2';D=OUT/'data'
def event_coverage(a,row):
    t=a[:,0];p,t0,d=row['period_days'],row['epoch_btjd'],row['duration_hours']/24;records=[]
    for ev in row['events']:
        center=t0+ev['epoch']*p
        inside=int((abs(t-center)<d/2).sum())
        before=int(((t>center-2*d)&(t<center-.75*d)).sum())
        after=int(((t>center+.75*d)&(t<center+2*d)).sum())
        complete=inside>=.7*d*144 and before>=.5*1.25*d*144 and after>=.5*1.25*d*144
        records.append({'epoch':ev['epoch'],'sector':ev['sector'],'center_btjd':center,'in_transit_bins':inside,'before_baseline_bins':before,'after_baseline_bins':after,'bracketed':bool(complete)})
    return records
def noise_beta(a,period,epoch,duration):
    t,y,e=a[:,:3].T;phase=(t-epoch+period/2)%period-period/2
    out=abs(phase)>1.5*duration
    one=np.std(y[out],ddof=1); estimates=[]
    for hours in [1,2,4]:
        averages=[];counts=[]
        for sector in np.unique(a[:,3]):
            m=(a[:,3]==sector)&out;ts=t[m];ys=y[m]
            bins=np.floor((ts-ts.min())/(hours/24)).astype(int)
            for label in np.unique(bins):
                z=ys[bins==label]
                if len(z)>=.75*hours*6:averages.append(np.mean(z));counts.append(len(z))
        M=len(averages)
        if M>=10 and one>0:
            expected=one*np.sqrt(np.mean(1/np.array(counts)))*np.sqrt(M/(M-1))
            estimates.append({'hours':hours,'bins':M,'beta':float(np.std(averages,ddof=1)/expected)})
    return max([1]+[v['beta'] for v in estimates]),estimates
def main():
    rows=json.loads((D/'results.json').read_text());out=[]
    for row in rows:
        if row['role']=='control':continue
        tic=row['tic'];a=np.load(D/f'{tic}_processed.npz')['array'];duration=row['duration_hours']/24
        beta,scales=noise_beta(a,row['period_days'],row['epoch_btjd'],duration)
        row['noise_beta']=beta;row['red_snr_diagnostic']=row['depth_snr_white']/beta;row['beta_scales']=scales
        row['event_coverage']=event_coverage(a,row)
        row['bracketed_event_count']=sum(e['bracketed'] for e in row['event_coverage'])
        # The beta gate was set before inspecting the stage-2 results. The
        # coverage gate is an additional exploratory safeguard motivated by
        # the later-sector lead's missing post-event baselines; not preregistered.
        row['extended_triage_pass']=bool(row['triage_pass'] and row['red_snr_diagnostic']>=8 and row['bracketed_event_count']>=3)
        m=row['stellar_metadata'];row['nominal_radius_rearth_if_central_undiluted']=109.076*float(m['rad'])*np.sqrt(max(row['depth_ppm'],0)*1e-6)
        row['status']='unvalidated signal needing pixel, catalog and literature vetting' if row['extended_triage_pass'] else 'not promoted by extended triage; cause unclassified'
        out.append(row)
    out.sort(key=lambda r:(r['extended_triage_pass'],r['red_snr_diagnostic']),reverse=True)
    (D/'vetted_results.json').write_text(json.dumps(out,indent=2))
    simple=[]
    for rank,r in enumerate(out,1):
        simple.append({'rank':rank,**{k:v for k,v in r.items() if k not in ['headers','events','sector_tests','stellar_metadata','tls_template_options','beta_scales','event_coverage']}})
    frame=pd.DataFrame(simple);frame.to_csv(OUT/'ranked_signals.csv',index=False)
    frame[frame.extended_triage_pass].to_csv(OUT/'unvalidated_followup_signals.csv',index=False)
    print('Search targets',len(out),'extended passes',sum(r['extended_triage_pass'] for r in out))
    print(frame[['tic','period_days','tls_period_days','red_snr_diagnostic','extended_triage_pass']].head(10).to_string(index=False))
if __name__=='__main__':main()
