"""Extract deployed verified data; stage only if exact literal structure is recognized."""
import argparse, shutil
from pathlib import Path
from common import load,write,validate,index_for
from legacy import extract_pc
from requirements_catalog import validate_catalog, merged_index
def install(root,apply=False):
    p=root/'pc-check.html';s=p.read_text(encoding='utf-8')
    h,g=extract_pc(s);validate(h,g)
    required={'hogwarts','wildhearts','metro','elden','bg3','cyberpunk'}
    if not required<=set(x['id'] for x in g):raise ValueError('missing original game IDs')
    d=root/'data'
    if (d/'games.json').exists():
        old=load(d/'games.json');oldh=load(d/'hardware.json');validate(oldh,old)
        if h!=oldh:raise ValueError('existing hardware conflict, manual merge required')
        if any(x not in old for x in g):raise ValueError('existing seed conflict, manual merge required')
        g=old
    elif any((d/f).exists() for f in ('hardware.json','game-index.json','needs_review.json')):raise ValueError('partial prior data; manual review required')
    marker='<script src="./web/diagnosis-loader.js" defer></script>'
    partial_marker='<script src="./web/partial-diagnosis.js" defer></script>'
    if s.count('</body>')!=1:raise ValueError('unexpected page structure')
    if marker not in s:
        if any(x not in s for x in ('function render(', 'function fillParts(', 'let selected=', 'const GAMES=')):
            raise ValueError('unknown deployed structure; integrate loader manually')
        s=s.replace('</body>',marker+'\n</body>')
    if partial_marker not in s:s=s.replace('</body>',partial_marker+'\n</body>')
    catalog=load(d/'requirements-catalog.json') if (d/'requirements-catalog.json').exists() else []
    validate_catalog(catalog)
    if apply:
        write(d/'hardware.json',h);write(d/'games.json',g)
        if not (d/'needs_review.json').exists():write(d/'needs_review.json',{})
        write(d/'game-index.json',merged_index(g,catalog))
        target=root/'web'/'diagnosis-loader.js';target.parent.mkdir(exist_ok=True)
        source=Path(__file__).resolve().parents[1]/'web'/'diagnosis-loader.js'
        if source.resolve()!=target.resolve():shutil.copyfile(source,target)
        target2=root/'web'/'partial-diagnosis.js'
        source2=Path(__file__).resolve().parents[1]/'web'/'partial-diagnosis.js'
        if source2.resolve()!=target2.resolve():shutil.copyfile(source2,target2)
        if s!=p.read_text(encoding='utf-8'):p.write_text(s,encoding='utf-8')
    return len(g),len(h['CPU']),len(h['GPU'])
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--root',type=Path,default=Path('.'));a.add_argument('--apply',action='store_true');x=a.parse_args()
    print('games, CPU, GPU:',install(x.root,x.apply), 'APPLIED' if x.apply else 'DRY RUN')
