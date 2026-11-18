"""Two targeted diagnostic injections to test the effect of a known-anomaly mask.
Adaptive methodology check, not a sensitivity estimate or discovery search.
"""
from pathlib import Path
import json,pandas as pd
import analyze as base
from analyze_stage2 import search
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'stage2';D=OUT/'data'
def main():
    base.D=D;target=next(t for t in json.loads((D/'sample.json').read_text())['targets'] if t['tic']==262875656)
    a,_=base.read(target);epoch=a[0,0]+.37;records=[];original=pd.read_csv(OUT/'injection_recovery.csv')
    for period,dep in [(3.1,.0005),(14.35,.002)]:
        a,_=base.read(target,injection=(period,epoch,dep,.08));a=a[~((a[:,3]==4)&(a[:,0]>=1418.54)&(a[:,0]<=1424.21))]
        _,r,k=search(a);p=float(r.period[k]);before=original[(original.tic==262875656)&(original.period_days==period)&(original.depth_ppm==dep*1e6)].iloc[0]
        records.append({'tic':262875656,'period_days':period,'depth_ppm':dep*1e6,'duration_days':.08,'original_strongest_period':float(before.recovered_period_days),'masked_strongest_period':p,'masked_fundamental_match_1pct':abs(p/period-1)<.01})
    pd.DataFrame(records).to_csv(OUT/'artifact_mask_injections.csv',index=False);print(pd.DataFrame(records).to_string(index=False))
if __name__=='__main__':main()
