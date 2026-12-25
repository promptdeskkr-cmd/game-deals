"""Conservative partial diagnosis: display the publisher's requirement facts without inventing hardware equivalence."""
import re
from decimal import Decimal, InvalidOperation
from parse_requirements import plain, alternatives, Review
from common import steam_id
LABELS = {
 'os':'os','processor':'processor','memory':'memory','graphics':'graphics',
 'directx':'directx','network':'network','storage':'storage','hard drive':'storage',
 'sound card':'sound','sound':'sound','additional notes':'notes','vr support':'vr',
}
LABEL_RE = r'(?:OS(?:\s*\*)?|Processor|Memory|Graphics|DirectX(?:®)?|Network|Storage|Hard Drive|Sound Card|Sound|Additional Notes|VR Support)'
HEADER = re.compile(r'(?im)^\s*(Minimum|Recommended)\s*:\s*')
def clean(s):
    return ' '.join(s.split())
def split_tiers(raw):
    """Legacy Steam tables sometimes embed recommended inside minimum."""
    out={}
    for tier in ('minimum','recommended'):
        html=raw.get(tier)
        if not isinstance(html,str) or not html.strip():continue
        s=plain(html).strip()
        if not s:continue
        if tier=='minimum':
            # Only clearly marked Recommended: at start of a line (or legacy inline header).
            m=re.search(r'(?im)(?:^|\n)\s*Recommended\s*:',s)
            if m and s[:m.start()].strip():
                out['minimum']=s[:m.start()].strip()
                if not raw.get('recommended'):out['recommended']=s[m.end():].strip()
                continue
        out[tier]=s
    return out
def facts(text):
    s=HEADER.sub('',text,count=1)
    hits=list(re.finditer(r'(?im)(?:^|\n)\s*('+LABEL_RE+r')\s*:\s*',s))
    f={}
    if hits:
        pre=clean(s[:hits[0].start()])
        if pre:f['header']=pre
    for i,m in enumerate(hits):
        k=LABELS[m.group(1).lower().replace(' *','').replace('®','').strip()]
        value=clean(s[m.end():hits[i+1].start() if i+1<len(hits) else len(s)])
        if k in f: f[k]+=' | '+value
        else:f[k]=value
    return f
def mb(value,kind):
    """Only a single, unqualified number. No OS-dependent or mixed requirements."""
    if not value:return None
    s=clean(value)
    pattern=(r'(\d+(?:\.\d+)?)\s*(GB|MB)(?:\s+(?:of\s+system\s+RAM|RAM))?' if kind=='memory'
      else r'(\d+(?:\.\d+)?)\s*(GB|MB)(?:\s+(?:available space|free HD space|free hard drive space))?(?:\s*\(?SSD(?:\s+required)?\)?)?')
    m=re.fullmatch(pattern,s,re.I)
    if not m:return None
    try:
        v=Decimal(m.group(1))*(Decimal(1024 if kind=='memory' else 1000) if m.group(2).lower()=='gb' else 1)
        if not 0<v<=100000000 or v!=v.to_integral_value():return None
        return int(v)
    except InvalidOperation:return None
def prose_quantity(s,kind):
    """Read unique, explicitly labeled numeric facts in a one-line legacy table."""
    pat=(r'(?<![\d.])(\d+(?:\.\d+)?)\s*(GB|MB)\s+RAM\b' if kind=='memory' else r'(?<![\d.])(\d+(?:\.\d+)?)\s*(GB|MB)\s+(?:free hard drive space|available space)\b')
    hits=list(re.finditer(pat,s,re.I))
    if len(hits)!=1:return None
    return mb(hits[0].group(1)+' '+hits[0].group(2),kind)
def os_status(s):
    if not s:return 'unspecified'
    # This only describes listed versions, NOT actual compatibility.
    s=s.replace('®','').replace('™','')
    if not re.search(r'\bWindows\b|\bWindows\d',s,re.I):return 'unspecified'
    if re.search(r'(?<![\d.])(?:10|11)(?![\d.])',s):return 'modern_listed'
    return 'legacy_or_unclear'
