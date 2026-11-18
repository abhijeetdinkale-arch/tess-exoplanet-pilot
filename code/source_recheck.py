"""Re-fetch each public source without using the local cache; compare SHA-256.
Never modifies observations. This does not repair invalid embedded checksums.
"""
from pathlib import Path
import json,urllib.request,hashlib,datetime
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'data'
def check(f):
    with urllib.request.urlopen(f['url'],timeout=120) as r:
        blob=r.read();url=r.geturl()
    actual=hashlib.sha256(blob).hexdigest()
    return {'file':f['file'],'retrieval_url':f['url'],'resolved_url':url,'bytes':len(blob),'sha256':actual,'matches_original_download':actual==f['sha256']}
def main():
    sample=json.loads((D/'sample.json').read_text());files=[f for t in sample['targets'] for f in t['files']]
    with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(check,files))
    (D/'source_recheck.json').write_text(json.dumps({'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':results,'interpretation':'Repeated retrieval identity only; does not validate upstream embedded checksum or independently certify original NASA bytes.'},indent=2))
    assert all(x['matches_original_download'] for x in results)
    print('All',len(results),'re-fetched public files match original SHA-256 values')
if __name__=='__main__':main()
