"""Archive ExoFOP pages and catalog identity checks; absence is not originality."""
from pathlib import Path
import json, urllib.request, hashlib, datetime, re
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'data'
def main():
    targets=json.loads((D/'sample.json').read_text())['targets']
    toi=json.loads((D/'toi.json').read_text());planets=json.loads((D/'planets.json').read_text()); rows=[]
    for target in targets:
        tic=target['tic']; url=f'https://exofop.ipac.caltech.edu/tess/target.php?id={tic}'; path=D/f'exofop_{tic}.html'
        status='unretrieved'; error='';counts={};aliases=''
        try:
            if not path.exists():
                with urllib.request.urlopen(url,timeout=90) as r:path.write_bytes(r.read())
            html=path.read_text(errors='replace'); status='page archived; manual interpretation required'
            if not re.search(str(tic),html):status='response missing TIC identity; unusable'
            plain=BeautifulSoup(html,'html.parser').get_text(' ',strip=True)
            m=re.search(r'TOIs (\d+) CTOIs (\d+)',plain)
            if m:counts={'toi':int(m.group(1)),'ctoi':int(m.group(2))};status='archived; displayed TOI/CTOI counts extracted'
            m=re.search(r'Star Name\(s\):(.*?)Confirmed Planet',plain)
            if m:aliases=m.group(1).strip()
        except Exception as exc:error=str(exc)
        rows.append({'tic':tic,'toi_matches':[x for x in toi if str(x.get('tid'))==str(tic)],'confirmed_matches':[x for x in planets if re.sub(r'\D','',str(x.get('tic_id','')))==str(tic)],'exofop_url':url,'exofop_status':status,'displayed_counts':counts,'aliases':aliases,'error':error,'sha256':hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None})
        print(tic,status,flush=True)
    (D/'crosschecks.json').write_text(json.dumps({'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'targets':rows},indent=2))
if __name__=='__main__':main()
