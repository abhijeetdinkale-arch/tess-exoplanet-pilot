"""Reproducible identity cross-matches to specific published catalogs.
No catalog non-match is treated as evidence of originality.
"""
from pathlib import Path
import json,re,csv,io,urllib.request,hashlib
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'stage2/data'
SOURCES={
 'newton2018_rotation.tsv':'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AJ/156/217/table1&-out.all=1&-out.max=unlimited',
 'gunther2020_flare_stars.tsv':'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AJ/159/60/table2&-out.all=1&-out.max=unlimited',
 'tess_eb_catalog_v1.csv':'https://archive.stsci.edu/hlsps/tess-ebs/hlsp_tess-ebs_tess_lcf-ffi_s0001-s0026_tess_v1.0_cat.csv'}
def tsv(path):
    lines=[line for line in path.read_text().splitlines() if line and not line.startswith('#')]
    assert lines[0].startswith('recno\t')
    return [{k:v.strip() for k,v in row.items()} for row in csv.DictReader(io.StringIO('\n'.join([lines[0]]+[x for x in lines[1:] if x.split('\t')[0].strip().isdigit()])),delimiter='\t')]
def main():
    for name,url in SOURCES.items():
        path=D/name
        if not path.exists():
            with urllib.request.urlopen(url,timeout=120) as r:path.write_bytes(r.read())
    rotation=tsv(D/'newton2018_rotation.tsv');flares=tsv(D/'gunther2020_flare_stars.tsv');ebs=list(csv.DictReader((D/'tess_eb_catalog_v1.csv').open()))
    checks=json.loads((D/'crosschecks.json').read_text())['targets'];rows=[]
    for target in checks:
        tic=target['tic'];match=re.search(r'2MASS J([0-9+\-]+)',target['aliases']);tmass=match.group(1) if match else None
        rows.append({'tic':tic,'tmass':tmass,'newton2018_matches':[x for x in rotation if x['2MASS']==tmass],'gunther2020_matches':[x for x in flares if x['TIC']==str(tic)],'tess_eb_v1_matches':[x for x in ebs if x['tess_id']==str(tic)]})
    (D/'published_catalog_matches.json').write_text(json.dumps({'sources':[{'file':n,'url':u,'sha256':hashlib.sha256((D/n).read_bytes()).hexdigest()} for n,u in SOURCES.items()],'targets':rows,'limitation':'Only three specific catalogs, with exact identifiers. No comprehensive bibliography, VSX, coordinate match, latest EB catalog, or all TESS variability catalog search. No-match never establishes novelty.'},indent=2))
    for r in rows:
        if r['newton2018_matches'] or r['gunther2020_matches'] or r['tess_eb_v1_matches']:
            print(r['tic'],'rotation',[x['Per'] for x in r['newton2018_matches']],'flare-period',[x['Prot'] for x in r['gunther2020_matches']],'EB',len(r['tess_eb_v1_matches']))
if __name__=='__main__':main()
