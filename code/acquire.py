"""Deterministic pilot selection and public data acquisition. No external writes."""
from pathlib import Path
import urllib.request, urllib.parse, json, re, random, hashlib, datetime
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'data'
def fetch(url,path):
    if not path.exists():
        with urllib.request.urlopen(url,timeout=120) as r: path.write_bytes(r.read())
    return path.read_bytes()
def tap(query,name):
    url='https://exoplanetarchive.ipac.caltech.edu/TAP/sync?'+urllib.parse.urlencode({'query':query,'format':'json'})
    return json.loads(fetch(url,D/name))
def main():
    toi=tap('select tid,toi,toipfx,tfopwg_disp,pl_orbper from toi','toi.json')
    planets=tap('select pl_name,hostname,tic_id,pl_orbper from pscomppars','planets.json')
    excluded={int(x['tid']) for x in toi if x.get('tid')}
    excluded|={int(re.sub(r'\D','',str(x['tic_id']))) for x in planets if x.get('tic_id') and re.sub(r'\D','',str(x['tic_id']))}
    manifests={}
    for s in [1,2]:
        p=D/f'sector_{s}_manifest.sh'
        fetch(f'https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{s}_lc.sh',p)
        manifests[s]={int(m.group(2)):(m.group(1),m.group(3)) for m in re.finditer(r'-o (\S+-s\d+-(\d+)-\S+\.fits) (https://\S+)',p.read_text())}
    eligible=sorted((set(manifests[1])&set(manifests[2]))-excluded)
    sample=random.Random(20261119).sample(eligible,8)
    records=[]
    controls=[(100100827,'WASP-18 b'),(25155310,'WASP-126 b')]
    for tic,name in controls+[(t,'catalog-screened pilot') for t in sample]:
        files=[]
        for s in [1,2]:
            if tic not in manifests[s]: continue
            filename,url=manifests[s][tic]; p=D/filename
            print('download',tic,s,flush=True); fetch(url,p)
            files.append({'sector':s,'file':filename,'url':url,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
        records.append({'tic':tic,'role':'control' if (tic,name) in controls else 'search','name':name,'files':files})
    (D/'sample.json').write_text(json.dumps({'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seed':20261119,'eligible_count':len(eligible),'rule':'SPOC sector 1 and 2 intersection, excluding all current TOI and pscomppars TIC IDs; uniform random eight','targets':records},indent=2))
if __name__=='__main__': main()
