"""Stage 2: fixed, stellar-metadata-prioritized, >=3-sector sample.
Reads public services only. Keeps the first pilot and its snapshots unchanged.
"""
from pathlib import Path
import urllib.request,urllib.parse,json,re,random,hashlib,datetime,math,shutil
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'stage2';D=OUT/'data'
D.mkdir(parents=True,exist_ok=True);(OUT/'plots').mkdir(exist_ok=True)
def fetch(url,path,data=None):
    if not path.exists():
        request=urllib.request.Request(url,data=data)
        with urllib.request.urlopen(request,timeout=120) as r:blob=r.read()
        path.write_bytes(blob)
    return path.read_bytes()
def main():
    manifests={}
    for s in [1,2,3,4]:
        p=D/f'sector_{s}_manifest.sh';old=ROOT/'data'/p.name
        if old.exists() and not p.exists():shutil.copyfile(old,p)
        fetch(f'https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{s}_lc.sh',p)
        manifests[s]={int(m.group(2)):(m.group(1),m.group(3)) for m in re.finditer(r'-o (\S+-s\d+-(\d+)-\S+\.fits) (https://\S+)',p.read_text())}
    toi=json.loads((ROOT/'data/toi.json').read_text());planets=json.loads((ROOT/'data/planets.json').read_text())
    excluded={int(x['tid']) for x in toi if x.get('tid')}
    excluded|={int(re.sub(r'\D','',str(x['tic_id']))) for x in planets if x.get('tic_id') and re.sub(r'\D','',str(x['tic_id']))}
    excluded|={x['tic'] for x in json.loads((ROOT/'data/sample.json').read_text())['targets']}
    allids=set().union(*[set(m) for m in manifests.values()])
    eligible=sorted(t for t in allids-excluded if sum(t in m for m in manifests.values())>=3)
    sampled=random.Random(20261120).sample(eligible,min(512,len(eligible)))
    metadata=[]
    for j in range(0,len(sampled),128):
        request={'service':'Mast.Catalogs.Filtered.Tic.Rows','format':'json','pagesize':1000,'page':1,'params':{'columns':'ID,ra,dec,Tmag,rad,mass,Teff,logg,contratio','filters':[{'paramName':'ID','values':[str(t) for t in sampled[j:j+128]]}]}}
        path=D/f'tic_metadata_{j//128}.json';payload=urllib.parse.urlencode({'request':json.dumps(request)}).encode()
        resp=json.loads(fetch('https://mast.stsci.edu/api/v0/invoke',path,payload))
        if resp.get('status') not in ['COMPLETE']:raise RuntimeError(str(resp)[:500])
        metadata+=resp['data'];print('metadata',len(metadata),flush=True)
    def num(r,k):
        try:return float(r[k]) if r[k] is not None else float('nan')
        except (ValueError,KeyError):return float('nan')
    acceptable=[r for r in metadata if .25<=num(r,'rad')<=1.5 and 8<=num(r,'Tmag')<=12.5 and 2800<=num(r,'Teff')<=6500 and num(r,'logg')>=4.0 and 0<=num(r,'contratio')<=.1]
    # Approximate fixed-radius transit S/N proxy: R^-2 times photon rate^0.5.
    acceptable.sort(key=lambda r:(num(r,'Tmag')+10*math.log10(num(r,'rad')),int(r['ID'])))
    selected=acceptable[:24]
    if len(selected)<12:raise RuntimeError(f'Only {len(selected)} stars pass metadata cuts')
    records=[];jobs=[]
    for star in selected:
        tic=int(star['ID']);files=[]
        for s,m in manifests.items():
            if tic not in m:continue
            filename,url=m[tic];files.append({'sector':s,'file':filename,'url':url});jobs.append((filename,url))
        records.append({'tic':tic,'role':'search','name':'metadata-screened dwarf','stellar_metadata':star,'files':files})
    def download(job):
        name,url=job;blob=fetch(url,D/name);return name,hashlib.sha256(blob).hexdigest()
    with ThreadPoolExecutor(max_workers=4) as pool:hashes=dict(pool.map(download,jobs))
    for target in records:
        for f in target['files']:f['sha256']=hashes[f['file']]
    out={'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seed':20261120,'eligible_multisector_ids':len(eligible),'metadata_pool_ids':sampled,'metadata_acceptable_count':len(acceptable),'rule':'Exclude pilot and all cached TOI/confirmed TIC hosts; >=3 sectors among 1-4; random 512 pool; rad 0.25-1.5 R_sun, Tmag 8-12.5, Teff 2800-6500 K, logg>=4, contratio 0-0.1; choose up to 24 lowest Tmag+10log10(radius). Not a completeness sample.','targets':records}
    (D/'sample.json').write_text(json.dumps(out,indent=2));print('Selected',len(records),'targets;',len(jobs),'light curves',flush=True)
if __name__=='__main__':main()
