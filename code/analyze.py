"""Offline TESS pilot: BLS and independent TLS searches; no discovery inference.
Run with OMP_NUM_THREADS=2. All times are BTJD (BJD_TDB - 2457000).
"""
from pathlib import Path
import json, warnings, os
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parents[2]/'work'/'mpl'))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from scipy.ndimage import median_filter
from transitleastsquares import transitleastsquares
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'data'; P=ROOT/'plots'
DUR=np.array([.04,.06,.09,.13,.18,.24])
def classify(row):
    if row['role']=='control':
        row['status']='known-planet recovery control; not an original candidate'
        row['triage_pass']=False
        return row
    row['triage_pass']=bool(row['depth_snr_white']>=8 and row['methods_agree_1pct'] and row['tls_sde']>=7 and row['odd_even_sigma']<3 and abs(row['secondary_sigma'])<3 and row['observed_events']>=3 and row['trend_stable_1pct'] and len(row['sector_tests'])>=2 and all(s['snr']>=3 for s in row['sector_tests']))
    row['status']='needs pixel-level vetting; originality unestablished' if row['triage_pass'] else 'not promoted by pilot triage; planetary origin unestablished'
    return row
def read(target,window=1.,injection=None):
    pieces=[]; headers=[]
    for f in target['files']:
        with fits.open(D/f['file']) as h:
            a=h[1].data; hdr=h[1].header
            good=(a['QUALITY']==0)&np.isfinite(a['TIME'])&np.isfinite(a['PDCSAP_FLUX'])&(a['PDCSAP_FLUX']>0)&np.isfinite(a['PDCSAP_FLUX_ERR'])&(a['PDCSAP_FLUX_ERR']>0)
            t=a['TIME'][good].astype(float); raw=a['PDCSAP_FLUX'][good].astype(float); e=a['PDCSAP_FLUX_ERR'][good].astype(float)
            order=np.argsort(t); t,raw,e=t[order],raw[order],e[order]
            y=raw/np.median(raw); e=e/np.median(raw)
            if injection is not None:
                ip,it0,idepth,iduration=injection
                # Multiplicative synthetic box before detrending and binning.
                y*=1-idepth*(abs((t-it0+ip/2)%ip-ip/2)<iduration/2)
            # Never smooth across a spacecraft gap. Preserve negative excursions.
            trend=np.ones(len(t)); breaks=np.r_[0,np.where(np.diff(t)>.3)[0]+1,len(t)]
            for lo,hi in zip(breaks[:-1],breaks[1:]):
                if hi-lo<10: continue
                width=max(3,int(window/np.median(np.diff(t[lo:hi])))|1)
                trend[lo:hi]=median_filter(y[lo:hi],size=width,mode='nearest')
            flat=y/trend; err=e/trend
            # Remove only large upward excursions (flares); no downward clipping.
            scatter=1.4826*np.median(abs(flat-np.median(flat)))
            keep=flat<np.median(flat)+8*scatter
            t,y,flat,err=t[keep],y[keep],flat[keep],err[keep]
            # Weighted ten-minute bins. Do not bridge missing observations.
            labels=np.floor((t-t[0])*144).astype(int)
            for label in np.unique(labels):
                m=labels==label; w=1/err[m]**2
                pieces.append([np.average(t[m],weights=w),np.average(flat[m],weights=w),np.sqrt(1/w.sum()),f['sector'],np.average(y[m],weights=w)])
            headers.append({'sector':f['sector'],'crowdsap':hdr.get('CROWDSAP'),'flfrcsap':hdr.get('FLFRCSAP'),'tessmag':h[0].header.get('TESSMAG'),'radius':h[0].header.get('RADIUS'),'teff':h[0].header.get('TEFF')})
    arr=np.array(pieces); arr=arr[np.argsort(arr[:,0])]
    return arr,headers
def search(a):
    t,y,e=a[:,:3].T
    b=BoxLeastSquares(t,y,e)
    r=b.autopower(DUR,minimum_period=.6,maximum_period=12,frequency_factor=1,oversample=10)
    k=np.argmax(r.power)
    return b,r,k
def depth(t,y,e,p,t0,d,offset=0,parity=None):
    phase=(t-t0-offset*p+p/2)%p-p/2
    m=abs(phase)<d/2
    if parity is not None: m &= (np.rint((t-t0)/p).astype(int)%2==parity)
    out=abs(phase)>1.5*d
    if m.sum()<3 or out.sum()<3:return (float('nan'),float('nan'),int(m.sum()))
    w=1/e**2; v=np.average(y[out],weights=w[out])-np.average(y[m],weights=w[m])
    # Empirical point scatter floor: still not a red-noise false alarm probability.
    sig=max(1.,np.std(y[out])/np.median(e[out]))*np.sqrt(1/w[m].sum()+1/w[out].sum())
    return float(v),float(sig),int(m.sum())
