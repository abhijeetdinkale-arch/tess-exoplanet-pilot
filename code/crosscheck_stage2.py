"""Archive ExoFOP pages and catalog identity checks for the expanded sample."""
from pathlib import Path
import json,shutil,urllib.request
from concurrent.futures import ThreadPoolExecutor
import crosscheck as base
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'stage2';D=OUT/'data'
def main():
    for name in ['toi.json','planets.json']:shutil.copy2(ROOT/'data'/name,D/name)
    targets=json.loads((D/'sample.json').read_text())['targets']
    def fetch(target):
        p=D/f'exofop_{target["tic"]}.html'
        if not p.exists():
            with urllib.request.urlopen(f'https://exofop.ipac.caltech.edu/tess/target.php?id={target["tic"]}',timeout=120) as r:p.write_bytes(r.read())
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(fetch,targets))
    base.ROOT=OUT;base.D=D;base.main()
if __name__=='__main__':main()
