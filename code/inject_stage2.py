"""Limited pre-detrending BLS injection tests of the extended configuration."""
from pathlib import Path
import json,pandas as pd
import analyze as base
from analyze_stage2 import search
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'stage2';D=OUT/'data'
def annotate(frame):
    baseline={int(t):json.loads((D/f'{int(t)}_result.json').read_text())['period_days'] for t in frame.tic.unique()}
    frame['baseline_already_matches_1pct']=[abs(baseline[int(t)]/p-1)<.01 for t,p in zip(frame.tic,frame.period_days)]
    frame['new_fundamental_match_1pct']=frame.fundamental_match_1pct & ~frame.baseline_already_matches_1pct
    return frame
def main():
    base.D=D;targets=json.loads((D/'sample.json').read_text())['targets']
    # Fixed target choices: first two in selection order, the first initial lead,
    # and the final selection-order target. Not a random completeness experiment.
    chosen=[targets[0],targets[1],next(t for t in targets if t['tic']==31779649),targets[-1]];rows=[]
    for target in chosen:
        arr,_=base.read(target);epoch=arr[0,0]+.37
        for period in [3.1,14.35]:
            for dep in [.0005,.002]:
                print('inject',target['tic'],period,dep,flush=True)
                a,_=base.read(target,injection=(period,epoch,dep,.08));_,r,k=search(a);recovered=float(r.period[k])
                rows.append({'tic':target['tic'],'period_days':period,'depth_ppm':dep*1e6,'duration_days':.08,'recovered_period_days':recovered,'fundamental_match_1pct':abs(recovered/period-1)<.01})
    frame=annotate(pd.DataFrame(rows));frame.to_csv(OUT/'injection_recovery.csv',index=False)
    print(frame.groupby(['depth_ppm','period_days']).new_fundamental_match_1pct.agg(['sum','count']).to_string())
if __name__=='__main__':main()