def run(target):
    tic=target['tic']; print('analyze',tic,flush=True)
    a,headers=read(target); np.savez_compressed(D/f'{tic}_processed.npz',array=a,columns=['btjd','flat_flux','flux_err','sector','normalized_pdcsap'])
    t,y,e=a[:,:3].T; b,r,k=search(a)
    p,t0,d=map(float,[r.period[k],r.transit_time[k],r.duration[k]])
    dep,se,n=depth(t,y,e,p,t0,d)
    odd=depth(t,y,e,p,t0,d,parity=1); even=depth(t,y,e,p,t0,d,parity=0); sec=depth(t,y,e,p,t0,d,offset=.5)
    events=[]
    for epoch in np.unique(np.rint((t-t0)/p).astype(int)):
        m=abs(t-(t0+epoch*p))<d/2
        if m.sum()>=3: events.append({'epoch':int(epoch),'sector':int(np.median(a[m,3])),'points':int(m.sum()),'depth':float(1-np.average(y[m],weights=1/e[m]**2))})
    tls=transitleastsquares(t,y,e).power(period_min=.6,period_max=12,n_transits_min=3,use_threads=2,show_progress_bar=False,verbose=False,oversampling_factor=3,duration_grid_step=1.2)
    # TLS uses a solar default template; stellar parameters are not inferred here.
    tp=float(tls.period); agree=abs(tp-p)/p<.01
    a2,_=read(target,window=2.); _,r2,k2=search(a2); p2=float(r2.period[k2])
    sectors=[]
    for s in np.unique(a[:,3]):
        m=a[:,3]==s; sd=depth(t[m],y[m],e[m],p,t0,d)
        sectors.append({'sector':int(s),'depth':sd[0],'error':sd[1],'snr':sd[0]/sd[1]})
    oe=abs(odd[0]-even[0])/np.hypot(odd[1],even[1])
    secondary=sec[0]/sec[1]
    row={'tic':tic,'role':target['role'],'name':target['name'],'n_bins':len(t),'sectors':len(headers),'period_days':p,'epoch_btjd':t0,'duration_hours':24*d,'depth_ppm':dep*1e6,'depth_snr_white':dep/se,'odd_even_sigma':oe,'secondary_sigma':secondary,'observed_events':len(events),'tls_period_days':tp,'tls_sde':float(tls.SDE),'methods_agree_1pct':agree,'two_day_trend_period':p2,'trend_stable_1pct':abs(p2-p)/p<.01,'sector_tests':sectors,'headers':headers,'events':events}
    # Triage only; these thresholds are not calibrated discovery significance.
    row=classify(row)
    fig,ax=plt.subplots(3,2,figsize=(12,10))
    ax[0,0].plot(t,a[:,4],'.',ms=1);ax[0,0].set(xlabel='BTJD',ylabel='Normalized PDCSAP')
    ax[0,1].plot(t,y,'.',ms=1);ax[0,1].set(xlabel='BTJD',ylabel='Detrended flux')
    ax[1,0].plot(r.period,r.power);ax[1,0].axvline(p,c='r');ax[1,0].set(xlabel='BLS period (d)',ylabel='Log likelihood power')
    ax[1,1].plot(tls.periods,tls.power);ax[1,1].set(xlabel='TLS period (d)',ylabel='TLS power')
    phase=(t-t0+p/2)%p-p/2
    for s in np.unique(a[:,3]):
        m=a[:,3]==s; ax[2,0].plot(phase[m]*24,y[m],'.',ms=2,label=f'Sector {int(s)}')
    ax[2,0].set(xlim=(-3*d*24,3*d*24),xlabel='Hours from transit',ylabel='Flux');ax[2,0].legend()
    for parity in [0,1]:
        m=np.rint((t-t0)/p).astype(int)%2==parity; ax[2,1].plot(phase[m]*24,y[m],'.',ms=2,label=['Even','Odd'][parity])
    ax[2,1].set(xlim=(-3*d*24,3*d*24),xlabel='Hours from transit',ylabel='Flux');ax[2,1].legend()
    fig.suptitle(f'TIC {tic} | {target["role"]} | BLS {p:.6f} d; TLS {tp:.6f} d\nDiagnostic signal only; no planet validation')
    fig.tight_layout();fig.savefig(P/f'{tic}_diagnostics.png',dpi=150);plt.close(fig)
    (D/f'{tic}_result.json').write_text(json.dumps(row,indent=2,allow_nan=True));return row
def main():
    targets=json.loads((D/'sample.json').read_text())['targets'];rows=[]
    # Search sample is gated on recovery of two known planets at the fundamental.
    catalog=json.loads((D/'planets.json').read_text())
    expected={tic:float(next(x['pl_orbper'] for x in catalog if x['pl_name']==name)) for tic,name in [(100100827,'WASP-18 b'),(25155310,'WASP-126 b')]}
    for target in targets:
        path=D/f'{target["tic"]}_result.json'
        row=classify(json.loads(path.read_text()) if path.exists() else run(target));rows.append(row)
        path.write_text(json.dumps(row,indent=2))
        if target['role']=='control':
            p0=expected[target['tic']]
            if abs(row['period_days']/p0-1)>.01 or abs(row['tls_period_days']/p0-1)>.01:
                raise RuntimeError(f'Validation failed: TIC {target["tic"]}; search halted')
        (D/'results.json').write_text(json.dumps(rows,indent=2))
    simple=[{k:v for k,v in r.items() if k not in ['sector_tests','headers','events']} for r in rows]
    pd.DataFrame(simple).sort_values(['role','triage_pass','depth_snr_white'],ascending=[True,False,False]).to_csv(ROOT/'ranked_signals.csv',index=False)
if __name__=='__main__':main()
