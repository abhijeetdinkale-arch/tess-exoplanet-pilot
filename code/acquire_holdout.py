"""Request genuinely later SPOC observations for the first initial-screen lead.
The lead is not a discovery; it already fails the red-noise S/N gate.
"""
from pathlib import Path
import json,urllib.request,hashlib
from astroquery.mast import Observations
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'stage2';D=OUT/'data'
def main():
    tic=31779649
    obs=Observations.query_criteria(target_name=str(tic),obs_collection='TESS')
    products=Observations.get_product_list(obs)
    rows=[]
    for p in products:
        name=str(p['productFilename'])
        if name.endswith('_lc.fits') and name.startswith('tess'):
            import re
            match=re.search(r'-s(\d+)-',name)
            if match and 4<int(match.group(1))<=110:
                rows.append({'sector':int(match.group(1)),'file':name,'url':'https://mast.stsci.edu/api/v0.1/Download/file/?uri='+str(p['dataURI'])})
    rows.sort(key=lambda r:(r['sector'],r['file']))
    unique=[]
    for row in rows:
        if row['sector'] not in [x['sector'] for x in unique]:unique.append(row)
    selected=unique[:2]
    for f in selected:
        p=D/f['file']
        if not p.exists():
            with urllib.request.urlopen(f['url'],timeout=120) as r:p.write_bytes(r.read())
        f['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    star=next(t for t in json.loads((D/'sample.json').read_text())['targets'] if t['tic']==tic)
    target={**star,'files':selected,'name':'later-sector holdout, weak preliminary signal'}
    (D/'holdout_sample.json').write_text(json.dumps({'target':target,'available_later_files':unique,'rule':'First two distinct SPOC sectors after sector 4; picked without seeing flux'},indent=2))
    print('Holdout sectors:',[f['sector'] for f in selected],flush=True)
if __name__=='__main__':main()
