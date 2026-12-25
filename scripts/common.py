import json, re, os, tempfile
from pathlib import Path
from urllib.parse import urlsplit
from datetime import datetime, timezone
def now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def steam_id(url):
    if not isinstance(url,str):return None
    try:u=urlsplit(url)
    except ValueError:return None
    if u.scheme!='https' or u.netloc.lower()!='store.steampowered.com':return None
    m=re.fullmatch(r'/app/([1-9][0-9]{0,9})(?:/[^?#]*)?',u.path)
    return m.group(1) if m else None
def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p, obj):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    b=(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
    if p.exists() and p.read_bytes()==b:return False
    fd,tmp=tempfile.mkstemp(prefix='.'+p.name,dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f:f.write(b);f.flush();os.fsync(f.fileno())
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return True
def validate(h,games):
    assert isinstance(h,dict) and isinstance(games,list) and len(games)>=6,'seed missing'
    ids={}
    for kind in ('CPU','GPU'):
        rows=h[kind];assert isinstance(rows,list) and rows
        ids[kind]=set()
        for m in rows:
            assert isinstance(m,dict) and re.fullmatch(r'[a-z0-9-]+',m['id'])
            assert m['id'] not in ids[kind] and isinstance(m['name'],str)
            assert m['brand'] in ('AMD','Intel','NVIDIA','ARM')
            assert m['score'] is None or type(m['score']) is int and m['score']>0
            ids[kind].add(m['id'])
    seen=set();apps=set()
    for g in games:
        assert isinstance(g,dict) and re.fullmatch(r'[a-z0-9-]+',g['id']) and g['id'] not in seen
        seen.add(g['id'])
        app=steam_id(g['url']);assert app and app not in apps
        apps.add(app)
        assert all(isinstance(g[k],str) and g[k] for k in ('name','en','note'))
        for key in ('min','rec'):
            r=g[key]
            assert isinstance(r['cpu'],list) and r['cpu'] and all(x in ids['CPU'] for x in r['cpu'])
            assert isinstance(r['gpu'],list) and r['gpu'] and all(x['id'] in ids['GPU'] and (x['vram'] is None or type(x['vram']) is int and 0<x['vram']<=128) for x in r['gpu'])
            assert all(type(r[k]) is int and 0<r[k]<=100000 for k in ('ram','storage'))
            assert r['disk'] in ('any','ssd','preferred') and isinstance(r['target'],str)
    return True
def index_for(games):
    return {steam_id(g['url']):g['id'] for g in games}