def exact_models(s,h,kind):
    if not s:return None
    # Normalization is deliberately narrow; never strip a feature or a clock condition.
    s=s.replace('®','').replace('™','')
    try:return alternatives(s,h,kind)
    except Review:return None
def tier_partial(s,h):
    f=facts(s)
    ram=mb(f.get('memory'),'memory') if f else prose_quantity(s,'memory')
    space=mb(f.get('storage'),'storage') if f else prose_quantity(s,'storage')
    os=f.get('os','')
    disk='ssd' if space is not None and re.search(r'\bSSD\b',f.get('storage',''),re.I) else None
    return {'fields':f,'ram_mb':ram,'storage_mb':space,'disk':disk,
      'os_status':os_status(os),'cpu_ids':exact_models(f.get('processor'),h,'CPU'),
      'gpu_models':exact_models(f.get('graphics'),h,'GPU'),
      'legacy_text':clean(s)[:3500] if not f else '',
      'has_unparsed':bool(not f or any(k not in f for k in ('os','processor','memory','graphics','storage')) or ram is None or space is None)}
def catalog_game(data, app, h, reason):
    if not isinstance(data,dict) or str(data.get('steam_appid'))!=app:raise Review('response App ID mismatch')
    if data.get('type')!='game' or data.get('platforms',{}).get('windows') is not True:raise Review('not base Windows game')
    name=data.get('name')
    if not isinstance(name,str) or not 0<len(name)<=250:raise Review('missing title')
    raw=data.get('pc_requirements')
    if not isinstance(raw,dict):raise Review('no Windows requirement table')
    tiers=split_tiers(raw)
    if not tiers or all(not re.search(r'(?:\bRAM\b|\bprocessor\b|\bgraphics\b|\bstorage\b|\bGB\b|\bMB\b)',s,re.I) for s in tiers.values()):raise Review('no usable Windows requirements')
    rec={'id':'steam-'+app,'name':name,'url':'https://store.steampowered.com/app/'+app+'/','status':'partial','reason':str(reason)[:350],'tiers':{k:tier_partial(s,h) for k,s in tiers.items()}}
    try:validate_catalog([rec])
    except ValueError as e:raise Review(str(e)) from e
    return rec
def validate_catalog(rows):
    if not isinstance(rows,list):raise ValueError('catalog must be list')
    seen=set()
    for g in rows:
        app=steam_id(g.get('url'))
        if not app or g.get('id')!='steam-'+app or app in seen or g.get('status')!='partial':raise ValueError('catalog identity')
        seen.add(app)
        if not isinstance(g.get('name'),str) or not g['name'] or len(g['name'])>250:raise ValueError('catalog title')
        if not isinstance(g.get('tiers'),dict) or not g['tiers']:raise ValueError('catalog tiers')
        for key,t in g['tiers'].items():
            if key not in ('minimum','recommended') or not isinstance(t.get('fields'),dict):raise ValueError('catalog tier')
            if any(k not in (*LABELS.values(),'header') or not isinstance(v,str) or len(v)>5000 for k,v in t['fields'].items()):raise ValueError('catalog field')
            if not isinstance(t.get('legacy_text'),str) or len(t['legacy_text'])>3500:raise ValueError('catalog legacy')
            for k in ('ram_mb','storage_mb'):
                v=t.get(k)
                if v is not None and (type(v)!=int or not 0<v<=100000000):raise ValueError('catalog numeric')
            if t.get('disk') not in (None,'ssd') or t.get('os_status') not in ('unspecified','modern_listed','legacy_or_unclear'):raise ValueError('catalog constraints')
    return True
def merged_index(games,catalog):
    from common import index_for
    out=index_for(games)
    for g in catalog:
        app=steam_id(g['url'])
        if app not in out:out[app]=g['id']
    return out
