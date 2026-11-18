"""SAP/background/moment centroid diagnostics, not difference-image localization."""
from analyze import *
from scipy.stats import spearmanr
def main():
    targets=json.loads((D/'sample.json').read_text())['targets'];results={r['tic']:r for r in json.loads((D/'results.json').read_text())};summary=[]
    for target in targets:
        if target['role']!='search':continue
        row=results[target['tic']];fig,ax=plt.subplots(4,2,figsize=(12,11));metrics=[]
        for f in target['files']:
            with fits.open(D/f['file']) as h:
                a=h[1].data;good=(a['QUALITY']==0)&np.isfinite(a['TIME']);t=a['TIME'][good].astype(float)
                flux=a['PDCSAP_FLUX'][good].astype(float);phase=((t-row['epoch_btjd']+row['period_days']/2)%row['period_days']-row['period_days']/2)*24
                vals=[a['SAP_FLUX'][good].astype(float),a['SAP_BKG'][good].astype(float),a['MOM_CENTR1'][good].astype(float),a['MOM_CENTR2'][good].astype(float)]
                labels=['Normalized SAP','Background (e-/s)','Moment column offset (pixels)','Moment row offset (pixels)']
                for j,v in enumerate(vals):
                    if j==0:v=v/np.nanmedian(v)
                    if j>=2:v=v-np.nanmedian(v)
                    m=np.isfinite(v)&np.isfinite(flux)
                    ax[j,0].plot(t[m][::5],v[m][::5],'.',ms=1,label=f'S{f["sector"]}')
                    ax[j,1].plot(phase[m][::5],v[m][::5],'.',ms=1)
                    ax[j,0].set_ylabel(labels[j]); ax[j,1].set_xlim(-row['duration_hours']*3,row['duration_hours']*3)
                    if j>0:metrics.append({'sector':f['sector'],'channel':labels[j],'raw_pdcsap_spearman':float(spearmanr(flux[m],v[m]).statistic),'n_points':int(m.sum())})
        ax[-1,0].set_xlabel('BTJD');ax[-1,1].set_xlabel('Hours from BLS epoch');ax[0,0].legend();fig.suptitle(f'TIC {target["tic"]}: ancillary checks; points decimated for display only')
        fig.tight_layout();fig.savefig(P/f'{target["tic"]}_ancillary.png',dpi=130);plt.close(fig)
        summary.append({'tic':target['tic'],'correlations':metrics,'warning':'Raw correlations can reflect trends and spacecraft motion. No pixel-level localization or false-positive probability inferred.'})
    (D/'ancillary_checks.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':main()
